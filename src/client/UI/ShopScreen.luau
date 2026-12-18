--!nocheck
-- ShopScreen. Day 20 rebuild (owner: "look at how tap simulator did the shop ui, see how theres creative ways theyre
-- ordering and managing each shop section, the Ui actually uses the space given ... the gingerbread egg for example has
-- vfx and glows demostrating what each thing is ... the gamepasses have a moving unique background and expolinations on
-- what they do and there isnt a ... useless background color for every single UI").
-- Layout = Tap Simulator REBORN (References/H_Lobby_UI_Lock TSR-02 / TSR-03): a full-screen window (Window.Layout =
-- "Full": no panel, the cards sit on the blurred world), the title and the section tabs in the top bar, one long list:
--   FEATURED   a hero carousel over the left two thirds (auto-turns every 5 s; arrows, dots, a drag swipes) and two
--              promo cards stacked in the right third
--   BOOSTS     the short boosts as big glowing cards: turning light rays, a glow behind the bobbing icon, twinkles
--   PASSES     one box per kind (Flying / Pets / Money) with its "owned" count, under a collection bar; every pass has
--              its own moving striped background and one line that says what it does
--   UPGRADES   the money ladders (ShopConfig.Ladders, HubAction BuyLevel { Key }): level, now > next, price
-- Every card lifts on hover and squashes on press (a spring on a UIScale), price buttons carry a shine that passes
-- every few seconds, a section's cards pop in one after another the first time they come into view.
-- No fake discounts: there are no struck-out prices, because there are no real old prices.
-- Open("Shop", { Section = "Upgrades" }) starts at that section.
-- Robux prices are fetched live once per session (ShopConfig PriceRobux until then). A card's tap -> HubAction
-- PromptPurchase { Kind = "Pass" | "Product", Key } (the server prompts); Id == 0 -> "SOON"; owned pass -> "OWNED"; paid
-- random items (RandomLuck) -> "UNAVAILABLE" while the RandomItemsRestricted attribute is not false (fail-closed like
-- the server).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local ShopScreen = {}
ShopScreen.Window = { Layout = "Full" }

local C = UITheme.Colors
local hex = Color3.fromHex
local BUNDLE_WING_TIER = 2 -- mirrors MonetizationServer: the Starter Bundle is refused once the player owns tier 2
local ROBUX = utf8.char(0xE002)
local AUTO_TURN = 5 -- seconds between the hero carousel's pages

-- face colours (top to bottom), icon, the value on the icon's tag, title, what it does
local ART = {
	MultiPet = { Face = { hex("#FF5FC8"), hex("#7A3BFF") }, Icon = "icon_pets", Mark = "x3", Title = "Save All 3", Line = "Rescue all 3 pets on every landing!" },
	VIP = { Face = { hex("#FFE14A"), hex("#FF8A1F") }, Icon = "icon_crown", Title = "VIP", Line = "+25% luck and +1 pen space, forever!" },
	DoubleStardust = { Face = { hex("#6BEA6B"), hex("#12985A") }, Icon = "icon_cash", Mark = "x2", Title = "x2 Money", Line = "Every pet in your pen earns double!" },
	DoubleWingPower = { Face = { hex("#58D6FF"), hex("#2C68F5") }, Icon = "icon_wingpower", Mark = "x2", Title = "x2 Wing Power", Line = "Double Wing Power from flying and training!" },
	AutoLaunch = { Face = { hex("#8DF25A"), hex("#18A85B") }, Icon = "icon_wings", Title = "Auto Launch", Line = "Fly again by yourself, and come back faster!" },
	InstantOverdrive = { Face = { hex("#FFD84A"), hex("#FF6A1F") }, Icon = "icon_overdrive", Mark = "100%", Title = "Overdrive Now", Line = "Your Overdrive bar is full right away." },
	LuckPotion15 = { Face = { hex("#7DF27A"), hex("#0E9A66") }, Icon = "icon_potion", Mark = "x2", Title = "Luck Potion", Line = "Double luck for 15 minutes." },
	StarterBundle = { Face = { hex("#FF6A9C"), hex("#FF9F2E") }, Icon = "icon_gift", Title = "Starter Bundle", Line = "Everything to fly far on day one!" },
	ServerSkyEvent = { Face = { hex("#B07BFF"), hex("#4B33E8") }, Icon = "icon_star", Mark = "15m", Title = "Sky Event", Line = "Event pets and luck for the whole server!" },
	SaveAllThree = { Face = { hex("#FFB13D"), hex("#FF4F8B") }, Icon = "icon_pets", Mark = "3", Title = "Save All 3", Line = "Rescue all 3 pets this landing." },
}
local LADDER_ART = {
	Training = { Face = { hex("#4FC8FF"), hex("#2367E8") }, Title = "Training Speed" },
	Income = { Face = { hex("#FFC93A"), hex("#EE8A12") }, Title = "Pen Income" },
	Luck = { Face = { hex("#69E86B"), hex("#119A58") }, Title = "Lucky Charm" },
	Bag = { Face = { hex("#FF8C5A"), hex("#E0417A") }, Title = "Bag Size" },
	Space = { Face = { hex("#B98BFF"), hex("#6B45EA") }, Title = "Pen Space" },
}
local SECTIONS = {
	{ Key = "Featured", Text = "Featured" },
	{ Key = "Boosts", Text = "Boosts", Icon = "icon_potion", Line = "Short boosts for your next flights" },
	{ Key = "Passes", Text = "Gamepasses", Icon = "icon_crown", Line = "Pay once, keep forever" },
	{ Key = "Upgrades", Text = "Upgrades", Icon = "icon_cash", Line = "Spend your money on lasting upgrades" },
}
-- the passes by kind, in their boxes (a key with no pass in ShopConfig is skipped)
local PASS_GROUPS = {
	{ Title = "Flying", Keys = { "AutoLaunch", "DoubleWingPower" } },
	{ Title = "Pets", Keys = { "MultiPet", "VIP" } },
	{ Title = "Money", Keys = { "DoubleStardust" } },
}
-- Day 21: InstantOverdrive is off sale: the charge is now the in-flight dash, filled by golden rings each flight
local BOOSTS = { "LuckPotion15", "ServerSkyEvent" }
-- the hero carousel's pages, in order (StarterBundle only while it can be bought; a pass once owned drops out)
local HEROES = { "StarterBundle", "MultiPet", "ServerSkyEvent", "VIP" }
-- the promo cards beside the carousel: the first two of these that are not owned
local PROMO = { "LuckPotion15", "DoubleStardust", "AutoLaunch" }

local priceCache = {} -- "Pass:<id>" / "Product:<id>" -> live Robux price, kept for the session
local ownedCache = {} -- pass key -> true (display only: the server re-checks every purchase)
local asked = {}

local function fetchPrice(kind, id, onPrice)
	local key = kind .. ":" .. id
	if priceCache[key] then
		onPrice(priceCache[key])
		return
	end
	task.spawn(function()
		local infoType = if kind == "Pass" then Enum.InfoType.GamePass else Enum.InfoType.Product
		local ok, info = pcall(function()
			return MarketplaceService:GetProductInfoAsync(id, infoType)
		end)
		if not ok then
			ok, info = pcall(function()
				return MarketplaceService:GetProductInfo(id, infoType)
			end)
		end
		local price = if ok and type(info) == "table" then tonumber(info.PriceInRobux) else nil
		if price then
			priceCache[key] = price
			onPrice(price)
		end
	end)
end

local function checkOwned(def, onOwned)
	if def.Id == 0 or asked[def.Key] then
		return
	end
	asked[def.Key] = true
	task.spawn(function()
		local ok, res = pcall(function()
			return MarketplaceService:UserOwnsGamePassAsync(Players.LocalPlayer.UserId, def.Id)
		end)
		if ok and res == true then
			ownedCache[def.Key] = true
			onOwned()
		elseif not ok then
			asked[def.Key] = nil -- API hiccup: ask again next time the shop opens
		end
	end)
end

local function owned(key)
	return ownedCache[key] or (key == "VIP" and Kit.Attr("VIP") == true)
end

local function defOf(key)
	for _, def in ShopConfig.Passes do
		if def.Key == key then
			return def, "Pass"
		end
	end
	for _, def in ShopConfig.Products do
		if def.Key == key then
			return def, "Product"
		end
	end
	return nil, nil
end

local function reduced()
	return UITheme.Motion and UITheme.Motion.reduced
end

local function loop(inst, seconds, props, delay)
	if reduced() then
		return
	end
	local tw = TweenService:Create(inst, TweenInfo.new(seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true, delay or 0), props)
	tw:Play()
	inst.Destroying:Connect(function()
		tw:Cancel()
	end)
end

local function twoTone(label, pair)
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Color = ColorSequence.new(pair[1], pair[2])
	g.Parent = label
	return g
end

------------------------------------------------------------------------------------------------------------ the look
-- A bright offer card: a face lit from the top that slowly breathes (its gradient turns a few degrees back and forth),
-- a turning sunburst and a soft light behind its picture (at rx, ry), a crisp thin edge. Clips its effects.
-- Day 21 (owner: "you can see the borders of rounded items", "the look is just a glow, it should be creative,
-- abstract and on theme"). The moving art sits in a CanvasGroup with the card's corner: ClipsDescendants cuts square
-- and ignores UICorner, which showed the square corners of the rays. The art is the game's flight from sky to space:
-- cloud puffs drifting along the bottom, a turning orbit ring with a planet behind the picture, and a constellation
-- whose stars twinkle, instead of a sunburst and a glow.
local function spin(inst, seconds)
	if reduced() then
		return
	end
	local tw = TweenService:Create(inst, TweenInfo.new(seconds, Enum.EasingStyle.Linear, Enum.EasingDirection.In, -1), { Rotation = inst.Rotation + 360 })
	tw:Play()
	inst.Destroying:Connect(function()
		tw:Cancel()
	end)
end
local function dot(parent, x, y, size, alpha, z)
	local d = UITheme.frame(parent, { Name = "Dot", Color = C.White, Transparency = alpha, Size = UDim2.fromScale(size, size), Position = UDim2.fromScale(x, y), ZIndex = z })
	d.SizeConstraint = Enum.SizeConstraint.RelativeYY
	UITheme.corner(d, 0.5)
	return d
end
local function artLayer(f)
	local art = Instance.new("CanvasGroup")
	art.Name = "Art"
	art.AnchorPoint = Kit.CENTER
	art.Position = UDim2.fromScale(0.5, 0.5)
	art.Size = UDim2.fromScale(1, 1)
	art.BackgroundTransparency = 1
	art.ZIndex = f.ZIndex
	UITheme.corner(art, 0.07)
	art.Parent = f
	return art
end
local function skyArt(art, rx, ry, seed)
	local z = art.ZIndex
	local rng = Random.new(seed)
	-- the orbit: a thin ring round the picture's spot, a small planet riding it
	for i, r in { 1.15, 1.7 } do
		local ring = UITheme.frame(art, { Name = "Orbit" .. i, Transparency = 1, Size = UDim2.fromScale(r, r), Position = UDim2.fromScale(rx, ry), ZIndex = z })
		ring.SizeConstraint = Enum.SizeConstraint.RelativeYY
		ring.Rotation = rng:NextNumber(0, 360)
		UITheme.corner(ring, 0.5)
		local st = UITheme.stroke(ring, 0.006, C.White, Enum.ApplyStrokeMode.Border)
		st.Transparency = 0.72 + i * 0.06
		dot(ring, 0.5, 0, 0.07 / i, 0.15, z)
		spin(ring, 14 + i * 9)
	end
	-- cloud puffs along the bottom, drifting
	for i = 1, 4 do
		local sz = rng:NextNumber(0.32, 0.55)
		local x = (i - 0.5) / 4 + rng:NextNumber(-0.06, 0.06)
		local puff = dot(art, x, 1.02 - sz * 0.25, sz, 0.8, z)
		loop(puff, rng:NextNumber(2.6, 4), { Position = UDim2.fromScale(x + 0.035, 1.0 - sz * 0.25) }, rng:NextNumber(0, 1.5))
	end
	-- a constellation on the side away from the picture: 5 stars joined by faint lines
	local side = if rx > 0.5 then 0.22 else 0.78
	local pts = {}
	for i = 1, 5 do
		pts[i] = Vector2.new(side + rng:NextNumber(-0.17, 0.17), 0.12 + (i - 1) * 0.11 + rng:NextNumber(-0.03, 0.03))
	end
	local lines = {}
	for i = 1, 4 do
		local l = UITheme.frame(art, { Name = "Line" .. i, Color = C.White, Transparency = 0.7, ZIndex = z })
		lines[i] = l
	end
	local function draw()
		local a = art.AbsoluteSize
		if a.X <= 0 or a.Y <= 0 then
			return
		end
		for i, l in lines do
			local p0, p1 = pts[i] * a, pts[i + 1] * a
			local mid, dv = (p0 + p1) / 2, p1 - p0
			l.Position = UDim2.fromScale(mid.X / a.X, mid.Y / a.Y)
			l.Size = UDim2.fromScale(dv.Magnitude / a.X, math.max(1.5, a.Y * 0.006) / a.Y)
			l.Rotation = math.deg(math.atan2(dv.Y, dv.X))
		end
	end
	draw()
	art:GetPropertyChangedSignal("AbsoluteSize"):Connect(draw)
	for i, pt in pts do
		local s = dot(art, pt.X, pt.Y, if i == 1 then 0.05 else 0.032, 0.1, z + 1)
		loop(s, rng:NextNumber(0.8, 1.4), { BackgroundTransparency = 0.6 }, rng:NextNumber(0, 1))
	end
end
local function face(parent, rect, pair, rx, ry, glow)
	local f = UITheme.frame(parent, { Name = "Face", ZIndex = parent.ZIndex + 1 })
	Kit.place(f, rect[1], rect[2], rect[3], rect[4])
	local g = UITheme.gradient(f, { UITheme.shade(pair[1], 0.12), pair[2] }, 80)
	loop(g, 3.2, { Rotation = 100 })
	UITheme.corner(f, 0.07)
	UITheme.outline(f, { LightAlpha = 0.5 })
	local art = artLayer(f)
	skyArt(art, rx, ry, math.floor(rx * 997 + ry * 131 + (glow or 1) * 71))
	-- a soft light behind the picture only (was a strong glow over a sunburst)
	UITheme.glow(art, UDim2.fromScale(rx, ry), UDim2.fromScale((glow or 1.1) * 0.75, (glow or 1.1) * 0.75), C.White, 0.28, art.ZIndex)
	return f
end

-- moving diagonal stripes over a card (the passes' "moving unique background"): a light band pattern that drifts
local function stripes(f, alpha)
	f = f:FindFirstChild("Art") or f
	local s = UITheme.frame(f, { Name = "Stripes", Color = C.White, Transparency = 0, ZIndex = f.ZIndex })
	s.Size = UDim2.fromScale(2.2, 2.2)
	local g = Instance.new("UIGradient")
	g.Rotation = 35
	local k, a = {}, 1 - (alpha or 0.1)
	for i = 0, 8 do
		local x = i / 8
		table.insert(k, NumberSequenceKeypoint.new(x, if i % 2 == 0 then 1 else a))
	end
	g.Transparency = NumberSequence.new(k)
	g.Parent = s
	if not reduced() then
		local tw = TweenService:Create(s, TweenInfo.new(6, Enum.EasingStyle.Linear, Enum.EasingDirection.In, -1), { Position = UDim2.fromScale(0.5 + 0.125, 0.5) })
		tw:Play()
		s.Destroying:Connect(function()
			tw:Cancel()
		end)
	end
	return s
end

-- a few twinkling stars on a card
local function twinkles(f, n, z)
	f = f:FindFirstChild("Art") or f
	local rng = Random.new(#f:GetFullName() * 7919)
	for i = 1, n do
		local s = UITheme.icon(f, "icon_star", { Name = "Twinkle" .. i, Size = UDim2.fromScale(0.07, 0.07), Position = UDim2.fromScale(rng:NextNumber(0.08, 0.92), rng:NextNumber(0.08, 0.6)), ZIndex = z })
		if s then
			UITheme.aspect(s, 1)
			if s:IsA("ImageLabel") then
				s.ImageTransparency = 1
				loop(s, rng:NextNumber(0.7, 1.3), { ImageTransparency = 0.15, Rotation = 40 }, rng:NextNumber(0, 1.5))
			end
		end
	end
end

-- a small dark pill tag
local function tag(parent, rect, z, text, pair)
	local p = UITheme.frame(parent, { Name = "Tag", Color = C.Navy, Transparency = 0.2, ZIndex = z })
	Kit.place(p, rect[1], rect[2], rect[3], rect[4])
	UITheme.corner(p, 0.5)
	if text then
		twoTone(Kit.text(p, { Name = "Text", Text = text, Rect = { 0.5, 0.5, 0.86, 0.84 }, ZIndex = z + 1, Stroke = 0.12 }), pair or { hex("#FFF6A0"), hex("#FFB41F") })
	end
	return p
end

-- the whole card is the tap target: it lifts on hover and squashes on press (a spring on a UIScale)
local function tapCard(card, onTap)
	local sc = Instance.new("UIScale")
	sc.Name = "HoverScale"
	sc.Parent = card
	local hit = Instance.new("TextButton")
	hit.Name, hit.Text, hit.AutoButtonColor, hit.BackgroundTransparency = "Hit", "", false, 1
	hit.AnchorPoint, hit.Position, hit.Size = Kit.CENTER, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1)
	hit.ZIndex = card.ZIndex + 40
	hit.Parent = card
	local function to(x, kick)
		if UITheme.spring then
			UITheme.spring.set(sc, x, kick)
		else
			sc.Scale = x
		end
	end
	hit.MouseEnter:Connect(function()
		if UserInputService.MouseEnabled then
			to(1.035)
		end
	end)
	hit.MouseLeave:Connect(function()
		to(1)
	end)
	hit.MouseButton1Down:Connect(function()
		to(0.96, -0.4)
	end)
	hit.MouseButton1Up:Connect(function()
		to(if UserInputService.MouseEnabled then 1.035 else 1)
	end)
	hit.Activated:Connect(onTap)
	return hit
end

------------------------------------------------------------------------------------------------------------ build
function ShopScreen.Build(body, args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local tapPx = if d.Touch then 46 else 34
	local W, H = d.W - 8, d.H -- list width and window height in px
	local narrow = W < 900 -- a phone: the promos go under the hero and rows hold fewer cards
	local scroll = Kit.scroll(body, { Name = "List", Rect = { 0.5, 0.5, 1, 1 } })
	Kit.list(scroll)
	local heads = {} -- section key -> heading row
	local entries = {} -- { Kind, Def, Button, Desc, Base, Narrow }
	local ladders = {} -- { Key, Button, Now, Next, Level, Arrow, Shown }
	local reveal = {} -- section key -> { cards } that pop in the first time their section comes into view
	local order, promptLock = 0, 0

	local function row(name, px)
		order += 1
		return Kit.row(scroll, name, W / px, order)
	end

	local function buy(e)
		if e.Button and e.Button:GetAttribute("Disabled") == true then
			return
		end
		if os.clock() >= promptLock then
			promptLock = os.clock() + 1.5
			Kit.Sfx("UIClick")
			Kit.HubAction("PromptPurchase", { Kind = e.Kind, Key = e.Def.Key })
		end
	end

	-- the price button of a card (shows the state; the card is the tap target) with a shine that passes now and then
	local function priceButton(f, e, rect, z)
		e.Button = Kit.button(f, { Name = "Buy", Text = "", Kind = "Lime", Corner = 0.18, Rect = rect, ZIndex = z })
		e.Button.Active = false
		UITheme.shine(e.Button, { Alpha = 0.38, Every = 3.4 + (#entries % 3) * 0.7 })
		table.insert(entries, e)
	end

	-- TSR-03: a section opens with its icon, its name big and a line of what it is; the right end carries `right`
	local function heading(s, right)
		local px = math.max(0.085 * H, 34)
		local r = row("Head_" .. s.Key, px)
		heads[s.Key] = r
		if not s.Icon then
			return r
		end
		local ar = W / px
		UITheme.icon(r, s.Icon, { Name = "Icon", Size = UDim2.fromScale(0.86 / ar, 0.86), Position = UDim2.fromScale(0.5 / ar + 0.004, 0.5), ZIndex = r.ZIndex + 1 })
		local tw = math.min(0.3, (#s.Text * 0.52 * px * 0.7 + px * 0.2) / W)
		local title = Kit.text(r, { Name = "Title", Text = s.Text, Rect = { 1.05 / ar + tw / 2, 0.5, tw, 0.72 }, ZIndex = r.ZIndex + 1, Stroke = 0.12 })
		title.TextXAlignment = Enum.TextXAlignment.Left
		local line = Kit.text(r, { Name = "Line", Text = s.Line or "", Rect = { 1.05 / ar + tw + 0.012 + 0.2, 0.55, 0.4, 0.36 }, ZIndex = r.ZIndex + 1, Stroke = 0.1 })
		line.TextXAlignment = Enum.TextXAlignment.Left
		line.TextColor3 = C.White
		line.TextTransparency = 0.15
		if right then
			right(r, ar)
		end
		return r
	end

	------------------------------------------------------------------------------------------------ featured
	heading(SECTIONS[1])
	local heroPx = math.max(0.44 * H, tapPx * 3.2)
	local heroRow = row("Featured", heroPx)
	local HERO_W = if narrow then 0.97 else 0.645
	local SIDE_W = 1 - HERO_W - 0.045
	local holder = Kit.box(heroRow, "Carousel", { 0.015 + HERO_W / 2, 0.5, HERO_W, 0.96 }, heroRow.ZIndex + 1)
	holder.ClipsDescendants = true
	UITheme.corner(holder, 0.07)
	local pages, dots, page = {}, {}, 1
	local function heroPictures(f, list, x0, x1, z)
		local n = #list
		for i, it in list do
			local w = (x1 - x0) / n
			local cell = Kit.box(f, "Item" .. i, { x0 + (i - 0.5) * w, 0.44, w * 0.92, 0.64 }, z)
			local back = UITheme.frame(cell, { Name = "Back", Color = C.Black, Transparency = 0.7, ZIndex = z })
			UITheme.corner(back, 0.14)
			if it.Pet then
				-- Day 21 (owner: "advertised pets need a unique animation or highlight"): the pet turns on its stand
				-- (a live preview, not a still), bobs, and a ring of light runs round it
				local halo = UITheme.frame(cell, { Name = "Halo", Transparency = 1, Size = UDim2.fromScale(0.86, 0.86), Position = UDim2.fromScale(0.5, 0.5), ZIndex = z })
				halo.SizeConstraint = Enum.SizeConstraint.RelativeYY
				UITheme.corner(halo, 0.5)
				local hs = UITheme.stroke(halo, 0.03, C.White, Enum.ApplyStrokeMode.Border)
				local hg = Instance.new("UIGradient")
				hg.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, Kit.rarityColor(PetsConfig.Get(it.Pet) and PetsConfig.Get(it.Pet).Rarity or "Rare")), ColorSequenceKeypoint.new(0.5, C.White), ColorSequenceKeypoint.new(1, Kit.rarityColor(PetsConfig.Get(it.Pet) and PetsConfig.Get(it.Pet).Rarity or "Rare")) })
				hg.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(0.5, 0.9), NumberSequenceKeypoint.new(1, 0.1) })
				hg.Parent = hs
				spin(hg, 2.4 + i * 0.3)
				local vf = Kit.viewport(cell, "View", nil, z + 1)
				local stop = Kit.petPreview(vf, it.Pet, "Normal", it.Mut or "None")
				if stop then
					bag.add(stop)
				else
					Kit.petPicture(vf, it.Pet, "Normal", it.Mut or "None", false)
				end
				loop(cell, 1.3 + i * 0.15, { Position = cell.Position - UDim2.fromScale(0, 0.03) }, i * 0.25)
			elseif it.Wing then
				Kit.wingPicture(Kit.viewport(cell, "View", nil, z + 1), it.Wing, 1.3)
			else
				local ic = UITheme.icon(cell, it.Icon, { Name = "View", Size = UDim2.fromScale(0.84, 0.84), ZIndex = z + 1 })
				if ic then
					loop(ic, 1.4 + i * 0.2, { Position = UDim2.fromScale(0.5, 0.44) })
				end
			end
			local l = Kit.text(cell, { Name = "Caption", Text = it.Text, Rect = { 0.5, 0.93, 1.1, 0.24 }, ZIndex = z + 3, Stroke = 0.14 })
			if it.Color then
				l.TextColor3 = it.Color
			end
		end
	end
	local function heroPage(key, i)
		local art = ART[key]
		local def, kind = defOf(key)
		local f = face(holder, { 0.5, 0.5, 1, 1 }, art.Face, 0.74, 0.42, 1.3)
		f.Name = "Page_" .. key
		f.Position = UDim2.fromScale(if i == 1 then 0.5 else 1.5, 0.5)
		local z = f.ZIndex + 2
		twinkles(f, 5, z)
		local small = HERO_W * W < 520
		if key == "StarterBundle" then
			heroPictures(f, { { Wing = 2, Text = "TIER 2" }, { Pet = "StarHamster", Text = if small then "RARE" else "RARE PET", Color = Kit.rarityColor("Rare") }, { Icon = "icon_potion", Text = "LUCK" } }, 0.47, 0.98, z)
		elseif key == "MultiPet" then
			heroPictures(f, { { Pet = "PrismFox", Text = "1" }, { Pet = "StormDragon", Mut = "Golden", Text = "2" }, { Pet = "AstroCat", Text = "3" } }, 0.47, 0.98, z)
		elseif key == "VIP" then
			heroPictures(f, { { Icon = "icon_crown", Text = "VIP" }, { Icon = "icon_luck", Text = "+25%" }, { Icon = "icon_pedestal", Text = "+1 PEN" } }, 0.47, 0.98, z)
		else
			heroPictures(f, { { Icon = "icon_star", Text = "EVENT" }, { Icon = "icon_luck", Text = "LUCK" }, { Icon = "icon_pets", Text = "PETS" } }, 0.47, 0.98, z)
		end
		local bh = math.max(0.2, tapPx / (heroPx * 0.96))
		tag(f, { 0.13, 0.11, 0.22, 0.12 }, z + 2, if kind == "Pass" then "FOREVER" else "SPECIAL OFFER", { hex("#FFFFFF"), hex("#FFE7A6") })
		twoTone(Kit.text(f, { Name = "Title", Text = art.Title, Rect = { 0.24, 0.3, 0.44, 0.24 }, ZIndex = z + 2, Stroke = 0.14 }), { hex("#FFFBD0"), hex("#FFD93B") })
		local desc = Kit.text(f, { Name = "Desc", Text = art.Line, Rect = { 0.24, 0.5, 0.42, 0.14 }, ZIndex = z + 2, Stroke = 0.12 })
		local e = { Kind = kind, Def = def, Desc = desc, Base = art.Line }
		if def then
			priceButton(f, e, { 0.2, 0.94 - bh / 2, 0.34, bh }, z + 2)
			tapCard(f, function()
				buy(e)
			end)
		end
		return f
	end
	local function heroKeys()
		local out = {}
		for _, key in HEROES do
			local def = defOf(key)
			if def and not owned(key) and not (key == "StarterBundle" and Kit.Num("WingTier", 1) >= BUNDLE_WING_TIER) then
				table.insert(out, key)
			end
		end
		if #out == 0 then
			table.insert(out, "ServerSkyEvent")
		end
		return out
	end
	local keys = heroKeys()
	for i, key in keys do
		pages[i] = heroPage(key, i)
	end
	-- arrows and dots, TSR's "< o o o >" at the bottom right of the hero
	local nav = Kit.box(holder, "Nav", { 0.83, 0.9, 0.3, 0.13 }, holder.ZIndex + 60)
	local function show(i, dir)
		if #pages < 2 then
			return
		end
		local old = pages[page]
		page = (i - 1) % #pages + 1
		local new = pages[page]
		for k, dot in dots do
			dot.BackgroundTransparency = if k == page then 0 else 0.55
			dot.Size = UDim2.fromScale(if k == page then 0.16 else 0.08, 0.5)
		end
		if reduced() then
			old.Position, new.Position = UDim2.fromScale(1.5, 0.5), UDim2.fromScale(0.5, 0.5)
			return
		end
		new.Position = UDim2.fromScale(0.5 + dir, 0.5)
		local ti = TweenInfo.new(0.45, Enum.EasingStyle.Quint, Enum.EasingDirection.Out)
		TweenService:Create(old, ti, { Position = UDim2.fromScale(0.5 - dir, 0.5) }):Play()
		TweenService:Create(new, ti, { Position = UDim2.fromScale(0.5, 0.5) }):Play()
		UITheme.pop(new, 0.96, 0.4)
	end
	if #pages > 1 then
		local back = UITheme.frame(nav, { Name = "Back", Color = C.Black, Transparency = 0.45, ZIndex = nav.ZIndex })
		UITheme.corner(back, 0.5)
		for k = 1, #pages do
			local dot = UITheme.frame(nav, { Name = "Dot" .. k, Color = C.White, Transparency = if k == 1 then 0 else 0.55, ZIndex = nav.ZIndex + 1 })
			Kit.place(dot, 0.5 + (k - (#pages + 1) / 2) * 0.13, 0.5, if k == 1 then 0.16 else 0.08, 0.5)
			UITheme.corner(dot, 0.5)
			dots[k] = dot
		end
		for _, side in { -1, 1 } do
			local b = Kit.button(nav, { Name = if side < 0 then "Prev" else "Next", Text = if side < 0 then "<" else ">", Kind = "Ghost", Corner = 0.5, Rect = { 0.5 + side * 0.4, 0.5, 0.16, 0.86 }, ZIndex = nav.ZIndex + 2, OnActivated = function()
				show(page + side, side)
			end })
			UITheme.aspect(b, 1)
		end
		-- a drag across the hero swipes it
		local downX = nil
		bag.add(holder.InputBegan:Connect(function(input)
			if input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1 then
				downX = input.Position.X
			end
		end))
		bag.add(holder.InputEnded:Connect(function(input)
			if downX and (input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1) then
				local dx = input.Position.X - downX
				downX = nil
				if math.abs(dx) > 0.12 * holder.AbsoluteSize.X then
					show(page + (if dx < 0 then 1 else -1), if dx < 0 then 1 else -1)
				end
			end
		end))
		local hovering = false
		bag.add(holder.MouseEnter:Connect(function()
			hovering = true
		end))
		bag.add(holder.MouseLeave:Connect(function()
			hovering = false
		end))
		task.spawn(function()
			while api.IsCurrent() do
				task.wait(AUTO_TURN)
				if api.IsCurrent() and not hovering then
					show(page + 1, 1)
				end
			end
		end)
	end

	-- the promo cards: picture at the left, title and price at the right
	local function promo(parent, key, rect)
		local art = ART[key]
		local def, kind = defOf(key)
		if not def then
			return
		end
		local f = face(parent, rect, art.Face, 0.2, 0.5, 0.9)
		f.Name = "Promo_" .. key
		local z = f.ZIndex + 2
		local w, h = rect[3] * W, rect[4] * heroPx
		local k = math.min(0.4, h / w)
		local icon = UITheme.icon(f, art.Icon, { Name = "Icon", Size = UDim2.fromScale(0.8 * k, 0.8), Position = UDim2.fromScale(0.03 + 0.45 * k, 0.5), ZIndex = z })
		if icon then
			loop(icon, 1.3, { Rotation = 6 })
		end
		if art.Mark then
			tag(f, { 0.03 + 0.8 * k, 0.8, 0.3 * k, 0.26 }, z + 2, art.Mark)
		end
		local x0 = 0.06 + 0.9 * k
		local tw = 0.96 - x0
		local title = Kit.text(f, { Name = "Title", Text = art.Title, Rect = { x0 + tw / 2, 0.24, tw, 0.32 }, ZIndex = z, Stroke = 0.13 })
		local line = Kit.text(f, { Name = "Line", Text = art.Line, Rect = { x0 + tw / 2, 0.5, tw, 0.2 }, ZIndex = z, Stroke = 0.1 })
		local e = { Kind = kind, Def = def, Desc = line, Base = art.Line, Narrow = tw * w < 130 }
		line.Visible = h > 70
		priceButton(f, e, { x0 + tw / 2, 0.78, tw, math.min(0.34, math.max(0.26, tapPx / h)) }, z)
		tapCard(f, function()
			buy(e)
		end)
		return title
	end
	local sides = {}
	for _, key in PROMO do
		if #sides < 2 and not owned(key) and defOf(key) and not table.find(keys, key) then
			table.insert(sides, key)
		end
	end
	if narrow then
		local pr = row("Promos", math.max(0.22 * H, tapPx * 2))
		for i, key in sides do
			promo(pr, key, { 0.015 + (i - 0.5) * 0.485, 0.5, 0.47, 0.92 })
		end
	else
		for i, key in sides do
			promo(heroRow, key, { 1 - 0.015 - SIDE_W / 2, if i == 1 then 0.02 + 0.465 / 2 else 0.98 - 0.465 / 2, SIDE_W, 0.465 })
		end
	end

	------------------------------------------------------------------------------------------------ cards
	-- cards in rows: n columns, a short last row centred. build(f, key, z, w, h, bh): w, h = the card in px, bh = the
	-- price button's share of its height.
	local function cards(name, list, cols, aspect, build)
		local cw = 0.97 / cols
		local cardW = cw * 0.94 * W
		local cardPx = math.max(tapPx * 3.2, math.min(cardW / aspect, 0.62 * H)) -- a short phone window: the tap floor wins
		local bh = math.max(0.16, tapPx / cardPx)
		local made = {}
		for i0 = 1, #list, cols do
			local r = row(name .. i0, cardPx / 0.94)
			local n = math.min(cols, #list - i0 + 1)
			for j = 1, n do
				local it = list[i0 + j - 1]
				local f = build(r, it, { 0.5 + (j - 0.5 - n / 2) * cw, 0.5, cw * 0.94, 0.94 }, cardW, cardPx, bh)
				if f then
					table.insert(made, f)
				end
			end
		end
		return made
	end

	------------------------------------------------------------------------------------------------ boosts
	heading(SECTIONS[2])
	local boostList = {}
	for _, key in BOOSTS do
		if defOf(key) then
			table.insert(boostList, key)
		end
	end
	reveal.Boosts = cards("Boosts", boostList, if narrow then 2 else 3, 1.45, function(r, key, rect, w, h, bh)
		local art = ART[key]
		local def, kind = defOf(key)
		local f = face(r, rect, art.Face, 0.5, 0.42, 1.25)
		f.Name = key
		local z = f.ZIndex + 2
		twinkles(f, 6, z)
		local is = 0.5
		local icon = UITheme.icon(f, art.Icon, { Name = "Icon", Size = UDim2.fromScale(is * h / w, is), Position = UDim2.fromScale(0.5, 0.42), ZIndex = z })
		if icon then
			loop(icon, 1.1, { Position = UDim2.fromScale(0.5, 0.39) })
			if art.Mark then
				tag(icon, { 0.82, 0.84, 0.6, 0.32 }, z + 3, art.Mark)
			end
		end
		Kit.text(f, { Name = "Title", Text = art.Title, Rect = { 0.5, 0.09, 0.9, 0.13 }, ZIndex = z, Stroke = 0.13 })
		local line = Kit.text(f, { Name = "Line", Text = art.Line, Rect = { 0.5, 0.72, 0.9, 0.1 }, ZIndex = z, Stroke = 0.1 })
		local e = { Kind = kind, Def = def, Desc = line, Base = art.Line }
		priceButton(f, e, { 0.5, 0.97 - bh / 2, 0.8, bh }, z)
		tapCard(f, function()
			buy(e)
		end)
		return f
	end)

	------------------------------------------------------------------------------------------------ passes
	local collection = {} -- the collection bar's fill and count, set in refresh
	heading(SECTIONS[3], function(r, ar)
		local cnt = Kit.text(r, { Name = "Count", Text = "", Rect = { 0.78, 0.5, 0.12, 0.5 }, ZIndex = r.ZIndex + 1, Stroke = 0.1 })
		cnt.TextXAlignment = Enum.TextXAlignment.Right
		local track = UITheme.frame(r, { Name = "Collection", Color = C.Black, Transparency = 0.45, ZIndex = r.ZIndex + 1 })
		Kit.place(track, 0.92, 0.5, 0.15, 0.32)
		UITheme.corner(track, 0.5)
		local fill = UITheme.frame(track, { Name = "Fill", Anchor = Vector2.new(0, 0.5), AnchorReason = "fill grows from its start edge", Position = UDim2.fromScale(0, 0.5), Size = UDim2.fromScale(0, 1), ZIndex = track.ZIndex + 1 })
		UITheme.gradient(fill, UITheme.Gradients.Gold or { hex("#FFE14A"), hex("#FF9A1F") }, 90)
		UITheme.corner(fill, 0.5)
		collection.Count, collection.Fill = cnt, fill
	end)
	local groups = {}
	local total = 0
	for _, g in PASS_GROUPS do
		local list = {}
		for _, key in g.Keys do
			local def, kind = defOf(key)
			if def and kind == "Pass" then
				table.insert(list, key)
			end
		end
		if #list > 0 then
			table.insert(groups, { Title = g.Title, Keys = list })
			total += #list
		end
	end
	local passPx = math.max(tapPx * 4.2, if narrow then 0.62 * H else 0.5 * H)
	reveal.Passes = {}
	local function passCard(box, key, rect, boxW)
		local art = ART[key]
		local def, kind = defOf(key)
		local f = UITheme.frame(box, { Name = key, ZIndex = box.ZIndex + 1 })
		Kit.place(f, rect[1], rect[2], rect[3], rect[4])
		UITheme.gradient(f, { UITheme.shade(art.Face[1], 0.1), art.Face[2] }, 90)
		UITheme.corner(f, 0.07)
		UITheme.outline(f, { LightAlpha = 0.5 }) -- Day 21: rounded clip via the art layer (see face)
		local artL = artLayer(f)
		stripes(f, 0.1)
		skyArt(artL, 0.5, 0.36, #key * 131)
		UITheme.glow(artL, UDim2.fromScale(0.5, 0.36), UDim2.fromScale(0.9, 0.9), C.White, 0.3, f.ZIndex)
		local z = f.ZIndex + 2
		local w, h = rect[3] * boxW, rect[4] * passPx * 0.86
		local icon = UITheme.icon(f, art.Icon, { Name = "Icon", Size = UDim2.fromScale(0.4 * h / w, 0.4), Position = UDim2.fromScale(0.5, 0.36), ZIndex = z })
		if icon then
			loop(icon, 1.2, { Position = UDim2.fromScale(0.5, 0.33) })
			if art.Mark then
				tag(icon, { 0.84, 0.84, 0.66, 0.34 }, z + 3, art.Mark)
			end
		end
		Kit.text(f, { Name = "Title", Text = art.Title, Rect = { 0.5, 0.09, 0.92, 0.13 }, ZIndex = z, Stroke = 0.13 })
		local line = Kit.text(f, { Name = "Line", Text = art.Line, Rect = { 0.5, 0.66, 0.9, 0.16 }, ZIndex = z, Stroke = 0.1 })
		local check = UITheme.icon(f, "icon_check", { Name = "Owned", Size = UDim2.fromScale(0.16 * h / w, 0.16), Position = UDim2.fromScale(0.88, 0.12), ZIndex = z + 4 })
		if check then
			check.Visible = false
		end
		local bh = math.max(0.15, tapPx / h)
		local e = { Kind = kind, Def = def, Desc = line, Base = art.Line, Check = check }
		priceButton(f, e, { 0.5, 0.97 - bh / 2, 0.84, bh }, z)
		tapCard(f, function()
			buy(e)
		end)
		table.insert(reveal.Passes, f)
	end
	if narrow then -- a phone: one box a row
		for _, g in groups do
			local r = row("Box_" .. g.Title, passPx)
			local box = UITheme.glass(r, { Name = "Box", Size = UDim2.fromScale(0.97, 0.96), ZIndex = r.ZIndex + 1, Alpha = 0.3, Corner = 0.06 })
			local t = Kit.text(box, { Name = "Title", Text = g.Title, Rect = { 0.15, 0.06, 0.28, 0.1 }, ZIndex = box.ZIndex + 3, Stroke = 0.12 })
			t.TextXAlignment = Enum.TextXAlignment.Left
			for i, key in g.Keys do
				passCard(box, key, { (i - 0.5) / #g.Keys, 0.56, 0.94 / #g.Keys * 0.98, 0.84 }, 0.97 * W)
			end
		end
	else -- one row of boxes side by side, each as wide as its cards
		local r = row("Boxes", passPx)
		local x = 0.015
		local unit = (0.97 - 0.015 * (#groups - 1)) / total
		for _, g in groups do
			local bw = unit * #g.Keys
			local box = UITheme.glass(r, { Name = "Box_" .. g.Title, Size = UDim2.fromScale(bw, 0.96), Position = UDim2.fromScale(x + bw / 2, 0.5), ZIndex = r.ZIndex + 1, Alpha = 0.3, Corner = 0.06 })
			local t = Kit.text(box, { Name = "Title", Text = g.Title, Rect = { 0.28, 0.065, 0.5, 0.1 }, ZIndex = box.ZIndex + 3, Stroke = 0.12 })
			t.TextXAlignment = Enum.TextXAlignment.Left
			local o = Kit.text(box, { Name = "Owned", Text = "", Rect = { 0.78, 0.065, 0.36, 0.08 }, ZIndex = box.ZIndex + 3, Stroke = 0.1 })
			o.TextXAlignment = Enum.TextXAlignment.Right
			g.OwnedText = o
			for i, key in g.Keys do
				passCard(box, key, { (i - 0.5) / #g.Keys, 0.56, 0.94 / #g.Keys, 0.84 }, bw * W)
			end
			x += bw + 0.015
		end
	end

	------------------------------------------------------------------------------------------------ upgrades
	heading(SECTIONS[4])
	reveal.Upgrades = cards("Upgrades", ShopConfig.Ladders, if narrow then 3 else 5, 0.82, function(r, def, rect, w, h, bh)
		local art = LADDER_ART[def.Key]
		local f = face(r, rect, art.Face, 0.5, 0.34, 0.95)
		f.Name = def.Key
		local z = f.ZIndex + 2
		Kit.text(f, { Name = "Title", Text = art.Title, Rect = { 0.5, 0.08, 0.92, 0.11 }, ZIndex = z, Stroke = 0.13 })
		local is = 0.38
		local icon = UITheme.icon(f, def.Icon, { Name = "Icon", Size = UDim2.fromScale(is * h / w, is), Position = UDim2.fromScale(0.5, 0.36), ZIndex = z })
		if icon then
			loop(icon, 1.4, { Rotation = 7 })
		end
		local u = { Key = def.Key }
		u.Level = Kit.text(f, { Name = "Level", Rect = { 0.5, 0.58, 0.6, 0.09 }, ZIndex = z + 4, Stroke = 0.14 })
		local pill = tag(f, { 0.5, 0.71, 0.88, 0.11 }, z)
		u.Now = Kit.text(pill, { Name = "Now", Rect = { 0.24, 0.5, 0.42, 0.8 }, ZIndex = z + 1, Stroke = 0.1 })
		u.Arrow = UITheme.icon(pill, "icon_chevron", { Name = "Arrow", Size = UDim2.fromScale(0.12, 0.62), ZIndex = z + 1, Fallback = { Glyph = ">", Kind = "Slate" } })
		u.Next = Kit.text(pill, { Name = "Next", Rect = { 0.76, 0.5, 0.42, 0.8 }, ZIndex = z + 1, Stroke = 0.1 })
		twoTone(u.Next, { hex("#FFF6A0"), hex("#FFC01F") })
		u.Button = Kit.button(f, { Name = "Buy", Text = "", Kind = "Lime", Corner = 0.18, Rect = { 0.5, 0.965 - bh / 2, 0.86, bh }, ZIndex = z, OnActivated = function()
			Kit.HubAction("BuyLevel", { Key = def.Key })
		end })
		Kit.buttonIcon(u.Button, "icon_cash", nil, 0.86 * w / (bh * h))
		table.insert(ladders, u)
		return f
	end)
	row("Foot", 0.05 * H)

	------------------------------------------------------------------------------------------------ cards pop in
	-- the first time a section's top passes 80 % of the window, its cards pop in one after another
	local shown = {}
	local function popSection(key)
		if shown[key] or not reveal[key] then
			return
		end
		shown[key] = true
		for i, f in reveal[key] do
			local sc = f:FindFirstChild("HoverScale") or Instance.new("UIScale")
			sc.Name = "HoverScale"
			sc.Parent = f
			if not reduced() and UITheme.spring then
				sc.Scale = 0.82
				task.delay(0.05 * i, function()
					if sc.Parent then
						UITheme.spring.set(sc, 1, 2)
					end
				end)
			end
		end
	end
	local function revealCheck()
		for key in reveal do
			local head = heads[key]
			if head and head.AbsolutePosition.Y <= scroll.AbsolutePosition.Y + scroll.AbsoluteWindowSize.Y * 0.8 then
				popSection(key)
			end
		end
	end

	------------------------------------------------------------------------------------------------ state
	local function refresh()
		local restricted = Kit.Attr("RandomItemsRestricted") ~= false
		local money = Kit.Num("Stardust", 0)
		local levels = Kit.Profile().Levels
		for _, u in ladders do
			local now, level, cost, nextValue = ShopConfig.LadderValue(u.Key, levels)
			u.Now.Text = ShopConfig.LadderText(u.Key, now)
			u.Now.Position = UDim2.fromScale(if nextValue then 0.24 else 0.5, 0.5) -- a full ladder: its value alone, centred
			u.Arrow.Visible, u.Next.Visible = nextValue ~= nil, nextValue ~= nil
			u.Level.Text = "LV " .. level
			if u.Shown and u.Shown < level then
				UITheme.pop(u.Now, 1.35, 0.3)
			end
			u.Shown = level
			if cost then
				u.Next.Text = ShopConfig.LadderText(u.Key, nextValue)
				Kit.setButton(u.Button, UITheme.fmtShort(cost), if money >= cost then "Lime" else "Slate", false)
			else
				Kit.clearButtonIcon(u.Button)
				Kit.setButton(u.Button, "MAX!", "Gold", true)
			end
		end
		local have = 0
		for _, e in entries do
			local def = e.Def
			local text, kind, off, note = nil, "Lime", false, nil
			local isOwned = e.Kind == "Pass" and owned(def.Key)
			if isOwned then
				text, kind, off = "OWNED", "Gold", true
			elseif def.Id == 0 then
				text, kind, off = "SOON", "Slate", true
			elseif def.RandomLuck and restricted then
				text, kind, off, note = "UNAVAILABLE", "Slate", true, "Not available in your region"
				if e.Narrow then
					text, note = "N/A", nil
				end
			else
				text = ROBUX .. " " .. UITheme.fmt(priceCache[e.Kind .. ":" .. def.Id] or def.PriceRobux)
			end
			Kit.setButton(e.Button, text, kind, off)
			if e.Desc then
				e.Desc.Text = note or e.Base
			end
			if e.Check then
				e.Check.Visible = isOwned
				if isOwned then
					have += 1
				end
			end
		end
		if collection.Count then
			collection.Count.Text = string.format("Collection %d / %d", have, total)
			collection.Fill.Size = UDim2.fromScale(if total > 0 then have / total else 0, 1)
			collection.Fill.Visible = have > 0
		end
		for _, g in groups do
			if g.OwnedText then
				local n = 0
				for _, key in g.Keys do
					n += if owned(key) then 1 else 0
				end
				g.OwnedText.Text = string.format("%d / %d owned", n, #g.Keys)
			end
		end
	end

	local function later()
		if api.IsCurrent() then
			refresh()
		end
	end
	for _, list in { ShopConfig.Passes, ShopConfig.Products } do
		local kind = if list == ShopConfig.Passes then "Pass" else "Product"
		for _, def in list do
			if def.Id ~= 0 then
				fetchPrice(kind, def.Id, later)
				if kind == "Pass" then
					checkOwned(def, later)
				end
			end
		end
	end
	bag.add(MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(player, passId, purchased)
		if player ~= Players.LocalPlayer or not purchased then
			return
		end
		for _, def in ShopConfig.Passes do
			if def.Id ~= 0 and def.Id == passId then
				ownedCache[def.Key] = true
			end
		end
		later()
	end))

	------------------------------------------------------------------------------------------------ top bar tabs
	local function jump(key, instant)
		local y = scroll.CanvasPosition.Y + heads[key].AbsolutePosition.Y - scroll.AbsolutePosition.Y
		y = math.clamp(y, 0, math.max(0, scroll.AbsoluteCanvasSize.Y - scroll.AbsoluteWindowSize.Y))
		if instant or reduced() then
			scroll.CanvasPosition = Vector2.new(0, y)
		else
			TweenService:Create(scroll, TweenInfo.new(0.42, Enum.EasingStyle.Quint, Enum.EasingDirection.Out), { CanvasPosition = Vector2.new(0, y) }):Play()
		end
	end
	-- a tab jumps the list to its heading; the section at the top of the window is the lit tab (Current stays nil, so
	-- a tap on the lit tab still jumps)
	local tabs = Kit.headTabs(body, d, SECTIONS, function(key)
		jump(key)
	end)
	local function light(key)
		tabs.Set(key)
		tabs.Current = nil
	end
	local function spy()
		local at = SECTIONS[1].Key
		local atEnd = scroll.CanvasPosition.Y >= scroll.AbsoluteCanvasSize.Y - scroll.AbsoluteWindowSize.Y - 4 and scroll.CanvasPosition.Y > 4
		for _, s in SECTIONS do
			if atEnd or heads[s.Key].AbsolutePosition.Y <= scroll.AbsolutePosition.Y + scroll.AbsoluteWindowSize.Y * 0.35 then
				at = s.Key
			end
		end
		light(at)
		revealCheck()
	end
	bag.add(scroll:GetPropertyChangedSignal("CanvasPosition"):Connect(spy))
	light(SECTIONS[1].Key)

	Kit.watch(bag, { "Levels", "MaxPedestals" }, { "Stardust", "VIP", "RandomItemsRestricted", "WingTier" }, later)
	refresh()
	task.delay(0.05, function() -- the list needs one layout pass before it has positions
		if not api.IsCurrent() then
			return
		end
		if type(args) == "table" and heads[args.Section or ""] then
			jump(args.Section, true)
		end
		revealCheck()
	end)
	return bag.clear
end

return ShopScreen
