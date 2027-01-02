--!nocheck
-- SectionCard (2026-12-21, owner on the old one: "New sections should each have their own unique icon, the bottom is also a
-- little bit cropped ... The top part should display something related to the section, similar to how the shop popups display
-- the wings"): the card of a section reached for the first time. RevealUI shows it (ShowMilestone / HideMilestone).
--   SectionCard.Mount(gui)   SectionCard.Layout(mt)   SectionCard.Show(reward)   SectionCard.Hide()   SectionCard.Shown()
-- reward = HubServer.AwardBreakthroughs' table ({ ZoneId, Name, ...ZonesConfig Breakthrough fields }).
-- The top half is the section's moving scene of blocks (WindowScene.Section; tools/art/zone_scenes.py), fading into a body in the
-- section's colours; the section's medallion (zone_disc_NN, tools/art/zone_emblems.py) stands in it.
-- 2026-12-22 (owner: "The new section alert / popup overlaps / is above the layer for the border so it becomes above it"):
-- all of it is on SectionVeil, under a film's black bars (RevealUI's RevealBars, 49), and stands in the picture between
-- them; the painting, the icon and all that floats lie in one group cut at the card's edge, and the border (Rim) is over
-- everything there.
-- Everything is placed in units: the card is 100 wide and H high.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local UIText = require(script.Parent:WaitForChild("UIText"))
local Impact = require(script.Parent:WaitForChild("Impact"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local WindowScene = require(script.Parent:WaitForChild("WindowScene"))

local SectionCard = {}

local CENTER = Vector2.new(0.5, 0.5)
local C = UITheme.Colors
local hex = Color3.fromHex
local H = 91
local ORDER = 48 -- SectionVeil: under the bars, which are at 49 (52 while a reveal film runs)
local TALL = 0.76 -- the card in screen heights; the bars leave 0.82
local CORNER = 0.085
local BAND = 1.5 -- the border's width
local SCENE_H = 48 -- the painting's height; its last fifth fades into the body
local MIRROR_H = 52 -- the reflection under it, from the card's foot up
local ICON = { X = 50, Y = 21.7, W = 39 }
local TITLE_Y, NAME_Y, TILE_Y = 45.7, 56.5, 75.6
local BELOW, ABOVE = UDim2.fromScale(0.5, 1.7), UDim2.fromScale(0.5, -0.7) -- the card out of the picture, behind a bar
local RECT = Vector2.new(886, 436) -- the part of the 1024 x 440 painting that shows; the rest is its slow drift

-- body top and foot, the light behind the icon, its feathers, and what floats in the air: picture, colour, move
local LOOK = {
	{ hex("#2F80E2"), hex("#184EB0"), hex("#FFF3B8"), hex("#B4FF86"), "vfx_feather", C.White, "fall" },
	{ hex("#D660C4"), hex("#8634B0"), hex("#FFE6FA"), hex("#FFC0EE"), "vfx_star5", hex("#FFE27A"), "twinkle" },
	{ hex("#464FA6"), hex("#23276C"), hex("#7FE9FF"), hex("#8CEEFF"), "vfx_spark", hex("#8CF0FF"), "rise" },
	{ hex("#1F55C4"), hex("#0F2A7C"), hex("#A6E2FF"), hex("#9ADFFF"), "vfx_star4", C.White, "twinkle" },
	{ hex("#5A66B4"), hex("#30387C"), hex("#D8E8FF"), hex("#DCEAFF"), "vfx_star4", hex("#CFE6FF"), "twinkle" },
	{ hex("#8A2AA2"), hex("#4A126C"), hex("#FFB2F4"), hex("#FFA6F0"), "vfx_star5", hex("#FFD65C"), "twinkle" },
	{ hex("#C44422"), hex("#701E1A"), hex("#FFC56A"), hex("#FFB868"), "vfx_ember", hex("#FFB040"), "rise" },
	{ hex("#3486D2"), hex("#184A98"), hex("#DDF6FF"), hex("#C4F2FF"), "vfx_snowflake", C.White, "fall" },
	{ hex("#5630B0"), hex("#281468"), hex("#A8FFC4"), hex("#96FFB8"), "vfx_star4", hex("#8CFFB0"), "rise" },
	{ hex("#4A228E"), hex("#1C0C46"), hex("#FFD27A"), hex("#FFD37E"), "vfx_shard", hex("#C9A6FF"), "spiral" },
	{ hex("#E2A848"), hex("#A8642A"), hex("#FFF2C4"), hex("#FFF6DC"), "vfx_feather", hex("#FFE9A8"), "fall" },
	{ hex("#177E92"), hex("#0A4058"), hex("#FFE6CC"), hex("#FFD0B4"), "vfx_star4", hex("#FFE0C0"), "twinkle" },
	{ hex("#A8583E"), hex("#4A2450"), hex("#FFE2A4"), hex("#FFD48C"), "vfx_star4", hex("#7DF2DE"), "rise" },
	{ hex("#1F8A58"), hex("#0C4634"), hex("#FFF0AE"), hex("#C6F58A"), "vfx_feather", hex("#D8F78E"), "fall" },
	{ hex("#1FA6BC"), hex("#0E5C86"), hex("#FFE9F2"), hex("#D6FFF6"), "vfx_star5", hex("#FFD9E4"), "twinkle" },
	{ hex("#9A74DC"), hex("#5C46AE"), hex("#FFF0B4"), hex("#FFE3D2"), "vfx_star5", hex("#FFE07A"), "rise" },
}
SectionCard.LOOK = LOOK -- the wing cards take their section's colours from here
-- a reward's picture and the colours of its tile
local PRIZE = {
	Pedestals = { "icon_pedestal", hex("#C98BFF"), hex("#8C3EE8") },
	GuaranteedRarityMin = { "icon_egg", hex("#7FDCFF"), hex("#2790F6") },
	UnlockAutoDelete = { "icon_trash", hex("#FF8E8E"), hex("#E2384E") },
	SpeedPct = { "icon_speed", hex("#7DF0FF"), hex("#1AA2F2") },
	MultiPetTier = { "icon_pets", hex("#FF9CD6"), hex("#EA40A2") },
	LuckAdd = { "icon_luck", hex("#9CF772"), hex("#2ABD48") },
	PotionMinutes = { "icon_potion", hex("#9CF772"), hex("#2ABD48") },
	Trail = { "icon_wings", hex("#9FB2FF"), hex("#5560F0") },
}

local el = {}
local token = 0
local loop = nil

local function reduced()
	return UITheme.Motion ~= nil and UITheme.Motion.reduced == true
end

-- centre and size of a child of the panel, in units
local function put(gui, x, y, w, h)
	gui.Position = UDim2.fromScale(x / 100, y / H)
	gui.Size = UDim2.fromScale(w / 100, h / H)
end

local function picture(parent, name, z)
	local im = Instance.new("ImageLabel")
	im.Name = name
	im.AnchorPoint = CENTER
	im.BackgroundTransparency = 1
	im.BorderSizePixel = 0
	im.ZIndex = z
	im.Parent = parent
	return im
end

local function fade(parent, name, z, rotation)
	local f = UITheme.frame(parent, { Name = name, Color = C.White, ZIndex = z })
	local g = Instance.new("UIGradient")
	g.Rotation = rotation
	g.Parent = f
	return f, g
end

-- Impact's speed lines (51) would run across the black bars (and across UI/AirshipCard)
local function linesUnder(on)
	local g = el.Veil.Parent and el.Veil.Parent:FindFirstChild("ImpactFX")
	if g then
		g.DisplayOrder = if on then ORDER else 51
	end
end

SectionCard.LinesUnder = linesUnder

function SectionCard.Mount(gui)
	-- to the edges of the glass, as the bars: RevealUI's own gui is cut off at a phone's safe insets
	local back = UITheme.screenGui(gui.Parent, "SectionVeil", ORDER)
	back.IgnoreGuiInset, back.ScreenInsets = true, Enum.ScreenInsets.None
	el.Veil = back
	local dim = UITheme.frame(back, { Name = "MilestoneDim", Color = hex("#0B0A26"), Transparency = 1, Size = UDim2.fromScale(1, 1), Visible = false })
	el.Dim = dim
	local ms = UITheme.cluster(back, "Milestone", nil, nil, 20)
	ms.Visible = false
	el.Root = ms
	el.Rays = {}
	for i = 1, 2 do -- two sunbursts turning against each other
		local r = picture(ms, "Rays" .. i, 1)
		r.Image = UITheme.image("ui_rays") or ""
		r.SizeConstraint = Enum.SizeConstraint.RelativeXX
		r.Size = UDim2.fromScale(2.1, 2.1)
		r.Position = UDim2.fromScale(0.5, 0.36)
		el.Rays[i] = r
	end
	local panel = UITheme.frame(ms, { Name = "Panel", Transparency = 1, ZIndex = 2 })
	el.Panel = panel

	-- the body, and over it the painting fading into it
	local box = UITheme.frame(panel, { Name = "Box", Color = C.White, ZIndex = 2 })
	el.BodyGrad = UITheme.gradient(box, { C.White, C.White }, 90)
	UITheme.corner(box, CORNER)
	UITheme.shadow(box, { Alpha = 0.5 })
	local art = Kit.artLayer(panel, CORNER)
	art.ZIndex = 3
	el.Art = art
	-- 2026-12-22 (owner: "make sure no backgrounds are stale solids"): under the words the section lies mirrored, as in
	-- still water; it starts under the painting's foot, where it has faded out
	local mirror = picture(art, "Mirror", 1)
	put(mirror, 50, H - MIRROR_H / 2, 100, MIRROR_H)
	mirror.ImageRectSize = Vector2.new(RECT.X, 2 - RECT.Y)
	local mg = Instance.new("UIGradient")
	mg.Rotation = 90
	mg.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.24, 0.92), NumberSequenceKeypoint.new(0.55, 0.45), NumberSequenceKeypoint.new(1, 0.25) })
	mg.Parent = mirror
	el.Mirror = mirror
	local scene = picture(art, "Scene", 3)
	put(scene, 50, SCENE_H / 2, 100, SCENE_H)
	scene.ImageRectSize = RECT
	el.Scene = scene
	el.World = WindowScene.Section(scene, 1, 0) -- 2026-12-23: the painting is the back of the section's moving scene, which lies over it
	local foot, fg = fade(art, "SceneFoot", 4, 90)
	put(foot, 50, SCENE_H - 9.8, 100, 20)
	fg.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.45, 0.45), NumberSequenceKeypoint.new(0.85, 0), NumberSequenceKeypoint.new(1, 0) })
	el.Foot = foot
	-- the border over all of it, as the pet card's: a band in the section's colour in one dark edge, a light line inside it
	local frame = UITheme.frame(panel, { Name = "Rim", Transparency = 1, ZIndex = 20 })
	UITheme.corner(frame, CORNER)
	el.RimEdge = UITheme.outline(frame, { LightAlpha = 0, Share = 0.004 })
	local band = UITheme.stroke(frame, BAND / H, C.White, Enum.ApplyStrokeMode.Border)
	band.Name, band.BorderStrokePosition = "Band", Enum.BorderStrokePosition.Inner
	el.Band = Instance.new("UIGradient")
	el.Band.Rotation, el.Band.Parent = 90, band
	local line = UITheme.frame(frame, { Name = "Line", Transparency = 1, Size = UDim2.fromScale(1 - 2 * BAND / 100, 1 - 2 * BAND / H), ZIndex = 1 })
	UITheme.corner(line, (CORNER * H - BAND) / (H - 2 * BAND))
	local ls = UITheme.stroke(line, 0.5 / (H - 2 * BAND), C.White, Enum.ApplyStrokeMode.Border)
	ls.BorderStrokePosition, ls.Transparency = Enum.BorderStrokePosition.Center, 0.35

	el.Motes = {}
	for i = 1, 11 do
		el.Motes[i] = picture(art, "Mote", 5) -- all behind the icon: over it a fading one looked like a stain
		el.Motes[i].SizeConstraint = Enum.SizeConstraint.RelativeXX
	end

	-- the icon in its light: Hold sways, Art falls in
	local hold = UITheme.frame(art, { Name = "Icon", Transparency = 1, ZIndex = 7 })
	put(hold, ICON.X, ICON.Y, ICON.W, ICON.W)
	el.Hold = hold
	el.Glow = UITheme.glow(art, UDim2.fromScale(ICON.X / 100, (ICON.Y + 3) / H), UDim2.fromScale(0.86, 0.86), C.White, 0.75, 4)
	el.Shade = picture(hold, "Shade", 1)
	el.Shade.Position, el.Shade.Size = UDim2.fromScale(0.5, 0.545), UDim2.fromScale(1.02, 1.02)
	el.Shade.ImageColor3, el.Shade.ImageTransparency = hex("#0B0A26"), 0.55
	el.Icon = picture(hold, "Art", 2)
	el.Icon.Size = UDim2.fromScale(1, 1)
	el.Ring = picture(art, "Ring", 6)
	el.Ring.Image = UITheme.image("vfx_ring_hd") or ""
	el.Ring.SizeConstraint = Enum.SizeConstraint.RelativeXX
	el.Ring.Position = UDim2.fromScale(ICON.X / 100, (ICON.Y + 2) / H)

	-- the words and the rewards come in from the card's edges and are cut there
	local deck = UITheme.frame(panel, { Name = "Deck", Transparency = 1, ZIndex = 10 })
	deck.ClipsDescendants = true
	el.Title = UITheme.label(deck, { Name = "Title", Text = "Section Unlocked!", ZIndex = 11, Stroke = 0.15, Glint = true })
	put(el.Title, 50, TITLE_Y, 88, 12.4)
	UITheme.gradText(el.Title, "Gold")
	el.Name = UITheme.label(deck, { Name = "ZoneName", Text = "", ZIndex = 11, Stroke = 0.13, Glow = true })
	put(el.Name, 50, NAME_Y, 88, 9.8)
	UITheme.gradText(el.Name, "White")

	el.Tiles = {}
	for i = 1, 3 do
		local t = UITheme.frame(deck, { Name = "Reward" .. i, Color = C.White, ZIndex = 10, Visible = false })
		local grad = UITheme.gradient(t, { C.White, C.White }, 90)
		UITheme.corner(t, 0.2)
		local edge = UITheme.outline(t, { LightAlpha = 0.8, Share = 0.0028 })
		local pic = picture(t, "Art", 2)
		pic.SizeConstraint = Enum.SizeConstraint.RelativeYY
		pic.Size, pic.Position = UDim2.fromScale(0.47, 0.47), UDim2.fromScale(0.5, 0.265)
		local big = UITheme.label(t, { Name = "Value", Text = "", Size = UDim2.fromScale(0.92, 0.32), Position = UDim2.fromScale(0.5, 0.625), ZIndex = 3, Stroke = 0.13 })
		local small = UITheme.label(t, { Name = "What", Text = "", Size = UDim2.fromScale(0.92, 0.22), Position = UDim2.fromScale(0.5, 0.855), ZIndex = 3, Stroke = 0.1 })
		el.Tiles[i] = { Frame = t, Grad = grad, Edge = edge, Art = pic, Big = big, Small = small }
	end
