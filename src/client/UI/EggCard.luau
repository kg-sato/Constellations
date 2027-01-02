--!nocheck
-- EggCard (docs/WINTER_EGG.md): the Winter Egg for sale. One wide card, the same in the Shop (right under the Release Bundle) and at the top of
-- Frostfall's window. Since the owner's note of 2026-12-27 ("Like TSR, highlight the rarest pet to make it standout") it is laid out as Tap
-- Simulator REBORN's Gingerbread Egg (TSR-02): the rarest creature stands large and alive in a frame of its own with light turning behind
-- it, then the egg, then the offers one under the other at the right end; the other five are small, in a row. At the top the clock of
-- Frostfall's end. Behind it all a winter night with northern lights (WindowScene "Egg").
-- The owner, 2026-12-28: "make the buttons for purchase look better, and make sure the pets are animated too." So an offer is a small card of
-- its own: a picture of what he gets (icon_eggs_N, tools/art/egg_icons.py), the count, the price, and what the larger ones save against single
-- eggs, worked out from the prices. And the egg and all six creatures move: since 2026-12-29 as pictures (Pets/PetPicture; as models they were
-- jagged on a phone); the star now and then jumps in its own lights (northern()). Reduced Motion and Performance Mode: still pictures.
-- Every creature stands with its true percent: Roblox wants all of them before the purchase
-- (create.roblox.com/docs/production/monetization/paid-random-items), and this card is the only place that shows them. The numbers are
-- EventsConfig.WinterEgg's, the ones the server rolls with, printed as they are and never rounded; the line says that luck does not touch them.
-- The owner, 2026-12-29: "Make sure players are able ti get the winter eggs via saving up in events too": one egg has a second price, in
-- Snowflakes (EventsConfig.Frost.Rewards "Egg", HubAction FrostBuy), which only the frosty pets he trades in and Boreas' gifts bring.
--   Shown() -> boolean                  only while Frostfall runs, and in the published game not before all three products exist on the site
--                                       (ShopConfig's Ids)
--   Mount(parent, rect, w, h, o)        w, h = the card in px. o = { Bag, IsCurrent, TapPx = the least height of a button, Body and Dims = the
--                                       window's, for the question before Snowflakes are spent }
-- A buy for Robux goes the way of every product (HubAction PromptPurchase); the server refuses it again by the same two rules. Where Roblox does
-- not allow paid random items (or has not said) nothing is for sale for Robux: there the card has the one egg for Snowflakes only.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local LuckMath = require(ReplicatedStorage.Shared:WaitForChild("LuckMath"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local TierScene = require(script.Parent:WaitForChild("TierScene"))
local PetInfo = require(script.Parent:WaitForChild("PetInfo"))
local WindowScene = require(script.Parent:WaitForChild("WindowScene"))

local EggCard = {}

local C = UITheme.Colors
local PAIR = { Color3.fromHex("#5B7DFF"), Color3.fromHex("#2A2F9E") }
local GOLD = Color3.fromRGB(252, 228, 84)
local CORNER = 0.085 -- the Shop's cards
local ROBUX = utf8.char(0xE002)
local PINK = { Color3.fromHex("#FF74B4"), Color3.fromHex("#E8186E") }
-- the offers: product, words, picture and its size (heights of the offer), colours; Best = the light runs over it
local PACKS = {
	{ Key = "WinterEgg1", Text = "1 Egg", Art = "icon_eggs_1", Size = 1.14, Pair = { Color3.fromHex("#7FE0FF"), Color3.fromHex("#2A74F0") } },
	{ Key = "WinterEgg3", Text = "3 Eggs", Art = "icon_eggs_3", Size = 1.3, Pair = { Color3.fromHex("#E2A6FF"), Color3.fromHex("#7A35E8") } },
	{ Key = "WinterEgg10", Text = "10 Eggs", Art = "icon_eggs_10", Size = 1.48, Pair = { Color3.fromHex("#FFEA6E"), Color3.fromHex("#FF9A1F") }, Best = true },
}

local FLAKES = 0 -- one egg's price in Snowflakes
for _, reward in EventsConfig.Frost.Rewards do
	FLAKES = if reward.Id == "Egg" then reward.Price else FLAKES
end

function EggCard.Shown()
	for _, p in ShopConfig.Products do
		if EventsConfig.WinterEgg.Eggs[p.Key] and (not p.On or p.Id == 0 and not RunService:IsStudio()) then
			return false
		end
	end
	return EventsConfig.FrostState(workspace:GetServerTimeNow()).Live
end

local function still()
	local s = Kit.State()
	return UITheme.Motion and UITheme.Motion.reduced or s and s.Settings.LowEffects == true
end

-- the star's own move on its card: it jumps, and the northern lights rise from its wings and its crown behind it, small stars before it
-- (the colours of Pets/Moves/S17, AuroraWyrm)
local NORTH = { Color3.fromRGB(110, 255, 150), Color3.fromRGB(60, 244, 226), Color3.fromRGB(140, 104, 255), Color3.fromRGB(255, 92, 212) }
local function northern(tile, front, z)
	local rng = Random.new()
	local layers = {}
	for i, at in { z - 3, 1 } do
		local l = UITheme.frame(if i == 1 then tile else front, { Name = "MoveLight" .. i, Transparency = 1, Size = UDim2.fromScale(0.94, 0.94), ZIndex = at })
		l.ClipsDescendants = true
		layers[i] = l
	end
	local function light(front, image, color, x, y, w, h, goal, seconds)
		local l = Instance.new("ImageLabel")
		l.Name, l.Image, l.ImageColor3, l.ImageTransparency, l.BackgroundTransparency = "Light", UITheme.image(image) or "", color, 0, 1
		l.AnchorPoint, l.Position, l.Size, l.ZIndex, l.Parent = Vector2.new(0.5, 0.5), UDim2.fromScale(x, y), UDim2.fromScale(w, h), layers[1].ZIndex, layers[if front then 2 else 1]
		goal.ImageTransparency = 1
		local tw = TweenService:Create(l, TweenInfo.new(seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.Out), goal)
		tw.Completed:Once(function()
			l:Destroy()
		end)
		tw:Play()
	end
	return function()
		for _, at in { { 0.18, 0.42 }, { 0.82, 0.42 }, { 0.5, 0.2 } } do -- both wings, the crown
			for i = 1, 10 do -- curtains of light that go up one after another
				task.delay(0.07 * (i - 1), function()
					if tile.Parent then
						local x = at[1] + rng:NextNumber(-0.22, 0.22)
						light(false, "vfx_glow", NORTH[(i - 1) % #NORTH + 1], x, at[2] + 0.1, 0.2, 0.4, { Position = UDim2.fromScale(x + rng:NextNumber(-0.05, 0.05), at[2] - 0.3), Size = UDim2.fromScale(0.34, 1.3) }, 1.9)
					end
				end)
			end
			for i = 1, 7 do
				local a, r = (i + rng:NextNumber(-0.3, 0.3)) / 7 * 2 * math.pi, rng:NextNumber(0.16, 0.34)
				local s = rng:NextNumber(0.05, 0.1)
				light(true, "vfx_star4", NORTH[i % #NORTH + 1], at[1], at[2], s, s, { Position = UDim2.fromScale(at[1] + r * math.cos(a), at[2] + r * math.sin(a) - 0.08), Size = UDim2.fromScale(0.02, 0.02) }, rng:NextNumber(0.8, 1.2))
			end
		end
	end
end

-- three parts of the card from left to right: the egg over the row of the five; the star; the offers
local LEFT, STAR, BUY = { 0.018, 0.47 }, { 0.484, 0.728 }, { 0.748, 0.985 }

-- one of the six on its rarity's moving card with its percent; w, h = the tile in px. star: the rarest, larger than life. A tap shows what it can do
local function tile(parent, one, rect, w, h, o, star)
	local def = PetsConfig.ById[one.Id]
	local corner = if star then 0.07 else 0.1
	local t = UITheme.frame(parent, { Name = one.Id, Color = C.White, ZIndex = parent.ZIndex + 2 })
	Kit.place(t, table.unpack(rect))
	local z = t.ZIndex
	local face = Kit.tsrTile(t, def.Rarity, { Corner = corner, Bezel = if star then 0.022 else 0.03, EdgeShare = 0.0034, Bare = true })
	local top = UITheme.frame(parent, { Name = one.Id .. "Words", Transparency = 1, ZIndex = t.ZIndex + 5 }) -- over the creature, which stands out of its tile
	Kit.place(top, table.unpack(rect))
	o.Bag.add(TierScene.Mount(face.Face, def.Rarity, { Species = one.Id, Edge = face.Rim, Corner = corner, Focus = Vector2.new(0.5, if star then 0.44 else 0.38), ZIndex = z + 2 }).Destroy)
	if star then -- the light behind it
		local back = UITheme.frame(face.Face, { Name = "Light", Transparency = 1, ZIndex = z + 12 })
		back.ClipsDescendants = true
		UITheme.rays(back, { Alpha = 0.42, Size = 1.5, Position = UDim2.fromScale(0.5, 0.44), Spin = 40, ZIndex = z + 12 })
		local glow = UITheme.glow(back, UDim2.fromScale(0.5, 0.44), UDim2.fromScale(1.05, 1.05), Color3.fromRGB(170, 255, 232), 0.7, z + 13)
		if glow then
			Kit.loop(glow, 1.6, { Size = UDim2.fromScale(1.2, 1.2) })
		end
	end
	local names = star or w >= 104 -- on a phone the small ones have room for the number only
	local veil = UITheme.frame(face.Face, { Name = "Veil", Color = face.Tone.Edge, ZIndex = z + 16 })
	UITheme.corner(veil, corner)
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(if star then 0.6 else 0.5, 1), NumberSequenceKeypoint.new(0.78, 0.42), NumberSequenceKeypoint.new(1, 0.14) })
	g.Parent = veil
	local foot, high = if star then 0.72 elseif names then 0.67 else 0.78, if star then 0.8 elseif names then 0.78 else 0.84 -- it stands on its name, its head out of the tile
	local vf = Kit.viewport(t, "Pet", { 0.5, foot - high / 2, 1.1, high }, z + 20)
	Kit.popOut(vf, if star then { Grow = 0.02, Shadow = 0.4 } else { Shadow = 0.4 })
	if Kit.petPicture(vf, one.Id, "Normal", "None", false, 1.08, 0.97) and not still() then
		local pv = Kit.PV()
		pv.RegisterTile(vf, "quiet")
		if star then
			local lights = northern(t, top, z + 20)
			task.spawn(function()
				local wait = 0.6 -- the first one as the window opens
				while true do
					task.wait(wait)
					if not (o.IsCurrent() and vf.Parent) then
						break
					end
					pv.PreviewReact(vf, "press")
					lights()
					wait = 10 + math.random() * 4
				end
			end)
		end
	end
	local function words(name, text, x, y, wide, tall, color)
		local l = UITheme.label(top, { Name = name, Text = text, Color = color or C.White, ZIndex = 4, Stroke = 0.13 })
		Kit.place(l, x, y, wide, tall)
		return l
	end
	local percent = EventsConfig.WinterEggPercent(one.Parts)
	if star then
		words("PetName", def.Name, 0.5, 0.775, 0.92, 0.13):SetAttribute("SculptGlow", true)
		words("Rarity", string.upper(def.Rarity), 0.31, 0.905, 0.48, 0.105, Kit.rarityColor(def.Rarity):Lerp(C.White, 0.35))
		words("Chance", percent, 0.77, 0.905, 0.34, 0.135, GOLD)
	else
		if names then
			words("PetName", def.Name, 0.5, 0.715, 0.94, 0.13)
		end
		words("Chance", percent, 0.5, if names then 0.88 else 0.82, if names then 0.92 else 0.98, if names then 0.19 else 0.34, GOLD)
	end
	local hit = Instance.new("TextButton") -- a tap shows what it can do
	hit.Name, hit.AnchorPoint, hit.Position, hit.Size = "Hit", Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1)
	hit.Text, hit.BackgroundTransparency, hit.ZIndex, hit.Parent = "", 1, 6, top
	hit.Activated:Connect(function()
		Kit.Sfx("UIClick")
		PetInfo.Open(one.Id)
	end)
end

function EggCard.Mount(parent, rect, w, h, o)
	local f = Kit.slab(parent, { Name = "WinterEgg", Rect = rect, Pair = PAIR, Corner = CORNER, ZIndex = parent.ZIndex + 1 })
	Kit.ownEdge(f, PAIR)
	local world = WindowScene.Mount(f, "Egg", CORNER)
	if world then
		o.Bag.add(world.Destroy)
	end
	local z = f.ZIndex + 2
	local hatch = EventsConfig.WinterEgg.Hatch
	local wide = LEFT[2] - LEFT[1]
	local eggW, rowY = 0.4 * wide, 0.62 -- how wide the egg's place is; where the row of the five begins

	local textX, textW = LEFT[1] + eggW + (wide - eggW) / 2, wide - eggW - 0.012
	local title = Kit.text(f, { Name = "Title", Text = "WINTER EGG", Rect = { textX, 0.145, textW, 0.19 }, ZIndex = z + 8, Stroke = 0.15 })
	title:SetAttribute("SculptGlow", true)
	local clock = Kit.tsrPill(f, { Name = "Ends", Kind = "Pink", Text = "...", Size = UDim2.fromScale(0.94 * textW, 0.135), Position = UDim2.fromScale(textX, 0.32), ZIndex = z + 8, LabelSize = UDim2.fromScale(0.72, 0.78) })
	clock.Label.Position = UDim2.fromScale(0.57, 0.5)
	local k = 0.135 * h / (0.94 * textW * w) -- the pill's height as a share of its width
	UITheme.icon(clock, "icon_timer", { Name = "Icon", Size = UDim2.fromScale(1.3 * k, 1.3), Position = UDim2.fromScale(0.5 * k + 0.02, 0.47), ZIndex = clock.ZIndex + 4 })
	task.spawn(function()
		while o.IsCurrent() and clock.Parent do
			local now = workspace:GetServerTimeNow()
			local left = EventsConfig.FrostState(now).SeasonEnds - now
			clock.Label.Text = if left <= 0 then "It is over" elseif left >= 86400 then string.format("Ends in %dd %dh", left // 86400, left % 86400 // 3600) else "Ends in " .. UITheme.fmtClock(left)
			task.wait(1)
		end
	end)
	Kit.text(f, { Name = "Line", Text = "Luck does not change\nthese chances", Rect = { textX, 0.49, textW, 0.17 }, ZIndex = z + 8, Stroke = 0.12 })

	local bh = math.max(0.27, o.TapPx / h) -- an offer
	local gap = (0.94 - 3 * bh) / 2
	local bw = BUY[2] - BUY[1]
	local pw, ph = bw * w, bh * h -- an offer in px
	local prices, tags = {}, {}
	local function savings() -- against as many single eggs, in whole percent, never more than it is
		for key, tag in tags do
			local single, price = prices[PACKS[1].Key], prices[key]
			local save = if single and price then math.floor(100 * (1 - price / (single * EventsConfig.WinterEgg.Eggs[key]))) else 0
			tag(if save > 0 then `SAVE {save}%` else nil)
		end
	end
	local paid = Kit.Attr("RandomItemsRestricted") == false
	for i, pack in if paid then PACKS else { PACKS[1] } do
		local b = Kit.slab(f, { Name = pack.Key, Rect = { (BUY[1] + BUY[2]) / 2, if paid then 0.03 + bh / 2 + (i - 1) * (bh + gap) else 0.5, bw, bh }, Pair = pack.Pair, Corner = 0.24, Light = 0.35, ZIndex = z + 8 })
		Kit.ownEdge(b, pack.Pair)
		local bz = b.ZIndex
		if pack.Best then
			UITheme.shine(b, { Alpha = 0.5, Every = 3.4 })
		end
		-- the picture stands on the offer's left end and out of its top; the words have the rest
		local px = 0.54 * ph + 0.02 * pw
		local art = Kit.box(b, "Art", { px / pw, 0.44, ph / pw, 1 }, bz + 4)
		UITheme.glow(art, UDim2.fromScale(0.5, 0.52), UDim2.fromScale(1.25, 1.25), C.White, 0.55, bz + 3)
		local pic = UITheme.icon(art, pack.Art, { Name = "Eggs", Size = UDim2.fromScale(pack.Size, pack.Size), Position = UDim2.fromScale(0.5, 0.5), ZIndex = bz + 5 })
		if pack.Best then
			Kit.loop(pic, 1.3, { Position = UDim2.fromScale(0.5, 0.44) })
		end
		local x0 = (px + 0.64 * ph) / pw
		local tw = 0.965 - x0
		local count = Kit.text(b, { Name = "Count", Text = pack.Text, Rect = { x0 + tw / 2, 0.32, tw, 0.42 }, ZIndex = bz + 8, Stroke = 0.14 })
		count:SetAttribute("SculptGlow", true)
		-- its price; the single egg has two side by side, Robux and Snowflakes
		local two = i == 1 and paid
		local each, cost = if two then 0.4 * (tw - 0.02) else tw, LuckMath.WholeOneIn(FLAKES)
		local face = cost
		if two and 0.9 * 0.6 * (tw - 0.02) * pw / (0.42 * ph) < 0.8 * (0.92 + UITheme.wide(cost, 0.86)) then -- 2,000 would be too small to read: 2K, and both halves alike
			face, each = UITheme.fmtShort(FLAKES), 0.5 * (tw - 0.02)
		end
		local price, holder = Kit.button(b, { Name = "Price", Text = "", Kind = "LimeTSR", TSR = true, Corner = 0.34, Rect = { x0 + each / 2, 0.73, each, 0.42 }, ZIndex = bz + 7 })
		price.Label.Size = UDim2.fromScale(0.94, 0.86)
		price.Active, price.Selectable = false, false -- the whole offer is the button
		holder.Visible = paid
		if i == 1 then
			local own = if two then tw - 0.02 - each else tw -- four digits need more room than the Robux
			local x = x0 + tw - own / 2
			local snow = Kit.button(b, { Name = "Flakes", Text = "", Kind = "Slate", TSR = true, Corner = 0.34, Rect = { x, 0.73, own, 0.42 }, ZIndex = bz + 7 })
			snow.Active, snow.Selectable = false, false
			local function enough()
				return (tonumber(Kit.Profile().Snowflakes) or 0) >= FLAKES
			end
			-- the picture right beside the number, the two in the button's middle
			local a = own * pw / (0.42 * ph)
			local k = math.min(1, 0.9 * a / (0.92 + UITheme.wide(face, 0.86))) -- both smaller where they would touch the edges
			local iw, lw = 0.92 * k / a, UITheme.wide(face, 0.86) * k / a
			local function paint()
				if snow.Parent then
					Kit.setButton(snow, face, if enough() then "Sky" else "Slate")
				end
			end
			UITheme.icon(snow, "icon_snowflake", { Name = "BtnIcon", Size = UDim2.fromScale(iw, 0.92 * k), Position = UDim2.fromScale(0.5 - lw / 2, UITheme.LABEL_Y), ZIndex = snow.ZIndex + 4 })
			snow.Label.Size, snow.Label.Position = UDim2.fromScale(1.5 * lw, 0.86 * k), UDim2.fromScale(0.5 + iw / 2, UITheme.LABEL_Y) -- (room for the plain letters under the drawn ones, which are broader: too narrow a box shrank both)
			paint()
			Kit.watch(o.Bag, { "Snowflakes" }, nil, paint)
			local hit = Instance.new("TextButton") -- its half of the offer, as high as all of it; over the offer's own tap area (Kit.tapCard, + 40)
			hit.Name, hit.Text, hit.BackgroundTransparency, hit.ZIndex, hit.AnchorPoint = "FlakesHit", "", 1, bz + 42, Vector2.new(0.5, 0.5)
			hit.Position, hit.Size, hit.Parent = UDim2.fromScale(if two then x + 0.01 else 0.5, 0.5), UDim2.fromScale(if two then own + 0.03 else 1, 1), b
			local function buy()
				Kit.HubAction("FrostBuy", { Id = "Egg" })
			end
			hit.Activated:Connect(function()
				Kit.Sfx("UIClick")
				if enough() then -- saved up for long: it asks first
					Kit.confirm(o.Body, o.Dims, `Hatch a Winter Egg for {cost} Snowflakes?`, "HATCH", buy, "Lime")
				else
					buy() -- the server says what is missing
				end
			end)
		end
		if i > 1 then
			local th = math.clamp(0.24 * ph, 15, 28) -- its tag hangs over its upper edge
			local tag = UITheme.frame(b, { Name = "Save", Color = C.White, ZIndex = bz + 12, Visible = false })
			UITheme.gradient(tag, PINK, 90)
			UITheme.corner(tag, 0.42)
			UITheme.outline(tag, { Dark = UITheme.shade(PINK[2], -0.6), LightAlpha = 0.5, Share = 0.0022, Min = 1.5 })
			tag.Rotation = 3
			local l = Kit.text(tag, { Name = "Text", Text = "", Rect = { 0.5, 0.5, 0.9, 0.74 }, ZIndex = bz + 13, Stroke = 0.12 })
			tags[pack.Key] = function(text)
				tag.Visible = text ~= nil
				if text then
					local function wideOf(words)
						return (1.1 * UITheme.wide(words, 0.74 * th) + 0.9 * th) / pw
					end
					local best = "BEST VALUE! " .. text
					l.Text = if not pack.Best then text elseif wideOf(best) < 0.8 then best else "BEST! " .. text -- (a phone has no room for more)
					local wide = wideOf(l.Text)
					Kit.place(tag, 0.99 - wide / 2, -0.05, wide, th / ph)
				end
			end
		end
		local lock = 0
		Kit.tapCard(b, function()
			if os.clock() >= lock then
				lock = os.clock() + 1.5 -- a double tap asks once
				Kit.Sfx("UIClick")
				Kit.HubAction("PromptPurchase", { Kind = "Product", Key = pack.Key })
			end
		end)
		Kit.ProductPrice(pack.Key, function(robux)
			if b.Parent then
				prices[pack.Key] = robux
				Kit.setButton(price, ROBUX .. " " .. UITheme.fmt(robux))
				savings()
			end
		end)
	end

	task.spawn(function() -- the moving worlds are the heaviest part of the opening: one a frame, the star first, then the egg
		task.wait()
		if not o.IsCurrent() then
			return
		end
		local sw = STAR[2] - STAR[1]
		tile(f, hatch[#hatch], { (STAR[1] + STAR[2]) / 2, 0.5, sw, 0.94 }, sw * w, 0.94 * h, o, true)
		task.wait()
		if not o.IsCurrent() then
			return
		end
		local vf = Kit.viewport(f, "Egg", { LEFT[1] + eggW / 2, 0.31, 0.58 * h / w, 0.58 }, z + 6)
		local pv = Kit.PV()
		if pv and pv.PetPicture(vf, "WinterEgg") or Kit.assetPicture(vf, "Pets", "WinterEgg") then
			Kit.popOut(vf, { Grow = 0.022 })
			if pv and not still() then
				pv.RegisterTile(vf, "quiet")
			end
		end
		local n = #hatch - 1
		local tw = (wide - 0.008 * (n - 1)) / n
		for i = 1, n do
			task.wait()
			if not o.IsCurrent() then
				return
			end
			tile(f, hatch[i], { LEFT[1] + (i - 1) * (tw + 0.008) + tw / 2, (rowY + 0.97) / 2, tw, 0.97 - rowY }, tw * w, (0.97 - rowY) * h, o, false)
		end
	end)
	return f
end

return EggCard
