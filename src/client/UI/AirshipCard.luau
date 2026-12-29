--!nocheck
-- AirshipCard (owner, 2026-12-28: "add ... a similar, but better banner for that specific gamemode / upgrade section thats like the new
-- section unlocked cards"): the card that shows him his pet airship, once in a save. AirshipServer says when it is due (New in the
-- snapshot key Airship) and is told as soon as it stands (action AirshipSeen); HUDController says when nothing else is on the screen.
--   AirshipCard.Mount(playerGui, { State, Open, HubAction, Ready, OnChange })   AirshipCard.Run()   AirshipCard.Show()   AirshipCard.Hide()
--   AirshipCard.Shown()   AirshipCard.Due()   AirshipCard.Warm()
-- As UI/SectionCard it is on its own veil, stands in units (100 wide, H high), comes from below and leaves above. The ship is the real one
-- (AirshipScreen.ShipView) with his best pets on deck: it sails in from the left, brakes with its bow over the card's edge and then rocks in
-- the sky of its section, in a sea of clouds (WindowScene: Ship behind it, ShipSea before its keel and under the words).
-- Studio: the LocalPlayer's QAShipCard = "Show" shows it now and tells nobody; any other value lets it come by itself in a tool's Play.
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local AirshipConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("AirshipConfig"))
local AirshipScreen = require(script.Parent:WaitForChild("AirshipScreen"))
local Impact = require(script.Parent:WaitForChild("Impact"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local SectionCard = require(script.Parent:WaitForChild("SectionCard"))
local WindowScene = require(script.Parent:WaitForChild("WindowScene"))

local AirshipCard = {}

local CENTER = Vector2.new(0.5, 0.5)
local C = UITheme.Colors
local hex = Color3.fromHex
local H = 66
local ORDER = 48 -- as SectionVeil
local ROOM_W, ROOM_H = 0.8, 0.9 -- of the screen; the height with the wing that stands out above and the button below (OVER)
local OVER = 12
local CORNER = 0.09
local BAND = 1.5 -- the border's width
local SKY_H = 42 -- the sky's height
local SHIP = { X = 53, Y = 13.4, W = 96, H = 57 }
local TITLE_Y, LINE_Y, TILE_Y, GO_Y = 36.6, 44.6, 53.6, 66
local TILE_W, TILE_H = 30.6, 11.6
local GOLD, LIGHT = hex("#FFC93A"), hex("#FFE9A6")
local BELOW, ABOVE = UDim2.fromScale(0.5, 1.9), UDim2.fromScale(0.5, -0.9)
local SAIL, BRAKE = 0.3, 1.18 -- seconds after the card's start: the ship sets sail, and it brakes
local CLOSES = 1.2 -- from when on a tap beside the button puts it away
local QUIET = 1.5 -- so many seconds nothing else may have been on the screen

local el = {}
local o = nil
local token = 0
local done = false -- it has stood before him in this visit
local bag = nil -- the ship and the frame loop of the card that stands

local function reduced()
	return UITheme.Motion ~= nil and UITheme.Motion.reduced == true
end

local function put(gui, x, y, w, h) -- centre and size of a child of the panel, in units
	gui.Position = UDim2.fromScale(x / 100, y / H)
	gui.Size = UDim2.fromScale(w / 100, h / H)
end

local function picture(parent, name, art, z)
	local im = Instance.new("ImageLabel")
	im.Name, im.Image = name, UITheme.image(art) or ""
	im.AnchorPoint, im.BackgroundTransparency, im.BorderSizePixel, im.ZIndex = CENTER, 1, 0, z
	im.SizeConstraint = Enum.SizeConstraint.RelativeXX
	im.Parent = parent
	return im
end

-- what the three tiles say, and on how many lines; the numbers are those of his own ship
local function facts(ship)
	local minutes = math.ceil(AirshipConfig.At(ship, "Speed", "Seconds") / 60)
	return {
		{ "icon_pets", "Crew", AirshipConfig.At(ship, "Cabin", "Slots") .. " pets you do not use", 2 },
		{ "icon_crate", "Flight Perks", `money, luck, big pets and more, every {minutes} minutes`, 2 },
		{ "icon_tre_crown", "Treasures", #AirshipConfig.Treasures .. " to find", 1 },
	}
end
local TILES = { { hex("#FF9CD6"), hex("#E63C9E") }, { hex("#FFD766"), hex("#F0801C") }, { hex("#7DF0FF"), hex("#1A98EE") } }

local function mine() -- his ship as the server last told it
	local ship = Kit.Profile().Airship
	return if type(ship) == "table" then ship else {}
end
local function levels(ship)
	return { Speed = ship.Speed or 1, Cargo = ship.Cargo or 1, Cabin = ship.Cabin or 1 }
end
local function bestPets(n) -- his best ones, as the attribute ShipCrew names a crew
	local list, out = Kit.ownedPets(), {}
	table.sort(list, function(a, b)
		local ra, rb = Kit.rarityTier(a.Pet.Rarity), Kit.rarityTier(b.Pet.Rarity)
		if ra ~= rb then
			return ra > rb
		end
		return a.Uid < b.Uid
	end)
	for i = 1, math.min(n, #list) do
		out[i] = list[i].Pet.SpeciesId .. ":" .. tostring(list[i].Pet.MutMod or "None")
	end
	return table.concat(out, ",")
end

function AirshipCard.Mount(playerGui, opts)
	o = opts
	local back = UITheme.screenGui(playerGui, "AirshipVeil", ORDER)
	back.IgnoreGuiInset, back.ScreenInsets = true, Enum.ScreenInsets.None
	back.Enabled = false
	el.Veil = back
	el.Dim = UITheme.frame(back, { Name = "Dim", Color = hex("#0B0A26"), Transparency = 1, Size = UDim2.fromScale(1, 1) })
	local away = Instance.new("TextButton") -- a tap beside the button
	away.Name, away.Text, away.AutoButtonColor, away.BackgroundTransparency, away.BorderSizePixel = "Away", "", false, 1, 0
	away.Size, away.ZIndex, away.Parent = UDim2.fromScale(1, 1), 2, back
	away.Activated:Connect(function()
		if el.Since and os.clock() - el.Since > CLOSES then
			AirshipCard.Hide()
		end
	end)
	local root = UITheme.cluster(back, "AirshipCard", nil, nil, 20)
	el.Root = root
	el.Rays = {}
	for i = 1, 2 do -- gold light behind the card, two sunbursts turning against each other
		local r = picture(root, "Rays" .. i, "ui_rays", 1)
		r.Position, r.ImageColor3 = UDim2.fromScale(0.5, 0.36), if i == 1 then GOLD else LIGHT
		el.Rays[i] = r
	end
	local panel = UITheme.frame(root, { Name = "Panel", Transparency = 1, ZIndex = 2 })
	el.Panel = panel

	-- the sky of its section, the light behind the ship, the clouds far off
	local box = UITheme.frame(panel, { Name = "Box", Color = C.White, ZIndex = 2 })
	UITheme.gradient(box, { hex("#3F86FF"), hex("#4A22B8") }, 90)
	UITheme.corner(box, CORNER)
	UITheme.shadow(box, { Alpha = 0.5 })
	local art = Kit.artLayer(panel, CORNER)
	art.ZIndex = 3
	el.Art = art
	local sky = UITheme.frame(art, { Name = "Sky", Transparency = 1, ZIndex = 1 })
	put(sky, 50, SKY_H / 2, 100, SKY_H)
	local still = picture(sky, "Painting", string.format("zone_sky_%02d", AirshipConfig.UnlockZone), 0) -- the scene draws itself only once it is on the screen: until then its painting
	still.SizeConstraint, still.Size, still.Position = Enum.SizeConstraint.RelativeXY, UDim2.fromScale(1, 1), UDim2.fromScale(0.5, 0.5)
	still.ImageRectOffset, still.ImageRectSize = Vector2.new(0, 10), Vector2.new(1024, 430)
	WindowScene.Section(sky, AirshipConfig.UnlockZone, 0)
	WindowScene.Veil(art, { hex("#1E5CFF"), hex("#5A2BE0") }, 0, 90, { 0, 0.72, 0.4, 0.5, 0.66, 0, 1, 0 }).ZIndex = 2 -- its violet turns to deep blue, and into the sea
	local glow = UITheme.glow(art, UDim2.fromScale(SHIP.X / 100, (SHIP.Y + 2) / H), UDim2.fromScale(0.95, 0.95), GOLD, 0.45, 3)
	el.Glow = glow
	el.Beams = picture(art, "Beams", "ui_rays", 3)
	el.Beams.Size, el.Beams.Position = UDim2.fromScale(1.5, 1.5), UDim2.fromScale(SHIP.X / 100, (SHIP.Y + 2) / H)
	el.Beams.ImageColor3, el.Beams.ImageTransparency = LIGHT, 0.62
	local far = UITheme.frame(art, { Name = "Far", Transparency = 1, ZIndex = 4 })
	WindowScene.Mount(far, "Ship", 0)
	el.Ring = picture(art, "Ring", "vfx_ring_hd", 5)
	el.Ring.Position, el.Ring.ImageColor3 = UDim2.fromScale((SHIP.X + 6) / 100, (SHIP.Y + 3) / H), LIGHT

	-- the border: gold in one dark edge, a light line inside it
	local rim = UITheme.frame(panel, { Name = "Rim", Transparency = 1, ZIndex = 20 })
	UITheme.corner(rim, CORNER)
	UITheme.outline(rim, { Dark = hex("#241058"), LightAlpha = 0, Share = 0.004 })
	local band = UITheme.stroke(rim, BAND / H, C.White, Enum.ApplyStrokeMode.Border)
	band.Name, band.BorderStrokePosition = "Band", Enum.BorderStrokePosition.Inner
	local g = Instance.new("UIGradient")
	g.Color, g.Rotation, g.Parent = ColorSequence.new(hex("#FFF08A"), hex("#F39A17")), 90, band
	local inner = UDim2.fromScale(1 - 2 * BAND / 100, 1 - 2 * BAND / H)
	local corner = (CORNER * H - BAND) / (H - 2 * BAND)

	-- over the border: the ship, and before its keel the sea of clouds, which ends inside the border
	el.Ship = UITheme.frame(panel, { Name = "ShipPlace", Transparency = 1, ZIndex = 22 })
	local sea = Kit.artLayer(panel, corner)
	sea.Name, sea.Size, sea.ZIndex = "Sea", inner, 26
	WindowScene.Mount(sea, "ShipSea", corner)
	WindowScene.Veil(sea, { hex("#2C62F2"), hex("#3B1AA6") }, corner, 90, { 0, 1, 0.5, 1, 0.68, 0.45, 1, 0.12 })
	el.Blown = {}
	for i = 1, 13 do -- feathers and coins on the wind: the coins and half of the feathers behind the ship, where they hide no pet
		local coin = i % 3 == 0
		local behind = coin or i % 2 == 0
		local m = picture(if behind then art else sea, "Blown", if coin then "icon_train_coin" else "vfx_feather", if behind then 6 else 3)
		m.ImageColor3 = if coin then C.White elseif i % 4 == 1 then LIGHT else C.White
		el.Blown[i] = m
	end

	-- the words and the tiles come in from the card's edges and are cut there
	local deck = UITheme.frame(panel, { Name = "Deck", Transparency = 1, ZIndex = 30 })
	deck.ClipsDescendants = true
	el.Title = UITheme.label(deck, { Name = "Title", Text = "Airship Unlocked!", ZIndex = 31, Stroke = 0.15, Glint = true })
	UITheme.gradText(el.Title, "Gold")
	el.Line = UITheme.label(deck, { Name = "Line", Text = "Your pets bring boosts for your flights!", ZIndex = 31, Stroke = 0.13, Glow = true })
	UITheme.gradText(el.Line, "White")
	el.Tiles = {}
	for i, pair in TILES do
		local t = UITheme.frame(deck, { Name = "Fact" .. i, Color = C.White, ZIndex = 31 })
		UITheme.gradient(t, { C.White, C.White }, 90).Color = Kit.slabSeq(pair)
		UITheme.corner(t, 0.24)
		UITheme.outline(t, { Dark = UITheme.shade(pair[2], -0.66), LightAlpha = 0.8, Share = 0.0028 })
		local pic = picture(t, "Art", "", 2)
		pic.SizeConstraint = Enum.SizeConstraint.RelativeYY
		pic.Size, pic.Position = UDim2.fromScale(0.82, 0.82), UDim2.fromScale(0.17, 0.5)
		local big = UITheme.label(t, { Name = "Value", Text = "", Size = UDim2.fromScale(0.64, 0.35), Position = UDim2.fromScale(0.655, 0.25), ZIndex = 3, Stroke = 0.13 })
		local small = UITheme.label(t, { Name = "What", Text = "", Position = UDim2.fromScale(0.655, 0.68), ZIndex = 3, Stroke = 0.1 })
		el.Tiles[i] = { Frame = t, Art = pic, Big = big, Small = small }
	end
	local _, go = Kit.button(panel, { Name = "SeeShip", Text = "See Your Ship!", Kind = "LimeTSR", TSR = true, Corner = 0.3, ZIndex = 40, OnActivated = function()
		AirshipCard.Hide()
		o.Open("Airship")
	end })
	el.Go = go

	UITheme.watchLayout(back, function()
		local glass = back.AbsoluteSize
		if glass.Y > 0 then
			local u = math.min(ROOM_H / (H + OVER), ROOM_W * glass.X / glass.Y / 100)
			root.Size = UDim2.fromScale(100 * u, H * u)
			root.Position = UDim2.fromScale(0.5, 0.5 + 0.8 * u) -- more stands out above it than below
		end
	end)
	for _, mark in { "UIModalOpen", "Training" } do
		Players.LocalPlayer:GetAttributeChangedSignal(mark):Connect(function()
			if Players.LocalPlayer:GetAttribute(mark) == true then
				AirshipCard.Hide()
			end
		end)
	end
	o.State.Signals.FlightStateChanged:Connect(function(new)
		if new ~= "Hub" then
			AirshipCard.Hide()
		end
	end)
	if RunService:IsStudio() then
		Players.LocalPlayer:GetAttributeChangedSignal("QAShipCard"):Connect(function()
			if Players.LocalPlayer:GetAttribute("QAShipCard") == "Show" then
				AirshipCard.Warm()
				AirshipCard.Show()
			end
		end)
	end
end

function AirshipCard.Shown()
	return el.Veil ~= nil and el.Veil.Enabled
end

local function rnd(i)
	local x = math.sin(i * 12.9898 + 4.1) * 43758.5453
	return x - math.floor(x)
end

-- the ship u seconds after it set sail: how far it is from its place, in units, and its tilt. It shoots past the place as it brakes, with
-- its bow up, and swings back
local function way(u)
	if u < 0 then
		return -140, 0
	end
	return -125 * math.exp(-1.6 * u) * math.cos(3 * u), -11 * math.exp(-1.7 * u) * math.sin(3 * u)
end

local function step(t)
	local x, tilt = way(t - SAIL)
	el.Ship.Position = UDim2.fromScale((SHIP.X + x) / 100, (SHIP.Y + 0.9 * math.sin(t * 1.5)) / H)
	el.Ship.Rotation = tilt + 1.3 * math.sin(t * 1.15)
	el.Glow.ImageTransparency = 0.4 + 0.12 * math.sin(t * 2.4)
	el.Beams.Rotation, el.Rays[1].Rotation, el.Rays[2].Rotation = t * 8, t * 9, -t * 6 + 9
	local gust = 0.055 * t + 0.5 * (1 - math.exp(-1.6 * math.max(0, t - SAIL))) -- the wind of its coming, which dies down
	for i, m in el.Blown do
		local q = (rnd(i) + gust * (0.7 + 0.6 * rnd(i + 2))) % 1
		m.Position = UDim2.fromScale(1.08 - 1.16 * q, (4 + 30 * rnd(i + 5) + 2.5 * math.sin(t * 1.6 + i * 2)) / H)
		m.Rotation = 50 * math.sin(t * 1.3 + i) + 70 * i
		local k = if i % 3 == 0 then 0.034 + 0.016 * rnd(i + 7) else 0.045 + 0.03 * rnd(i + 7)
		m.Size = UDim2.fromScale(k, k)
	end
end

local function clear()
	if bag then
		bag.clear()
		bag = nil
	end
end

-- what it shows, there before it comes: yields until the ship and the pictures are loaded
function AirshipCard.Warm()
	local ship = levels(mine())
	for i, f in facts(ship) do
		local tile = el.Tiles[i]
		tile.Art.Image, tile.Big.Text, tile.Small.Text = UITheme.asset(f[1]) or "", f[2], f[3]
		tile.Small.Size = UDim2.fromScale(0.66, 0.25 * f[4])
	end
	local props = ReplicatedStorage:FindFirstChild("Assets") and ReplicatedStorage.Assets:FindFirstChild("Props")
	pcall(ContentProvider.PreloadAsync, ContentProvider, { el.Veil, props and props:FindFirstChild("Airship" .. AirshipConfig.Look(ship)) })
end

function AirshipCard.Show()
	if not el.Veil or AirshipCard.Shown() then
		return
	end
	token += 1
	local tok, calm = token, reduced()
	local ship = levels(mine())
	clear()
	bag = Kit.bag()
	put(el.Ship, SHIP.X, SHIP.Y, SHIP.W, SHIP.H)
	local view = AirshipScreen.ShipView(el.Ship, { 0.5, 0.5, 1, 1 }, SHIP.W / SHIP.H, bag)
	view.Set(AirshipConfig.Look(ship), bestPets(AirshipConfig.At(ship, "Cabin", "Slots")), true)
	for i, tile in el.Tiles do
		put(tile.Frame, 50 + (i - 2) * (TILE_W + 1.4), TILE_Y, TILE_W, TILE_H)
	end
	put(el.Title, 50, TITLE_Y, 88, 10.6)
	put(el.Line, 50, LINE_Y, 84, 5.4)
	put(el.Go, 50, GO_Y, 42, 10.8)
	el.Panel.Position, el.Panel.Rotation = UDim2.fromScale(0.5, 0.5), 0
	el.Since = os.clock()
	el.Veil.Enabled = true
	if o.OnChange then
		o.OnChange()
	end
	step(if calm then 9 else 0)
	local late = { el.Title, el.Line, el.Go, el.Tiles[1].Frame, el.Tiles[2].Frame, el.Tiles[3].Frame }
	el.Ring.Visible = false
	if calm then
		el.Dim.BackgroundTransparency = 0.45
		el.Ship.Rotation = 0
		for _, r in el.Rays do
			r.ImageTransparency, r.Size = 0.6, UDim2.fromScale(1.9, 1.9)
		end
		for _, g in late do
			g.Visible = true
		end
		return
	end
	view.Sailing = true
	local from = el.Since
	local loop = RunService.RenderStepped:Connect(function()
		step(os.clock() - from)
	end)
	bag.add(function()
		loop:Disconnect()
	end)
	local function at(t, fn)
		task.delay(t, function()
			if token == tok then
				fn()
			end
		end)
	end
	local function run(gui, t, props, style)
		TweenService:Create(gui, TweenInfo.new(t, style or Enum.EasingStyle.Quad, Enum.EasingDirection.Out), props):Play()
	end
	local function glide(gui, t, start, seconds, style) -- from there to where it stands now
		local to = gui.Position
		gui.Visible = false
		at(t, function()
			gui.Position, gui.Visible = start, true
			run(gui, seconds, { Position = to }, style or Enum.EasingStyle.Back)
		end)
	end
	local sfx = o.State.PlaySfx

	el.Dim.BackgroundTransparency = 1
	run(el.Dim, 0.4, { BackgroundTransparency = 0.45 })
	for i, r in el.Rays do
		r.ImageTransparency, r.Size = 1, UDim2.fromScale(1.9 + 0.15 * i, 1.9 + 0.15 * i)
		run(r, 0.9, { ImageTransparency = if i == 1 then 0.4 else 0.62 })
	end
	el.Panel.Position, el.Panel.Rotation = BELOW, -5
	run(el.Panel, 0.5, { Position = UDim2.fromScale(0.5, 0.5), Rotation = 0 }, Enum.EasingStyle.Back)
	at(SAIL, function()
		sfx("WingFlapBig")
	end)
	at(SAIL + 0.42, function()
		sfx("WingFlapBig")
	end)
	at(BRAKE, function() -- it is there: the bell, a ring of light, feathers off its wings
		sfx("BellToll", { Pitch = 1.5 })
		view.Sailing = false
		el.Ring.Visible, el.Ring.ImageTransparency, el.Ring.Size = true, 0, UDim2.fromScale(0.3, 0.3)
		run(el.Ring, 0.7, { Size = UDim2.fromScale(1.3, 1.3), ImageTransparency = 1 }, Enum.EasingStyle.Quart)
		Kit.feathers(el.Art, UDim2.fromScale(SHIP.X / 100, (SHIP.Y + 6) / H), LIGHT, 14, 7)
		Impact.Hit(1, GOLD)
		SectionCard.LinesUnder(true)
	end)
	at(BRAKE + 0.3, function()
		sfx("Fanfare")
	end)
	glide(el.Title, BRAKE + 0.3, UDim2.fromScale(-0.5, TITLE_Y / H), 0.5, Enum.EasingStyle.Quint)
	glide(el.Line, BRAKE + 0.65, UDim2.fromScale(1.5, LINE_Y / H), 0.5, Enum.EasingStyle.Quint)
	for i, tile in el.Tiles do
		local t = BRAKE + 0.8 + 0.3 * i
		glide(tile.Frame, t, UDim2.fromScale(tile.Frame.Position.X.Scale, 1.14), 0.4)
		at(t, function()
			tile.Art.Rotation = -16
			run(tile.Art, 0.9, { Rotation = 0 }, Enum.EasingStyle.Elastic)
			sfx("RevealPop")
		end)
	end
	glide(el.Go, BRAKE + 2.2, UDim2.fromScale(0.5, 1.6), 0.42)
end

function AirshipCard.Hide()
	if not AirshipCard.Shown() or el.Since == nil then
		return
	end
	token += 1
	local tok = token
	el.Since = nil -- on its way out: no second tap
	local function gone()
		if token == tok then
			clear()
			SectionCard.LinesUnder(false)
			el.Veil.Enabled = false
			if o.OnChange then
				o.OnChange()
			end
		end
	end
	if reduced() then
		gone()
		return
	end
	TweenService:Create(el.Panel, TweenInfo.new(0.32, Enum.EasingStyle.Back, Enum.EasingDirection.In), { Position = ABOVE, Rotation = 4 }):Play()
	TweenService:Create(el.Dim, TweenInfo.new(0.34), { BackgroundTransparency = 1 }):Play()
	for _, r in el.Rays do
		TweenService:Create(r, TweenInfo.new(0.24), { ImageTransparency = 1 }):Play()
	end
	task.delay(0.36, gone)
end

-- it is still to come: the small offers wait for it (HUDController)
function AirshipCard.Due()
	return not done and mine().New == true
		and not (RunService:IsStudio() and workspace:GetAttribute("FrostShift") ~= nil and Players.LocalPlayer:GetAttribute("QAShipCard") == nil) -- the tools' own Plays (tools/studio.py) ask for it
end

-- its moment: due, and nothing else on the screen for QUIET seconds
function AirshipCard.Run()
	local calm = 0
	while true do
		task.wait(0.5)
		calm = if AirshipCard.Due() and o.Ready() and not SectionCard.Shown() then calm + 0.5 else 0
		if calm == 0.5 then
			task.spawn(AirshipCard.Warm)
		elseif calm >= QUIET then
			AirshipCard.Show()
			done = true
			o.HubAction("AirshipSeen", nil) -- as soon as it stands: he may leave before he has put it away
			return
		end
	end
end

return AirshipCard