end

function SectionCard.Layout(mt)
	if not el.Root then
		return
	end
	local glass = el.Veil.AbsoluteSize -- mt is RevealUI's gui, inside the safe insets; the bars and the card go by the whole screen
	local u = math.min(TALL / H, 0.92 * (if glass.Y > 0 then glass.X / glass.Y else mt.W / mt.H) / 100)
	el.Root.Size = UDim2.fromScale(100 * u, H * u)
end

function SectionCard.Shown()
	return el.Root ~= nil and el.Root.Visible
end

local function frac(x)
	return x - math.floor(x)
end
local function rnd(i)
	return frac(math.sin(i * 12.9898 + 4.1) * 43758.5453)
end

-- where floating piece i is at t seconds: x, y in units, its turn, its opacity, its size
local MOVE = {
	fall = function(t, i)
		local p = 6 + 4 * rnd(i)
		local q = frac(t / p + rnd(i + 3))
		local sway = math.sin(t * 1.5 + i * 2)
		return 6 + 88 * frac(i * 0.618) + 3.5 * sway, 2 + 42 * q, 40 * sway + 60 * i, math.sin(q * math.pi) ^ 0.6, 4.6 + 3.4 * rnd(i + 7)
	end,
	rise = function(t, i)
		local p = 2.6 + 2.6 * rnd(i)
		local q = frac(t / p + rnd(i + 3))
		return 6 + 88 * frac(i * 0.618) + 2 * math.sin(t * 3 + i), 42 - 40 * q, t * 40 + 70 * i, math.sin(q * math.pi) ^ 0.7, 3 + 3 * rnd(i + 7)
	end,
	twinkle = function(t, i)
		local p = 1.7 + 1.5 * rnd(i)
		local q, n = frac(t / p + rnd(i + 3)), math.floor(t / p + rnd(i + 3))
		local k = math.sin(q * math.pi)
		return 5 + 90 * rnd(n * 3 + i), 3 + 36 * rnd(n * 5 + i * 2), 30 * q, k, (4 + 4.5 * rnd(i + 7)) * (0.4 + 0.6 * k)
	end,
	spiral = function(t, i) -- drawn into the black hole behind the icon
		local p = 4 + 2.4 * rnd(i)
		local q = frac(t / p + rnd(i + 3))
		local a = i * 2.4 + 7 * q * q
		local r = 46 * (1 - q) ^ 0.8
		return ICON.X + r * math.cos(a), math.clamp(ICON.Y + 5 + 0.42 * r * math.sin(a), 2, 42), a * 60, math.sin(q * math.pi) ^ 0.6, 2 + 4 * (1 - q)
	end,
}

