--!nocheck
-- PetCard (2026-12-21, owner on the old name plates: "still looks a little weak and too generic. Can we have the popup for
-- the actual pet be shown too and replace the background colors aswell as fonts?"): the card of a rescued pet. The pet itself,
-- alive, stands in its tier's moving world and breaks out over the card's top edge; beside it its name, tier and odds.
--   PetCard.Make(gui, name) -> c      c.Card = the cluster RevealUI places (R wide to 1 high), c.Body
--   PetCard.Fill(c, pet, i, n) -> the pet's rarity row     pet = { SpeciesId, Rarity, SizeTier, MutMod, OneIn, IsNew, AutoDeleted, BagFull }
--   PetCard.Words(pet) -> what a pet's card says { Id, Rarity, Rar, Name, Tier, Bonus, New, Gone, OneIn } (UI/CallBackCard)
--   PetCard.Clear(c)      hides it and lets go of the pet and the moving world
--   PetCard.Small(gui, pet) -> c      the words alone, one under the other, for a pet that stands over its card itself (Pets/AllOfThem):
--                         c.Card (hidden; 1.5 to 1.9 times as wide as high), c.Odds = its number's line (UI/OddsCount) and c.OneIn = the
--                         number, both nil for a pet without odds, c.Destroy()
-- Units: the card is 100 wide and H high; the plate starts TOP down, so the pet has room to stand out above it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local TierScene = require(script.Parent:WaitForChild("TierScene"))
local TierArt = require(script.Parent:WaitForChild("TierArt"))
local OddsCount = require(script.Parent:WaitForChild("OddsCount"))

local PetCard = {}
PetCard.R = 2.38

local C = UITheme.Colors
local H = 100 / PetCard.R
local TOP, PLATE = 12.5, 26 -- where the plate starts and how high it is
local CORNER = 0.24
local PET = { X = 19.5, Y = 20.5, S = 39 } -- the pet's square
local TEXT_X, TEXT_W = 40, 52.5
local WORLD = 0.5 -- the share of the plate the moving world takes, round the pet
local NEW_TILT = 8
local ODDS = Color3.fromRGB(252, 228, 84)

local function put(gui, x, y, w, h)
	gui.Position = UDim2.fromScale(x / 100, y / H)
	gui.Size = UDim2.fromScale(w / 100, h / H)
end

local function reduced()
	return UITheme.Motion ~= nil and UITheme.Motion.reduced == true
end

-- a colour bright enough for letters: a dark tier or mutation keeps its hue
local function bright(color)
	local h, s, v = color:ToHSV()
	return Color3.fromHSV(h, math.min(s, 0.72), math.max(v, 0.96))
end
local function tinted(text, color)
	return string.format('<font color="#%s">%s</font>', bright(color):ToHex(), text)
end

-- what a pet's card says: its name, its tier, what is special about this one, and its odds, or what became of it
local function wordsOf(pet)
	local def = PetsConfig.Get(tostring(pet.SpeciesId or ""))
	local rarity = if PetsConfig.Rarities[pet.Rarity] then pet.Rarity else "Common"
	local rar = PetsConfig.Rarities[rarity]
	local bonus = {}
	local mut = if pet.MutMod and pet.MutMod ~= "None" then PetsConfig.Mutations[pet.MutMod] else nil
	if mut then
		table.insert(bonus, tinted(PetsConfig.MutLabel(pet.MutMod), mut.Color))
	end
	local size = PetsConfig.Sizes[pet.SizeTier or "Normal"]
	if size and size ~= PetsConfig.Sizes.Normal then
		table.insert(bonus, tinted(pet.SizeTier, size.Pair[2]))
	end
	local oneIn = if def and def.Exclusive then nil else tonumber(pet.OneIn) -- one that is only sold has no odds, whoever asks for the card
	local gone = if pet.BagFull then "Bag Full" elseif pet.AutoDeleted then "Auto-Deleted" else nil
	return { Id = if def then def.Id else nil, Rarity = rarity, Rar = rar, Name = if def then def.Name else tostring(pet.SpeciesId or "???"),
		Tier = tinted(rarity, rar.Color), Bonus = table.concat(bonus, " "), New = pet.IsNew == true and not gone,
		Gone = if gone then tinted(gone, Color3.fromRGB(255, 92, 92)) else nil,
		OneIn = if oneIn then LuckMath.ShownOneIn(oneIn, pet) else nil }
end

PetCard.Words = wordsOf

function PetCard.Make(gui, name)
	local c = { Row = {} }
	local card = UITheme.cluster(gui, name, Vector2.new(0.5, 1), "pinned to the bottom centre under the revealed pet", 5)
	card.Visible = false
	c.Card = card
	local body = UITheme.frame(card, { Name = "Body", ZIndex = 5, Transparency = 1 })
	c.Body = body
	-- the rays end with the card's foot: a film's black bar starts right under it (RevealUI layout)
	c.Rays = UITheme.rays(body, { Alpha = 0.5, Size = 2 * (1 - TOP / H), Position = UDim2.fromScale(PET.X / 100, TOP / H), Spin = 30, ZIndex = 1 })
	local plate = UITheme.frame(body, { Name = "Plate", Color = C.White, ZIndex = 3 })
	put(plate, 50, TOP + PLATE / 2, 97, PLATE)
	UITheme.shadow(plate, { Alpha = 0.45 })
	c.Tile = Kit.tsrTile(plate, "Common", { Corner = CORNER, Bezel = 0.055, Rays = 0, Glow = 0, EdgeShare = 0.0034 })
	-- the tier's sky fills the plate; its world stands round the pet and melts into that sky where the words are
	local sky = Instance.new("ImageLabel")
	sky.Name, sky.BackgroundTransparency, sky.BorderSizePixel = "Sky", 1, 0
	sky.AnchorPoint, sky.Position, sky.Size, sky.ZIndex = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1), 4
	UITheme.corner(sky, CORNER)
	sky.Parent = c.Tile.Face
	c.Sky = sky
	local world = Instance.new("CanvasGroup") -- the scene clears its own frame when it changes, so the fade sits on this one
	world.Name, world.BackgroundTransparency, world.BorderSizePixel = "World", 1, 0
	world.Size, world.ZIndex = UDim2.fromScale(WORLD, 1), 5
	world:SetAttribute("AnchorReason", "from the plate's left edge, as wide as the pet's half")
	UITheme.corner(world, CORNER)
	local melt = Instance.new("UIGradient")
	melt.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.62, 0), NumberSequenceKeypoint.new(1, 1) })
	melt.Parent = world
	world.Parent = c.Tile.Face
	c.Scene = TierScene.Mount(world, nil, { Focus = Vector2.new(PET.X / 100 / WORLD, 0.5), Corner = CORNER, Level = 2, ZIndex = 5, Scale = 0.75 })
	-- a shade of the tier's own deep colour under the words
	local veil = UITheme.frame(c.Tile.Face, { Name = "Veil", ZIndex = 20 })
	UITheme.corner(veil, CORNER)
	local g = Instance.new("UIGradient")
	g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.34, 1), NumberSequenceKeypoint.new(0.56, 0.5), NumberSequenceKeypoint.new(1, 0.38) })
	g.Parent = veil
	c.Veil = veil
	c.Pet = UITheme.frame(body, { Name = "Pet", Transparency = 1, ZIndex = 5 })
	put(c.Pet, PET.X, PET.Y, PET.S, PET.S)

	local function words(label, y, h, stroke)
		local l = UITheme.label(body, { Name = label, Text = "", ZIndex = 7, Stroke = stroke, XAlign = Enum.TextXAlignment.Left })
		put(l, TEXT_X + TEXT_W / 2, y, TEXT_W, h)
		return l
	end
	c.Bonus = words("Bonus", 16.2, 5.6, 0.1)
	c.Name = words("PetName", 22.4, 10.5, 0.13)
	c.Tier = words("Rarity", 32.6, 7.4, 0.12)
	c.Bonus.RichText, c.Tier.RichText = true, true
	c.Name:SetAttribute("SculptGlow", true)
	c.New = Kit.tsrPill(body, { Name = "New", Kind = "Pink", Text = "NEW!", ZIndex = 10, Visible = false, Corner = 0.3, TextStroke = 0.12, Caps = true })
	put(c.New, 91, TOP - 1, 17.5, 8)
	c.New.Rotation = NEW_TILT
	c.Count = Kit.tsrPill(body, { Name = "Count", Kind = "Navy", Text = "1/1", ZIndex = 10, Visible = false })
	put(c.Count, 91, TOP + PLATE + 0.4, 11.5, 5.6)
	return c
