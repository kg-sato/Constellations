--!nonstrict
-- TunnelUI (2026-12-22, owner: "Build it"; docs/superpowers/specs/2026-12-22-wind-tunnel-training-design.md): the screen of the
-- Wind Tunnel (Flight/WindTunnel). It took the place of the FLAP button, the tube and the NEXT bar of the old training screen; the
-- counter, the Lift chip, the pops, the gusts' banner and the upgrade card are that screen's. Remade 2026-12-23 (owner: "the training mode
-- doesnt take up enough space on the screen"): everything is larger, and the bar is a tube of coins in the finish of the launch bar.
--   left edge    three upgrade cards, one for each stat of the Workshop (owner, 2026-12-24: "The upgrade for wings section / workshop isnt
--                really intuitive and its hard to see, make it combined witht he training part"): its picture and level, what it is now and
--                what it becomes, and the price, a bar that fills up to it. A card that can be paid is green and awake, and a tap on it buys.
--                Since 2026-12-25 small and one under the other: over them is the chat's place, under them the thumb's, and the middle and
--                the right of the picture stay free
--   top right    "POWER:" and the number, and under it the Lift chip: the row's multiplier and a bar to its next step
--   foot         the coin bar: every caught coin flies into the one at its head; and LEAVE beside it
--   for a moment "+N" at the player, a gust's banner, a new level at the side he is not on and, on a first visit, the hand that shows how to
--                steer
--   after it     the Tailwind upgrade card, when he is back at his pen and the next level can be paid
-- Everything comes in by moving. Only the cards and LEAVE take a touch: a drag to steer may begin anywhere else.
-- TrainingClient draws here only what the server answered: this module holds no rule.
--   Mount(playerGui, { Leave = fn, Upgrade = fn, Buy = fn(stat) })  Show(on)  Under(modal)  Power(n)  Row(lift, step)  Bar(n, need)  Coin(at)
--   Stats(gates of TunnelRules, power, better = he owns better wings than he wears) -> did one just come into reach
--   Bought(stat)  Deny(stat) = its card's answer to a buy and to a press that buys nothing
--   Gain(pay, heat, at)  Burst(jackpot, pay)  Level(stat, level, side = -1 left, 1 right)  Hint(on)
--   Offer(levelText, buttonText, kind, nextName), which waits for the notices to go  HideOffer()
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")
local TextChatService = game:GetService("TextChatService")
local TweenService = game:GetService("TweenService")
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local ShopConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("ShopConfig"))
local WorkshopConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WorkshopConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local WindowScene = require(script.Parent:WaitForChild("WindowScene"))
local Figures = require(script.Parent:WaitForChild("Figures"))

local TunnelUI = {}

local C = UITheme.Colors
local WHITE = Color3.new(1, 1, 1)
local RGB = Color3.fromRGB
local COIN = "icon_train_coin"
local ROUND = 0.3 -- the coin bar's corners, of its height
local RUN = { { 0, RGB(255, 150, 44) }, { 0.36, RGB(255, 206, 46) }, { 0.7, RGB(214, 238, 56) }, { 1, RGB(74, 232, 96) } } -- the launch bar's colours, from orange over gold to green
local FLY = 0.32 -- seconds a caught coin flies to the bar
local MIDDLE = UDim2.fromScale(0.5, 0.5)
local STAT = { -- its colours, the picture of its gate, and the paint of its big number
	WingSize = { Kind = "Gold", Icon = "icon_train_size", Text = "Gold" },
	TopSpeed = { Kind = "Purple", Icon = "icon_train_speed", Text = { RGB(236, 200, 255), RGB(166, 74, 255) } },
	Glide = { Kind = "Sky", Icon = "icon_train_glide", Text = "Cyan" },
}
local POWER_TEXT = { Color3.fromRGB(150, 236, 255), Color3.fromRGB(40, 160, 250) } -- the counter, in our blue
local MEGA_TEXT = { Color3.fromRGB(205, 250, 255), Color3.fromRGB(45, 170, 255) }
local JACKPOT_TEXT = { Color3.fromRGB(255, 248, 160), Color3.fromRGB(255, 168, 30) }
local INK_BLUE = Color3.fromRGB(8, 14, 40) -- the outline of the big blue words
local GOLD = Color3.fromRGB(255, 214, 60)
local CARD_SECONDS = 7.5 -- the upgrade card stays about this long
local CARD_CORNER = 0.16
local THUMB = 145 -- pixels over the lower edge of a touch screen that belong to the thumb
local AWAKE = Color3.fromRGB(150, 255, 60) -- the light round a card that can be paid

local gui = nil
local el = {}
local cards = {}
local shown = false -- a flight runs; the gui itself also steps aside for an open window
local shownPower, shownBar, shownLift = nil, 0, 1
local wantBar = 0 -- the bar rises when a coin arrives in it
local rows = false -- the counter's number stands in a row of its own
local coins, flying = {}, 0 -- pictures of coins that wait, and how many are on their way
local cardToken, burstToken, newToken = 0, 0, 0
local handTween = nil

local function fmt(n)
	n = math.floor(tonumber(n) or 0)
	if n >= 1e9 then
		return UITheme.fmtShort(n)
	end
	local s = tostring(n)
	repeat
		local k
		s, k = string.gsub(s, "^(-?%d+)(%d%d%d)", "%1,%2")
	until k == 0
	return s
end

-- the Wing Power of one flap: "0.5" at the first levels (the server carries the fractions over), whole from 10 up
local function fmtPay(n)
	n = tonumber(n) or 0
	return if n < 9.95 then (string.gsub(string.format("%.1f", n), "%.0$", "")) else fmt(n + 0.5)
end

local function powerText(n)
	return (if rows then "POWER:\n" else "POWER: ") .. fmt(n)
end

local function calm()
	return UITheme.Motion ~= nil and UITheme.Motion.reduced == true
end

local function strokeColor(inst, color)
	local s = inst:FindFirstChildOfClass("UIStroke")
	if s then
		s.Color = color
	end
end

-- the piece inside a cluster comes to its place there (the middle) from (x, y) of the cluster's own size; layout moves only the cluster
local function come(inner, x, y, seconds, place)
	place = place or MIDDLE
	inner.Position = place
	if not calm() then
		inner.Position = place + UDim2.fromScale(x, y)
		TweenService:Create(inner, TweenInfo.new(seconds or 0.42, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = place }):Play()
	end
end
local function go(inner, x, y, seconds)
	if not calm() then
		TweenService:Create(inner, TweenInfo.new(seconds or 0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = UDim2.fromScale(0.5 + x, 0.5 + y) }):Play()
	end
end
local function part(name, anchor, reason, z)
	local f = UITheme.cluster(gui, name, anchor, reason, z)
	el[name] = f
	el[name .. "In"] = UITheme.frame(f, { Name = "Inner", Transparency = 1, ZIndex = z })
	return el[name .. "In"]
end

-- an icon left of a number: the pair is centred as one, and follows the number's width
local function hug(label, icon)
	local function place()
		local pw = label.Parent.AbsoluteSize.X
		if pw > 0 then
			local tw, iw = UITheme.words(label).X / pw, icon.AbsoluteSize.X / pw
			local left = 0.5 - (tw + iw * 1.1) / 2
			icon.Position = UDim2.fromScale(left + iw / 2, icon.Position.Y.Scale)
			label.Position = UDim2.fromScale(left + iw * 1.1 + tw / 2, label.Position.Y.Scale)
		end
	end
	UITheme.onWords(label, place)
	icon:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
	place()
end

-- a card that can be paid is awake: a green light round it, one that runs over it, and its picture sways. Any other has a shadow under it
local function wake(c)
	local on, px = c.Gate == "open", c.Px or 0
	c.Glow.Color, c.Glow.Transparency = if on then AWAKE else UITheme.Look.Edge, if on then 0.15 else 0.53
	c.Glow.Offset, c.Glow.BlurRadius = UDim2.fromOffset(0, if on then 0 else 0.05 * px), UDim.new(0, (if on then 0.13 else 0.05) * px)
	on = on and not UITheme.Motion.reduced
	c.Sweep.Visible = on
	if not on then
		c.Sway:Cancel()
		c.Icon.Rotation = 0
	elseif c.Sway.PlaybackState ~= Enum.PlaybackState.Playing then
		c.Icon.Rotation = -6
		c.Sway:Play()
	end
end

-- the lower and the right edge of the chat, in height units, with the line one writes in; until Roblox tells, those it has on a PC
local function chat(mt)
	local foot, right = 0, 0
	for _, name in { "ChatWindowConfiguration", "ChatInputBarConfiguration" } do
		local box = TextChatService:FindFirstChildOfClass(name)
		if box and box.AbsoluteSize.Y > 0 then
			local to = box.AbsolutePosition + box.AbsoluteSize - gui.AbsolutePosition
			foot, right = math.max(foot, to.Y), math.max(right, to.X)
		end
	end
	return (if foot > 0 then foot else 329) / mt.H, (if right > 0 then right else 483) / mt.H
end

local function layout()
	local mt = UITheme.metrics(gui)
	local s = if mt.Touch then mt.Soft else 1
	local maxW = 0.92 * mt.W / mt.H -- widest a cluster may be, in height units
	local top = math.max(0.02, (tonumber(Players.LocalPlayer:GetAttribute("IslandBottom")) or 0) + 0.012)
	local phone, wide = mt.Touch and mt.Aspect > 1.9, mt.Aspect > 1.7
	local side, gap = if phone then 0.01 else 0.02, 0.013
	-- the cards: one under the other at the left edge, under the chat (closed on a phone); on a touch screen they end over the thumb
	local chatFoot, chatRight = 0, side
	if not phone then
		chatFoot, chatRight = chat(mt)
	end
	local from = math.max(0.02, chatFoot + 0.012)
	local least = UITheme.TOUCH_PX / mt.H -- on a low screen (a 16:9 phone) more than the 0.1
	local ch = math.clamp(((if mt.Touch then 1 - THUMB / mt.H else 0.83) - from - 2 * gap) / 3, least, math.max(least, if phone then 0.175 else 0.1))
	local cw, tall = 2.5 * ch, 3 * ch + 2 * gap
	el.Cards.Size, el.Cards.Position = UDim2.fromScale(cw, tall), UDim2.fromScale(UITheme.ux(mt, side), from)
	local a = cw / ch
	local words, at = a - 1.02, a / 2 + 0.41 -- the words stand right of the picture: how wide, and their middle
	for i, stat in WorkshopConfig.Stats do
		local c = cards[stat]
		UITheme.placeU(c.Slot, cw, tall, cw / 2, ch / 2 + (i - 1) * (ch + gap), cw, ch)
		UITheme.placeU(c.Shine, a, 1, 0.47, 0.42, 1.1, 1.1)
		UITheme.placeU(c.Icon, a, 1, 0.47, 0.4, 0.76, 0.76)
		UITheme.placeU(c.Lock, a, 1, 0.79, 0.2, 0.38, 0.38)
		UITheme.placeU(c.Level, a, 1, 0.47, 0.83, 0.86, 0.27)
		UITheme.placeU(c.Name, a, 1, at, 0.18, words, 0.29)
		UITheme.placeU(c.Value, a, 1, at, 0.47, words, 0.27)
		UITheme.placeU(c.Track, a, 1, at, 0.785, words, 0.29)
		UITheme.placeU(c.Say, a, 1, at, 0.64, words, 0.6)
		c.LevelAt, c.Px = c.Level.Position, ch * mt.H
		wake(c)
	end
	-- the counter stands in the right upper corner
	local ph, pw = if phone then 0.225 elseif wide then 0.13 else 0.155, if phone then 0.47 elseif wide then 0.5 * mt.Aspect - 0.42 else math.min(0.8, mt.Aspect - side - chatRight - 0.02)
	local under = top + ph + 0.015
	rows = phone
	el.Count.Text = powerText(shownPower)
	el.Power.Size, el.Power.Position = UDim2.fromScale(pw, ph), UDim2.fromScale(1 - UITheme.ux(mt, side + pw / 2), top)
	el.Count.Size, el.Count.Position = UDim2.fromScale(0.84, if phone then 0.72 else 0.64), UDim2.fromScale(0.5, if phone then 0.36 else 0.32)
	el.PowerIcon.Size, el.PowerIcon.Position = UDim2.fromScale(0.2, if phone then 0.42 else 0.56), UDim2.fromScale(0.3, if phone then 0.36 else 0.32)
	local lift = if phone then 0.24 else 0.3
	el.Chip.Size, el.ChipAt = UDim2.fromScale(math.min(5 * lift * ph / pw, 1), lift), UDim2.fromScale(0.5, 1 - lift / 2)
	el.Chip.Position = el.ChipAt
	-- the Tailwind card, when all of this is gone: under the island, on a phone at the right, where the hub's own cards make room for it
	local beside = 0.5 * mt.Aspect - 0.335
	local uh = if mt.Touch then math.max(0.215 * s, 0.21 * mt.M) else 0.215
	el.Upgrade.Size = UDim2.fromScale(math.min(if mt.Touch then 2.3 * uh else 0.56, if phone then beside else maxW), uh)
	el.Upgrade.Position = if phone then UDim2.fromScale(1 - UITheme.ux(mt, beside / 2 + 0.035), top) else UDim2.fromScale(0.5, top)
	-- the coin bar and LEAVE are one pair in the middle of the foot, on a phone a little above it: both lower corners stay free for thumbs
	local lh = if mt.Touch then math.max(0.07 * mt.M, UITheme.TOUCH_PX / mt.H) else 0.085
	local bh = if mt.Touch then 0.074 * s else 0.08
	local lw, between = 2.5 * lh, 0.025 + 0.9 * bh -- the coin at the bar's head needs its room
	local bw = math.min(0.5 * mt.W / mt.H, maxW - lw - between)
	local y = (if mt.Touch then 0.95 else 0.975) - lh / 2
	el.Bar.Size, el.Bar.Position = UDim2.fromScale(bw, bh), UDim2.fromScale(0.5 - UITheme.ux(mt, lw + between) / 2, y)
	el.Head.Size, el.CoinSize = UDim2.fromScale(1.7 * bh / bw, 1.7), UDim2.fromScale(1.2 * bh, 1.2 * bh)
	el.Streak.Size, el.Rim.Size = UDim2.fromScale(1 - 0.39 * bh / bw, 0.14), UDim2.fromScale(1 - 0.036 * bh / bw, 0.964)
	el.Shadow.Offset, el.Shadow.BlurRadius = UDim2.fromOffset(0, 0.06 * bh * mt.H), UDim.new(0, 0.05 * bh * mt.H)
	el.Leave.Size, el.Leave.Position = UDim2.fromScale(lw, lh), UDim2.fromScale(0.5 + UITheme.ux(mt, bw + between) / 2, y)
	-- a gust's banner: at the top between the chat or the cards and the counter; on a tablet, which has no room there, under the counter
	local left, right = math.max(chatRight, if phone then side + cw else 0) + 0.03, mt.Aspect - side - pw - 0.03
	local gh, fits = 0.2 * math.min(s, 1.2), right - left > 0.5
	local gw = math.min(if phone then 1.1 * s else 0.7, if fits then right - left else mt.Aspect - side - left)
	el.Burst.Size, el.BurstAt = UDim2.fromScale(gw, gh), Vector2.new(UITheme.ux(mt, if fits then (left + right) / 2 else mt.Aspect - side - gw / 2), (if fits then top else under) + gh / 2)
	-- a new level: at the left side beside the cards, on a phone under the banner; at the right one under the counter
	local nh = if phone then 0.24 else 0.2
	local nw = 11 / 6 * nh
	el.New.Size = UDim2.fromScale(nw, nh)
	el.NewAt = {
		[-1] = UDim2.fromScale(UITheme.ux(mt, side + cw + 0.03 + nw / 2), math.max(from + tall / 2, if phone then top + gh + nh / 2 else 0)),
		[1] = UDim2.fromScale(1 - UITheme.ux(mt, 0.05 + nw / 2), under + (if fits then 0 else gh) + nh / 2),
	}
	el.Hand.Size, el.Hand.Position = UDim2.fromScale(0.62 * s, 0.13 * s), UDim2.fromScale(0.5, y - lh / 2 - 0.07 * s)
	el.FloatSize = UDim2.fromScale(0.22 * s, 0.07 * s)
	el.FloatFrom = UITheme.ux(mt, side + cw + 0.13 * s) -- right of the cards
end

-- the Tailwind card is alone on this screen, after a flight (owner's design, 2026-12-23: not while he flies)
local function hideCard()
	cardToken += 1
	Players.LocalPlayer:SetAttribute("TunnelCard", nil) -- the HUD's own offer card waits for it (HUDController)
	if el.Upgrade.Visible then
		el.Upgrade.Visible = false
		for _, name in { "Power", "Cards", "Bar", "Leave" } do
			el[name].Visible = true
		end
		gui.Enabled = shown
	end
end
TunnelUI.HideOffer = hideCard

local function buildCard(inner, stat, buy)
	local look, pal = STAT[stat], UITheme.tsrButtonPal(STAT[stat].Kind)
	local c = { Gate = "", Shook = 0 }
	cards[stat] = c
	c.Slot = UITheme.frame(inner, { Name = stat, Transparency = 1, ZIndex = 5 })
	c.Card = UITheme.frame(c.Slot, { Name = "Card", Transparency = 1, ZIndex = 5 })
	local b = UITheme.candyButton(c.Card, { Name = stat .. "Button", Kind = "Lime", TSR = true, Size = UDim2.fromScale(1, 1), Corner = CARD_CORNER, ZIndex = 6, OnActivated = function()
		buy(stat)
	end })
	c.Button, c.Glow = b, Instance.new("UIShadow")
	c.Glow.Parent = b
	c.Shine = UITheme.glow(b, MIDDLE, UDim2.fromScale(1, 1), pal[1], 0.6, 6)
	c.Icon = UITheme.icon(b, look.Icon, { Name = "Icon", ZIndex = 7 })
	c.Lock = UITheme.icon(b, "icon_lock", { Name = "Lock", ZIndex = 11 })
	local function words(parent, name, text, z)
		return UITheme.label(parent, { Name = name, Text = text, ZIndex = z, Glow = true })
	end
	c.Level = words(b, "Level", "", 12)
	c.Name = words(b, "Name", string.upper(WorkshopConfig.Names[stat]), 12)
	c.Value = words(b, "Value", "", 12)
	c.Value.RichText = true
	c.Say = words(b, "Say", "", 12)
	-- the price on a bar that fills up to it: a gradient that is clear right of its middle, moved
	c.Track = UITheme.frame(b, { Name = "Track", ZIndex = 8 })
	UITheme.corner(c.Track, 0.5)
	c.Fill = UITheme.frame(c.Track, { Name = "Fill", Color = pal[1], ZIndex = 9 })
	UITheme.corner(c.Fill, 0.5)
	c.Rise = Instance.new("UIGradient")
	c.Rise.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.5, 0), NumberSequenceKeypoint.new(0.501, 1), NumberSequenceKeypoint.new(1, 1) })
	c.Rise.Offset, c.Rise.Parent = Vector2.new(-0.5, 0), c.Fill
	c.Price = UITheme.label(c.Track, { Name = "Price", Text = "", Size = UDim2.fromScale(0.7, 0.8), Position = UDim2.fromScale(0.5, UITheme.LABEL_Y), ZIndex = 12, Glow = true })
	hug(c.Price, UITheme.icon(c.Track, "icon_wingpower", { Name = "PriceIcon", Size = UDim2.fromScale(0.3, 1), ZIndex = 12 }))
	c.Sweep = WindowScene.Veil(b, WHITE, CARD_CORNER, 20, { 0, 1, 0.4, 1, 0.5, 0.45, 0.6, 1, 1, 1 })
	c.Sweep.ZIndex, c.Sweep.UIGradient.Offset = 7, Vector2.new(-3, 0)
	Kit.slide(c.Sweep.UIGradient, 3.6, { Offset = Vector2.new(3, 0) })
	c.Flash = UITheme.frame(b, { Name = "Flash", Color = WHITE, Transparency = 1, ZIndex = 14 })
	UITheme.corner(c.Flash, CARD_CORNER)
	c.Sway = TweenService:Create(c.Icon, TweenInfo.new(0.6, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Rotation = 6 })
