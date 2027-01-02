--!strict
-- Sculpt (2026-12-21, owner: "especially the font, I really wanted the glow / special effects we have in the title to be
-- everywhere in our game"): draws a TextLabel's words in the title's sculpted letters. Roblox takes no fonts of our own, so
-- the letters are sprites (tools/art/title_font.py) laid over the label, one or two layers above one shared outline layer.
-- The TextLabel stays the model: code goes on setting Text, TextColor3, TextTransparency, MaxVisibleGraphemes (a typewriter)
-- and its size; the letters follow. The engine's own glyphs hide behind MaxVisibleGraphemes = 0.
--   Sculpt.attach(label)        UITheme.label calls it for every label it makes
--   attribute SculptPaint       "sky" | "gold" | "white" | "cash" (the title's two paints and the number paints) or a Color3;
--                               without it the paint follows the label's UIGradient, or its TextColor3
--   attribute SculptGlint = true  a glint runs over the letters every few seconds (window titles, rewards); they glow too
--   attribute SculptGlow = true   only the light behind the letters, in their own colour (the HUD's currencies)
-- The engine's text stays where sprites would read worse: small lines in Montserrat, letters under EM_MIN px, dark words on
-- light boxes, more than LONG letters, characters the sheets do not have; and everywhere until the sheets have loaded.
-- Other languages (2027-01-02): Roblox writes the translation (assets/locale/words.csv, tools/locale_words.py) into LocalizedText and
-- leaves Text alone, so the letters read LocalizedText. A translation with letters the sheets lack (accents, Cyrillic, Japanese
-- ...) shows in Roblox's own font with the same colour and an outline, as small as its box asks: in Fredoka One where it has the
-- letters, else in the small lines' Montserrat, whose stand-ins for other scripts are as bold as ours (Fredoka One's are thin).
-- A hidden window's labels wait until it is first shown; warm-up lays them out a little every frame before that.
local ContentProvider = game:GetService("ContentProvider")
local LocalizationService = game:GetService("LocalizationService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TextService = game:GetService("TextService")

local F = require(script.Parent:WaitForChild("SculptFont") :: ModuleScript) :: any
local ids = require(script.Parent:WaitForChild("UIAssetIds") :: ModuleScript) :: any

local Sculpt = {}

local INK = Color3.fromRGB(16, 26, 92)
local WHITE = Color3.new(1, 1, 1)
local EM_MIN = 10 -- px of an em on the screen
local LONG = 44 -- letters
local OTHER = "[\196-\225\227-\237]" -- letters beyond Western Europe's (not \226: dots, arrows, stars)
local BOLD = Enum.Font.MontserratBlack -- the small lines' font (an Enum.Font, not a Font.new: who measures words asks the label for it)
local TINY = 7 -- px: a translation may go down to this size, our own words stop at their label's least
local LINE = 1.16 -- ems a line takes in its box
local SIDE = F.Outline -- ems the outline reaches past the words left and right
-- 2026-12-22 (owner: the text "looks a little cheaper"): the letters are cut fatter than the font's, so they stand that much
-- further apart; at the font's own distances their fronts touched and a word ran together
local FAT = F.Fat
local BUDGET = 0.005 -- seconds of a frame the letters may use; the rest of a window's words follow on the next frames
local WARM = 0.0012 -- the same for the warm-up of hidden windows
local GLINT = { Every = 4.2, Speed = 26, Width = 2.4 } -- seconds between glints, letters a second, letters it covers
local SHEETS = {} :: { [string]: string }
for _, n in { "back", "sky", "gold", "white", "cash", "tint", "gloss" } do
	SHEETS[n] = ids[F.Set .. n] or ""
end
local LIGHT = ids[F.Set .. "glow"] :: string? -- the light behind the words: its colour by paint, and how strong it is
local GLOWS = { sky = Color3.fromRGB(56, 200, 255), gold = Color3.fromRGB(255, 166, 34), white = Color3.fromRGB(150, 196, 255), cash = Color3.fromRGB(90, 240, 90) }
local GLOW = 0.8
local PLAIN = { sky = Color3.fromRGB(96, 214, 255), gold = Color3.fromRGB(255, 208, 64), white = WHITE, cash = Color3.fromRGB(128, 236, 104) } -- the paints in one colour
local ready = false -- the sheets are in memory
local keep = Instance.new("ScreenGui") -- a speck of each sheet stays on screen, so none drops out of memory and comes back late
keep.Name, keep.ResetOnSpawn, keep.DisplayOrder = "SculptSheets", false, -100
local me = Players.LocalPlayer
local probe: TextLabel? = nil -- tells what a text becomes in the player's language
local spent, words = 0, 0 -- this run's cost, readable on the gui above in Studio (tools/text_shots.py)

type Run = { ch: string, paint: any } -- paint nil = the label's own
type State = {
	label: TextLabel, holder: Frame?, shape: UIAspectRatioConstraint?, layers: { Frame }, cells: { { ImageLabel } }, used: number,
	runs: { Run }?, text: string, typed: number, ratio: number, on: boolean, world: boolean, glint: boolean, glow: boolean, scaled: boolean,
	ink: UIStroke?, -- a translation's outline
	was: Enum.Font?, -- the label's own font, while a translation stands in BOLD
}

local states: { [TextLabel]: State } = {}
local glints: { [TextLabel]: State } = {}
local dirty: { [TextLabel]: boolean } = {}
local moved: { Frame } = {} -- this flush's letters that showed another text before
local flushing = false
local hooks: { [Instance]: { [TextLabel]: boolean } } = {} -- a hidden ancestor -> the labels waiting for it
local warm: { TextLabel } = {}

-- "white" on a near-white, the matching paint on a gold, green or sky colour, else the colour itself; nil = too dark
local function paintOf(c: Color3): any
	local h, s, v = c:ToHSV()
	if v < 0.42 then
		return nil
	elseif s < 0.16 and v > 0.84 then
		return "white"
	elseif h > 0.1 and h < 0.16 and s > 0.45 and v > 0.85 then
		return "gold"
	elseif h > 0.22 and h < 0.4 and s > 0.4 and v > 0.68 then
		return "cash"
	elseif h > 0.49 and h < 0.6 and s > 0.35 and v > 0.85 then
		return "sky"
	end
	return c
end

local function colorOf(s: string): Color3?
	if string.sub(s, 1, 1) == "#" then
		local ok, c = pcall(Color3.fromHex, s)
		return if ok then c else nil
	end
	local r, g, b = string.match(s, "rgb%((%d+),%s*(%d+),%s*(%d+)%)")
	return if r then Color3.fromRGB(tonumber(r) :: number, tonumber(g) :: number, tonumber(b) :: number) else nil
end

local ENTITY = { ["&lt;"] = "<", ["&gt;"] = ">", ["&amp;"] = "&", ["&quot;"] = '"', ["&apos;"] = "'" }

-- signs without a letter of their own on the sheets, and the letter that looks the same (one such sign, and the whole line
-- fell back to the engine's plain letters)
local ALIKE = { ["\194\160"] = " ", ["\226\128\153"] = "'", ["\194\183"] = "•", ["|"] = "I" }

-- a text's letters one by one with their colours; nil when the sheets cannot draw them
local function read(text: string, tags: boolean): { Run }?
	local rich = tags and (string.find(text, "<", 1, true) or string.find(text, "&", 1, true)) ~= nil
	local out: { Run } = {}
	local stack: { any } = {}
	local i, n = 1, #text
	while i <= n do
		local ch = string.sub(text, i, i)
		if rich and ch == "<" then
			local a, b = string.find(text, "^<[^>]*>", i)
			if not a then
				return nil
			end
			local tag = string.sub(text, a, b :: number)
			if string.find(tag, "^<font") then
				if string.find(tag, "size", 1, true) or string.find(tag, "transparency", 1, true) then
					return nil
				end
				local c = string.match(tag, 'color%s*=%s*["\']([^"\']+)["\']')
				table.insert(stack, (c and colorOf(c)) or stack[#stack] or false)
			elseif tag == "</font>" then
				table.remove(stack)
			elseif tag == "<br/>" or tag == "<br />" then
				table.insert(out, { ch = "\n", paint = nil })
			elseif not string.find(tag, "^</?[bi]>$") then
				return nil
			end
			i = (b :: number) + 1
		else
			local len = 1
			if rich and ch == "&" then
				local e = string.match(text, "^&%a+;", i)
				if e and ENTITY[e] then
					ch, len = ENTITY[e], #e
				end
			elseif string.byte(ch) >= 128 then
				local c = string.match(text, "^[\194-\244][\128-\191]*", i)
				if not c then
					return nil
				end
				ch, len = c, #c
			end
			ch = ALIKE[ch] or ch
			if ch ~= " " and ch ~= "\n" and not F.G[ch] then
				return nil
			end
			local c = stack[#stack]
			local p = if c then paintOf(c) else nil
			if c and p == nil then
				return nil
			end
			table.insert(out, { ch = ch, paint = p })
			i += len
		end
	end
	return if #out <= LONG then out else nil
end

-- the words set in lines no wider than `wide` ems: per line its first and last letter and its width; nil if a word is wider
local function lines(runs: { Run }, wide: number): { { number } }?
	local out: { { number } } = {}
	local from, w, cut, cutW = 1, 0, nil :: number?, 0
	local i, n = 1, #runs
	while i <= n do
		local ch = runs[i].ch
		if ch == "\n" then
			table.insert(out, { from, i - 1, w })
			from, w, cut, i = i + 1, 0, nil, i + 1
			continue
		end
		local adv = if ch == " " then F.Space else F.G[ch][5] + 2 * FAT
		if ch == " " then
			cut, cutW = i, w
		elseif w + adv > wide and i > from then
			if not cut then
				return nil
			end
			table.insert(out, { from, cut - 1, cutW })
			from, w, i, cut = cut + 1, 0, cut + 1, nil
			continue
		end
		w += adv
		i += 1
	end
	while n >= from and runs[n].ch == " " do
		w -= F.Space
		n -= 1
	end
	table.insert(out, { from, n, w })
	return out
end

local function widestOf(rows: { { number } }): number
	local w = 0
	for _, r in rows do
		w = math.max(w, r[3])
	end
	return w
end

-- does the player read another language than ours? (QALocale: tools/locale_words.py shows every language on an English account)
local function foreign(): boolean
	return me ~= nil and string.sub(LocalizationService:GetAttribute("QALocale") or me.LocaleId, 1, 2) ~= "en"
end

-- what the player reads for `text`, for who measures words before a label has them
function Sculpt.said(text: string): string
	if not foreign() then
		return text
	end
	local p = probe
	if not p then
		p = Instance.new("TextLabel")
		p.Visible, p.Parent = false, keep
		probe = p
	end
	p.Text = text
	return (p :: any).LocalizedText
end

-- For plates and rows that are sized before their words: how wide `text` comes out in a one-line box `h` high (in h's
-- unit), and the TextSize that fills a box w x h with it
function Sculpt.wide(text: string, h: number): number
	text = Sculpt.said(text)
	local runs = read(text, false)
	if not runs then
		local font = if string.find(text, OTHER) then BOLD else Enum.Font.FredokaOne
		return TextService:GetTextSize(text, 100, font, Vector2.new(1e5, 1e5)).X / 100 * h
	end
	return (widestOf(lines(runs, math.huge) :: { { number } }) + 2 * SIDE) * h / LINE
end

function Sculpt.size(text: string, w: number, h: number): number
	return math.min(1, w / Sculpt.wide(text, h)) * h * F.Line / LINE
end

-- The engine fits scaled text again whenever its box changes: half a millisecond a label, in every frame of a window that
-- pops in (measured 2026-12-22: 100 ms a frame in the Index). So TextScaled is on only while the engine's glyphs show.
-- Attribute Words = the share of its box the letters take (zero: hidden and still to be laid out; nil: the engine's text)
local function engine(st: State, on: boolean, words: Vector2?)
	local l = st.label
	if l:GetAttribute("Words") == nil then
		st.scaled = l.TextScaled -- what its owner asked for
	end
	if st.scaled then
		l.TextScaled = on
	end
	l:SetAttribute("Words", words)
end

local function native(st: State, on: boolean)
	st.on = not on
	if st.holder then
		st.holder.Visible = not on
	end
	st.label.MaxVisibleGraphemes = if on then st.typed else 0
	if on then
		engine(st, true)
	end
end

local function frame(name: string, parent: Instance, z: number): Frame
	local f = Instance.new("Frame")
	f.Name = name
	f.AnchorPoint, f.Position, f.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1)
	f.BackgroundTransparency, f.BorderSizePixel = 1, 0
	f.Interactable = false
	f.ZIndex = z
	f.Parent = parent
	return f
end

local function build(st: State)
	local h = frame("Sculpt", st.label, st.label.ZIndex)
	h:SetAttribute("AnchorReason", "the text's own alignment") -- for UIValidate
	-- a box that changes its shape is known one frame late: until then the letters keep their own spacing
	local shape = Instance.new("UIAspectRatioConstraint")
	shape.Parent = h
	st.holder, st.shape = h, shape
	for k, name in { "Ink", "Face", "Shine" } do
		st.layers[k], st.cells[k] = frame(name, h, h.ZIndex), {}
	end
end

local function cell(st: State, k: number, i: number): ImageLabel
	if not st.layers[k] then -- the light, once a label asks for it
		st.layers[k], st.cells[k] = frame("Glow", st.holder :: Frame, st.label.ZIndex - 1), {}
	end
	local c = st.cells[k][i]
	if not c then
		c = Instance.new("ImageLabel")
		c.Name = "L"
		c.AnchorPoint = Vector2.new(0.5, 0.5)
		c.BackgroundTransparency, c.BorderSizePixel = 1, 0
		c.ZIndex = st.label.ZIndex - (if k == 4 then 1 else 0) -- signs in the world draw by ZIndex alone, whatever the parent
		c.ImageTransparency = st.label.TextTransparency
		if k ~= 2 then
			c.Image = if k == 4 then LIGHT else SHEETS[if k == 1 then "back" else "gloss"]
			c.ImageColor3 = if k == 1 then INK else WHITE
		end
		if k == 4 then
			c:SetAttribute("Bleed", true) -- light may pass the screen's edge (tools/gates/ui_probe.luau)
		end
		c.Parent = st.layers[k]
		st.cells[k][i] = c
	end
	return c
end

-- its outline fades with it, as the letters' own does
local function inkFades(l: TextLabel)
	for _, s in l:GetChildren() do
		if s:IsA("UIStroke") then
			s.Transparency = l.TextTransparency
		end
	end
end

-- a translation in Roblox's own font: it may be longer than the English its box was made for, and has the letters' paint and outline
local function translated(st: State, painted: boolean) -- painted = not a small line, not dark words on a light box
	local l = st.label
	local limit = l:FindFirstChildOfClass("UITextSizeConstraint")
	if limit then
		limit.MinTextSize = math.min(limit.MinTextSize, TINY)
	end
	if not painted then
		return
	end
	local paint = l:GetAttribute("SculptPaint") :: any
	if paint ~= nil then
		l.TextColor3 = if typeof(paint) == "Color3" then paint else PLAIN[paint]
	end
	if not st.ink then
		local ink = Instance.new("UIStroke")
		ink.Name, ink.Color, ink.LineJoinMode, ink.ZIndex = "SaidInk", INK, Enum.LineJoinMode.Round, 0
		ink:SetAttribute("TextOutline", true) -- for UIValidate
		local function fit()
			local b = l.TextBounds
			local em = math.sqrt(b.X * b.Y / (0.72 * math.max(utf8.len(st.text) or 1, 1))) -- from the room the words take, in however many lines
			ink.Thickness = math.clamp(0.5 + 0.08 * em, 1, 6)
		end
		l:GetPropertyChangedSignal("TextBounds"):Connect(fit)
		fit()
		ink.Parent, st.ink = l, ink
	end
	inkFades(l)
end

local function layout(st: State)
	local l = st.label
	local box = l.AbsoluteSize
	if box.X < 1 or box.Y < 1 then
		st.ratio = 0 -- a sign out of sight has no size: when it has one again its letters are laid out anew, or it would show the old words
		return
	end
	local text = (l :: any).LocalizedText :: string
	if st.text ~= text or not st.runs then
		st.text, st.runs, st.ratio = text, read(text, l.RichText), 0
	end
	if l.RichText and text ~= l.Text and not string.find(text, "<", 1, true) then -- a translation comes without its colours: the line takes the first one
		local c = string.match(l.Text, 'color%s*=%s*["\']([^"\']+)["\']')
		l.TextColor3 = if c then colorOf(c) or l.TextColor3 else l.TextColor3
	end
	local runs = st.runs
	local own = l:GetAttribute("SculptPaint") :: any
	if own == nil then
		local c = l.TextColor3
		local g = l:FindFirstChildOfClass("UIGradient")
		if g then -- the engine multiplies the two
			local k = g.Color.Keypoints
			local m = k[1].Value:Lerp(k[#k].Value, 0.4)
			c = Color3.new(c.R * m.R, c.G * m.G, c.B * m.B)
		end
		own = paintOf(c)
	end
	local font = st.was or l.Font
	if st.was or text ~= l.Text then
		st.was = if string.find(text, OTHER) then font else nil
		if st.was then
			l.Font = BOLD
		else
			l.Font = font
		end
	end
	local ours = font == Enum.Font.FredokaOne
	if not ready or not runs or own == nil or not ours then
		if text ~= l.Text then
			translated(st, ours and own ~= nil)
		end
		native(st, true)
		return
	end
	-- the biggest letters that fit the box, as TextScaled does it: one line if two would not be bigger
	local W, H = box.X, box.Y
	local em, set = 0, nil :: { { number } }?
	if #runs > 0 then
		local one = lines(runs, math.huge) :: { { number } }
		local widest = widestOf(one)
		em, set = math.min(H / (LINE * #one), W / (widest + 2 * SIDE)), one
		if l.TextWrapped and em < H / (LINE * (#one + 1)) then
			local lo, hi = em, H / (LINE * (#one + 1))
			for _ = 1, 9 do
				local mid = (lo + hi) / 2
				local try = lines(runs, W / mid - 2 * SIDE)
				if try and #try * LINE * mid <= H then
					lo, em, set = mid, mid, try
				else
					hi = mid
				end
			end
		end
		local limit = l:FindFirstChildOfClass("UITextSizeConstraint")
		if not (if l:GetAttribute("Words") then st.scaled else l.TextScaled) then
			em = math.min(em, l.TextSize / F.Line)
		elseif limit and limit.MaxTextSize < 100 and not st.world then -- 100 and up is only the engine's own limit: a title fills its box on any screen
			em = math.min(em, limit.MaxTextSize / F.Line)
		end
	end
	if em < EM_MIN and #runs > 0 and not st.world then
		if text ~= l.Text then
			translated(st, ours)
		end
		native(st, true)
		return
	end
	if not st.holder then
		build(st)
	end
	if not st.on then
		native(st, false)
	elseif st.used > 0 then
		table.insert(moved, st.holder :: Frame)
	end
	engine(st, false, Vector2.new(widestOf(set or {}) * em / W, #(set or {}) * F.Line * em / H))
	st.ratio, st.glint = W / H, l:GetAttribute("SculptGlint") == true
	st.glow = LIGHT ~= nil and (st.glint or l:GetAttribute("SculptGlow") == true)
	local alignX = if l.TextXAlignment == Enum.TextXAlignment.Left then 0 elseif l.TextXAlignment == Enum.TextXAlignment.Right then 1 else 0.5
	local alignY = if l.TextYAlignment == Enum.TextYAlignment.Top then 0 elseif l.TextYAlignment == Enum.TextYAlignment.Bottom then 1 else 0.5
	local holder = st.holder :: Frame
	holder.AnchorPoint, holder.Position = Vector2.new(alignX, alignY), UDim2.fromScale(alignX, alignY)
	;(st.shape :: UIAspectRatioConstraint).AspectRatio = W / H
	local cellH = F.CellPx / F.Em * em
	local hy = cellH / H
	local i = 0
	for n, row in set or {} do
		local x = (W - (row[3] + 2 * SIDE) * em) * alignX + SIDE * em
		local mid = (H - #(set :: any) * LINE * em) * alignY + (n - 0.5) * LINE * em
		local base = mid + (F.Cap - F.Drop) / 2 * em
		local y = (base - F.Base * em + cellH / 2) / H
		for k = row[1], row[2] do
			local r = runs[k]
			if r.ch == " " then
				x += F.Space * em
				continue
			end
			local g = F.G[r.ch]
			local w = g[3] / F.Em * em
			local pos, size = UDim2.fromScale((x + (g[4] + FAT) * em + w / 2) / W, y), UDim2.fromScale(w / W, hy)
			local at, sz = Vector2.new(g[1], g[2]), Vector2.new(g[3], F.CellPx)
			local paint = if r.paint ~= nil then r.paint else own
			local tinted = typeof(paint) == "Color3"
			i += 1
			for layer = 1, 4 do
				if (layer == 3 and not (tinted or st.glint)) or (layer == 4 and not st.glow) then
					local c = st.cells[layer] and st.cells[layer][i]
					if c then
						c.Visible = false
					end
					continue
				end
				local c = cell(st, layer, i)
				c.Position, c.Size, c.ImageRectOffset, c.ImageRectSize = pos, size, at, sz
				c.Visible = st.typed < 0 or k <= st.typed
				if layer == 2 then
					c.Image = SHEETS[if tinted then "tint" else paint]
					c.ImageColor3 = if tinted then paint else WHITE
				elseif layer == 3 then
					c.ImageTransparency = if tinted then l.TextTransparency else 1
				elseif layer == 4 then
					c.Size = UDim2.fromScale(size.X.Scale / F.Glow, size.Y.Scale / F.Glow)
					if tinted then
						local h, s = (paint :: Color3):ToHSV()
						c.ImageColor3 = Color3.fromHSV(h, s, 1)
					else
						c.ImageColor3 = GLOWS[paint]
					end
					c.ImageTransparency = 1 - GLOW * (1 - l.TextTransparency)
				end
			end
			x += (g[5] + 2 * FAT) * em
		end
	end
	for k = i + 1, st.used do
		for layer = 1, 4 do
			local c = st.cells[layer] and st.cells[layer][k]
			if c then
				c.Visible = false
			end
		end
	end
	st.used = i
	glints[l] = if st.glint then st else nil
end

-- the nearest ancestor that hides the label (nil = it is on screen); false = not in a gui at all yet
local function hiddenBy(l: TextLabel): any
	local p: Instance? = l
	while p do
		if p:IsA("GuiObject") then
			if not p.Visible then
				return p
			end
		elseif p:IsA("LayerCollector") then
			return if p.Enabled then nil else p
		end
		p = p.Parent
	end
	return false
end

local mark: (l: TextLabel) -> ()

local function wait(l: TextLabel, by: Instance)
	local set = hooks[by]
	if set then
		set[l] = true
		return
	end
	hooks[by] = { [l] = true }
	local con: RBXScriptConnection
	con = by:GetPropertyChangedSignal(if by:IsA("LayerCollector") then "Enabled" else "Visible"):Connect(function()
		if (by :: any)[if by:IsA("LayerCollector") then "Enabled" else "Visible"] then
			con:Disconnect()
			local list = hooks[by]
			hooks[by] = nil
			for w in list do
				local st = states[w]
				if st then
					if not st.on then
						engine(st, true) -- until its letters are there
					end
					mark(w)
				end
			end
		end
	end)
	by.Destroying:Connect(function()
		hooks[by] = nil
	end)
end

local function flush()
	flushing = false
	local t0 = os.clock()
	for l in dirty do
		if os.clock() - t0 > BUDGET then
			flushing = true
			RunService.Heartbeat:Once(flush)
			break
		end
		dirty[l] = nil
		local st = states[l]
		if st then
			local by = hiddenBy(l)
			if by == nil then
				layout(st)
				words += 1
			elseif by then
				if not st.on then
					engine(st, false, Vector2.zero)
				end
				wait(l, by)
				table.insert(warm, l)
			end
		end
	end
	-- a flush may come after the engine has placed this frame's gui: the new letters would be drawn once at the old ones'
	-- places. Asking for a place makes it place them again
	for _, h in moved do
		local _ = h.AbsolutePosition
	end
	table.clear(moved)
	if RunService:IsStudio() then
		spent += os.clock() - t0
		keep:SetAttribute("Ms", spent * 1000)
		keep:SetAttribute("Words", words)
	end
end

function mark(l: TextLabel)
	dirty[l] = true
	if not flushing then
		flushing = true
		task.defer(flush)
	end
end

function Sculpt.attach(l: TextLabel)
	if states[l] or not (RunService:IsClient() or not RunService:IsRunning()) then
		return
	end
	local copy = l:FindFirstChild("Sculpt") -- a clone of a label that had its letters already
	if copy then
		copy:Destroy()
		l.MaxVisibleGraphemes = -1
	end
	if l:GetAttribute("Words") then
		l.TextScaled = true
		l:SetAttribute("Words", nil)
	end
	local st: State = { label = l, holder = nil, shape = nil, layers = {}, cells = {}, used = 0, runs = nil, text = "", typed = l.MaxVisibleGraphemes, ratio = 0, on = false, world = false, glint = false, glow = false, scaled = true, ink = nil, was = nil }
	states[l] = st
	local function again()
		mark(l)
	end
	for _, p in { "Text", "TextColor3", "TextXAlignment", "TextYAlignment", "RichText", "FontFace" } do
		l:GetPropertyChangedSignal(p :: any):Connect(again)
	end
	l:GetAttributeChangedSignal("SculptPaint"):Connect(again)
	l:GetAttributeChangedSignal("SculptGlint"):Connect(again)
	l:GetAttributeChangedSignal("SculptGlow"):Connect(again)
	l:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		local a = l.AbsoluteSize
		-- a window scaling up on its way in keeps every share the same: only a new shape needs new places
		if st.on and a.Y > 0 and math.abs(a.X / a.Y - st.ratio) < 0.004 * st.ratio then
			return
		end
		mark(l)
	end)
	l:GetPropertyChangedSignal("TextTransparency"):Connect(function()
		for layer = 1, if st.glint then 2 else 3 do
			for _, c in st.cells[layer] or {} do
				c.ImageTransparency = l.TextTransparency
			end
		end
		for _, c in st.cells[4] or {} do
			c.ImageTransparency = 1 - GLOW * (1 - l.TextTransparency)
		end
		if st.ink then
			inkFades(l)
		end
	end)
	l:GetPropertyChangedSignal("ZIndex"):Connect(function()
		if st.holder then
			for _, d in st.holder:GetDescendants() do
				if d:IsA("GuiObject") then
					d.ZIndex = l.ZIndex
				end
			end
			st.holder.ZIndex = l.ZIndex
			if st.layers[4] then
				st.layers[4].ZIndex = l.ZIndex - 1
			end
		end
	end)
	l:GetPropertyChangedSignal("MaxVisibleGraphemes"):Connect(function()
		local n = l.MaxVisibleGraphemes
		if not st.on or n == 0 then
			if not st.on then
				st.typed = n
			end
			return
		end
		st.typed = n -- a typewriter: show that many letters, keep the engine's hidden
		l.MaxVisibleGraphemes = 0
		mark(l)
	end)
	l.AncestryChanged:Connect(function(_, parent)
		if parent then
			st.world = l:FindFirstAncestorWhichIsA("BillboardGui") ~= nil or l:FindFirstAncestorWhichIsA("SurfaceGui") ~= nil
			mark(l)
		end
	end)
	l.Destroying:Connect(function()
		states[l], dirty[l], glints[l] = nil, nil, nil
	end)
	st.world = l:FindFirstAncestorWhichIsA("BillboardGui") ~= nil or l:FindFirstAncestorWhichIsA("SurfaceGui") ~= nil
	mark(l)
end

-- lay out at once (a window about to show), instead of at the end of this step
function Sculpt.now(root: Instance)
	for _, d in root:GetDescendants() do
		local st = if d:IsA("TextLabel") then states[d] else nil
		if st then
			dirty[st.label] = nil
			layout(st)
		end
	end
end

-- the sheets first: until they are here the engine's own text shows
task.spawn(function()
	local pics = {}
	local all = table.clone(SHEETS)
	all.glow = LIGHT :: any
	for _, id in all do
		if id == "" then
			return
		end
		local im = Instance.new("ImageLabel")
		im.Image, im.ImageTransparency, im.BackgroundTransparency = id, 0.98, 1
		im.AnchorPoint, im.Position, im.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.002, 0.002)
		im.Parent = keep
		table.insert(pics, im)
	end
	local me = game:GetService("Players").LocalPlayer
	if me and RunService:IsRunning() then
		keep.Parent = me:WaitForChild("PlayerGui")
	end
	for try = 1, 5 do
		local bad = 0
		ContentProvider:PreloadAsync(pics, function(_, status)
			if status ~= Enum.AssetFetchStatus.Success then
				bad += 1
			end
		end)
		if bad == 0 then
			ready = true
			for l in states do
				mark(l)
			end
			return
		end
		task.wait(2 * try)
	end
end)

if RunService:IsClient() and RunService:IsRunning() then
	-- translations may come after the words they belong to, and a player can change his language while he plays
	task.spawn(function()
		local was = false
		while true do
			local is = foreign()
			if is or was then
				for l, st in states do
					if st.text ~= (l :: any).LocalizedText then
						mark(l)
					end
				end
			end
			was = is
			task.wait(2)
		end
	end)
	RunService.Heartbeat:Connect(function()
		local now = os.clock()
		while #warm > 0 and ready and time() > 6 and os.clock() - now < WARM do
			local st = states[table.remove(warm) :: TextLabel]
			if st and (not st.on or st.text ~= (st.label :: any).LocalizedText) then -- its first letters, or a text that changed while hidden
				layout(st)
			end
		end
		local at = now % GLINT.Every * GLINT.Speed
		for l, st in glints do
			if st.on and at < st.used + GLINT.Width * 2 then
				for i, c in st.cells[3] do
					local k = 1 - math.abs(at - i - GLINT.Width) / GLINT.Width
					c.ImageTransparency = 1 - math.max(k, 0) * (1 - l.TextTransparency)
				end
			end
		end
	end)
end

return Sculpt
