--!nocheck
-- OfflineScreen: the "Welcome Back!" window (owner, 2026-12-23: "Also add a afk / offline bonus similar to other games, but ours
-- should also slightly upgrade the tree aswell as training while theyre offlone too"). It says how long the player was away and
-- what that earned, a tile each: the pen's money, Wing Power, and the Sky Tree, whose bar fills toward its next level, which hops
-- onto the tree when it is full. The server has worked it all out (snapshot key Offline, OfflineServer); Claim (HubAction
-- "ClaimRestedBonus") pays it. A tile only stands there when it has something to show.
--   Mount(o)       o = { State, Ready = () -> the hub HUD stands and nothing covers it, Open = (window, args), Rows = () -> the
--                  HUD's rows (Currency.Rows), Relayout = () -> HUDController's layout }
--   Call()         the window opens as soon as the hub is free: after a long absence (HUDController.Start), and at the first key,
--                  tap or click after standing still in the lobby (EventsConfig.Rested.AfkSeconds)
--   Claimed(info)  the server's answer: the window goes, notes fly to the money and feathers to the Wing Power, and the grown
--                  levels stand named on a card at the right. False for an answer it has shown already
--   Card(parent), CardSize()   that card, which HUDController's right column places; its size in layout units
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local Fx = require(script.Parent:WaitForChild("RewardFx"))
local Figures = require(script.Parent:WaitForChild("Figures"))
local TierArt = require(script.Parent:WaitForChild("TierArt"))
local TierScene = require(script.Parent:WaitForChild("TierScene"))

local OfflineScreen = {}
OfflineScreen.Window = { Look = "TSR", Size = { 0.6, 0.56 } }

local hex = Color3.fromHex
local C, R = UITheme.Colors, EventsConfig.Rested
local reduced, picture = Fx.reduced, Fx.picture

---------------------------------------------------------------------------------------------------------- the world behind it
-- the Sky Tree's own morning sky, light turning in it, and the clouds of the cloud cover ("that look of the clouds", which the
-- owner likes) sailing past in four depths, the near ones larger and faster
TierArt.away_sky = { "tree_sky", 0, 0, 1024, 680, 1, 1 }
TierArt.away_heap0 = { "cover_mid", 0, 0, 512, 512, 1, 1 }
TierArt.away_heap1 = { "cover_mid", 512, 0, 512, 512, 1, 1 }
TierArt.away_heap2 = { "cover_c", 0, 0, 1024, 512, 1, 1 }
TierArt.away_bank = { "ui_cloud_bank", 0, 0, 1024, 256, 1, 1 }
local fr, wave = TierScene.Math.fr, TierScene.Math.wave
local function sail(art, w, y, secs, from, n, c)
	return { art, on = true, w = w, c = c, n = n, move = function(t, i)
		return 1.05 + w / 2 - (1.1 + w) * fr(t / secs + from + i / n), y + 0.005 * wave(t, 7 + 4 * from, i / n)
	end }
end
local function bank(w, y, secs, c) -- a row of clouds along the foot, two pictures long
	return { "away_bank", on = true, w = w, c = c, n = 2, move = function(t, i)
		return 0.5 + w * (1 - 2 * fr(t / secs + i / 2)), y + 0.004 * wave(t, 9, y)
	end }
end
TierScene.Worlds.WindowOffline = { rank = 50, still = 9, lit = { 255, 255, 255, 0 },
	cam = function(t)
		return 0.006 * wave(t, 21), 0.005 * wave(t, 16, 0.2), 1.03
	end,
	back = {
		{ cover = "away_sky", at = 0.25 },
		{ "rays", on = true, w = 1.3, x = 0.68, y = 0, a = 0.35, c = { 255, 252, 214 }, move = function(t)
			return nil, nil, t * 2
		end },
		sail("away_heap0", 0.13, 0.12, 170, 0.12, 2, { 196, 220, 255 }),
		sail("away_heap1", 0.2, 0.2, 110, 0.4, 2, { 218, 234, 255 }),
		bank(1.15, 0.5, 120, { 206, 226, 255 }),
		sail("away_heap2", 0.5, 0.33, 64, 0.72, 2),
		bank(1.5, 0.6, 70),
	},
}

