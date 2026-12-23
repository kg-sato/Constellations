--!nonstrict
-- TunnelUI (2026-12-22, owner: "Build it"; docs/superpowers/specs/2026-12-22-wind-tunnel-training-design.md): the screen of the
-- Wind Tunnel (Flight/WindTunnel). It took the place of the FLAP button, the tube and the NEXT bar of the old training screen; the
-- counter, the Lift chip, the pops, the gusts' banner and the upgrade card are that screen's.
--   top centre   "POWER: 5,013" under the dynamic island, and under it the Lift chip: the row's multiplier and a bar to its next step.
--                On a phone both stand in the upper right corner: in the middle they hid the gates and their prices
--   left         three small tiles, one for each stat of the Workshop: its level, and its colour rising in it toward the price of the
--                next one; a full tile glows. A lock = the level waits for the next wing tier
--   foot         the bar the feathers fill, and LEAVE beside it
--   for a moment "+N" at the player, a gust's banner, a new level beside the player, the Tailwind upgrade card and, on a first
--                visit, the hand that shows how to steer
-- Everything comes in by moving. Only LEAVE and the card take a touch: a drag to steer may begin anywhere else.
-- TrainingClient draws here only what the server answered: this module holds no rule.
--   Mount(playerGui, { Leave = fn, Upgrade = fn })  Show(on)  Under(modal)  Power(n)  Row(lift, step)  Bar(n, need)
--   Stats(gates of TunnelRules, power) -> did one just come into reach  Gain(pay, heat, at)  Burst(jackpot, pay)
--   Level(stat, level)  Hint(on)  SetUpgrade(levelText, buttonText, kind, disabled, nextName)  HideUpgrade()
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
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
local NIGHT = Color3.fromRGB(20, 11, 52) -- the island's
local MIDDLE = UDim2.fromScale(0.5, 0.5)
local STAT = { -- as in the Workshop's window: button colours, icon, and the colour of its big number
	WingSize = { Kind = "Gold", Icon = "icon_wings", Text = "Gold" },
	TopSpeed = { Kind = "Red", Icon = "icon_speed", Text = "Red" },
	Glide = { Kind = "Sky", Icon = "icon_timer", Text = "Cyan" },
}
local POWER_TEXT = { Color3.fromRGB(150, 236, 255), Color3.fromRGB(40, 160, 250) } -- the counter, in our blue
local MEGA_TEXT = { Color3.fromRGB(205, 250, 255), Color3.fromRGB(45, 170, 255) }
local JACKPOT_TEXT = { Color3.fromRGB(255, 248, 160), Color3.fromRGB(255, 168, 30) }
local INK_BLUE = Color3.fromRGB(8, 14, 40) -- the outline of the big blue words
local GOLD = Color3.fromRGB(255, 214, 60)
local CHIP_AT = UDim2.fromScale(0.5, 0.83)
local CARD_SECONDS = 7.5 -- the upgrade card stays about this long

local gui = nil
local el = {}
local tiles = {}
local shown = false -- a flight runs; the gui itself also steps aside for an open window
local shownPower, shownBar, shownLift = nil, 0, 1
local cardFor = nil -- the level name the upgrade card last came for (it comes again only for a new one)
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

-- the Wing Power of one feather: "0.5" at the first levels (the server carries the fractions over), whole from 10 up
local function fmtPay(n)
	n = tonumber(n) or 0
	return if n < 9.95 then (string.gsub(string.format("%.1f", n), "%.0$", "")) else fmt(n + 0.5)
end

local function powerText(n)
	return "POWER: " .. fmt(n)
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