end

function TunnelUI.Mount(playerGui, cb)
	if gui and gui.Parent then
		return gui
	end
	gui = UITheme.screenGui(playerGui, "TunnelUI", 21) -- over the HUD (10)
	gui:ClearAllChildren()
	gui.Enabled = false

	local power = part("Power", Vector2.new(0.5, 0), "pinned under the top bar, at the right (Wing Power)", 5)
	el.Count = UITheme.label(power, { Name = "Power", Text = powerText(0), ZIndex = 6, Stroke = 0.13, MaxText = 170, Glow = true })
	UITheme.gradient(el.Count, POWER_TEXT, 90)
	strokeColor(el.Count, INK_BLUE)
	el.PowerIcon = UITheme.icon(power, "icon_wingpower", { Name = "PowerIcon", ZIndex = 7 })
	hug(el.Count, el.PowerIcon)
	el.Chip = UITheme.pill(power, { Name = "Chip", Color = Color3.fromRGB(18, 20, 28), ZIndex = 6, Stroke = 0.06, Gloss = false })
	strokeColor(el.Chip, Color3.fromRGB(104, 110, 130)) -- the lock's thin light rim
	el.Lift = UITheme.label(el.Chip, { Name = "Label", Text = "x1", Size = UDim2.fromScale(0.4, 0.78), Position = UDim2.fromScale(0.24, 0.5), ZIndex = 9, Stroke = 0.12, Glow = true })
	el.LiftBar = UITheme.progressBar(el.Chip, { Name = "Bar", Kind = "Cyan", Size = UDim2.fromScale(0.46, 0.4), Position = UDim2.fromScale(0.71, 0.5), ZIndex = 8, TrackColor = Color3.fromRGB(8, 9, 14), Stroke = 0.08 })

	local column = part("Cards", Vector2.new(0, 0), "pinned to the left edge, under the chat (upgrade cards)", 5)
	for _, stat in WorkshopConfig.Stats do
		buildCard(column, stat, cb.Buy)
	end

	-- the launch bar's tube, lying (UI/LaunchUI buildBar): its colours stand in it, and what is still empty is night over them
	local bar, edge = part("Bar", Vector2.new(0.5, 0.5), nil, 5), UITheme.Look.Edge
	local tube, run = UITheme.frame(bar, { Name = "Tube", ZIndex = 5 }), {}
	for _, r in RUN do
		table.insert(run, ColorSequenceKeypoint.new(r[1], r[2]))
	end
	UITheme.gradient(tube, { WHITE, WHITE }, 0).Color = ColorSequence.new(run)
	UITheme.corner(tube, ROUND)
	UITheme.outline(tube, { Dark = edge, LightAlpha = 0 })
	el.Shadow = Instance.new("UIShadow")
	el.Shadow.Color, el.Shadow.Transparency, el.Shadow.Parent = edge, 0.53, tube
	el.Empty = UITheme.frame(bar, { Name = "Empty", Color = RGB(44, 30, 96), Position = UDim2.fromScale(1, 0.5), ZIndex = 6, Anchor = Vector2.new(1, 0.5), AnchorReason = "the empty part ends at the bar's end" })
	UITheme.corner(el.Empty, ROUND)
	WindowScene.Veil(bar, RGB(60, 10, 60), ROUND, 90, { 0, 1, 0.55, 1, 0.78, 0.89, 1, 0.72 }).ZIndex = 7
	for i = 1, 4 do
		UITheme.frame(bar, { Name = "LineLight", Color = WHITE, Transparency = 0.65, Position = UDim2.fromScale(i / 5 + 0.0022, 0.5), Size = UDim2.fromScale(0.0022, 1), ZIndex = 8 })
		UITheme.frame(bar, { Name = "Line", Color = edge, Transparency = 0.08, Position = UDim2.fromScale(i / 5, 0.5), Size = UDim2.fromScale(0.0028, 1), ZIndex = 8 })
	end
	el.Streak = UITheme.frame(bar, { Name = "Streak", Color = WHITE, Transparency = 0.53, Position = UDim2.fromScale(0.5, 0.2), ZIndex = 9 })
	UITheme.corner(el.Streak, 0.5)
	el.Rim = UITheme.frame(bar, { Name = "Rim", Transparency = 1, ZIndex = 10 })
	UITheme.corner(el.Rim, ROUND)
	local rim = UITheme.stroke(el.Rim, 0.037, WHITE, Enum.ApplyStrokeMode.Border)
	rim.BorderStrokePosition, rim.Transparency = Enum.BorderStrokePosition.Inner, 0.49
	el.Flash = WindowScene.Veil(bar, WHITE, ROUND, 0, { 0, 1, 0.3, 0.45, 0.5, 0, 0.52, 1, 1, 1 }) -- a white front with a tail, which runs through it when it is full
	el.Flash.ZIndex, el.Flash.Visible = 11, false
	el.Head = UITheme.frame(bar, { Name = "Head", Transparency = 1, ZIndex = 12 })
	el.HeadCoin = UITheme.icon(el.Head, COIN, { Name = "Coin", ZIndex = 12 })

	local leave = part("Leave", Vector2.new(0.5, 0.5), nil, 5)
	UITheme.candyButton(leave, { Name = "LeaveButton", Text = "LEAVE", Kind = "Red", Size = UDim2.fromScale(1, 1), Corner = 0.3, ZIndex = 8, OnActivated = cb.Leave })

	-- a gust's banner: gold with turning rays behind it when it is the golden one
	local burst = part("Burst", nil, nil, 4) -- it leaves behind the counter
	el.BurstRays = UITheme.rays(burst, { Color = C.Gold, Alpha = 0.34, Size = 2.4, Spin = 9, ZIndex = 12 })
	el.BurstTitle = UITheme.label(burst, { Name = "Title", Text = "", Glint = true, Size = UDim2.fromScale(1, 0.6), Position = UDim2.fromScale(0.5, 0.32), ZIndex = 14, Stroke = 0.14 })
	el.BurstGrad = UITheme.gradient(el.BurstTitle, MEGA_TEXT, 90)
	strokeColor(el.BurstTitle, INK_BLUE)
	el.BurstPay = UITheme.label(burst, { Name = "Sub", Text = "", Size = UDim2.fromScale(1, 0.36), Position = UDim2.fromScale(0.5, 0.8), ZIndex = 14, Stroke = 0.14, Glow = true })
	el.Burst.Visible = false

	-- a new level: the stat's name over its number
	local new = part("New", nil, nil, 4) -- at the left it comes out from behind the cards
	el.NewName = UITheme.label(new, { Name = "Name", Text = "", Size = UDim2.fromScale(1, 0.27), Position = UDim2.fromScale(0.5, 0.14), ZIndex = 14, Glow = true })
	el.NewLevel = UITheme.label(new, { Name = "Number", Text = "", Glint = true, Size = UDim2.fromScale(1, 0.7), Position = UDim2.fromScale(0.5, 0.64), ZIndex = 14 })
	el.New.Visible = false

	local hand = part("Hand", nil, nil, 20)
	el.HandIcon = UITheme.icon(hand, "qte_hand", { Name = "Icon", Size = UDim2.fromScale(0.5, 1), ZIndex = 20 })
	el.Hand.Visible = false

	-- the Tailwind upgrade card of the old training screen: it shows only while the next level can be paid
	local card = UITheme.panel(part("Upgrade", Vector2.new(0.5, 0), "pinned under the dynamic island (training upgrade card)", 6), { Name = "Card", Size = UDim2.fromScale(1, 1), ZIndex = 6, Corner = 0.08, Pattern = false })
	el.Upgrade.Visible = false
	WindowScene.Mount(card, "Workshop", 0.08) -- the wind this upgrade is about
	WindowScene.Veil(card, Color3.fromRGB(12, 40, 104), 0.08, 90, { 0, 0.4, 1, 0.5 })
	UITheme.header(card, "UPGRADE READY!", "HeaderCyan", 0.28, 0.08)
	UITheme.closeX(card, { Name = "Close", Size = UDim2.fromScale(0.12, 0.22), Position = UDim2.fromScale(0.955, 0.14), ZIndex = 10, OnActivated = hideCard })
	local tile = UITheme.frame(card, { Name = "Tile", Size = UDim2.fromScale(0.17, 0.48), Position = UDim2.fromScale(0.105, 0.6), ZIndex = 7 })
	UITheme.aspect(tile, 1)
	UITheme.gradient(tile, UITheme.Gradients.Cyan, 90)
	UITheme.corner(tile, 0.2)
	Figures.Mount(Kit.artLayer(tile, 0.2), "Tailwind", { W = 1, H = 1, Size = 0.46, ZIndex = 1 })
	UITheme.stroke(tile, 0.04, nil, Enum.ApplyStrokeMode.Border)
	UITheme.icon(tile, "icon_wingpower", { Name = "Icon", Size = UDim2.fromScale(0.82, 0.82), ZIndex = 8 })
	UITheme.label(card, { Name = "Top", Text = "YOUR NEXT TAILWIND", Color = Color3.fromRGB(205, 208, 222), XAlign = Enum.TextXAlignment.Left, Size = UDim2.fromScale(0.4, 0.13), Position = UDim2.fromScale(0.41, 0.41), ZIndex = 7, Stroke = 0.1 })
	el.NextName = UITheme.label(card, { Name = "NextName", Text = "", XAlign = Enum.TextXAlignment.Left, Size = UDim2.fromScale(0.4, 0.22), Position = UDim2.fromScale(0.41, 0.59), ZIndex = 7, Stroke = 0.12 })
	el.NextRate = UITheme.label(card, { Name = "Level", Text = "", Color = C.Cyan, XAlign = Enum.TextXAlignment.Left, Size = UDim2.fromScale(0.4, 0.14), Position = UDim2.fromScale(0.41, 0.8), ZIndex = 7, Stroke = 0.12 })
	el.UpBtn = UITheme.candyButton(card, { Name = "UpgradeButton", Text = "UPGRADE", Kind = "Lime", Size = UDim2.fromScale(0.34, 0.37), Position = UDim2.fromScale(0.8, 0.66), Corner = 0.3, ZIndex = 8, OnActivated = cb.Upgrade })
	el.Timer = UITheme.progressBar(card, { Name = "Timer", Kind = "Gold", Size = UDim2.fromScale(0.94, 0.05), Position = UDim2.fromScale(0.5, 0.95), ZIndex = 8, TrackColor = Color3.fromRGB(40, 42, 54), Stroke = 0.04 })

	layout()
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(layout)
	Players.LocalPlayer:GetAttributeChangedSignal("IslandBottom"):Connect(layout)
	return gui