end

local function letGo(c)
	if c.Stop then
		pcall(c.Stop)
		c.Stop = nil
	end
	c.Pet:ClearAllChildren()
end

function PetCard.Clear(c)
	c.Card.Visible = false
	letGo(c)
	c.Scene.Set(nil)
end

function PetCard.Fill(c, pet, i, n)
	local w = wordsOf(pet)
	local rar = w.Rar
	local tone = Kit.tsrTilePaint(c.Tile, w.Rarity)
	local hue = bright(rar.Color)
	c.Veil.BackgroundColor3 = tone.Edge
	if c.Rays then
		c.Rays.ImageColor3 = hue
		c.Rays.Visible = rar.Tier >= 4
	end
	local sky = TierArt[TierScene.Worlds[w.Rarity].sky]
	c.Sky.Image, c.Sky.ImageRectOffset, c.Sky.ImageRectSize = UITheme.image(sky[1]) or "", Vector2.new(sky[2], sky[3]), Vector2.new(sky[4], sky[5])
	c.Scene.Set(w.Rarity, w.Id)

	local special = w.Bonus ~= ""
	c.Bonus.Text = w.Bonus
	c.Bonus.Visible = special
	c.Name.Text = w.Name
	local dy = if special then 1.9 else 0
	put(c.Bonus, TEXT_X + TEXT_W / 2, 16.2, TEXT_W, 5.6)
	put(c.Name, TEXT_X + TEXT_W / 2, 21.6 + dy, TEXT_W, if special then 9.8 else 11.6)
	put(c.Tier, TEXT_X + TEXT_W / 2, 32 + dy * 0.6, TEXT_W, 7.2)
	local odds = w.Gone or (if w.OneIn then string.format('<font color="#%s">1 in %s</font>', ODDS:ToHex(), LuckMath.CardOneIn(w.OneIn)) else nil)
	c.Tier.Text = w.Tier .. (if odds then "   " .. odds else "")

	c.New.Visible = w.New
	local total = tonumber(n) or 1
	c.Count.Visible = total > 1
	c.Count.Label.Text = string.format("%d/%d", tonumber(i) or 1, total)

	-- the pet, alive: it drops in and says hello (Pets/PetMenuLife)
	letGo(c)
	if w.Id then
		local vf = Kit.viewport(c.Pet, "View", { 0.5, 0.5, 1, 1 }, 6)
		Kit.popOut(vf, { Shadow = 0.5 })
		c.Stop = Kit.petPreview(vf, w.Id, pet.SizeTier, pet.MutMod)
	end

	c.Card.Visible = true
	if reduced() then
		return rar
	end
	-- the card shoots in from the right at its own height (never across a film's bars), its words and NEW! close behind it
	local high = rar.Tier >= 4
	local function fly(gui, by, seconds)
		local to = gui.Position
		gui.Position = to + UDim2.fromScale(by, 0)
		TweenService:Create(gui, TweenInfo.new(seconds, Enum.EasingStyle.Back), { Position = to }):Play()
	end
	local room, wide = c.Card.Parent.AbsoluteSize.X, c.Card.AbsoluteSize.X
	c.Body.Position = UDim2.fromScale(0.5, 0.5)
	fly(c.Body, (1 - c.Card.Position.X.Scale) * room / math.max(wide, 1) + 0.6, if high then 0.36 else 0.46)
	c.Body.Rotation = if high then -5 else -3 -- a steeper one would dip its corner into the bar
	TweenService:Create(c.Body, TweenInfo.new(0.5, Enum.EasingStyle.Back), { Rotation = 0 }):Play()
	for k, l in { c.Bonus, c.Name, c.Tier } do
		fly(l, 0.3, 0.36 + 0.12 * k)
	end
	if c.New.Visible then
		put(c.New, 91, TOP - 1, 17.5, 8)
		fly(c.New, 0.4, 0.7)
		if UITheme.wiggle then
			task.delay(0.7, function()
				if c.New.Visible then
					UITheme.wiggle(c.New, { deg = 12, base = NEW_TILT })
				end
			end)
		end
		Kit.feathers(c.Body, UDim2.fromScale(0.9, 0.3), hue, 9, 12)
	end
	return rar
end

function PetCard.Small(gui, pet)
	local w = wordsOf(pet)
	local c = { OneIn = w.OneIn }
	local card = UITheme.frame(gui, { Name = "PetCard", Transparency = 1, Visible = false })
	c.Card = card
	local plate = UITheme.frame(card, { Name = "Plate", Color = C.White, ZIndex = 3 })
	UITheme.shadow(plate, { Alpha = 0.45 })
	local tile = Kit.tsrTile(plate, w.Rarity, { Corner = CORNER, Bezel = 0.055, Rays = 0, Glow = 0, EdgeShare = 0.0034 })
	c.Scene = TierScene.Mount(tile.Face, w.Rarity, { Species = w.Id, Group = true, First = false, Corner = CORNER, Level = 1, Focus = Vector2.new(0.5, 0.5), ZIndex = 5 })
	UITheme.corner(UITheme.frame(tile.Face, { Name = "Veil", Color = tile.Tone.Edge, Transparency = 0.45, ZIndex = 20 }), CORNER)

	local rows, sum = {}, 0
	local function row(line, share)
		table.insert(rows, { line, share })
		sum += share
	end
	local function words(name, text, share, stroke)
		local l = UITheme.label(card, { Name = name, ZIndex = 7, Stroke = stroke, Glow = name == "PetName" })
		l.RichText = true
		l.Text = text
		row(l, share)
	end
	words("PetName", w.Name, 1.5, 0.13)
	words("Rarity", w.Tier, 1, 0.12)
	if w.Gone then
		c.OneIn = nil
		words("Gone", w.Gone, 1, 0.12)
	elseif w.OneIn then
		c.Odds = OddsCount.New(card, { Name = "Odds", ZIndex = 7, Stroke = 0.12, Swell = 1.08, Lift = 0.08 }) -- close under the rarity: it may not climb into it
		c.Odds.Color(ODDS)
		row(c.Odds.Frame, 1.4)
	end
	if w.Bonus ~= "" then
		words("Bonus", w.Bonus, 1, 0.1)
	end
	local unit = 0.84 / math.max(sum, 3.9) -- a card with little to say has no larger letters than its neighbours
	local y = 0.5 - sum * unit / 2
	for _, r in rows do
		r[1].Position, r[1].Size = UDim2.fromScale(0.5, y + r[2] * unit / 2), UDim2.fromScale(0.9, r[2] * unit * 0.94)
		y += r[2] * unit
	end
	if w.New then
		Kit.tsrPill(card, { Name = "New", Kind = "Pink", Text = "NEW!", ZIndex = 10, Corner = 0.3, TextStroke = 0.12, Caps = true, Position = UDim2.fromScale(0.87, 0.02), Size = UDim2.fromScale(0.3, 0.2) }).Rotation = NEW_TILT
	end
	function c.Destroy()
		if c.Odds then
			c.Odds.Stop()
		end
		c.Scene.Destroy()
		card:Destroy()
	end
	return c
end

return PetCard