local function layout()
	local mt = UITheme.metrics(gui)
	local s = if mt.Touch then mt.Soft else 1
	local maxW = 0.92 * mt.W / mt.H -- widest a cluster may be, in height units
	local top = math.max(0.02, (tonumber(Players.LocalPlayer:GetAttribute("IslandBottom")) or 0) + 0.012)
	local corner = mt.Touch and mt.Aspect > 1.7
	local free = if corner then 0.5 * mt.Aspect - 0.335 else maxW -- beside the island, which is 0.6 wide at most
	local spot = if corner then UDim2.fromScale(1 - UITheme.ux(mt, free / 2 + 0.035), 0.03) else UDim2.fromScale(0.5, top)
	local ph = 0.15 * math.min(s, 1.35)
	el.Power.Size, el.Power.Position = UDim2.fromScale(math.min(6 * ph, free), ph), spot
	local uh = if mt.Touch then math.max(0.215 * s, 0.21 * mt.M) else 0.215
	el.Upgrade.Size, el.Upgrade.Position = UDim2.fromScale(math.min(if mt.Touch then 2.3 * uh else 0.56, free), uh), spot
	local d, gap = 0.112 * s, 0.024 * s
	local th = 3 * d + 2 * gap
	el.Tiles.Size, el.Tiles.Position = UDim2.fromScale(d, th), UDim2.fromScale(UITheme.ux(mt, 0.026), 0.5)
	for i, stat in WorkshopConfig.Stats do
		UITheme.placeU(tiles[stat].Slot, d, th, d / 2, d / 2 + (i - 1) * (d + gap), d, d)
	end
	-- the bar and LEAVE are one pair in the middle of the foot; both lower corners stay free for thumbs
	local lh = if mt.Touch then math.max(0.07 * mt.M, UITheme.TOUCH_PX / mt.H) else 0.085
	local lw, bw = 2.5 * lh, if mt.Touch then 0.62 * s else 0.8
	bw = math.min(bw, maxW - lw - 0.03)
	local y = 0.98 - lh / 2
	el.Bar.Size, el.Bar.Position = UDim2.fromScale(bw, 0.062 * s), UDim2.fromScale(0.5 - UITheme.ux(mt, lw + 0.03) / 2, y)
	el.Leave.Size, el.Leave.Position = UDim2.fromScale(lw, lh), UDim2.fromScale(0.5 + UITheme.ux(mt, bw + 0.03) / 2, y)
	el.Burst.Size, el.Burst.Position = UDim2.fromScale(math.min(1.1 * s, maxW), 0.2 * s), UDim2.fromScale(0.5, top + (if corner then 0 else ph) + 0.11 * s)
	el.BurstWay = if corner then 0 else 1.4 -- under the counter it comes from the side: from above the two would cross
	el.New.Size, el.New.Position = UDim2.fromScale(math.min(0.66 * s, 0.46 * mt.W / mt.H), 0.36 * s), UDim2.fromScale(0.73, if corner then 0.5 else 0.43)
	el.Hand.Size, el.Hand.Position = UDim2.fromScale(0.62 * s, 0.15 * s), UDim2.fromScale(0.5, y - lh / 2 - 0.1 * s)
	el.FloatSize = UDim2.fromScale(0.22 * s, 0.07 * s)
end

local function hideCard()
	cardToken += 1
	el.Upgrade.Visible = false
	el.Power.Visible = true
end
TunnelUI.HideUpgrade = hideCard -- it would stand before the gates' prices
-- the card comes down in the counter's place and leaves by itself (or on its X)
local function showCard()
	cardToken += 1
	local tok = cardToken
	el.Upgrade.Visible = true
	el.Power.Visible = false
	come(el.UpgradeIn, 0, -1.4, 0.4)
	el.Timer.Set(1)
	el.Timer.Set(0, CARD_SECONDS)
	task.delay(CARD_SECONDS, function()
		if cardToken == tok then
			hideCard()
		end
	end)
end