end

-- the bar and the coin at its head go to a share of it
local function fill(share, seconds)
	shownBar = share
	local how = TweenInfo.new(if calm() then 0 else seconds, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(el.Empty, how, { Size = UDim2.fromScale(1 - share, 1) }):Play()
	TweenService:Create(el.Head, how, { Position = UDim2.fromScale(share, 0.5) }):Play()
end

function TunnelUI.Show(on)
	shown = on == true
	hideCard()
	gui.Enabled = shown
	StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, not shown) -- on a PC Roblox's list of players opens over the counter's corner
	burstToken += 1
	newToken += 1
	el.Burst.Visible, el.New.Visible = false, false
	TunnelUI.Hint(false)
	if on then
		layout() -- the input may have changed since Mount (Studio's device simulator does it late)
		fill(0, 0) -- the coin starts at the bar's beginning
		come(el.PowerIn, 0, -2.5)
		for i, stat in WorkshopConfig.Stats do
			come(cards[stat].Card, -1.4, 0, 0.36 + 0.06 * i) -- one after the other
		end
		come(el.BarIn, 0, 3)
		come(el.LeaveIn, 0, 3, 0.5)
	end
end

-- a window is open over the tunnel: it owns the screen, as it does over the rest of the HUD
function TunnelUI.Under(modal)
	if gui.Enabled ~= (shown and not modal) then
		gui.Enabled = shown and not modal
	end
end

function TunnelUI.Power(n)
	n = tonumber(n) or 0
	if shownPower and n > shownPower and gui.Enabled then
		UITheme.countTo(el.Count, shownPower, n, 0.35, { Format = powerText })
	else
		el.Count.Text = powerText(n)
	end
	shownPower = n
end

-- lift = the row's multiplier as the server counted it (1 .. LiftMax), step = the share of the way to its next +0.1
function TunnelUI.Row(lift, step)
	local heat = math.clamp((lift - 1) / math.max(ShopConfig.Training.LiftMax - 1, 1e-9), 0, 1)
	el.LiftBar.Set(if heat >= 1 then 1 else step, 0.12)
	if lift ~= shownLift then
		el.Lift.Text = "x" .. (string.gsub(string.format("%.1f", lift), "%.0$", ""))
		el.Lift.TextColor3 = C.White:Lerp(GOLD, heat) -- it warms to gold as it climbs
		el.LiftBar.SetKind(if heat >= 1 then "Gold" else "Cyan")
		if lift > shownLift and gui.Enabled then
			come(el.Chip, 0, 0.3, 0.3, el.ChipAt) -- a step up: the chip hops
		end
		shownLift = lift
	end
end

-- the coins in the bar: what the server counted and what is still on its way there. When it is full a white light runs through it, and it
-- starts again
function TunnelUI.Bar(n, need)
	wantBar = math.clamp(n / need, 0, 1)
	if wantBar < shownBar - 0.5 then
		if not calm() then
			el.Flash.Visible, el.Flash.UIGradient.Offset = true, Vector2.new(-0.5, 0)
			local tw = TweenService:Create(el.Flash.UIGradient, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Offset = Vector2.new(1, 0) })
			tw.Completed:Once(function()
				el.Flash.Visible = false
			end)
			tw:Play()
		end
		fill(wantBar, 0.4)
	elseif wantBar ~= shownBar and (flying == 0 or wantBar < shownBar) then
		fill(wantBar, 0.14)
	end