local function step(look, t)
	local o = Vector2.new(1024, 440) - RECT
	el.Scene.ImageRectOffset = Vector2.new(o.X * (0.5 + 0.5 * math.sin(t * 0.42 - 1.2)), o.Y * (0.5 + 0.5 * math.sin(t * 0.33)))
	el.Mirror.ImageRectOffset = Vector2.new(math.clamp(el.Scene.ImageRectOffset.X + 5 * math.sin(t * 1.7), 0, o.X), RECT.Y)
	el.Hold.Rotation = 2.4 * math.sin(t * 1.35)
	el.Hold.Position = UDim2.fromScale(ICON.X / 100, (ICON.Y + 0.8 * math.sin(t * 2.1)) / H)
	el.Glow.ImageTransparency = 0.28 + 0.12 * math.sin(t * 2.6)
	el.Rays[1].Rotation, el.Rays[2].Rotation = t * 9, -t * 6 + 9
	local move = MOVE[look[7]]
	for i, m in el.Motes do
		local x, y, r, a, k = move(t, i)
		m.Position = UDim2.fromScale(x / 100, y / H)
		m.Rotation = r
		m.ImageTransparency = 1 - 0.95 * a
		m.Size = UDim2.fromScale(k / 100, k / 100)
	end
end

local function stop()
	if loop then
		loop:Disconnect()
		loop = nil
	end