local function buildTile(inner, stat)
	local look, pal = STAT[stat], UITheme.tsrButtonPal(STAT[stat].Kind)
	local slot = UITheme.frame(inner, { Name = stat, Transparency = 1, ZIndex = 5 })
	local light = UITheme.glow(slot, MIDDLE, UDim2.fromScale(2, 2), pal[1], 0.85, 4)
	local f = UITheme.frame(slot, { Name = "Tile", Color = WHITE, ZIndex = 5 })
	UITheme.gradient(f, UITheme.HUD_TILE, 90).Color = UITheme.candySeq(UITheme.HUD_TILE)
	UITheme.corner(f, 0.22)
	UITheme.outline(f, { Dark = UITheme.Look.Edge, LightAlpha = 0.45, Own = 0.028, Min = 1.5 }) -- UITheme.hudTile's edge
	-- the stat's colour stands in the tile as high as the Wing Power reaches: a gradient that is clear above its middle, moved
	local fill = UITheme.frame(f, { Name = "Fill", Color = WHITE, ZIndex = 5 })
	UITheme.corner(fill, 0.22)
	local rise = UITheme.gradient(fill, { pal[1], pal[2] }, 90)
	rise.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, pal[1]), ColorSequenceKeypoint.new(0.5, pal[1]), ColorSequenceKeypoint.new(1, UITheme.shade(pal[2], -0.12)) })
	rise.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.499, 1), NumberSequenceKeypoint.new(0.5, 0), NumberSequenceKeypoint.new(1, 0) })
	rise.Offset = Vector2.new(0, 0.5)
	local icon = UITheme.icon(f, look.Icon, { Name = "Icon", Size = UDim2.fromScale(0.78, 0.78), Position = UDim2.fromScale(0.5, 0.4), ZIndex = 6 })
	local lock = UITheme.icon(f, "icon_lock", { Name = "Lock", Size = UDim2.fromScale(0.44, 0.44), Position = UDim2.fromScale(0.84, 0.2), ZIndex = 10 })
	local level = UITheme.label(f, { Name = "Level", Text = "", Size = UDim2.fromScale(0.96, 0.28), Position = UDim2.fromScale(0.5, 0.79), ZIndex = 11, Glow = true })
	tiles[stat] = { Slot = slot, Tile = f, Light = light, Rise = rise, Icon = icon, Lock = lock, Level = level, Fill = -1, Open = false }
	light.Visible, lock.Visible = false, false
end