end

-- a caught coin's picture flies from the player into the bar, and the coin at the head of it hops
function TunnelUI.Coin(at)
	local size = gui.AbsoluteSize
	if calm() or not gui.Enabled or typeof(at) ~= "Vector2" or size.X <= 0 or size.Y <= 0 then
		return
	end
	local c = table.remove(coins) or UITheme.icon(gui, COIN, { Name = "Coin", ZIndex = 19 })
	local from, to = at - gui.AbsolutePosition, el.Bar.AbsolutePosition + el.Bar.AbsoluteSize * Vector2.new(shownBar, 0.5) - gui.AbsolutePosition
	c.Size, c.Position, c.Visible = el.CoinSize, UDim2.fromScale(from.X / size.X, from.Y / size.Y), true
	flying += 1
	local tw = TweenService:Create(c, TweenInfo.new(FLY, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = UDim2.fromScale(to.X / size.X, to.Y / size.Y) })
	tw.Completed:Once(function()
		c.Visible = false
		table.insert(coins, c)
		flying -= 1
		if wantBar > shownBar then
			fill(wantBar, 0.12)
		end
		el.HeadCoin.Position = UDim2.fromScale(0.5, 0.24)
		TweenService:Create(el.HeadCoin, TweenInfo.new(0.24, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = MIDDLE }):Play()
	end)
	tw:Play()
