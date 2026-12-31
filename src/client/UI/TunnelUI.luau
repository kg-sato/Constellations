--!nonstrict
-- TunnelUI (2026-12-22, owner: "Build it"; docs/superpowers/specs/2026-12-22-wind-tunnel-training-design.md): the screen of the
-- Wind Tunnel (Flight/WindTunnel). It took the place of the FLAP button, the tube and the NEXT bar of the old training screen; the
-- counter, the Lift chip, the pops, the gusts' banner and the upgrade card are that screen's. Remade 2026-12-23 (owner: "the training mode
-- doesnt take up enough space on the screen"): everything is larger, and the bar is a tube of coins in the finish of the launch bar.
--   foot         the road to the next section (2026-12-31, owner: "improve the skill tree and training upgrades to make more sense, be more streamline, and
--                easy to understand"; the design is qa/detail/ideas/IDEAS.md, section 4): a line says where to ("Next: Starlight Orbit"), the section's painting
--                stands at the end, and every step to it is a square: a tick for one that is done, a gate for a training level to come, wings for the next
--                pair out of the Wing Shop. The step he is on is the bar: blue Wing Power up to its price, or green money up to the next wings. When he can
--                pay it is a green button. Until then there were two bars and a card: 15 coins to a gust, and the price as a thin strip in a corner
--   top right    his Wing Power (the blue wing and the number, as in the HUD) and the X; under them the row's multiplier and a bar to its next step
--   for a moment "+N" at the player, a gust's banner, how much farther he flies after a buy, the section he reaches now and, on a first visit, the
--                hand that shows how to steer
-- Everything comes in by moving. Only the road's button and the X take a touch: a drag to steer may begin anywhere else.
-- TrainingClient draws here only what the server answered: this module holds no rule.
--   Mount(playerGui, { Leave = fn, Step = fn(state) })  Show(on)  Under(modal)  Top() -> where its foot begins  Power(n)  Row(lift, step)  Coin(at)
--   Road(r) -> did the price just come into reach      r = { Zone (its painting), Title, Done, ToGo = { "gate" | "wings", ... }, State, Have, Need }
--              State: "poor" (Wing Power short), "open" (Wing Power there), "save" (money for new wings short), "wings" (money there), "wear" (he owns
--              better ones than he wears), "done"; "asked" = as it is, the server has not answered yet
--   Bought()  Deny() = the bar's answer to a buy and to a press that buys nothing
--   Gain(pay, heat, at)  Burst(jackpot, pay)  Farther(studs, side = -1 left, 1 right)  Reach(zone, name)  Hint(on)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")
local TextChatService = game:GetService("TextChatService")
local TweenService = game:GetService("TweenService")
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local ShopConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("ShopConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local WindowScene = require(script.Parent:WaitForChild("WindowScene"))

local TunnelUI = {}

local C = UITheme.Colors
local WHITE = Color3.new(1, 1, 1)
local RGB = Color3.fromRGB
local COIN = "icon_train_coin"
local ROUND = 0.3 -- the coin bar's corners, of its height
local FLY = 0.32 -- seconds a caught coin flies to the bar
local MIDDLE = UDim2.fromScale(0.5, 0.5)
local BLUE, GREEN = { RGB(132, 226, 255), RGB(26, 132, 246) }, { RGB(178, 255, 96), RGB(74, 196, 22) } -- the step's bar: Wing Power, money
local SAY = { open = "FLY FARTHER!", wings = "NEW WINGS!", wear = "WEAR YOUR BEST!", done = "MAX!" } -- what the bar says as a button
local PAINT = Vector2.new(436, 436) -- the part of a section's painting that shows (it is 886 x 436)
local MOST_DONE, MOST_TOGO = 3, 4 -- squares
local POWER_TEXT = { Color3.fromRGB(150, 236, 255), Color3.fromRGB(40, 160, 250) } -- the counter, in our blue
local MEGA_TEXT = { Color3.fromRGB(205, 250, 255), Color3.fromRGB(45, 170, 255) }
local JACKPOT_TEXT = { Color3.fromRGB(255, 248, 160), Color3.fromRGB(255, 168, 30) }
local INK_BLUE = Color3.fromRGB(8, 14, 40) -- the outline of the big blue words
local GOLD = Color3.fromRGB(255, 214, 60)
local AWAKE = Color3.fromRGB(150, 255, 60) -- the light round the bar when it can be pressed

local gui = nil
local el = {}
local road = { State = "", Done = 0, ToGo = {} } -- what the foot shows
local shown = false -- a flight runs; the gui itself also steps aside for an open window
local shownPower, shownBar, shownLift = nil, 0, 1
local wantBar = 0 -- the bar rises when a coin arrives in it
local coins, flying = {}, 0 -- pictures of coins that wait, and how many are on their way
local burstToken, newToken, reachToken = 0, 0, 0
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
	return if n >= 1e6 then UITheme.fmtShort(n) else fmt(n) -- as short as the price it is saved for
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

-- the squares and the step's bar beside one another. The bar takes what the squares leave
local function layoutRoad()
	local W, rh, tile, H, y = el.RoadW, el.RoadRow, el.RoadTile, el.RoadH, el.RoadY
	local sq, gap = 0.9 * rh, 0.12 * rh
	local x = 0
	for i, q in el.Done do
		q.Visible = i <= math.min(road.Done, el.RoadTicks)
		if q.Visible then
			UITheme.placeU(q, W, H, x + sq / 2, y, sq, sq)
			x += sq + gap
		end
	end
	local right = W - tile - 1.6 * gap
	for i = MOST_TOGO, 1, -1 do
		local q, kind = el.ToGo[i], road.ToGo[i]
		q.Box.Visible = kind ~= nil
		if kind then
			q.Gate.Visible, q.Wings.Visible = kind == "gate", kind == "wings"
			UITheme.placeU(q.Box, W, H, right - sq / 2, y, sq, sq)
			right -= sq + gap
		end
	end
	local w = right - x
	UITheme.placeU(el.Step, W, H, x + w / 2, y, w, rh)
	UITheme.placeU(el.Title, W, H, (x + right) / 2, el.RoadTitle / 2, math.max(w, 0.5 * W), el.RoadTitle)
	UITheme.placeU(el.Goal.Box, W, H, W - tile / 2, H - tile / 2, tile, tile)
	el.StepWide = w / rh
	el.Head.Size = UDim2.fromScale(1.5 * rh / w, 1.5)
	el.Streak.Size, el.Rim.Size = UDim2.fromScale(1 - 0.39 * rh / w, 0.14), UDim2.fromScale(1 - 0.036 * rh / w, 0.964)
end

local function layout()
	local mt = UITheme.metrics(gui)
	local s = if mt.Touch then mt.Soft else 1
	local top = math.max(0.02, (tonumber(Players.LocalPlayer:GetAttribute("IslandBottom")) or 0) + 0.012)
	local phone, wide = mt.Touch and mt.Aspect > 1.9, mt.Aspect > 1.7
	local side = if phone then 0.01 else 0.02
	local least = UITheme.TOUCH_PX / mt.H -- on a low screen (a 16:9 phone) more than the shares below
	local chatRight = side
	if not phone then
		chatRight = select(2, chat(mt))
	end
	-- the counter and the X stand in the right upper corner
	local xs = math.max(if phone then 0.116 else 0.072, least)
	local high = math.max(0.02, if phone then 0.03 else top)
	el.Leave.Size, el.Leave.Position = UDim2.fromScale(xs, xs), UDim2.fromScale(1 - UITheme.ux(mt, side + xs / 2), high + xs / 2)
	local ph, pw = 1.72 * xs, if phone then 0.5 elseif wide then 0.42 else 0.36
	el.Power.Size, el.Power.Position = UDim2.fromScale(pw, ph), UDim2.fromScale(1 - UITheme.ux(mt, side + xs + 0.02 + pw / 2), high)
	el.Count.Size, el.Count.Position = UDim2.fromScale(0.8, 0.56), UDim2.fromScale(el.Count.Position.X.Scale, 0.29) -- (how far to the side: hug)
	el.PowerIcon.Size, el.PowerIcon.Position = UDim2.fromScale(0.62 * ph / pw, 0.62), UDim2.fromScale(el.PowerIcon.Position.X.Scale, 0.29)
	local lift = 0.36
	el.Chip.Size, el.ChipAt = UDim2.fromScale(math.min(5.4 * lift * ph / pw, 1), lift), UDim2.fromScale(0.5, 1 - lift / 2)
	el.Chip.Position = el.ChipAt
	-- the road: in the middle of the foot, on a phone a little above it: both lower corners stay free for thumbs
	local rh = if mt.Touch then math.max(0.104 * s, least) else 0.078
	local title = if mt.Touch then math.max(0.062 * s, 20 / mt.H) else 0.046
	local tile = 1.58 * rh
	local W = math.min(if phone then 1.62 elseif mt.Touch then 1.3 else 1.06, (if phone then 0.76 else 0.84) * mt.Aspect)
	local H = title + 0.1 * rh + (tile + rh) / 2
	H = math.max(H, tile)
	el.RoadTicks = if phone then 2 else MOST_DONE
	el.RoadW, el.RoadRow, el.RoadTile, el.RoadTitle, el.RoadH, el.RoadY = W, rh, tile, title, H, H - tile / 2
	el.Road.Size, el.Road.Position = UDim2.fromScale(W, H), UDim2.fromScale(0.5, (if mt.Touch then 0.965 else 0.975) - H / 2)
	el.CoinSize = UDim2.fromScale(1.1 * rh, 1.1 * rh)
	el.Shadow.Offset, el.Shadow.BlurRadius = UDim2.fromOffset(0, 0.06 * rh * mt.H), UDim.new(0, 0.05 * rh * mt.H)
	layoutRoad()
	-- a gust's banner: at the top between the chat and the counter; on a tablet, which has no room there, under the counter
	local under = high + ph + 0.015
	local left, right = (if phone then side else chatRight) + 0.03, mt.Aspect - side - xs - pw - 0.05
	local gh, fits = 0.2 * math.min(s, 1.2), right - left > 0.5
	local gw = math.min(if phone then 1.1 * s else 0.7, if fits then right - left else mt.Aspect - side - left)
	local mid = if fits then math.clamp(mt.Aspect / 2, left + gw / 2, right - gw / 2) else mt.Aspect - side - gw / 2
	el.Burst.Size, el.BurstAt = UDim2.fromScale(gw, gh), Vector2.new(UITheme.ux(mt, mid), (if fits then top else under) + gh / 2)
	-- how much farther he flies: at the side he is not on
	local nh = if phone then 0.26 else 0.2
	local nw = 2.3 * nh
	el.New.Size = UDim2.fromScale(nw, nh)
	el.NewAt = { [-1] = UDim2.fromScale(UITheme.ux(mt, side + 0.03 + nw / 2), 0.5), [1] = UDim2.fromScale(1 - UITheme.ux(mt, 0.05 + nw / 2), 0.5) }
	local rt = math.min(0.5, el.Road.Position.Y.Scale - H / 2 - high - 0.1) -- between the pill at the top and the foot
	el.ReachSize = UDim2.fromScale(1.8 * rt, rt)
	el.Reach.Size, el.Reach.Position = el.ReachSize, UDim2.fromScale(0.5, el.Road.Position.Y.Scale - H / 2 - 0.03 - rt / 2)
	el.Hand.Size, el.Hand.Position = UDim2.fromScale(0.62 * s, 0.13 * s), UDim2.fromScale(0.5, el.Road.Position.Y.Scale - H / 2 - 0.07 * s)
	el.FloatSize = UDim2.fromScale(0.22 * s, 0.07 * s)
	el.FloatFrom = UITheme.ux(mt, side + 0.13 * s)
end

-- a picture that is shown nowhere is not fetched: a dot of it that is all but clear, so that it is here when its place opens
local function keep(name)
	el.Kept = el.Kept or {}
	if not el.Kept[name] then
		local dot = Instance.new("ImageLabel")
		dot.Name, dot.Image = "Keep", UITheme.image(name) or ""
		dot.Size, dot.ImageTransparency, dot.BackgroundTransparency = UDim2.fromScale(0.002, 0.002), 0.98, 1
		dot.Position, dot.Parent = UDim2.fromScale(0.5, 0.5), el.Road
		el.Kept[name] = dot
	end
end

-- a section's painting with its sign, in a white frame
local function painting(parent, z)
	local box = UITheme.frame(parent, { Name = "Painting", Color = UITheme.Look.Edge, ZIndex = z })
	UITheme.aspect(box, 1)
	UITheme.corner(box, 0.2)
	local pic = Instance.new("ImageLabel")
	pic.Name, pic.BackgroundTransparency, pic.ZIndex, pic.ScaleType = "Sky", 1, z + 1, Enum.ScaleType.Stretch
	pic.AnchorPoint, pic.Position, pic.Size = Vector2.new(0.5, 0.5), MIDDLE, UDim2.fromScale(1, 1)
	pic.ImageRectSize, pic.ImageRectOffset = PAINT, Vector2.new(225, 0)
	pic.Parent = box
	UITheme.corner(pic, 0.2)
	UITheme.stroke(pic, 0.045, WHITE, Enum.ApplyStrokeMode.Border)
	local sign = Instance.new("ImageLabel")
	sign.Name, sign.BackgroundTransparency, sign.ZIndex, sign.ScaleType = "Sign", 1, z + 2, Enum.ScaleType.Fit
	sign.AnchorPoint, sign.Position, sign.Size = Vector2.new(0.5, 0.5), MIDDLE, UDim2.fromScale(0.8, 0.8)
	sign.Parent = box
	return { Box = box, Set = function(zone)
		pic.Image, sign.Image = UITheme.image(string.format("zone_sky_%02d", zone)) or "", UITheme.image(string.format("zone_%02d", zone)) or ""
	end }
end

local function buildRoad(cb)
	local inner, edge = part("Road", Vector2.new(0.5, 0.5), nil, 5), UITheme.Look.Edge
	el.Title = UITheme.label(inner, { Name = "Goal", Text = "", ZIndex = 9, Glow = true })
	el.Done, el.ToGo = {}, {}
	local function square(name, kind)
		local q = UITheme.frame(inner, { Name = name, Color = WHITE, ZIndex = 6, Visible = false })
		UITheme.corner(q, 0.24)
		UITheme.gradient(q, kind, 90)
		UITheme.outline(q, { Dark = edge, LightAlpha = 0.45 })
		return q
	end
	for i = 1, MOST_DONE do
		local q = square("Done" .. i, { RGB(190, 255, 70), RGB(92, 206, 12) })
		UITheme.icon(q, "icon_check", { Name = "Tick", Size = UDim2.fromScale(0.74, 0.74), ZIndex = 8 })
		el.Done[i] = q
	end
	for i = 1, MOST_TOGO do
		local q = square("Next" .. i, { RGB(78, 58, 156), RGB(46, 30, 104) })
		el.ToGo[i] = { Box = q, Gate = UITheme.icon(q, "icon_train_gate", { Name = "Gate", Size = UDim2.fromScale(0.84, 0.84), ZIndex = 8 }),
			Wings = UITheme.icon(q, "icon_wings", { Name = "Wings", Size = UDim2.fromScale(0.8, 0.8), ZIndex = 8 }) }
	end
	el.Goal = painting(inner, 8)
	-- the step he is on: a tube of night that fills
	local step = UITheme.frame(inner, { Name = "Step", Transparency = 1, ZIndex = 5 })
	el.Step = step
	local tube = UITheme.frame(step, { Name = "Tube", Color = RGB(44, 30, 96), ZIndex = 5 })
	UITheme.corner(tube, ROUND)
	UITheme.outline(tube, { Dark = edge, LightAlpha = 0 })
	el.Tube, el.Shadow = tube, Instance.new("UIShadow")
	el.Shadow.Color, el.Shadow.Transparency, el.Shadow.Parent = edge, 0.53, tube
	el.Fill = UITheme.frame(step, { Name = "Fill", Color = WHITE, Position = UDim2.fromScale(0, 0.5), ZIndex = 6, Anchor = Vector2.new(0, 0.5), AnchorReason = "the bar fills from its left end" })
	UITheme.corner(el.Fill, ROUND)
	el.FillColor = UITheme.gradient(el.Fill, BLUE, 90)
	el.Streak = UITheme.frame(step, { Name = "Streak", Color = WHITE, Transparency = 0.6, Position = UDim2.fromScale(0.5, 0.2), ZIndex = 9 })
	UITheme.corner(el.Streak, 0.5)
	el.Rim = UITheme.frame(step, { Name = "Rim", Transparency = 1, ZIndex = 10 })
	UITheme.corner(el.Rim, ROUND)
	local rim = UITheme.stroke(el.Rim, 0.037, WHITE, Enum.ApplyStrokeMode.Border)
	rim.BorderStrokePosition, rim.Transparency = Enum.BorderStrokePosition.Inner, 0.49
	el.Flash = WindowScene.Veil(step, WHITE, ROUND, 0, { 0, 1, 0.3, 0.45, 0.5, 0, 0.52, 1, 1, 1 }) -- a white front with a tail, which runs through it after a gust
	el.Flash.ZIndex, el.Flash.Visible = 11, false
	el.Head = UITheme.frame(step, { Name = "Head", Transparency = 1, ZIndex = 12 })
	el.HeadCoin = UITheme.icon(el.Head, COIN, { Name = "Coin", ZIndex = 12 })
	el.Sum = UITheme.label(step, { Name = "Sum", Text = "", Size = UDim2.fromScale(0.72, 0.6), Position = UDim2.fromScale(0.5, UITheme.LABEL_Y), ZIndex = 16, Glow = true })
	el.SumPower = UITheme.icon(step, "icon_wingpower", { Name = "SumPower", Size = UDim2.fromScale(0.2, 0.8), ZIndex = 16 })
	el.SumWings = UITheme.icon(step, "icon_wings", { Name = "SumWings", Size = UDim2.fromScale(0.2, 0.92), ZIndex = 16 })
	hug(el.Sum, el.SumPower)
	hug(el.Sum, el.SumWings)
	-- and the button it is when he can pay
	el.Button = UITheme.candyButton(step, { Name = "StepButton", Text = SAY.open, Kind = "Lime", TSR = true, Size = UDim2.fromScale(1, 1), Corner = ROUND, ZIndex = 18, OnActivated = function()
		cb.Step(road.State)
	end })
	el.ButtonGlow = Instance.new("UIShadow")
	el.ButtonGlow.Color, el.ButtonGlow.Transparency, el.ButtonGlow.Parent = AWAKE, 0.15, el.Button
	el.Sweep = WindowScene.Veil(el.Button, WHITE, ROUND, 20, { 0, 1, 0.4, 1, 0.5, 0.45, 0.6, 1, 1, 1 })
	el.Sweep.ZIndex, el.Sweep.UIGradient.Offset = 19, Vector2.new(-3, 0)
	Kit.slide(el.Sweep.UIGradient, 3.2, { Offset = Vector2.new(3, 0) })
	el.Button.Visible = false
	el.White = UITheme.frame(step, { Name = "White", Color = WHITE, Transparency = 1, ZIndex = 26 })
	UITheme.corner(el.White, ROUND)
end

function TunnelUI.Mount(playerGui, cb)
	if gui and gui.Parent then
		return gui
	end
	gui = UITheme.screenGui(playerGui, "TunnelUI", 21) -- over the HUD (10)
	gui:ClearAllChildren()
	gui.Enabled = false

	local power = part("Power", Vector2.new(0.5, 0), "pinned under the top bar, at the right (Wing Power)", 5)
	el.Count = UITheme.label(power, { Name = "Power", Text = powerText(0), ZIndex = 6, Stroke = 0.13, MaxText = 170, Glow = true, XAlign = Enum.TextXAlignment.Center })
	UITheme.gradient(el.Count, POWER_TEXT, 90)
	strokeColor(el.Count, INK_BLUE)
	el.PowerIcon = UITheme.icon(power, "icon_wingpower", { Name = "PowerIcon", ZIndex = 7 })
	hug(el.Count, el.PowerIcon)
	el.Chip = UITheme.pill(power, { Name = "Chip", Color = Color3.fromRGB(18, 20, 28), ZIndex = 6, Stroke = 0.06, Gloss = false })
	strokeColor(el.Chip, Color3.fromRGB(104, 110, 130)) -- the lock's thin light rim
	el.Lift = UITheme.label(el.Chip, { Name = "Label", Text = "x1", Size = UDim2.fromScale(0.34, 0.78), Position = UDim2.fromScale(0.36, 0.5), ZIndex = 9, Stroke = 0.12, Glow = true })
	UITheme.icon(el.Chip, COIN, { Name = "Coin", Size = UDim2.fromScale(0.16, 0.86), Position = UDim2.fromScale(0.11, 0.5), ZIndex = 9 })
	el.LiftBar = UITheme.progressBar(el.Chip, { Name = "Bar", Kind = "Cyan", Size = UDim2.fromScale(0.38, 0.4), Position = UDim2.fromScale(0.75, 0.5), ZIndex = 8, TrackColor = Color3.fromRGB(8, 9, 14), Stroke = 0.08 })

	buildRoad(cb)

	local leave = part("Leave", Vector2.new(0.5, 0.5), nil, 8)
	UITheme.closeX(leave, { Name = "LeaveButton", TSR = true, Size = UDim2.fromScale(1, 1), Position = MIDDLE, ZIndex = 8, OnActivated = cb.Leave })

	-- a gust's banner: gold with turning rays behind it when it is the golden one
	local burst = part("Burst", nil, nil, 4) -- it leaves behind the counter
	el.BurstRays = UITheme.rays(burst, { Color = C.Gold, Alpha = 0.34, Size = 2.4, Spin = 9, ZIndex = 12 })
	el.BurstTitle = UITheme.label(burst, { Name = "Title", Text = "", Glint = true, Size = UDim2.fromScale(1, 0.6), Position = UDim2.fromScale(0.5, 0.32), ZIndex = 14, Stroke = 0.14 })
	el.BurstGrad = UITheme.gradient(el.BurstTitle, MEGA_TEXT, 90)
	strokeColor(el.BurstTitle, INK_BLUE)
	el.BurstPay = UITheme.label(burst, { Name = "Sub", Text = "", Size = UDim2.fromScale(1, 0.36), Position = UDim2.fromScale(0.5, 0.8), ZIndex = 14, Stroke = 0.14, Glow = true })
	el.Burst.Visible = false

	-- after a buy: how much farther he flies now
	local new = part("New", nil, nil, 4)
	el.NewName = UITheme.label(new, { Name = "Name", Text = SAY.open, Size = UDim2.fromScale(1, 0.32), Position = UDim2.fromScale(0.5, 0.17), ZIndex = 14, Glow = true })
	el.NewLevel = UITheme.label(new, { Name = "Number", Text = "", Glint = true, Caps = true, Size = UDim2.fromScale(1, 0.62), Position = UDim2.fromScale(0.5, 0.66), ZIndex = 14 })
	el.New.Visible = false

	-- the last step of a road: the section he reaches now
	local reach = part("Reach", nil, nil, 24)
	el.ReachRays = UITheme.rays(reach, { Color = C.Gold, Alpha = 0.34, Size = 1.9, Spin = 9, ZIndex = 24 })
	el.ReachPic = painting(reach, 25)
	el.ReachPic.Box.Size, el.ReachPic.Box.Position = UDim2.fromScale(0.31, 0.56), UDim2.fromScale(0.5, 0.3)
	el.ReachSay = UITheme.label(reach, { Name = "Say", Text = "NOW YOU REACH", Size = UDim2.fromScale(1, 0.13), Position = UDim2.fromScale(0.5, 0.69), ZIndex = 28, Glow = true })
	el.ReachName = UITheme.label(reach, { Name = "Name", Text = "", Glint = true, Size = UDim2.fromScale(1, 0.24), Position = UDim2.fromScale(0.5, 0.87), ZIndex = 28 })
	el.Reach.Visible = false

	local hand = part("Hand", nil, nil, 20)
	el.HandIcon = UITheme.icon(hand, "qte_hand", { Name = "Icon", Size = UDim2.fromScale(0.5, 1), ZIndex = 20 })
	el.Hand.Visible = false

	layout()
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(layout)
	Players.LocalPlayer:GetAttributeChangedSignal("IslandBottom"):Connect(layout)
	return gui
end

-- the bar and the coin at its head go to a share of it
local function fill(share, seconds)
	shownBar = share
	local how = TweenInfo.new(if calm() then 0 else seconds, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(el.Fill, how, { Size = UDim2.fromScale(math.max(share, 0.6 / math.max(el.StepWide or 8, 1)), 1) }):Play() -- never narrower than its round ends
	TweenService:Create(el.Head, how, { Position = UDim2.fromScale(share, 0.5) }):Play()
end

function TunnelUI.Show(on)
	shown = on == true
	gui.Enabled = shown
	StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, not shown) -- on a PC Roblox's list of players opens over the counter's corner
	burstToken += 1
	newToken += 1
	reachToken += 1
	el.Burst.Visible, el.New.Visible, el.Reach.Visible = false, false, false
	TunnelUI.Hint(false)
	if on then
		layout() -- the input may have changed since Mount (Studio's device simulator does it late)
		come(el.PowerIn, 0, -2.5)
		come(el.LeaveIn, 0, -2.5, 0.5)
		come(el.RoadIn, 0, 2.2)
	end
end

-- where the foot begins, a share of the screen's height: he flies over it (Flight/WindTunnel Room)
function TunnelUI.Top()
	return el.Road.Position.Y.Scale - el.Road.Size.Y.Scale / 2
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

-- a caught coin's picture flies from the player into the bar, and the coin at the head of it hops
function TunnelUI.Coin(at)
	local size = gui.AbsoluteSize
	if calm() or not gui.Enabled or road.State ~= "poor" or typeof(at) ~= "Vector2" or size.X <= 0 or size.Y <= 0 then
		return
	end
	local c = table.remove(coins) or UITheme.icon(gui, COIN, { Name = "Coin", ZIndex = 19 })
	local from, to = at - gui.AbsolutePosition, el.Step.AbsolutePosition + el.Step.AbsoluteSize * Vector2.new(shownBar, 0.5) - gui.AbsolutePosition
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

-- the road changes: what stands at its end, its squares and the step he is on
function TunnelUI.Road(r)
	if r.State == "asked" then
		return false
	end
	local same = r.Done == road.Done and #r.ToGo == #road.ToGo and r.State == road.State
	for i, kind in r.ToGo do
		same = same and road.ToGo[i] == kind
	end
	if r.Zone ~= road.Zone then
		el.Goal.Set(r.Zone)
		keep("icon_train_gate")
		keep("icon_wings")
		keep("icon_check")
		for i = r.Zone + 1, r.Zone + 2 do
			keep(string.format("zone_%02d", i))
			keep(string.format("zone_sky_%02d", i))
		end
	end
	if r.Title ~= road.Title then
		el.Title.Text = r.Title
	end
	local was = road.State
	road = r
	local say, money = SAY[r.State], r.State == "save"
	if not same then
		el.Button.Visible, el.Sum.Visible = say ~= nil, say == nil
		el.Head.Visible, el.SumPower.Visible, el.SumWings.Visible = r.State == "poor", r.State == "poor", money
		el.Tube.Visible, el.Fill.Visible, el.Streak.Visible, el.Rim.Visible = say == nil, say == nil, say == nil, say == nil
		if say then
			UITheme.tsrPaint(el.Button, if r.State == "done" then "Gold" else "Lime")
			local l = el.Button:FindFirstChild("Label", true)
			if l then
				l.Text = say
			end
			el.ButtonGlow.Enabled, el.Sweep.Visible = r.State ~= "done", r.State ~= "done" and not calm()
			el.ButtonGlow.BlurRadius = UDim.new(0, 0.16 * el.Button.AbsoluteSize.Y)
		end
		el.FillColor.Color = ColorSequence.new(if money then GREEN[1] else BLUE[1], if money then GREEN[2] else BLUE[2])
		layoutRoad()
	end
	local news = false
	if say then
		wantBar = 1
		if was ~= r.State and gui.Enabled and r.State ~= "done" then
			news = true
			come(el.Button, 0, 0.25, 0.4) -- it can be paid now: it gives a hop
		end
	else
		local sign = if money then "$" else ""
		el.Sum.Text = sign .. UITheme.fmtShort(r.Have) .. " / " .. sign .. UITheme.fmtShort(r.Need)
		wantBar = math.clamp(r.Have / math.max(r.Need, 1), 0, 1)
		if was ~= r.State or wantBar < shownBar then
			fill(wantBar, 0.4)
		elseif flying == 0 and wantBar ~= shownBar then
			fill(wantBar, 0.14)
		end
	end
	return news
end

-- the bar's answer to a buy: a white flash, and feathers fly
function TunnelUI.Bought()
	local size = gui.AbsoluteSize
	if not gui.Enabled or calm() or size.X <= 0 or size.Y <= 0 then
		return
	end
	el.White.BackgroundTransparency = 0.1
	TweenService:Create(el.White, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 1 }):Play()
	local at = el.Step.AbsolutePosition + el.Step.AbsoluteSize / 2 - gui.AbsolutePosition
	Kit.feathers(gui, UDim2.fromScale(at.X / size.X, at.Y / size.Y), BLUE[1], 10, 18)
end
-- a press that buys nothing: the bar shakes its head
local shook = 0
function TunnelUI.Deny()
	if os.clock() - shook > 0.35 then -- a second one in the middle of the first would leave it beside its place
		shook = os.clock()
		UITheme.shake(el.RoadIn)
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
	el.BurstPay.Text = "+" .. fmtPay(pay)
	if road.State == "poor" and not calm() then -- the light of it runs through the bar as it jumps
		el.Flash.Visible, el.Flash.UIGradient.Offset = true, Vector2.new(-0.5, 0)
		local tw = TweenService:Create(el.Flash.UIGradient, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Offset = Vector2.new(1, 0) })
		tw.Completed:Once(function()
			el.Flash.Visible = false
		end)
		tw:Play()
	end
	el.BurstPay.TextColor3 = if jackpot then GOLD else C.Cyan
	if el.BurstRays then
		el.BurstRays.Visible = jackpot
	end
	local half, foot = el.Burst.Size.Y.Scale / 2, noticeFoot()
	local under = foot and el.BurstAt.Y + half > 0.3 -- it reaches down to where the notices stand (HUDController): under them, not on them
	el.Burst.Position = UDim2.fromScale(el.BurstAt.X, if under then math.clamp(foot + half, el.BurstAt.Y, math.max(el.BurstAt.Y, 0.56)) else el.BurstAt.Y)
	if el.Reach.Visible then
		return -- the section he reaches is the bigger news, and both stand there
	end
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

-- side = where he is not: -1 the left edge, 1 the right one. It comes from there and goes back. No studs (the world ends there) = faster, not farther
function TunnelUI.Farther(studs, side)
	newToken += 1
	local tok = newToken
	el.NewName.Text = if studs >= 1 then SAY.open else "FLY FASTER!"
	el.NewLevel.Text = if studs >= 1 then "+" .. fmt(studs) .. " m" else ""
	UITheme.gradText(el.NewLevel, "Gold")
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

-- the last step of the road: its painting jumps up large
function TunnelUI.Reach(zone, name)
	reachToken += 1
	local tok = reachToken
	el.ReachPic.Set(zone)
	el.ReachName.Text = string.upper(name) .. "!"
	UITheme.gradText(el.ReachName, "Gold")
	el.Burst.Visible = false
	el.Reach.Size, el.Reach.Visible = el.ReachSize, true
	come(el.ReachIn, 0, 1.4, 0.5)
	UITheme.pop(el.ReachPic.Box, 0.4, 0.5)
	task.delay(2.5, function()
		if reachToken == tok then
			TweenService:Create(el.Reach, TweenInfo.new(if calm() then 0 else 0.22, Enum.EasingStyle.Back, Enum.EasingDirection.In), { Size = UDim2.fromScale(0, 0) }):Play() -- it shrinks away: up there is the pill
			task.wait(0.24)
			if reachToken == tok then
				el.Reach.Visible = false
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

return TunnelUI