function TunnelUI.Mount(playerGui, cb)
	if gui and gui.Parent then
		return gui
	end
	gui = UITheme.screenGui(playerGui, "TunnelUI", 21) -- over the HUD (10)
	gui:ClearAllChildren()
	gui.Enabled = false

	local power = part("Power", Vector2.new(0.5, 0), "pinned under the dynamic island (Wing Power)", 5)
	el.Count = UITheme.label(power, { Name = "Power", Text = powerText(0), Size = UDim2.fromScale(0.84, 0.6), Position = UDim2.fromScale(0.5, 0.32), ZIndex = 6, Stroke = 0.13, Glow = true }) -- the icon needs the rest
	UITheme.gradient(el.Count, POWER_TEXT, 90)
	strokeColor(el.Count, INK_BLUE)
	hug(el.Count, UITheme.icon(power, "icon_wingpower", { Name = "PowerIcon", Size = UDim2.fromScale(0.14, 0.52), Position = UDim2.fromScale(0.3, 0.32), ZIndex = 7 }))
	el.Chip = UITheme.pill(power, { Name = "Chip", Color = Color3.fromRGB(18, 20, 28), Size = UDim2.fromScale(0.27, 0.32), Position = CHIP_AT, ZIndex = 6, Stroke = 0.06, Gloss = false })
	strokeColor(el.Chip, Color3.fromRGB(104, 110, 130)) -- the lock's thin light rim
	el.Lift = UITheme.label(el.Chip, { Name = "Label", Text = "x1", Size = UDim2.fromScale(0.4, 0.78), Position = UDim2.fromScale(0.24, 0.5), ZIndex = 9, Stroke = 0.12, Glow = true })
	el.LiftBar = UITheme.progressBar(el.Chip, { Name = "Bar", Kind = "Cyan", Size = UDim2.fromScale(0.46, 0.4), Position = UDim2.fromScale(0.71, 0.5), ZIndex = 8, TrackColor = Color3.fromRGB(8, 9, 14), Stroke = 0.08 })

	local left = part("Tiles", Vector2.new(0, 0.5), "pinned to the left safe edge (upgrade tiles)", 4)
	for _, stat in WorkshopConfig.Stats do
		buildTile(left, stat)
	end

	local bar = part("Bar", Vector2.new(0.5, 0.5), nil, 5)
	local pill = UITheme.frame(bar, { Name = "Pill", Color = NIGHT, Transparency = 0.08, ZIndex = 5 })
	UITheme.corner(pill, 0.5)
	el.Fill = UITheme.progressBar(pill, { Name = "Feathers", Kind = "Gold", Size = UDim2.fromScale(0.975, 0.66), ZIndex = 6, TrackColor = Color3.fromRGB(44, 30, 96), Stroke = 0 })
	el.Flash = UITheme.frame(el.Fill.Frame, { Name = "Flash", Color = WHITE, Transparency = 1, ZIndex = 9 })
	UITheme.corner(el.Flash, 0.5)
	el.BarIcon = UITheme.icon(bar, "icon_wingpower", { Name = "Icon", Size = UDim2.fromScale(0.2, 1.75), Position = UDim2.fromScale(0.005, 0.48), ZIndex = 10 })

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

	-- a new level, beside the player: the stat's name over its number
	local new = part("New", nil, nil, 13)
	el.NewName = UITheme.label(new, { Name = "Name", Text = "", Size = UDim2.fromScale(1, 0.27), Position = UDim2.fromScale(0.5, 0.14), ZIndex = 14, Glow = true })
	el.NewLevel = UITheme.label(new, { Name = "Number", Text = "", Glint = true, Size = UDim2.fromScale(1, 0.7), Position = UDim2.fromScale(0.5, 0.64), ZIndex = 14 })
	el.New.Visible = false

	local hand = part("Hand", nil, nil, 20)
	el.HandIcon = UITheme.icon(hand, "qte_hand", { Name = "Icon", Size = UDim2.fromScale(0.5, 1), ZIndex = 20 })
	el.Hand.Visible = false

	-- the Tailwind upgrade card of the old training screen: it shows only while the next level can be paid
	local card = UITheme.panel(part("Upgrade", Vector2.new(0.5, 0), "pinned under the dynamic island (training upgrade card)", 6), { Name = "Card", Size = UDim2.fromScale(1, 1), ZIndex = 6, Corner = 0.08, Pattern = false })
	el.Upgrade.Visible = false
	WindowScene.Mount(card, "Workshop", 0.08) -- the forge this upgrade comes from
	WindowScene.Veil(card, Color3.fromRGB(20, 10, 24), 0.08, 90, { 0, 0.4, 1, 0.5 })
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

function TunnelUI.Show(on)
	shown = on == true
	gui.Enabled = shown
	hideCard()
	cardFor = nil -- each visit opens with the card while the next level can be paid
	burstToken += 1
	newToken += 1
	el.Burst.Visible, el.New.Visible = false, false
	TunnelUI.Hint(false)
	if on then
		layout() -- the input may have changed since Mount (Studio's device simulator does it late)
		come(el.PowerIn, 0, -2)
		come(el.TilesIn, -2, 0)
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
			come(el.Chip, 0, 0.3, 0.3, CHIP_AT) -- a step up: the chip hops
		end
		shownLift = lift
	end
end

-- the feathers in the bar: what the server counted and what is still on its way there. It warms from orange over gold to lime as the
-- tube did; when it is full and starts again it flashes
function TunnelUI.Bar(n, need)
	local share = math.clamp(n / need, 0, 1)
	if share ~= shownBar then
		el.Fill.SetKind(if share < 0.4 then "Orange" elseif share < 0.8 then "Gold" else "Lime")
	end
	if share < shownBar - 0.5 then
		el.Fill.Set(1)
		if not calm() then
			el.Flash.BackgroundTransparency = 0
			TweenService:Create(el.Flash, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 1 }):Play()
		end
		el.Fill.Set(share, 0.4)
	elseif share ~= shownBar then
		el.Fill.Set(share, if share > shownBar then 0.14 else 0.3)
		if share < shownBar and not calm() then -- a storm cloud blew some away: the bar shakes
			el.BarIn.Position = UDim2.fromScale(0.485, 0.5)
			TweenService:Create(el.BarIn, TweenInfo.new(0.5, Enum.EasingStyle.Elastic, Enum.EasingDirection.Out), { Position = MIDDLE }):Play()
		end
	end
	shownBar = share