end

-- a card changes: green and awake, or calm; one that waits for the server's answer keeps its look
local function paint(c, state)
	local on = state == "open"
	c.Gate = state
	if on then
		UITheme.tsrPaint(c.Button, "Lime")
	else
		c.Button.UIGradient.Color, c.Button.OutlineDark.Color = UITheme.candySeq(UITheme.HUD_TILE), UITheme.Look.Edge
	end
	c.Track.BackgroundColor3 = if on then RGB(18, 92, 8) else RGB(22, 24, 48)
	c.Fill.Visible, c.Shine.Visible, c.Lock.Visible = state == "poor", not on, state == "tier"
	local priced = on or state == "poor"
	c.Value.Visible, c.Track.Visible, c.Say.Visible = priced, priced, not priced
	wake(c)
end

function TunnelUI.Stats(gates, power, better)
	local news = false
	for _, g in gates do
		local c = cards[g.Stat]
		if g.State ~= "asked" then
			local on = g.State == "open"
			if g.State ~= c.Gate then
				paint(c, g.State)
				if on and gui.Enabled then
					news = true
					come(c.Card, 0.12, 0, 0.5) -- it can be paid now: the card gives a hop
				end
			end
			c.Level.Text = "LV " .. (g.Level - 1)
			if on or g.State == "poor" then
				local now = if rows then "" else WorkshopConfig.Shown(g.Stat, g.Level - 1) .. "  " -- a phone's card has room for the new value alone
				c.Value.Text = string.format('%s\u{2192}  <font color="%s">%s</font>', now, if on then "#FFFFFF" else "#FFDC46", WorkshopConfig.Shown(g.Stat, g.Level))
				c.Price.Text = UITheme.fmtShort(g.Cost)
				c.Rise.Offset = Vector2.new(math.clamp(power / g.Cost, 0, 1) - 0.5, 0)
			else
				c.Say.Text = if g.State == "done" then "MAX" elseif better then "WEAR YOUR\nBEST WINGS" else "NEXT WINGS\nOPEN MORE"
			end
		end
	end
	return news