---------------------------------------------------------------------------------------------------------- pieces
-- a tile: its two colours, its deepest one, the small sign that drifts faintly behind its picture, its word
local LOOK = {
	Stardust = { Pair = { hex("#B6FF4A"), hex("#0FA34B") }, Deep = hex("#04391F"), Sign = "pat_note", Word = "MONEY", Paint = "Gold" },
	WingPower = { Pair = { hex("#5FE3FF"), hex("#2450F0") }, Deep = hex("#0A2070"), Sign = "vfx_feather", Word = "WING POWER", Paint = "White" },
	Tree = { Pair = { hex("#F0A8FF"), hex("#7B2FF2") }, Deep = hex("#2C0A6B"), Sign = "vfx_star4", Word = "SKY TREE", Paint = "White" },
}
local CASH = { { 1, "icon_cash_fan" }, { 4, "icon_cash_stacks" }, { 12, "icon_cash_heap" }, { math.huge, "icon_cash_hoard" } } -- up to so many hours: a bigger pile
-- a level of the tree as the tree shows it (SkyTreeScreen): its tile in the sheet tree_nodes, and its name there
local NODE = { Space = { 284, 0, "SPACE" }, Income = { 0, 0, "INCOME" }, Training = { 568, 0, "TRAINING" }, Luck = { 0, 284, "LUCK" }, Bag = { 284, 284, "BAG" } }
local CORNER = 0.1 -- a tile's
local PIC, PIC_H = 0.325, 0.54 -- where a tile's picture stands
local WING, WING_ROOM = 0.86, 1.85 -- the wings' height in it, and how many times that their view is high
local BAR_Y = 0.575 -- the tree's bar
local SPOTS = { { 0.25, 0.3 }, { 0.75, 0.24 }, { 0.5, 0.08 }, { 0.12, 0.62 } } -- where grown levels land on the tree's picture
local START, APART, COUNT = 0.35, 0.45, 0.9 -- the numbers: seconds until the first, between two, and one's run

local o = nil -- Mount's options
local open = nil -- the open window: its Api, and At[name] = the tile whose winnings fly off
local card = nil -- the grown levels' card: Frame, W, Token
local due, lastId = false, nil

local function lit(parent, options) -- words with the light behind them, as everywhere (owner, 2026-12-21)
	local l = Kit.text(parent, options)
	l:SetAttribute("SculptGlow", true)
	return l
end
local function icon(parent, name, options) -- without the disc that stands in for a picture on its way: its black ring flashed up
	local f = UITheme.icon(parent, name, options)
	local disc = f:FindFirstChild("Fallback")
	if disc then
		disc:Destroy()
	end
	return f
end
local function sfx(key, opts)
	Kit.State().PlaySfx(key, opts)
end

local function offerNow()
	local v = Kit.Profile().Offline
	return if type(v) == "table" then v else nil
end
local function pays(offer)
	return offer ~= nil and (offer.Money > 0 or offer.Power > 0 or offer.Growth > 0)
end

-- one level of the tree; level: its number on the tile's chip
local function node(parent, name, key, rect, z, level)
	local f = Kit.box(parent, name, rect, z)
	UITheme.aspect(f, 1)
	local at = NODE[key]
	local tile = picture(f, "Tile", "tree_nodes", { 0.5, 0.5, 1, 1 }, z)
	if tile and at then
		tile.ImageRectOffset, tile.ImageRectSize = Vector2.new(at[1], at[2]), Vector2.new(280, 280)
	end
	icon(f, ShopConfig.LadderByKey[key].Icon, { Name = "Icon", Size = UDim2.fromScale(0.58, 0.58), Position = UDim2.fromScale(0.5, if level then 0.37 else 0.46), ZIndex = z + 1 })
	if level then
		lit(f, { Name = "Level", Text = "LV " .. level, Rect = { 0.5, 0.75, 0.8, 0.27 }, ZIndex = z + 6, Stroke = 0.12 })
	end
	return f
end

