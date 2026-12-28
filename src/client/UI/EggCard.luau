--!nocheck
-- EggCard (docs/WINTER_EGG.md): the Winter Egg for sale. One wide card, the same in the Shop (right under the Release Bundle) and at the top of
-- Frostfall's window. Since the owner's note of 2026-12-27 ("Like TSR, highlight the rarest pet to make it standout") it is laid out as Tap
-- Simulator REBORN's Gingerbread Egg (TSR-02): the rarest creature stands large and alive in a frame of its own with light turning behind
-- it, then the turning egg, then the prices one under the other at the right end; the other five are small, in a row. At the top the clock of
-- Frostfall's end. Behind it all a winter night with northern lights (WindowScene "Egg").
-- Every creature stands with its true percent: Roblox wants all of them before the purchase
-- (create.roblox.com/docs/production/monetization/paid-random-items), and this card is the only place that shows them. The numbers are
-- EventsConfig.WinterEgg's, the ones the server rolls with, printed as they are and never rounded; the line says that luck does not touch them.
--   Shown() -> boolean                  only while Frostfall runs, never where Roblox does not allow paid random items (or has not said), and in
--                                       the published game not before all three products exist on the site (ShopConfig's Ids)
--   Mount(parent, rect, w, h, o)        w, h = the card in px. o = { Bag, IsCurrent, TapPx = the least height of a button }
-- A buy goes the way of every product (HubAction PromptPurchase); the server refuses it again by the same two rules.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local TierScene = require(script.Parent:WaitForChild("TierScene"))
local WindowScene = require(script.Parent:WaitForChild("WindowScene"))

local EggCard = {}

local C = UITheme.Colors
local PAIR = { Color3.fromHex("#5B7DFF"), Color3.fromHex("#2A2F9E") }
local GOLD = Color3.fromRGB(252, 228, 84)
local CORNER = 0.085 -- the Shop's cards
local ROBUX = utf8.char(0xE002)
local GAP = utf8.char(0xA0) -- a blank at which no line breaks: "3 Eggs" and its price stay side by side
local PACKS = { { "WinterEgg1", "1" .. GAP .. "Egg" }, { "WinterEgg3", "3" .. GAP .. "Eggs" }, { "WinterEgg10", "10" .. GAP .. "Eggs" } }

function EggCard.Shown()
	for _, p in ShopConfig.Products do
		if EventsConfig.WinterEgg.Eggs[p.Key] and (not p.On or p.Id == 0 and not RunService:IsStudio()) then
			return false
		end
	end
	return EventsConfig.FrostState(workspace:GetServerTimeNow()).Live and Kit.Attr("RandomItemsRestricted") == false
end

-- a creature as large as its frame allows with nothing cut off: its face to the viewer, seen a little from below. It is fitted by its parts'
-- own boxes, which are tighter than the one box round all of it that Kit.petPicture goes by
local VIEW = CFrame.Angles(0, math.pi - 0.3, 0) * CFrame.Angles(math.rad(7), 0, 0)
local function portrait(vf, aspect)
	local cam, corners = vf.CurrentCamera, {}
	for _, p in vf:GetDescendants() do
		if p:IsA("BasePart") and p.Transparency < 1 then
			for i = 0, 7 do
				table.insert(corners, VIEW:PointToObjectSpace(p.CFrame * (p.Size / 2 * Vector3.new(if i % 2 == 0 then 1 else -1, if i // 2 % 2 == 0 then 1 else -1, if i // 4 == 0 then 1 else -1))))
			end
		end
	end
	local t = 0.96 * math.tan(math.rad(cam.FieldOfView / 2))
	local x, y, away = 0, 0, 40
	for _ = 1, 16 do -- each round puts it in the middle and moves the camera to where the longer side just fits
		local l, r, d, u = math.huge, -math.huge, math.huge, -math.huge
		for _, c in corners do
			local k = 1 / math.max(away - c.Z, 0.5)
			l, r, d, u = math.min(l, (c.X - x) * k), math.max(r, (c.X - x) * k), math.min(d, (c.Y - y) * k), math.max(u, (c.Y - y) * k)
		end
		x, y, away = x + (l + r) / 2 * away, y + (d + u) / 2 * away, away * math.max((r - l) / aspect, u - d) / (2 * t)
	end
	cam.CFrame = VIEW * CFrame.new(x, y, away)
end

-- one of the six on its rarity's moving card with its percent; w, h = the tile in px. star: the rarest, larger than life. tell(name): where a
-- tap on a small one that has no room for its name says it
local function tile(parent, one, rect, w, h, o, star, tell)
	local def = PetsConfig.ById[one.Id]
	local corner = if star then 0.07 else 0.1
	local t = UITheme.frame(parent, { Name = one.Id, Color = C.White, ZIndex = parent.ZIndex + 2 })
	Kit.place(t, table.unpack(rect))
	local z = t.ZIndex
	local face = Kit.tsrTile(t, def.Rarity, { Corner = corner, Bezel = if star then 0.022 else 0.03, EdgeShare = 0.0034, Bare = true })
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
	local high = if star then 0.74 elseif names then 0.64 else 0.8
	local k = if star then 1.4 else 1 -- a living one keeps room round it for its moves: that room lies outside its frame
	local vf = Kit.viewport(t, "Pet", { 0.5, 0.03 + high / 2, 0.97 * k, high * k }, z + 20)
	if star then
		o.Bag.add(Kit.petPreview(vf, one.Id, "Normal", "None")) -- alive
		Kit.popOut(vf, { Grow = 0.02, Shadow = 0.4 })
	elseif Kit.petPicture(vf, one.Id) then
		portrait(vf, 0.97 * w / (high * h))
		Kit.popOut(vf, { Shadow = 0.4 })
	end
	local function words(name, text, x, y, wide, tall, color)
		local l = UITheme.label(t, { Name = name, Text = text, Color = color or C.White, ZIndex = z + 24, Stroke = 0.13 })
		Kit.place(l, x, y, wide, tall)
		return l
	end
	local percent = EventsConfig.WinterEggPercent(one.Parts)
	if star then
		words("PetName", def.Name, 0.5, 0.775, 0.92, 0.13):SetAttribute("SculptGlow", true)
		words("Rarity", string.upper(def.Rarity), 0.33, 0.905, 0.5, 0.105, Kit.rarityColor(def.Rarity):Lerp(C.White, 0.35))
		words("Chance", percent, 0.74, 0.905, 0.38, 0.135, GOLD)
	else
		if names then
			words("PetName", def.Name, 0.5, 0.715, 0.94, 0.13)
		end
		if not names then
			local hit = Instance.new("TextButton")
			hit.Name, hit.AnchorPoint, hit.Position, hit.Size = "Hit", Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1)
			hit.Text, hit.BackgroundTransparency, hit.ZIndex, hit.Parent = "", 1, z + 30, t
			hit.Activated:Connect(function()
				Kit.Sfx("UIClick")
				tell(def.Name)
			end)
		end
		words("Chance", percent, 0.5, if names then 0.88 else 0.865, 0.92, if names then 0.19 else 0.25, GOLD)
	end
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
	-- three parts from left to right: the egg over the row of the five; the star; the prices
	local LEFT, STAR, BUY = { 0.018, 0.482 }, { 0.497, 0.785 }, { 0.803, 0.985 }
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
	local LINE, said = "Luck does not change\nthese chances", 0
	local line = Kit.text(f, { Name = "Line", Text = LINE, Rect = { textX, 0.49, textW, 0.17 }, ZIndex = z + 8, Stroke = 0.12 })

	local function tell(name)
		said += 1
		local mine = said
		line.Text = name
		task.delay(2, function()
			if said == mine and line.Parent then
				line.Text = LINE
			end
		end)
	end

	local bh = math.max(0.27, o.TapPx / h) -- a price button
	local gap = (0.94 - 3 * bh) / 2
	for i, pack in PACKS do
		local lock = 0
		local b = Kit.button(f, { Name = pack[1], Text = "", Kind = "LimeTSR", TSR = true, Corner = 0.24, Rect = { (BUY[1] + BUY[2]) / 2, 0.03 + bh / 2 + (i - 1) * (bh + gap), BUY[2] - BUY[1], bh }, ZIndex = z + 8, OnActivated = function()
			if os.clock() >= lock then
				lock = os.clock() + 1.5 -- a double tap asks once
				Kit.Sfx("UIClick")
				Kit.HubAction("PromptPurchase", { Kind = "Product", Key = pack[1] })
			end
		end })
		UITheme.shine(b, { Alpha = 0.4, Every = 3.2 + 0.7 * i })
		Kit.ProductPrice(pack[1], function(price)
			if b.Parent then
				Kit.setButton(b, pack[2] .. GAP .. GAP .. ROBUX .. GAP .. UITheme.fmt(price))
			end
		end)
	end

	task.spawn(function() -- the models are the heaviest part of the opening: one a frame, the star first, then the egg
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
		local vf = Kit.viewport(f, "Egg", { LEFT[1] + eggW / 2, 0.31, 0.66 * h / w, 0.66 }, z + 6)
		if Kit.assetPicture(vf, "Pets", "WinterEgg") then
			Kit.popOut(vf, { Grow = 0.022 })
			local cam = vf.CurrentCamera
			local from, light = cam.CFrame, vf.LightDirection
			if not (UITheme.Motion and UITheme.Motion.reduced) then
				o.Bag.add(RunService.RenderStepped:Connect(function() -- the camera goes round it with its light: the picture is an egg that turns
					local turn = CFrame.Angles(0, -0.6 * os.clock(), 0)
					cam.CFrame = turn * from
					vf.LightDirection = turn * light
				end))
			end
		end
		local n = #hatch - 1
		local tw = (wide - 0.008 * (n - 1)) / n
		for i = 1, n do
			task.wait()
			if not o.IsCurrent() then
				return
			end
			tile(f, hatch[i], { LEFT[1] + (i - 1) * (tw + 0.008) + tw / 2, (rowY + 0.97) / 2, tw, 0.97 - rowY }, tw * w, (0.97 - rowY) * h, o, false, tell)
		end
	end)
	return f
end

return EggCard