end

function SectionCard.Show(reward)
	if not el.Root or type(reward) ~= "table" then
		return
	end
	local z = tonumber(reward.ZoneId) or 1
	local look = LOOK[z] or LOOK[1]
	local deep, dark = look[2], UITheme.shade(look[2], -0.62)
	el.BodyGrad.Color = ColorSequence.new(look[1], deep)
	el.RimEdge.Color, el.Band.Color = dark, ColorSequence.new(UITheme.shade(look[1], 0.3), look[1])
	-- the painting ends in the body's own colour at that height
	el.Foot.BackgroundColor3 = look[1]:Lerp(deep, SCENE_H / H)
	el.Glow.ImageColor3 = look[3]
	el.Ring.ImageColor3 = look[3]
	for _, r in el.Rays do
		r.ImageColor3 = look[3]
	end
	local pic = string.format("%02d", z)
	el.Scene.Image = UITheme.image("zone_sky_" .. pic) or ""
	el.World.Go(z)
	el.Mirror.Image, el.Mirror.ImageColor3 = el.Scene.Image, look[1]:Lerp(C.White, 0.45)
	el.Icon.Image = UITheme.image("zone_disc_" .. pic) or UITheme.image("icon_wings") or ""
	el.Shade.Image = el.Icon.Image
	el.Name.Text = tostring(reward.Name or UIText.zoneName(z))
	for _, m in el.Motes do
		m.Image, m.ImageColor3 = UITheme.image(look[5]) or "", look[6]
	end
	local parts = UIText.breakthroughParts(reward)
	local n = math.min(#parts, #el.Tiles)
	local w = if n >= 3 then 29 elseif n == 2 then 37 else 46
	for i, tile in el.Tiles do
		tile.Frame.Visible = false
		local p = parts[i]
		if p then
			local art = PRIZE[p.Key] or PRIZE.LuckAdd
			put(tile.Frame, 50 + (i - (n + 1) / 2) * (w + 2.4), TILE_Y, w, 23)
			tile.Grad.Color = Kit.slabSeq({ art[2], art[3] })
			tile.Edge.Color = UITheme.shade(art[3], -0.66)
			tile.Art.Image = UITheme.asset(art[1]) or ""
			tile.Big.Text, tile.Small.Text = p.Big, p.Small
		end
	end

	token += 1
	local tok = token
	local calm = reduced()
	el.Panel.Position, el.Panel.Rotation = UDim2.fromScale(0.5, 0.5), 0
	el.Root.Visible, el.Dim.Visible = true, true
	stop()
	step(look, 1.5)
	if calm then
		el.Dim.BackgroundTransparency = 0.45
		el.Ring.Visible = false
		for i = 1, n do
			el.Tiles[i].Frame.Visible = true
		end
		for _, r in el.Rays do
			r.ImageTransparency = 0.6
		end
		return
	end
	local from = os.clock()
	loop = RunService.RenderStepped:Connect(function()
		step(look, os.clock() - from)
	end)
	local function at(t, fn)
		task.delay(t, function()
			if token == tok and el.Root.Visible then
				fn()
			end
		end)
	end
	local function run(gui, t, props, style, direction)
		TweenService:Create(gui, TweenInfo.new(t, style or Enum.EasingStyle.Quad, direction or Enum.EasingDirection.Out), props):Play()
	end

	el.Dim.BackgroundTransparency = 1
	run(el.Dim, 0.4, { BackgroundTransparency = 0.45 })
	for i, r in el.Rays do
		r.ImageTransparency, r.Size = 1, UDim2.fromScale(0.9, 0.9)
		run(r, 0.9, { ImageTransparency = if i == 1 then 0.35 else 0.6, Size = UDim2.fromScale(2.1 + 0.2 * i, 2.1 + 0.2 * i) }, Enum.EasingStyle.Quint)
	end
	-- the card swings up from behind the lower bar, the icon drops out of its sky and lands, then title, name and rewards
	-- come in one by one
	for _, g in { el.Icon, el.Shade, el.Title, el.Name, el.Ring } do
		g.Visible = false
	end
	el.Panel.Position, el.Panel.Rotation = BELOW, -7
	run(el.Panel, 0.5, { Position = UDim2.fromScale(0.5, 0.5), Rotation = 0 }, Enum.EasingStyle.Back)
	local function glide(gui, from, seconds) -- to where it stands now
		local to = gui.Position
		gui.Position, gui.Visible = from, true
		run(gui, seconds, { Position = to }, Enum.EasingStyle.Back)
	end
	at(0.42, function()
		el.Icon.Visible, el.Shade.Visible = true, true
		el.Icon.Position, el.Icon.Size = UDim2.fromScale(0.5, -0.9), UDim2.fromScale(0.86, 1.2)
		el.Shade.ImageTransparency = 1
		run(el.Icon, 0.3, { Position = UDim2.fromScale(0.5, 0.53) }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
	end)
	at(0.72, function() -- it lands: squash, ring, feathers, the camera feels it
		el.Icon.Size, el.Icon.Position = UDim2.fromScale(1.26, 0.8), UDim2.fromScale(0.5, 0.58)
		run(el.Icon, 0.6, { Size = UDim2.fromScale(1, 1), Position = UDim2.fromScale(0.5, 0.5) }, Enum.EasingStyle.Elastic)
		run(el.Shade, 0.2, { ImageTransparency = 0.55 })
		el.Ring.Visible, el.Ring.ImageTransparency, el.Ring.Size = true, 0, UDim2.fromScale(0.2, 0.2)
		run(el.Ring, 0.65, { Size = UDim2.fromScale(1.35, 1.35), ImageTransparency = 1 }, Enum.EasingStyle.Quart)
		Kit.feathers(el.Art, UDim2.fromScale(ICON.X / 100, (ICON.Y + 8) / H), look[4], 12, 6)
		Impact.Hit(1, look[3])
		linesUnder(true)
	end)
	put(el.Title, 50, TITLE_Y, 88, 12.4)
	put(el.Name, 50, NAME_Y, 88, 9.8)
	at(1.05, function()
		glide(el.Title, UDim2.fromScale(-0.5, TITLE_Y / H), 0.36)
	end)
	at(1.35, function()
		glide(el.Name, UDim2.fromScale(1.5, NAME_Y / H), 0.36)
	end)
	for i = 1, n do
		at(1.45 + 0.28 * i, function()
			local tile = el.Tiles[i]
			glide(tile.Frame, UDim2.fromScale(tile.Frame.Position.X.Scale, 1.14), 0.4)
			tile.Art.Rotation = -16
			run(tile.Art, 0.9, { Rotation = 0 }, Enum.EasingStyle.Elastic)
			if UITheme.sfx then
				UITheme.sfx("RevealPop")
			end
		end)
	end
end

function SectionCard.Hide()
	token += 1
	local tok = token
	if not SectionCard.Shown() then
		return
	end
	local function gone()
		if token == tok then
			stop()
			linesUnder(false)
			el.Root.Visible, el.Dim.Visible = false, false
		end
	end
	if reduced() then
		gone()
		return
	end
	TweenService:Create(el.Panel, TweenInfo.new(0.32, Enum.EasingStyle.Back, Enum.EasingDirection.In), { Position = ABOVE, Rotation = 5 }):Play()
	TweenService:Create(el.Dim, TweenInfo.new(0.34), { BackgroundTransparency = 1 }):Play()
	for _, r in el.Rays do
		TweenService:Create(r, TweenInfo.new(0.24), { ImageTransparency = 1 }):Play()
	end
	task.delay(0.36, gone)
end

return SectionCard