---------------------------------------------------------------------------------------------------------- the window
function OfflineScreen.Build(body, _args, api)
	local d, bag = api.Dims, Kit.bag()
	local W, H, phone = d.W, d.H, d.Phone == true
	local panel = body.Parent
	local burst = Fx.layer(panel, 0.04, body.ZIndex + 1)
	local me = { Api = api, At = {}, Paid = false }
	open, due = me, false
	local tiles, looks = {}, Kit.bag() -- what the drawn offer stands on
	local shown, drawn, turn = {}, nil, 0

	-- how long it was: the sleeping moon and the time, in the middle
	local rowH = if phone then 0.13 else 0.1
	local away = Kit.box(body, "Away", { 0.5, rowH / 2, 1, rowH })
	local moon = icon(away, "icon_afk", { Name = "Moon", ZIndex = away.ZIndex + 1 })
	local time = lit(away, { Name = "Time", XAlign = Enum.TextXAlignment.Left, ZIndex = away.ZIndex + 1, Stroke = 0.13 })
	local function setAway(secs)
		local text = "Away for " .. UITheme.fmtDuration(secs) .. (if secs >= R.CapSeconds then string.format(" (max %dh)", R.CapSeconds // 3600) else "")
		local h = rowH * H
		local words = UITheme.wide(text, 0.86 * h)
		local left = (W - 1.7 * h - words) / 2
		Kit.place(moon, (left + 0.75 * h) / W, 0.5, 1.5 * h / W, 1.5)
		Kit.place(time, (left + 1.7 * h + 0.52 * words) / W, 0.5, 1.04 * words / W, 0.86)
		time.Text = text
	end

	local btnH = math.max(d.T, 0.165)
	local y0, y1 = rowH + 0.03, 1 - btnH - 0.04
	local gap = 0.018 * W
	local tw, th = (W - 2 * gap) / 3, (y1 - y0) * H -- a tile in px

	-- the i-th of n tiles. Its picture hangs in Hop, which hops when its number has landed, and that in Pic, which sways
	local function tile(key, i, n)
		local l = LOOK[key]
		local slab = Kit.box(body, key, { 0.5 + (i - (n + 1) / 2) * (tw + gap) / W, (y0 + y1) / 2, tw / W, y1 - y0 })
		local z = slab.ZIndex
		local face = UITheme.frame(slab, { Name = "Face", Color = C.White, ZIndex = z + 1 })
		UITheme.gradient(face, l.Pair, 90)
		UITheme.corner(face, CORNER)
		Figures.Ground(Fx.group(face, "Ground", CORNER, z + 2), { W = tw, H = th, Y = PIC, Light = UITheme.shade(l.Pair[1], 0.5), Deep = l.Deep, Sign = l.Sign })
		picture(face, "Floor", "vfx_glow", { 0.5, PIC + 0.24, 0.7, 0.2 }, z + 2, l.Deep, 0.8)
		Fx.edge(slab, CORNER, z + 3, { LightAlpha = 0.75, Bevel = false })
		local shade = UITheme.frame(slab, { Name = "Shade", Color = l.Deep, ZIndex = z + 9 }) -- the words stand on it
		UITheme.corner(shade, CORNER)
		local fade = Instance.new("UIGradient")
		fade.Rotation = 90
		fade.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.45, 1), NumberSequenceKeypoint.new(0.8, 0.45), NumberSequenceKeypoint.new(1, 0.2) })
		fade.Parent = shade
		local pic = Kit.box(slab, "Pic", { 0.5, PIC, 1, PIC_H }, z + 6)
		Kit.loop(pic, 1.5 + 0.2 * i, { Position = UDim2.fromScale(0.5, PIC - 0.022) })
		lit(slab, { Name = "Word", Text = l.Word, Rect = { 0.5, 0.69, 0.92, if phone then 0.14 else 0.12 }, ZIndex = z + 12, Stroke = 0.13 })
		local amount = lit(slab, { Name = "Amount", Rect = { 0.5, 0.855, 0.92, if phone then 0.21 else 0.18 }, ZIndex = z + 12, Stroke = 0.14 })
		UITheme.gradText(amount, l.Paint)
		table.insert(tiles, slab)
		return { Key = key, Slab = slab, Z = z, Hop = Kit.box(pic, "Hop", { 0.5, 0.5, 1, 1 }, 1), Amount = amount, At = START + (i - 1) * APART, I = i }
	end

	local function landed(t)
		Fx.hop(t.Hop, { 0.5, 0.5, 1, 1 }, 0.08)
		sfx("PickupChime", { Volume = 0.4, Pitch = 0.9 + 0.12 * t.I })
	end
	-- the number runs from what it showed (nothing at first) to what it is
	local function count(t, to, prefix)
		local from, now = shown[t.Key] or 0, turn
		shown[t.Key] = to
		t.Amount.Text = prefix .. UITheme.fmtShort(from)
		task.delay(if reduced() then 0 else t.At, function()
			if now ~= turn then
				return
			end
			UITheme.countTo(t.Amount, from, to, COUNT, { Prefix = prefix })
			if not reduced() then
				task.wait(COUNT * 0.8) -- it has all but arrived: the last fifth creeps
				if now == turn then
					landed(t)
				end
			end
		end)
	end

	-- the Sky Tree: its bar runs to the next level's price; a full bar's level hops onto the tree and the bar goes on for the one
	-- after. Nothing full: the bar has moved, and the number says by how much
	local function growth(t, offer)
		local now, z = turn, t.Z
		local steps = {}
		for _, g in offer.Grown do
			table.insert(steps, { Key = g.Key, Cost = ShopConfig.LadderByKey[g.Key].Costs[g.Level] })
		end
		local n = #steps
		if offer.Next then
			table.insert(steps, { Key = offer.Next, Cost = offer.Cost })
		end
		local bar = UITheme.progressBar(t.Slab, { Name = "Bar", Kind = "Gold", TrackColor = Kit.TSR.Track, Size = UDim2.fromScale(0.62, 0.07), Position = UDim2.fromScale(0.44, BAR_Y), ZIndex = z + 12 })
		local size = 0.215
		local spot = { 0.83, BAR_Y - 0.01, size * th / tw, size }
		local goal = nil
		local function aim(k)
			goal = if steps[k] then node(t.Slab, "Goal", steps[k].Key, spot, z + 14) else nil
		end
		local function word(k)
			t.Amount.Text = "+" .. k .. (if k == 1 then " LEVEL" else " LEVELS")
		end
		local function land(k) -- level k stands on the tree
			local s = SPOTS[k]
			node(t.Hop, "Grown" .. k, steps[k].Key, { s[1], s[2], 0.4, 0.4 }, 8)
			word(k)
		end
		local rest = if offer.Next then offer.Fund / offer.Cost else 1
		local moved = 100 * (offer.Fund - offer.FundBefore) / math.max(offer.Cost, 1)
		local percent = { Prefix = "+", Suffix = "%", Format = function(v)
			return string.format(if moved >= 1 then "%.0f" else "%.1f", v)
		end }
		if reduced() then
			for k = 1, n do
				land(k)
			end
			aim(n + 1)
			bar.Set(rest)
			if n == 0 then
				UITheme.countTo(t.Amount, 0, moved, 0, percent)
			end
			return
		end
		aim(1)
		bar.Set(offer.FundBefore / steps[1].Cost)
		if n > 0 then
			word(0)
		else
			t.Amount.Text = "+0%"
		end
		task.delay(t.At, function()
			for k = 1, n do
				if now ~= turn then
					return
				end
				bar.Set(1, 0.5)
				task.wait(0.55)
				if now ~= turn then
					return
				end
				-- over an arc from the bar's end onto the tree
				local flier, s = goal, SPOTS[k]
				local to = Vector2.new(s[1], PIC + (s[2] - 0.5) * PIC_H)
				flier.ZIndex = z + 16
				sfx("WhooshBy", { Volume = 0.3, Pitch = 1.3 })
				UITheme.animate(flier, 0.42, function(u)
					local e = u * u * (3 - 2 * u)
					flier.Position = UDim2.fromScale(spot[1] + (to.X - spot[1]) * e, spot[2] + (to.Y - spot[2]) * e - 0.16 * math.sin(math.pi * e))
					flier.Rotation = -360 * e
				end)
				task.wait(0.44)
				if now ~= turn then
					return
				end
				flier:Destroy()
				land(k)
				landed(t)
				local at = (t.Slab.AbsolutePosition + t.Slab.AbsoluteSize * to - panel.AbsolutePosition) / panel.AbsoluteSize
				burst({ X = at.X, Y = at.Y, Size = 0.62 * th, Bits = { "vfx_star4", "vfx_feather" }, Color = LOOK.Tree.Pair[1], N = 9 })
				bar.Set(0)
				aim(k + 1)
				task.wait(0.3)
			end
			if now ~= turn then
				return
			end
			bar.Set(rest, 0.7)
			if n == 0 then
				UITheme.countTo(t.Amount, 0, moved, COUNT, percent)
				task.wait(COUNT * 0.8)
				if now == turn then
					landed(t)
				end
			end
		end)
	end

	local claim, claimHolder = nil, nil
	local function draw(offer)
		turn += 1
		looks.clear()
		for _, slab in tiles do
			slab:Destroy()
		end
		table.clear(tiles)
		table.clear(me.At)
		local list = {}
		local empty = offer.NoPet and offer.MoneySeconds > 0 -- the pen is empty: that time stays banked (as since Day 9)
		if offer.Money > 0 or empty then
			table.insert(list, "Stardust")
		end
		if offer.Power > 0 then
			table.insert(list, "WingPower")
		end
		if offer.Growth > 0 and (offer.Next or #offer.Grown > 0) then
			table.insert(list, "Tree")
		end
		for i, key in list do
			local t = tile(key, i, #list)
			if key == "Stardust" then
				local pile = "icon_cash"
				for _, c in CASH do
					if offer.MoneySeconds < c[1] * 3600 then
						pile = c[2]
						break
					end
				end
				local cash = icon(t.Hop, pile, { Name = "Icon", ZIndex = 1 })
				if empty then
					local im = cash:FindFirstChild("Image")
					if im then
						im.ImageColor3 = hex("#5E8A6E") -- in the shade: it waits
					end
					t.Amount.Size = UDim2.fromScale(0.94, 0.115)
					t.Amount.Text = "PUT A PET IN YOUR PEN!"
					UITheme.gradText(t.Amount, "White")
				else
					me.At[key] = t.Slab
					count(t, offer.Money, "+$")
				end
			elseif key == "WingPower" then
				-- the view is much taller than the wings, so that no flap is cut off at its edge (as in WingShopScreen)
				local vf = Kit.viewport(t.Hop, "Wings", { 0.5, 1 - WING / 2, 0.96, WING * WING_ROOM }, 1)
				looks.add(Kit.wingPicture(vf, math.max(1, Kit.Num("EquippedWingTier", 1)), 0.96 * tw / (1.08 * WING * PIC_H * th)))
				if vf.CurrentCamera then
					vf.CurrentCamera.FieldOfView = math.deg(2 * math.atan(WING_ROOM / 1.08 * math.tan(math.rad(15)))) -- Kit's 30, in the taller view
				end
				me.At[key] = t.Slab
				count(t, offer.Power, "+")
			else
				local vf = Kit.viewport(t.Hop, "Tree", { 0.5, 0.45, 1.25, 1.36 }, 1)
				Kit.assetPicture(vf, "Props", "HubSkyTree", math.pi - 0.25)
				growth(t, offer)
			end
		end
	end

	-- Claim, and beside it the place of the bought 2x (its product has no id yet: ShopConfig DoubleOffline)
	local double = nil
	for _, p in ShopConfig.Products do
		if p.Key == "DoubleOffline" and p.On and p.Id ~= 0 then
			double = p
		end
	end
	local lockUntil = 0
	local function paint()
		local offer = offerNow()
		Kit.setButton(claim, nil, nil, not pays(offer) or os.clock() < lockUntil)
	end
	local by = 1 - btnH / 2
	claim, claimHolder = Kit.button(body, { Name = "Claim", Text = "CLAIM", Kind = "Lime", TSR = true, Corner = 0.3, Rect = { 0.5, by, 0.36, btnH }, OnActivated = function()
		if me.Paid or os.clock() < lockUntil or not pays(offerNow()) then
			return
		end
		lockUntil = os.clock() + 3 -- no answer by then: another press gets the same one again
		paint()
		task.delay(3.05, function()
			if open == me then
				paint()
			end
		end)
		Kit.HubAction("ClaimRestedBonus", nil)
	end })
	UITheme.shine(claim, { Alpha = 0.4, Every = 2.6 })
	local twice, twiceHolder = nil, nil
	if double then
		twice, twiceHolder = Kit.button(body, { Name = "Double", Text = "2x " .. utf8.char(0xE002) .. " " .. UITheme.fmt(double.PriceRobux), Kind = "Orange", TSR = true, Corner = 0.3, Rect = { 0.695, by, 0.36, btnH }, OnActivated = function()
			Kit.HubAction("PromptPurchase", { Kind = "Product", Key = double.Key })
		end })
		Kit.signs(twice, 0.36 * W, btnH * H, 0.6 * btnH * H, "pat_cash", 0.3)
		Kit.ProductPrice(double.Key, function(robux) -- what Roblox really asks from this player
			local label = twice:FindFirstChild("Label", true)
			if label then
				label.Text = "2x " .. utf8.char(0xE002) .. " " .. UITheme.fmt(robux)
			end
		end)
	end

	local function refresh()
		local offer = offerNow()
		if not offer or me.Paid or open ~= me then
			return
		end
		local names = {}
		for _, g in offer.Grown do
			table.insert(names, g.Key .. g.Level)
		end
		-- pets, levels and standing still move the numbers a little while the window is open: only a new picture is drawn anew
		local key = table.concat({ offer.Times, tostring(offer.NoPet), tostring(offer.Money > 0), tostring(offer.Power > 0), tostring(offer.Next), table.concat(names, "+") }, "|")
		setAway(math.max(offer.Seconds, offer.Away))
		if key ~= drawn then
			drawn = key
			draw(offer)
		else
			for name, slab in me.At do
				local to = if name == "Stardust" then offer.Money else offer.Power
				if to ~= shown[name] then
					UITheme.countTo(slab.Amount, shown[name], to, 0.4, { Prefix = if name == "Stardust" then "+$" else "+" })
					shown[name] = to
				end
			end
		end
		if twice then
			local on = offer.Money > 0 and offer.Times == 1
			twiceHolder.Visible = on
			claimHolder.Position = UDim2.fromScale(if on then 0.305 else 0.5, by)
		end
		paint()
	end
	refresh()
	Kit.watch(bag, { "Offline" }, nil, refresh)
	if not offerNow() then
		paint()
	end

	return function()
		turn += 1
		bag.clear()
		looks.clear()
		if open == me then
			open = nil
		end
	end
end

---------------------------------------------------------------------------------------------------------- after Claim
local FLY = { Stardust = { Bits = { "rew_bill", "rew_coin", "rew_bill" }, N = 12, Light = "Cash" }, WingPower = { Bits = { "vfx_feather" }, N = 9, Light = "Cyan" } }
local OUT, IN, NEXT = 0.32, 0.44, 0.03 -- seconds a piece takes out of its tile, into its number, and until the next one starts
local BIT = 0.06 -- a piece, share of the screen's height

-- what was won bursts out of where its tile stood and dives into its number on the HUD, whose picture gulps each piece. Under
-- Reduced Motion the number only lights up. from: px of the screen, nil = the middle
local function fly(name, from)
	local row = nil
	for _, f in o.Rows() do
		row = if f.Name == name then f else row
	end
	if not row then
		return
	end
	local look, icon = FLY[name], row:FindFirstChild("Icon", true) or row
	local function light()
		local g = UITheme.glow(icon, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(2.6, 2.6), C[look.Light], 0.9, icon.ZIndex)
		if g then
			TweenService:Create(g, TweenInfo.new(0.8), { ImageTransparency = 1 }):Play()
			task.delay(0.85, function()
				g:Destroy()
			end)
		end
	end
	if reduced() then
		light()
		return
	end
	local gui = UITheme.screenGui(Players.LocalPlayer:WaitForChild("PlayerGui"), "OfflineFly", 14)
	local size = gui.AbsoluteSize
	local function at(p)
		return (p - gui.AbsolutePosition) / size
	end
	local start = if from then at(from) else Vector2.new(0.5, 0.5)
	local rng, ratio, live, landings = Random.new(), size.X / size.Y, {}, 0
	for i = 1, look.N do
		local p = picture(gui, "Bit", look.Bits[(i - 1) % #look.Bits + 1], { start.X, start.Y, 0, 0 }, 2)
		if p then
			p.SizeConstraint, p.Visible = Enum.SizeConstraint.RelativeYY, false
			local a, far = rng:NextNumber(-math.pi, 0), rng:NextNumber(0.07, 0.17)
			table.insert(live, { Gui = p, T = -(i - 1) * NEXT, Mid = start + Vector2.new(1.5 * math.cos(a) * far / ratio, math.sin(a) * far), Turn = rng:NextNumber(-200, 200), Size = BIT * rng:NextNumber(0.85, 1.2) })
		end
	end
	local scale = icon:FindFirstChildOfClass("UIScale") or Instance.new("UIScale")
	if not scale.Parent then
		scale.Name, scale.Parent = "PopScale", icon -- UITheme.pop's
	end
	sfx("WhooshBy", { Volume = 0.4, Pitch = 1.15 })
	local conn
	conn = RunService.RenderStepped:Connect(UITheme.wrap("OfflineFly", function(dt)
		local to = at(icon.AbsolutePosition + icon.AbsoluteSize / 2)
		for i = #live, 1, -1 do
			local b = live[i]
			b.T += dt
			if b.T >= OUT + IN then
				b.Gui:Destroy()
				table.remove(live, i)
				landings += 1
				UITheme.spring.set(scale, 1, 5)
				if landings == 1 then
					light()
				end
				if landings % 3 == 1 then
					sfx("PickupChime", { Volume = 0.35, Pitch = 1 + 0.05 * landings })
				end
			elseif b.T > 0 then
				local p, s
				if b.T < OUT then
					local u = 1 - (1 - b.T / OUT) ^ 3
					p, s = start:Lerp(b.Mid, u), 0.4 + 0.6 * u
				else
					local e = ((b.T - OUT) / IN) ^ 2
					local top = b.Mid:Lerp(to, 0.5) - Vector2.new(0, 0.1)
					p, s = b.Mid:Lerp(top, e):Lerp(top:Lerp(to, e), e), 1 - 0.45 * e
				end
				b.Gui.Visible, b.Gui.Position, b.Gui.Rotation = true, UDim2.fromScale(p.X, p.Y), b.Turn * b.T
				b.Gui.Size = UDim2.fromScale(b.Size * s, b.Size * s)
			end
		end
		if #live == 0 then
			conn:Disconnect()
		end
	end))
end

-- the card, in layout units: a level's tile over its name each, and beside them the key to the tree. It slides in from the right
-- edge and out again
local CARD_H, NODE_W, KEY_W, PAD, CARD_SECONDS = 0.122, 0.09, 0.14, 0.012, 10
function OfflineScreen.Card(parent)
	card = { Frame = UITheme.frame(parent, { Name = "Grown", Transparency = 1, ZIndex = 4, Visible = false }), W = 1, Token = 0 }
	return card.Frame
end
function OfflineScreen.CardSize()
	return card.W, CARD_H
end

local function showGrown(list)
	local n = #list
	card.Token += 1
	local token, f = card.Token, card.Frame
	f:ClearAllChildren()
	card.W = n * NODE_W + KEY_W + 2 * PAD
	local body = UITheme.hudTile(UITheme.frame(f, { Name = "Body", ZIndex = 4 })) -- the Rested card's finish
	UITheme.corner(body, 0.16)
	local function leave()
		if token ~= card.Token then
			return
		end
		card.Token += 1
		f.Visible = false
		o.Relayout()
	end
	for i, g in list do
		local x, w = (0.6 * PAD + (i - 0.5) * NODE_W) / card.W, NODE_W / card.W
		node(body, "Node" .. i, g.Key, { x, 0.39, w, 0.68 }, 6, g.Level)
		UITheme.label(body, { Name = "Name" .. i, Text = NODE[g.Key][3], Size = UDim2.fromScale(w * 0.96, 0.2), Position = UDim2.fromScale(x, 0.82), ZIndex = 8, Glow = true })
	end
	Kit.button(body, { Name = "Tree", Text = "SKY TREE", Kind = "Lime", TSR = true, Corner = 0.3, Rect = { 1 - (PAD + KEY_W / 2) / card.W, 0.5, KEY_W / card.W, 0.6 }, ZIndex = 6, OnActivated = function()
		leave()
		o.Open("SkyTree", { Key = list[1].Key })
	end })
	f.Visible = true
	o.Relayout()
	local rest, out = UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1.8, 0.5)
	if not reduced() then
		body.Position = out
		TweenService:Create(body, TweenInfo.new(0.42, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = rest }):Play()
	end
	task.delay(CARD_SECONDS, function()
		if token == card.Token and not reduced() then
			TweenService:Create(body, TweenInfo.new(0.26, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = out }):Play()
			task.wait(0.28)
		end
		leave()
	end)
end

function OfflineScreen.Claimed(info)
	local from = {}
	if open then
		open.Paid = true
		for name, slab in open.At do
			from[name] = slab.AbsolutePosition + slab.AbsoluteSize * Vector2.new(0.5, PIC)
		end
		open.Api.Close()
	end
	if info.Id ~= nil and info.Id == lastId then
		return false
	end
	lastId = info.Id
	if o then
		task.delay(0.12, function() -- the window is gone and the HUD is back
			if (tonumber(info.Stardust) or 0) > 0 then
				fly("Stardust", from.Stardust)
			end
			if (tonumber(info.Power) or 0) > 0 then
				fly("WingPower", from.WingPower)
			end
			if card and type(info.Grown) == "table" and #info.Grown > 0 then
				showGrown(info.Grown)
			end
		end)
	end
	return true
end

---------------------------------------------------------------------------------------------------------- when it opens
-- the pictures only this window needs, so that it does not open on a bare panel
local function preload()
	local list = {}
	for _, name in { "tree_sky", "ui_cloud_bank", "cover_mid", "cover_c", "tree_nodes", "icon_afk", "icon_cash_fan", "icon_cash_stacks", "icon_cash_heap", "icon_cash_hoard", "rew_bill", "rew_coin" } do
		local im = Instance.new("ImageLabel") -- (an id alone answers Failure)
		im.Image = UITheme.asset(name) or ""
		table.insert(list, im)
	end
	pcall(function()
		ContentProvider:PreloadAsync(list)
	end)
end

function OfflineScreen.Call()
	if due or not o then
		return
	end
	due = true
	local loaded, t0 = false, os.clock()
	task.spawn(function()
		preload()
		loaded = true
	end)
	task.spawn(function()
		local calm = 0
		while calm < 0.4 or not (loaded or os.clock() - t0 > 4) do -- the hub HUD has stood for a moment
			local dt = task.wait(0.1)
			calm = if o.Ready() then calm + dt else 0
			if not due or not pays(offerNow()) then -- opened from the card at the right, or claimed, in the meantime
				due = false
				return
			end
		end
		due = false
		o.Open("Offline")
	end)
end

local PRESS = { [Enum.UserInputType.Keyboard] = true, [Enum.UserInputType.MouseButton1] = true, [Enum.UserInputType.MouseButton2] = true, [Enum.UserInputType.Touch] = true, [Enum.UserInputType.Gamepad1] = true }
function OfflineScreen.Mount(opts)
	o = opts
	local last = os.clock()
	UserInputService.InputBegan:Connect(function(input)
		if not PRESS[input.UserInputType] then
			return
		end
		local now, offer = os.clock(), offerNow()
		if now - last >= R.AfkSeconds and offer and offer.Afk > 0 then
			OfflineScreen.Call()
		end
		last = now
	end)
end

return OfflineScreen
