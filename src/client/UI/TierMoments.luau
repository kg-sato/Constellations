--!nocheck
-- TierMoments (client): a pet's rarity in the places where a game normally shows nothing (docs/FILM_PLAN.md, the tier
-- table). Two more are in Pets/TierAura: what a pet leaves in the grass where it walks, and the sky over a pen when a
-- Cosmic or rarer pet arrives.
--   TierMoments.Start(ctx)   once. From then on the names over the nearest pets move like their tier (MOVE: a breeze, a wave,
--                            a bell's swing, a clock's tick ...), and now and then the money the best pet of the own pen
--                            brings in carries that pet's world: it lights up behind the number and the digits move with it
--   TierMoments.Window(body, rarity, species, from)   the Pets window becomes the world of the pet that was just picked, for
--                            two seconds, out of the picked tile `from` (Legendary and up; `body` = the window's Body)
--   TierMoments.Word(label, rarity)   a pet's name in a menu moves the same way until the label is gone
-- Reduced Motion shows none of it.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local WorldConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WorldConfig"))
local FXKit = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local TierScene = require(script.Parent:WaitForChild("TierScene"))
local GLOW = require(script.Parent:WaitForChild("TierArt")).glow

local TierMoments = {}

local TOUCH = UserInputService.TouchEnabled
local TAGS = if TOUCH then 3 else 6 -- names that move at once: the nearest ones
local NEAR = 48 -- studs
local HIGH = 5 -- Legendary: from here up a pet takes over the window and the money
local PULSE_EVERY = 9 -- seconds between two incomes that show it
local sin, cos, floor, abs, max, min, exp = math.sin, math.cos, math.floor, math.abs, math.max, math.min, math.exp
local TAU = 2 * math.pi
local WHITE = Color3.new(1, 1, 1)

local function tierOf(rarity)
	local def = PetsConfig.Rarities[rarity]
	return if def then def.Tier else 0
end
local function rnd(i) -- the same number for the same i, 0 .. 1
	return (sin(i * 12.9898 + 4.1) * 43758.5453) % 1
end
local function out(u)
	return 1 - (1 - u) ^ 3
end

-- how a word moves -----------------------------------------------------------------------------------------------------
-- letter i of n at second t, x = how far it stands from the word's middle. Lengths are letter heights, y points down.
-- returns dx, dy, turn (degrees), size, width (a share of its size), light (0 .. 1, toward the tier's LIGHT), fade (0 .. 1)

local LIGHT = PetsConfig.Likened({ Epic = Color3.fromRGB(236, 214, 255), Legendary = Color3.fromRGB(255, 252, 214), Mythic = Color3.fromRGB(255, 208, 96), Divine = Color3.fromRGB(255, 246, 190), Eternal = WHITE, Cosmic = Color3.fromRGB(190, 236, 255), Secret = WHITE, Ascended = WHITE, Primordial = Color3.fromRGB(255, 226, 130) })
local MOVE = PetsConfig.Likened({})
function MOVE.Common(i, _, t) -- it lies on a breeze
	return 0, 0.055 * sin(t * 1.5 + i * 0.42), 0, 1, 1, 0, 0
end
function MOVE.Uncommon(i, _, t) -- a push of wind goes through it as through leaves
	local g = max(0, sin(t * 0.9 - i * 0.12)) ^ 2
	return 0.07 * g, -0.04 * g * sin(t * 7 + i), 11 * g * sin(t * 6.5 + i * 1.3) + 2.5 * sin(t * 1.3 + i), 1, 1, 0, 0
end
function MOVE.Rare(i, _, t) -- a wave runs along it
	local a = t * 3.6 - i * 0.8
	local q = sin(a)
	return -0.05 * cos(a), -0.15 * q * abs(q), -7 * cos(a), 1, 1, 0, 0
end
function MOVE.Epic(i, n, t) -- lightning hits two or three letters
	local k, u = floor(t / 1.25), t % 1.25
	local at = 1 + rnd(k) * (n - 1)
	if u < 0.26 and abs(i - at) < 1.3 then
		local j = floor(t * 30) + i * 7
		return (rnd(j) - 0.5) * 0.24, (rnd(j + 3) - 0.5) * 0.24, (rnd(j + 5) - 0.5) * 26, 1.1, 1, if floor(u * 24) % 2 == 0 then 1 else 0.2, 0
	end
	return 0, 0, 0, 1, 1, 0, 0
end
function MOVE.Legendary(i, n, t) -- the sun passes over it
	local q = max(0, 1 - abs(i - ((t % 3.2) / 1.5 * (n + 4) - 2)) / 1.7)
	return 0, -0.09 * q, 0, 1 + 0.16 * q, 1, q, 0
end
function MOVE.Mythic(i, _, t) -- it burns
	local q = 0.5 + 0.28 * sin(t * 9.1 + i * 2.3) + 0.22 * sin(t * 14.7 + i * 5.1)
	return 0.025 * sin(t * 11 + i * 3), -0.11 * q, 3 * sin(t * 8 + i * 1.7), 1 + 0.08 * q, 1, q * q, 0
end
function MOVE.Sacred(_, _, t, x) -- the word is a bell: it swings from a point over its middle
	local u = t % 5.2
	local a = 0.17 * sin(u * TAU / 1.15) * exp(-u * 0.75)
	return x * (cos(a) - 1) - 1.5 * sin(a), x * sin(a), math.deg(a), 1, 1, 0, 0
end
function MOVE.Divine(i, n, t) -- hot air over it, and a small sun that goes back and forth
	local q = max(0, 1 - abs(i - (n + 1) / 2 - (n / 2) * sin(t * 1.5)) / 1.5)
	return 0.04 * sin(t * 8.3 + i * 1.9), 0.05 * sin(t * 6.1 + i * 1.2), 0, 1 + 0.04 * sin(t * 7 + i) + 0.10 * q, 1, q, 0
end
function MOVE.Celestial(i, _, t) -- every letter rises, stands full and wanes, one after the other
	local q = 0.5 + 0.5 * cos(t * 1.15 - i * 0.62)
	return 0, 0.10 - 0.20 * q, 0, 0.94 + 0.08 * q, 1, 0, 0.55 * (1 - q) ^ 2
end
function MOVE.Eternal(i, n, t) -- a tick goes from letter to letter
	local b = t / 0.5
	local u = b % 1
	if floor(b) % (n + 2) + 1 ~= i then
		return 0, 0, 0, 1, 1, 0, 0
	end
	local q = if u < 0.14 then u / 0.14 else exp(-(u - 0.14) * 6) * cos((u - 0.14) * 26)
	return 0, -0.13 * max(q, 0), 15 * q, 1 + 0.08 * max(q, 0), 1, max(q, 0), 0
end
function MOVE.Cosmic(i, _, t) -- the letters circle in space, near and far
	local a = t * 1.7 + i * 0.95
	return 0.09 * cos(a), 0.10 * sin(a), 5 * sin(a * 0.7), 1 + 0.13 * sin(a + 1.3), 1, 0.35 * max(0, sin(a + 1.3)), 0
end
function MOVE.Supreme(i, _, t) -- facets: they turn over in a row and every colour runs through them
	local u = (t % 2.6 - i * 0.07) / 0.45
	return 0, 0, 0, 1, if u > 0 and u < 1 then max(0.08, abs(cos(u * math.pi))) else 1, 0.8, 0
end
function MOVE.Secret(i, _, t) -- it is not quite here
	local k = floor(t / 1.9)
	local u = t - k * 1.9
	if u < 0.28 + 0.2 * rnd(k) then
		local j = floor(t * 18)
		local cut = rnd(j * 3 + i) > 0.72
		return (rnd(j) - 0.5) * 0.55 * (if i % 2 == 0 then 1 else -1), (rnd(j + i) - 0.5) * 0.1, 0, 1, 1, rnd(j + 9), if cut then 1 else 0
	end
	return 0.02 * sin(t * 2 + i), 0, 0, 1, 1, 0, 0
end
function MOVE.Ascended(i, _, t) -- letter by letter it is lifted into the light, hangs there and sinks back like a feather
	local u = (t / 4.4 - i * 0.07) % 1
	local up = if u < 0.2 then out(u / 0.2) elseif u < 0.4 then 1 else (1 - (u - 0.4) / 0.6) ^ 1.5
	local fall = max(0, u - 0.4) / 0.6
	return 0.12 * sin(fall * TAU) * (1 - fall), -0.26 * up, 13 * sin(fall * TAU * 1.5) * (1 - fall), 1 + 0.08 * up, 1, up, 0
end
function MOVE.Starborn(i, n, t) -- a falling star runs through it, and every letter it touches lights up and twinkles after it
	local d = t % 3.4 / 1.1 * (n + 3) - i
	local hit = if d > 0 then exp(-d * 0.55) else 0
	return 0, -0.1 * hit + 0.03 * sin(t * 1.4 + i * 0.6), 5 * hit * sin(t * 9 + i * 2), 1 + 0.16 * hit, 1, hit, 0
end
function MOVE.Primordial(i, n, t) -- fire creeps through it from both ends, and where the two meet the whole word heaves
	local u = t % 3.4
	local half = (n + 1) / 2
	local at = half - abs(i - half) -- 1 at the ends, the most in the middle
	local burn = if u < 2 then max(0, 1 - max(0, at - u / 2 * (half + 1)) * 1.2) * 0.55 else 0
	local blow = if u < 2 then 0 else exp(-(u - 2) * 3.4)
	local j = floor(t * 24) + i * 5
	return (rnd(j) - 0.5) * 0.16 * blow, (rnd(j + 3) - 0.5) * 0.16 * blow - 0.04 * burn, (rnd(j + 5) - 0.5) * 12 * blow, 1 + 0.2 * blow, 1, max(burn, blow), 0
end

-- the letters Shared/UI/Sculpt drew over a label: its layers (outline, face, shine, glow) hold the same letters in order
local function gather(label)
	local h = label:FindFirstChild("Sculpt")
	if not h or not h.Visible then
		return nil
	end
	local rows = {}
	for _, layer in h:GetChildren() do
		local i = 0
		for _, c in layer:GetChildren() do
			if c:IsA("ImageLabel") then
				i += 1
				if c.Visible then
					rows[i] = rows[i] or { C = {}, Layer = {} }
					table.insert(rows[i].C, c)
					table.insert(rows[i].Layer, layer.Name)
				end
			end
		end
	end
	return if #rows > 0 then rows else nil
end
TierMoments.Letters = gather
local function rebase(w) -- where Sculpt set the letters (again): the rest the motion starts from
	local lo, hi = math.huge, -math.huge
	for _, r in w.Rows do
		local c = r.C[1]
		r.X, r.Y, r.W, r.H = c.Position.X.Scale, c.Position.Y.Scale, c.Size.X.Scale, c.Size.Y.Scale
		for k, o in r.C do
			r.Big[k] = o.Size.X.Scale / max(r.W, 1e-6) -- the light behind a letter is a larger picture than the letter
		end
		lo, hi = min(lo, r.X), max(hi, r.X)
	end
	local s = w.Label.AbsoluteSize
	w.uy = w.Rows[1].H * 0.6 -- a letter's height, as shares of the label
	w.ux = w.uy * s.Y / max(s.X, 1)
	w.Mid = (lo + hi) / 2
	for _, r in w.Rows do
		r.Off = (r.X - w.Mid) / w.ux
	end
end
local function word(label, rarity, solid) -- solid: no letter fades (a sum of money stays readable)
	local rows = gather(label)
	local clear = label.TextTransparency
	if not rows or not MOVE[rarity] or clear > 0.9 then
		return nil
	end
	local w = { Label = label, Rarity = rarity, Rows = rows, Seed = math.random() * 20, Solid = solid }
	for _, r in rows do
		r.Tint, r.Alpha, r.Big = {}, {}, {}
		for k, c in r.C do -- Alpha: how strong the layer is next to the label (its shine may be off, its light is weaker)
			r.Tint[k], r.Alpha[k] = c.ImageColor3, (1 - c.ImageTransparency) / (1 - clear)
		end
	end
	rebase(w)
	return w
end
local function rest(w)
	local ours = w.Last == nil or w.Rows[1].C[1].Position == w.Last -- else Sculpt has set the letters for another text since
	local seen = 1 - w.Label.TextTransparency
	for _, r in w.Rows do
		for k, c in r.C do
			if ours then
				c.Position, c.Size, c.ImageColor3 = UDim2.fromScale(r.X, r.Y), UDim2.fromScale(r.W * r.Big[k], r.H * r.Big[k]), r.Tint[k]
			end
			c.Rotation, c.ImageTransparency = 0, 1 - r.Alpha[k] * seen
		end
	end
end
local function moveWord(w, t)
	local first = w.Rows[1].C[1]
	if w.Last and first.Position ~= w.Last then
		rebase(w)
	end
	local fn, n = MOVE[w.Rarity], #w.Rows
	local hue = LIGHT[w.Rarity]
	local seen = 1 - w.Label.TextTransparency
	t += w.Seed
	for i, r in w.Rows do
		local dx, dy, turn, size, wide, light, fade = fn(i, n, t, r.Off)
		if w.Solid then
			fade = 0
		end
		local pos = UDim2.fromScale(r.X + dx * w.ux, r.Y + dy * w.uy)
		local lit = hue or Color3.fromHSV((i / n * 0.8 + t * 0.22) % 1, 0.55, 1)
		for k, c in r.C do
			c.Position, c.Rotation = pos, turn
			if size ~= r.S or wide ~= r.Wide then
				c.Size = UDim2.fromScale(r.W * r.Big[k] * size * wide, r.H * r.Big[k] * size)
			end
			if r.Layer[k] == "Face" and (light > 0 or r.Lit) then
				c.ImageColor3 = r.Tint[k]:Lerp(lit, light)
			end
			if fade > 0 or r.Faded then
				c.ImageTransparency = 1 - r.Alpha[k] * seen * (1 - fade)
			end
		end
		r.S, r.Wide, r.Lit, r.Faded = size, wide, light > 0, fade > 0
	end
	w.Last = first.Position
end

-- the names over the pets ----------------------------------------------------------------------------------------------

local words, held = {}, {} -- label -> word; label -> rarity: the names in menus (TierMoments.Word)
local function hold(keep, label, rarity)
	local w = words[label]
	local rows = label:FindFirstChild("Sculpt") and gather(label)
	if w and (not rows or #rows ~= #w.Rows or w.Rarity ~= rarity) then
		rest(w)
		w = nil
	end
	keep[label] = w or word(label, rarity)
end
local function nearestTags()
	local cam = workspace.CurrentCamera
	local plots = workspace:FindFirstChild("Plots")
	local found = {}
	if plots and cam and not FXKit.calm() and Players.LocalPlayer:GetAttribute("UIModalOpen") ~= true then
		for i in WorldConfig.Plots do
			local plot = plots:FindFirstChild("Plot_" .. i)
			if plot and (WorldConfig.PlotCFrame(i).Position - cam.CFrame.Position).Magnitude < NEAR + 26 then
				for _, ped in plot:GetChildren() do
					local sign = ped:FindFirstChild("Sign")
					local at = sign and sign:IsA("BillboardGui") and sign.Enabled and sign.Adornee
					local rarity = ped:GetAttribute("PetRarity")
					if at and at ~= ped and MOVE[rarity or ""] then
						local off = at.Position - cam.CFrame.Position
						if off.Magnitude < NEAR and off:Dot(cam.CFrame.LookVector) > 0 then
							table.insert(found, { sign:FindFirstChild("Title", true), rarity, off.Magnitude })
						end
					end
				end
			end
		end
		table.sort(found, function(a, b)
			return a[3] < b[3]
		end)
	end
	local keep = {}
	for i = 1, min(TAGS, #found) do
		if found[i][1] then
			hold(keep, found[i][1], found[i][2])
		end
	end
	for label, rarity in held do
		if not label.Parent then
			held[label] = nil
		elseif not FXKit.calm() then
			hold(keep, label, rarity)
		end
	end
	for label, w in words do
		if not keep[label] and label.Parent then
			rest(w)
		end
	end
	words = keep
end
function TierMoments.Word(label, rarity)
	held[label] = rarity
end


-- a world behind something, for a moment ---------------------------------------------------------------------------------
-- It grows out of a small rectangle (the picked tile, the money's icon) until it fills its parent and goes back into it, as
-- if that opened. What is inside keeps its place meanwhile, so nothing stretches. The money's is a pill with a bright edge.
-- The window's (o.Soft) has no edge at all: the world seeps in from the tile to all sides.

local shows = {}
local function zoomed(p) -- the world comes a little closer to the eye from the place it opens at
	return 1.14 - 0.14 * out(p)
end
local function place(s, p) -- p: 0 the small rectangle, 1 the whole parent. The sides go one by one, those near it arrive first
	local o, size = s.O, s.Parent.AbsoluteSize
	if size.X < 2 or size.Y < 2 then
		return
	end
	s.Rect = o.From() or s.Rect
	local x0, y0, x1, y1 = table.unpack(s.Rect)
	local far = max(x0, y0, 1 - x1, 1 - y1, 0.01)
	local function gone(d)
		return out(min(1, p / (0.5 + 0.5 * d / far)))
	end
	local left, top = x0 * (1 - gone(x0)), y0 * (1 - gone(y0))
	local w, h = x1 + (1 - x1) * gone(1 - x1) - left, y1 + (1 - y1) * gone(1 - y1) - top
	local short = max(min(w * size.X, h * size.Y), 1)
	local px = min((x1 - x0) * size.X, (y1 - y0) * size.Y) * o.Small * (1 - p) + min(size.X, size.Y) * o.Corner * p
	local bow = 2 * p * (1 - p) -- half way it is as round as it gets: a hole opening into that world, not a box growing
	local at, area, round = UDim2.fromScale(left + w / 2, top + h / 2), UDim2.fromScale(w, h), UDim.new(min(max(px / short, bow), 0.5), 0)
	s.Group.Position, s.Group.Size, s.Round.CornerRadius = at, area, round
	s.Rim.Position, s.Rim.Size, s.RimRound.CornerRadius = at, area, round
	s.Line.Thickness = min(max(2, size.Y * o.Line) / short, 1)
	local zoom, cx, cy = zoomed(p), (x0 + x1) / 2, (y0 + y1) / 2
	s.Inside.Size = UDim2.fromScale(zoom / w, zoom / h)
	s.Inside.Position = UDim2.fromScale((cx + (0.5 - cx) * zoom - left) / w, (cy + (0.5 - cy) * zoom - top) / h)
end

local STEPS = 16
local function ramp(a, b, soft) -- along one line across the window: clear from a to b, gone `soft` further out
	local k = {}
	for i = 0, STEPS do
		local x = i / STEPS
		local v = max(0, min(1, (x - a) / soft + 1, (b - x) / soft + 1))
		k[i + 1] = NumberSequenceKeypoint.new(x, 1 - v * v * (3 - 2 * v))
	end
	return NumberSequence.new(k)
end
-- how the rarest worlds open, in the way they move: u = the share of the time gone, returns how far it is open
local WAY = PetsConfig.Likened({
	Mythic = function(u) -- it flickers up like fire
		return u + 0.07 * sin(u * 36) * (1 - u)
	end,
	Eternal = function(u) -- in five ticks
		local n = u * 5
		return (floor(n) + out(min(1, n % 1 * 2.4))) / 5
	end,
	Cosmic = function(u) -- slow, then it draws everything in
		return u ^ 2.2
	end,
	Secret = function(u) -- in three blows
		return if u < 0.3 then 0.16 elseif u < 0.6 then 0.42 else 1
	end,
	Ascended = function(u) -- in two strokes of a wing
		return if u < 0.45 then 0.5 * out(u / 0.45) else 0.5 + 0.5 * out((u - 0.45) / 0.55)
	end,
	Primordial = function(u) -- it glows and creeps, then it bursts open
		return if u < 0.6 then 0.3 * u / 0.6 + 0.03 * sin(u * 50) * u else 0.3 + 0.7 * out((u - 0.6) / 0.4)
	end,
})
local TURN = PetsConfig.Likened({ Supreme = 45, Secret = 28 }) -- a gem and a splinter open on the slant, the others to all sides
local function seep(s, p) -- p: 0 a soft spot behind the tile, 1 the whole window
	local size = s.Parent.AbsoluteSize
	s.Rect = s.O.From() or s.Rect
	local x0, y0, x1, y1 = table.unpack(s.Rect)
	local cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
	for _, g in s.Fade do
		local a = math.rad(g.Rotation)
		local ux, uy = cos(a) * size.X, sin(a) * size.Y
		local mid = 0.5 + ((cx - 0.5) * ux + (cy - 0.5) * uy) / max(abs(ux) + abs(uy), 1) -- where on the gradient's line the tile is
		local far = max(mid, 1 - mid) * out(p)
		g.Transparency = ramp(max(0, mid - far), min(1, mid + far), 0.14 + 0.28 * p)
	end
	local zoom = zoomed(p)
	s.Inside.Size, s.Inside.Position = UDim2.fromScale(zoom, zoom), UDim2.fromScale(cx + (0.5 - cx) * zoom, cy + (0.5 - cy) * zoom)
end
local function burst(s) -- the light that comes out of the tile first
	local u, size = min(1, s.T / 0.6), s.Parent.AbsoluteSize
	s.Burst.Visible = u < 1
	if u < 1 and size.X > 2 then
		local x0, y0, x1, y1 = table.unpack(s.Rect)
		local d = (y1 - y0) * size.Y * 1.7 * (1 - u) + size.X * 1.5 * out(u)
		s.Burst.Position, s.Burst.Size = UDim2.fromScale((x0 + x1) / 2, (y0 + y1) / 2), UDim2.fromScale(d / size.X, d / size.Y)
		s.Burst.ImageTransparency = 0.05 + 0.95 * u
	end
end
local function layer(parent, z)
	local g = Instance.new("CanvasGroup")
	g.Name, g.AnchorPoint, g.BackgroundTransparency, g.ZIndex = "TierWorld", Vector2.new(0.5, 0.5), 1, z
	g.Position, g.Size = UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1)
	g:SetAttribute("Decor", true)
	g.Parent = parent
	return g
end
local function fadeOf(g, turn)
	local f = Instance.new("UIGradient")
	f.Rotation = turn
	f.Parent = g
	return f
end
local function show(parent, rarity, species, o)
	local g = layer(nil, o.ZIndex)
	local s = { Parent = parent, Group = g, Rarity = rarity, Rect = { 0.4, 0.4, 0.6, 0.6 }, T = 0, O = o }
	if o.Soft then -- a group fades along one line only, so there are two, one in the other
		UITheme.corner(g, o.Corner)
		local inner = layer(g, 1)
		local turn = TURN[rarity] or 0
		s.Fade, s.Inside = { fadeOf(g, turn), fadeOf(inner, turn + 90) }, UITheme.frame(inner, { Name = "Inside", Transparency = 1 })
		s.Light = UITheme.frame(parent, { Name = "TierLight", Transparency = 1, ZIndex = o.ZIndex })
		s.Light.ClipsDescendants = true
		s.Light:SetAttribute("Decor", true)
		local im = Instance.new("ImageLabel")
		im.Name, im.AnchorPoint, im.BackgroundTransparency, im.Image, im.ImageColor3 = "Burst", Vector2.new(0.5, 0.5), 1, UITheme.image(GLOW[1]) or "", UITheme.Rarity[rarity]:Lerp(WHITE, 0.45)
		im.ImageRectOffset, im.ImageRectSize = Vector2.new(GLOW[2] + 1, GLOW[3] + 1), Vector2.new(GLOW[4] - 2, GLOW[5] - 2)
		im.Parent = s.Light
		s.Burst = im
		seep(s, 0)
	else
		s.Rim = UITheme.frame(parent, { Name = "TierRim", Transparency = 1, ZIndex = o.ZIndex })
		s.Rim:SetAttribute("Decor", true)
		s.Inside, s.Round, s.RimRound = UITheme.frame(g, { Name = "Inside", Transparency = 1 }), UITheme.corner(g, 0.1), UITheme.corner(s.Rim, 0.1)
		s.Line = UITheme.stroke(s.Rim, 0.02, UITheme.Rarity[rarity]:Lerp(WHITE, 0.6), Enum.ApplyStrokeMode.Border)
		place(s, 0)
	end
	g.Parent = parent
	s.Scene = TierScene.Mount(s.Inside, rarity, { Species = species, Focus = o.Focus, Scale = o.Scale, Level = o.Level, Front = s.Inside, FrontZIndex = 2 })
	table.insert(shows, s)
	return s
end
local function stepShow(s, dt)
	s.T += dt
	local o = s.O
	local stay = s.T - o.In
	local close = max(0, (stay - o.Hold) / o.Out)
	if close >= 1 or not s.Group.Parent or not s.Parent.Parent then
		s.Scene.Destroy()
		s.Group:Destroy();
		(s.Rim or s.Light):Destroy()
		return false
	end
	local p = if close > 0 then 1 - close else min(1, s.T / o.In)
	s.Group.GroupTransparency = max(0, 1 - p * 8) -- what it came out of may have scrolled away
	if o.Soft then
		burst(s)
		if p < 1 or stay < dt * 2 then
			seep(s, if close == 0 and WAY[s.Rarity] then WAY[s.Rarity](p) else p)
		end
		return true
	end
	if p < 1 or stay < dt * 2 then
		place(s, p)
	end
	s.Line.Transparency = if close > 0 then max(0, 1 - close * 8, 1 - p * 8) else max(0, min(1, stay / 0.35)) -- its bright edge shows while it moves
	return true
end

-- heard while a world stands in the window: the game's own sounds, soft, faded out as it closes
local VOICE = PetsConfig.Likened({ Legendary = "HarpGliss", Mythic = "FireWings", Sacred = "BellToll", Divine = "ChoirSwell", Celestial = "SparkleRise", Eternal = "TimeStop", Cosmic = "WhooshLow", Supreme = "CrystalRing", Secret = "HitGlass", Ascended = "WingUnfurl", Primordial = "MoltenPour" })
local state = nil -- ClientState, once started
local lastWindow = nil
function TierMoments.Window(body, rarity, species, from)
	if tierOf(rarity) < HIGH or FXKit.calm() then
		return
	end
	local panel = body.Parent
	if state then
		state.PlaySfx(VOICE[rarity], { Volume = 0.3, For = 2.5, FadeOut = 0.8 })
	end
	if lastWindow then -- another pet picked meanwhile: this world goes, the new one opens over it
		lastWindow.T = max(lastWindow.T, lastWindow.O.In + lastWindow.O.Hold)
	end
	lastWindow = show(panel, rarity, species, { ZIndex = body.ZIndex - 1, Soft = true, Corner = 0.04, Focus = Vector2.new(0.5, 0.45), Level = if TOUCH then 2 else 3, In = 0.8, Hold = 1.5, Out = 0.5, From = function()
		local size = panel.AbsoluteSize
		if not from or not from.Parent or from.AbsoluteSize.X < 2 then
			return nil
		end
		local a = (from.AbsolutePosition - panel.AbsolutePosition) / size
		local b = a + from.AbsoluteSize / size
		return { max(0, min(0.95, a.X)), max(0, min(0.95, a.Y)), max(0.05, min(1, b.X)), max(0.05, min(1, b.Y)) }
	end })
end

-- the money ------------------------------------------------------------------------------------------------------------

local lastPulse, nextPet, digits = 0, 0, nil
function TierMoments.Income(row, rarity, species)
	local label = row:FindFirstChild("Value")
	local size = row.AbsoluteSize
	if not label or size.X < 20 then
		return
	end
	-- a pill round the icon and the number, with room behind the number for what the tier is known by (the eclipse, the
	-- wheel, the moon ...), whole and in the open; it opens out of a coin round the icon
	local h, tall = size.Y, 1.06
	local left = -0.16 * h
	local wide = label.AbsolutePosition.X - row.AbsolutePosition.X + UITheme.words(label).X + 1.62 * h - left
	local box = UITheme.frame(row, { Name = "TierPulse", Transparency = 1, Size = UDim2.fromScale(wide / size.X, tall), Position = UDim2.fromScale((left + wide / 2) / size.X, 0.5), ZIndex = 1 })
	box:SetAttribute("Decor", true)
	local coin = { 0, 0, tall * h / wide, 1 }
	local s = show(box, rarity, species, { ZIndex = 1, Small = 0.5, Corner = 0.5, Line = 0.05, Focus = Vector2.new(1 - 0.65 * coin[3], 0.5), Scale = 1.24 * coin[3] / 0.8, Level = 2, In = 0.45, Hold = 1.6, Out = 0.4, From = function()
		return coin
	end })
	s.Box = box
	digits = { Next = 0, Until = os.clock() + 2.3, Label = label, Rarity = rarity }
end
local function income()
	if os.clock() - lastPulse < PULSE_EVERY or FXKit.calm() then
		return
	end
	local me = Players.LocalPlayer
	local plot = workspace:FindFirstChild("Plots") and workspace.Plots:FindFirstChild("Plot_" .. tostring(me:GetAttribute("AssignedPlotIndex")))
	local best = {}
	for _, ped in if plot then plot:GetChildren() else {} do
		local r = ped:GetAttribute("PetRarity")
		if tierOf(r) >= HIGH and (ped:GetAttribute("PetSpecies") or "") ~= "" then
			table.insert(best, { r, ped:GetAttribute("PetSpecies") })
		end
	end
	local row = TierMoments.Row
	if #best == 0 or not row or not row.Parent then
		return
	end
	table.sort(best, function(a, b)
		return tierOf(a[1]) > tierOf(b[1])
	end)
	lastPulse = os.clock()
	nextPet = nextPet % #best + 1 -- the pen's high pets take turns, the rarest first
	TierMoments.Income(row, best[nextPet][1], best[nextPet][2])
end

-- the clock ------------------------------------------------------------------------------------------------------------

local look, debt = 0, 0
local function drive(dt)
	local now = os.clock()
	if now > look then
		look = now + 0.5
		nearestTags()
	end
	debt += dt
	if debt >= 1 / 32 then
		debt = 0
		for label, w in words do
			if label.Parent then
				moveWord(w, now)
			end
		end
	end
	if digits then
		local d = digits
		if now > d.Next and now <= d.Until then -- the number counts up meanwhile: other digits, set anew
			d.Next = now + 0.12
			local seed = d.W and d.W.Seed
			if d.W then
				rest(d.W)
			end
			d.W = word(d.Label, d.Rarity, true)
			if d.W and seed then
				d.W.Seed = seed
			end
		end
		if now > d.Until then
			if d.W then
				rest(d.W)
			end
			digits = nil
		elseif d.W then
			moveWord(d.W, now)
		end
	end
	for i = #shows, 1, -1 do
		if not stepShow(shows[i], dt) then
			local s = table.remove(shows, i)
			if s.Box then
				s.Box:Destroy()
			end
			if s == lastWindow then
				lastWindow = nil
			end
		end
	end
end

local started = false
function TierMoments.Start(ctx)
	if started then
		return
	end
	started = true
	state = ctx.State
	RunService.RenderStepped:Connect(UITheme.wrap("TierMoments", drive))
	local Currency = require(script.Parent:WaitForChild("Currency"))
	Currency.Gained:Connect(function(attr)
		if attr == "Stardust" then
			local f = Currency.Frame()
			TierMoments.Row = f and f:FindFirstChild("Stardust")
			income()
		end
	end)
	if RunService:IsStudio() then -- Studio-only QA seam (tools/gates/pens_stage.luau): LocalPlayer QATierGame = "arrive:<plot>:<Rarity>", "income:<Rarity>:<Species>", "show" (the flourish of every pet beside a player) or "names" (the labels of PlayerGui.QATiers with a Rarity move)
		local me = Players.LocalPlayer
		me:SetAttribute("QATierGame", "ready")
		me:GetAttributeChangedSignal("QATierGame"):Connect(function()
			local a = string.split(me:GetAttribute("QATierGame"), ":")
			if a[1] == "arrive" then
				require(script.Parent.Parent.Pets.TierAura).Arrive(tonumber(a[2]), a[3])
			elseif a[1] == "income" and TierMoments.Row then
				TierMoments.Income(TierMoments.Row, a[2], a[3])
			elseif a[1] == "show" then
				for _, m in workspace:FindFirstChild("Followers", true):GetChildren() do
					require(script.Parent.Parent.Pets.TierAura).Flourish(m)
				end
			elseif a[1] == "names" then
				for _, l in me.PlayerGui.QATiers:GetDescendants() do
					if l:GetAttribute("Rarity") then
						TierMoments.Word(l, l:GetAttribute("Rarity"))
					end
				end
			end
		end)
	end
end

return TierMoments