end

function TunnelUI.Stats(gates, power)
	local news = false
	for _, g in gates do
		local t = tiles[g.Stat]
		local open = g.State == "open"
		local share = if g.State == "poor" then math.clamp(power / g.Cost, 0, 0.97) elseif g.State == "tier" then 0 else 1
		if math.abs(share - t.Fill) > 0.004 or (share == 1) ~= (t.Fill == 1) then
			t.Fill = share
			TweenService:Create(t.Rise, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Offset = Vector2.new(0, 0.5 - share) }):Play()
		end
		t.Level.Text = "LV " .. (g.Level - 1)
		t.Lock.Visible = g.State == "tier"
		if open ~= t.Open then
			t.Open, t.Light.Visible = open, open
			if open and gui.Enabled then
				news = true
				come(t.Tile, 0.45, 0, 0.5) -- it can be paid now: the tile gives a jump
			end
		end
	end
	return news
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
		Position = UDim2.fromScale(math.clamp(x + (math.random() - 0.5) * 0.09, 0.1, 0.9), math.clamp(y - 0.12, 0.34, 0.8)), Rise = 0.14, ZIndex = 3, Stroke = 0.13 }):SetAttribute("SculptGlow", true) -- behind a gust's banner, which it crossed out
end

function TunnelUI.Burst(jackpot, pay)
	burstToken += 1
	local tok = burstToken
	local pair = if jackpot then JACKPOT_TEXT else MEGA_TEXT
	el.BurstTitle.Text = if jackpot then "JACKPOT GUST!" else "MEGA GUST!"
	el.BurstGrad.Color = ColorSequence.new(pair[1], pair[2])
	el.BurstPay.Text = "+" .. fmtPay(pay) .. " POWER"
	el.BurstPay.TextColor3 = if jackpot then GOLD else C.Cyan
	if el.BurstRays then
		el.BurstRays.Visible = jackpot
	end
	el.Burst.Visible = true
	come(el.BurstIn, el.BurstWay, if el.BurstWay == 0 then -1.3 else 0, 0.35)
	task.delay(if jackpot then 1.7 else 1.05, function()
		if burstToken == tok then
			go(el.BurstIn, -el.BurstWay, if el.BurstWay == 0 then -2.4 else 0)
			task.wait(0.26)
			if burstToken == tok then
				el.Burst.Visible = false
			end
		end
	end)
end

function TunnelUI.Level(stat, level)
	newToken += 1
	local tok = newToken
	el.NewName.Text = string.upper(WorkshopConfig.Names[stat])
	el.NewLevel.Text = tostring(level)
	UITheme.gradText(el.NewLevel, STAT[stat].Text)
	el.New.Visible = true
	come(el.NewIn, 1.4, 0, 0.45)
	task.delay(1.3, function()
		if newToken == tok then
			go(el.NewIn, 1.6, 0, 0.28)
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

-- levelText "+8/s > +16/s POWER"; buttonText "BUY $9K" / "$3.2K / $9K" / "MAXED" and kind "Lime" / "Slate" (Kit.trainUpgrade);
-- nextName "THERMAL"
function TunnelUI.SetUpgrade(levelText, buttonText, kind, disabled, nextName)
	el.NextRate.Text = levelText or ""
	el.NextName.Text = nextName or ""
	Kit.setButton(el.UpBtn, buttonText, kind, disabled == true)
	if disabled == true then
		if el.Upgrade.Visible then
			hideCard()
		end
	elseif cardFor ~= nextName and gui.Enabled then
		cardFor = nextName
		showCard()
	end
end

return TunnelUI