end

-- the card's answer to a buy: a white flash, its new level drops into place, and feathers fly
function TunnelUI.Bought(stat)
	local c, size = cards[stat], gui.AbsoluteSize
	if not gui.Enabled or calm() or size.X <= 0 or size.Y <= 0 then
		return
	end
	c.Flash.BackgroundTransparency = 0.15
	TweenService:Create(c.Flash, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 1 }):Play()
	come(c.Level, 0, -0.5, 0.35, c.LevelAt)
	local at = c.Slot.AbsolutePosition + c.Slot.AbsoluteSize / 2 - gui.AbsolutePosition
	Kit.feathers(gui, UDim2.fromScale(at.X / size.X, at.Y / size.Y), UITheme.tsrButtonPal(STAT[stat].Kind)[1], 8, 18)
end
-- a press that buys nothing: the card shakes its head
function TunnelUI.Deny(stat)
	local c = cards[stat]
	if os.clock() - c.Shook > 0.35 then -- a second one in the middle of the first would leave it beside its place
		c.Shook = os.clock()
		UITheme.shake(c.Slot)
	end
end

-- "+N" that rises from the player (at = the player's point on the screen). heat (0 .. 1) = how far the Lift is up: the pop grows and
-- warms from cyan to gold with it
function TunnelUI.Gain(pay, heat, at)
	local size = gui.AbsoluteSize
	if not gui.Enabled or pay <= 0 or typeof(at) ~= "Vector2" or size.X <= 0 or size.Y <= 0 then
		return
	end
	local x, y = (at.X - gui.AbsolutePosition.X) / size.X, (at.Y - gui.AbsolutePosition.Y) / size.Y
	local grow = 1 + 0.4 * heat
	UITheme.floatUp(gui, { Text = "+" .. fmtPay(pay), Color = C.Cyan:Lerp(GOLD, heat), Size = UDim2.fromScale(el.FloatSize.X.Scale * grow, el.FloatSize.Y.Scale * grow),
		Position = UDim2.fromScale(math.clamp(x + (math.random() - 0.5) * 0.09, el.FloatFrom, 0.9), math.clamp(y - 0.12, 0.34, 0.8)), Rise = 0.14, ZIndex = 3, Stroke = 0.13 }):SetAttribute("SculptGlow", true) -- behind a gust's banner, which it crossed out
end

-- the lower edge of the notice that stands on the screen, a share of the height; nil without one
local function noticeFoot()
	local y, notices = nil, gui.Parent:FindFirstChild("Toasts")
	for _, d in if notices then notices:GetDescendants() else {} do
		if d.Name == "Toast" and d.AbsoluteSize.Y > 0 then
			y = math.max(y or 0, (d.AbsolutePosition.Y + d.AbsoluteSize.Y - gui.AbsolutePosition.Y) / gui.AbsoluteSize.Y)
		end
	end
	return y
end

function TunnelUI.Burst(jackpot, pay)
	burstToken += 1
	local tok = burstToken
	local pair = if jackpot then JACKPOT_TEXT else MEGA_TEXT
	el.BurstTitle.Text = if jackpot then "SUPER GUST!" else "MEGA GUST!"
	el.BurstGrad.Color = ColorSequence.new(pair[1], pair[2])
	el.BurstPay.Text = "+" .. fmtPay(pay) .. " POWER"
	el.BurstPay.TextColor3 = if jackpot then GOLD else C.Cyan
	if el.BurstRays then
		el.BurstRays.Visible = jackpot
	end
	local half, foot = el.Burst.Size.Y.Scale / 2, noticeFoot()
	local under = foot and el.BurstAt.Y + half > 0.3 -- it reaches down to where the notices stand (HUDController): under them, not on them
	el.Burst.Position = UDim2.fromScale(el.BurstAt.X, if under then math.clamp(foot + half, el.BurstAt.Y, math.max(el.BurstAt.Y, 0.56)) else el.BurstAt.Y)
	el.Burst.Visible = true
	come(el.BurstIn, 0, -1.3, 0.35)
	task.delay(if jackpot then 1.7 else 1.05, function()
		if burstToken == tok then
			go(el.BurstIn, 0, -2.4)
			task.wait(0.26)
			if burstToken == tok then
				el.Burst.Visible = false
			end
		end
	end)
end

-- side = where he is not: -1 the left edge, 1 the right one. It comes from there and goes back
function TunnelUI.Level(stat, level, side)
	newToken += 1
	local tok = newToken
	el.NewName.Text = string.upper(WorkshopConfig.Names[stat])
	el.NewLevel.Text = tostring(level)
	UITheme.gradText(el.NewLevel, STAT[stat].Text)
	el.New.Position = el.NewAt[side]
	el.New.Visible = true
	come(el.NewIn, 1.4 * side, 0, 0.45)
	task.delay(1.5, function()
		if newToken == tok then
			go(el.NewIn, 1.6 * side, 0, 0.28)
			task.wait(0.3)
			if newToken == tok then
				el.New.Visible = false
			end
		end
	end)
end

-- the hand that drags left and right (slowly under Reduced Motion: it is the only word on how to steer)
function TunnelUI.Hint(on)
	if handTween then
		handTween:Cancel()
		handTween = nil
	end
	el.Hand.Visible = on
	if on then
		el.HandIcon.Position = UDim2.fromScale(0.12, 0.5)
		handTween = TweenService:Create(el.HandIcon, TweenInfo.new(if calm() then 2 else 0.85, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Position = UDim2.fromScale(0.88, 0.5) })
		handTween:Play()
	end
end

-- he is out, and the next Tailwind level can be paid: the card comes down under the island and leaves by itself, on its X or when it is
-- bought. levelText "+8/s > +16/s POWER"; buttonText "BUY $9K" and kind "Lime" (Kit.trainUpgrade); nextName "THERMAL"
function TunnelUI.Offer(levelText, buttonText, kind, nextName)
	if shown then
		return
	end
	cardToken += 1
	local tok = cardToken
	Players.LocalPlayer:SetAttribute("TunnelCard", true)
	for i = 1, 30 do -- a notice may still stand, or be about to, where the card goes: first the one, then the other
		task.wait(0.1)
		if cardToken ~= tok then
			return
		elseif i > 1 and not noticeFoot() then
			break
		end
	end
	layout()
	el.NextRate.Text, el.NextName.Text = levelText, nextName
	Kit.setButton(el.UpBtn, buttonText, kind, false)
	for _, name in { "Power", "Cards", "Bar", "Leave" } do
		el[name].Visible = false
	end
	el.Upgrade.Visible, gui.Enabled = true, true
	come(el.UpgradeIn, 0, -1.4, 0.4)
	el.Timer.Set(1)
	el.Timer.Set(0, CARD_SECONDS)
	task.delay(CARD_SECONDS, function()
		if cardToken == tok then
			hideCard()
		end
	end)
end

return TunnelUI
