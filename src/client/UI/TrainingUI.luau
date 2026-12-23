--!nonstrict
-- TrainingUI (Day 14): the Flap Training screen. Day 19, "Gust Rush" (owner: "Remake the training mechanic to be more
-- cool and animated. Make it more rewarding instead of a skill bar"): the timing bar is gone and nothing here needs
-- LaunchUI any more. The hub HUD stays on round these pieces (skin: References/H_Lobby_UI_Lock/LOCK_GUIDE.md section 1,
-- item 3):
--   top centre     "POWER: 5,013" with the Wing Power icon hugging the number, and under it the Lift chip: the row's
--                  multiplier ("x1.4") and a bar to its next step
--   right of the   the GUST tube (TFA-24's segmented power tube): every paid flap raises it one of GaugeFlaps steps,
--   station        the prize over it is what the full tube pays, the stars beside it count the Mega Gusts toward the
--                  Jackpot Gust; and FLAP, the tube's pump: under it with a mouse, a thumb button beside it on touch
--                  (hold = repeat; a tap anywhere, Space and gamepad A flap too, TrainingClient)
--   middle         "+N" pops rising from the pinwheel, and the "MEGA GUST! +N POWER" / "JACKPOT GUST!" banner
--   top centre     the upgrade card (over the counter) when the next Tailwind level (the Training ladder, shown as
--                  Tailwind) becomes affordable, and again each time training starts: icon tile, "YOUR NEXT
--                  TAILWIND", the level's name, its Wing Power step, BUY with the price, an X and a gold timer bar; it
--                  leaves after 7.5 s
--   bottom centre  a red LEAVE over the NEXT bar (the cheapest Wing Workshop level the wing tier allows, and the Wing
--                  Power toward it) with WORKSHOP beside it (opens the Wing Workshop), the hint line over LEAVE
-- TrainingClient draws only what the server answered: this module holds no rule.
--   Mount(playerGui, { Leave = fn, Upgrade = fn, Workshop = fn, FlapDown = fn(src), FlapUp = fn(src) })  Show(on)  SetPower(n)
--   SetNext(label, have, need, before)
--   SetUpgrade(levelText, buttonText, kind, disabled, nextName)  Hint(text?)
--   SetRush(lift, step, gauge, stars, prize)  Gain(pay, heat, at)  Burst(jackpot, pay)

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local ShopConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("ShopConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local WindowScene = require(script.Parent:WaitForChild("WindowScene"))
local Figures = require(script.Parent:WaitForChild("Figures"))

local TrainingUI = {}

local C = UITheme.Colors
local T = ShopConfig.Training
local gui = nil
local el = {}
local shownPower = nil
local CARD_SECONDS = 7.5 -- the unlock card stays about this long
local cardFor = nil -- the level name the upgrade card last dropped in for (it drops in again only for a new one)
local cardToken = 0
local burstToken = 0
local rush = { Lift = 1, Gauge = 0, Stars = 0 } -- what SetRush last asked for
local gaugeHold, starHold = 0, 0 -- os.clock() until which a burst owns the tube / the stars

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
TrainingUI.fmt = fmt

-- the Wing Power of one flap: "0.5" at the first levels (the server carries the fractions over), whole from 10 up
local function fmtPay(n)
	n = tonumber(n) or 0
	if n < 9.95 then
		return (string.gsub(string.format("%.1f", n), "%.0$", ""))
	end
	return fmt(n + 0.5)
end

local POWER_TEXT = { Color3.fromRGB(150, 236, 255), Color3.fromRGB(40, 160, 250) } -- the counter, in our blue
local MEGA_TEXT = { Color3.fromRGB(205, 250, 255), Color3.fromRGB(45, 170, 255) }
local JACKPOT_TEXT = { Color3.fromRGB(255, 248, 160), Color3.fromRGB(255, 168, 30) }
local INK_BLUE = Color3.fromRGB(8, 14, 40) -- the outline of the big blue words
local TRACK = Color3.fromRGB(18, 20, 28) -- the tube's glass and the chip: the lock's charcoal
local RIM = Color3.fromRGB(104, 110, 130) -- the thin light rim on them
local STAR_ON, STAR_OFF = Color3.fromRGB(255, 214, 60), Color3.fromRGB(70, 74, 90)

local function powerText(n)
	return "POWER: " .. fmt(n)
end

local function reduced()
	return UITheme.Motion ~= nil and UITheme.Motion.reduced == true
end

-- an icon left of a centred label's text: the pair is centred as one, and follows the text's width
local function hug(label, icon)
	local function place()
		local p = label.Parent
		local pw = p and p.AbsoluteSize.X or 0
		if pw <= 0 then
			return
		end
		local tw, iw = UITheme.words(label).X / pw, icon.AbsoluteSize.X / pw
		local left = 0.5 - (tw + iw * 1.12) / 2
		icon.Position = UDim2.fromScale(left + iw / 2, icon.Position.Y.Scale)
		label.Position = UDim2.fromScale(left + iw * 1.12 + tw / 2, label.Position.Y.Scale)
	end
	UITheme.onWords(label, place)
	icon:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
	place()
end

local function strokeColor(inst, color)
	local s = inst:FindFirstChildOfClass("UIStroke")
	if s then
		s.Color = color
	end
end

local function layout()
	if not gui then
		return
	end
	local mt = UITheme.metrics(gui)
	local s = if mt.Touch then mt.Soft else 1
	local k = if mt.Touch then mt.M else 1
	local maxW = 0.92 * mt.W / mt.H -- widest a cluster may be, in height units
	-- counter: top centre, under the top bar
	local cs = if mt.Touch then math.min(s, 1.35) else 1
	el.Counter.Size = UDim2.fromScale(math.min(0.9 * cs, maxW), 0.15 * cs)
	el.Counter.Position = UDim2.fromScale(0.5, 0.095)
	-- upgrade card: top centre over the counter
	local uh = if mt.Touch then math.max(0.215 * s, 0.21 * k) else 0.215
	el.Upgrade.Size = UDim2.fromScale(math.min(if mt.Touch then 2.3 * uh else 0.56, maxW), uh)
	el.Upgrade.Position = UDim2.fromScale(0.5, 0.025)
	-- the GUST tube stands where the timing bar stood: right of the station in the shoulder shot (the pinwheel ends at
	-- 0.61 of the width) and of the upgrade card. FLAP is its pump: with a mouse a button under the tube; on touch a
	-- thumb button (85 px or more) in the jump button's corner, which is empty while training, with the tube beside it.
	-- Both stay under the HUD's right column (Overdrive and the Rested card reach down to 0.4) and clear of its Salute
	-- button, which shows over the jump button's place (0.54 .. 0.7 of the height on a phone).
	local gw, gh = 0.17 * s, if mt.Touch then 0.42 else 0.5
	local gx, gy = 0.72, 0.47
	if mt.Touch then
		local fs = 0.13 * k
		local fx = 1 - UITheme.ux(mt, 0.02 + fs / 2)
		gx, gy = fx - UITheme.ux(mt, fs / 2 + 0.04 + gw / 2), 0.64
		el.Flap.Size = UDim2.fromScale(fs, fs)
		el.Flap.Position = UDim2.fromScale(fx, 0.98 - fs / 2)
	else
		el.Flap.Size = UDim2.fromScale(gw, 0.11)
		el.Flap.Position = UDim2.fromScale(gx, 0.79)
	end
	el.Gust.Size = UDim2.fromScale(gw, gh)
	el.Gust.Position = UDim2.fromScale(gx, gy)
	-- inside it: the prize on top (a bigger share of the short touch tube), the tube under it, the stars up its side
	local ph = if mt.Touch then 0.16 else 0.1
	local th = 1 - ph - 0.02
	el.Prize.Size = UDim2.fromScale(1.3, ph)
	el.Prize.Position = UDim2.fromScale(0.5, ph / 2)
	el.Tube.Frame.Size = UDim2.fromScale(0.5, th)
	el.Tube.Frame.Position = UDim2.fromScale(0.3, 1 - th / 2)
	for i, star in el.Stars do
		star.Position = UDim2.fromScale(0.8, 1 - th * (i - 0.5) / #el.Stars)
	end
	-- what stands in the middle of the screen stops short of the tube (never under 0.3: a very narrow window)
	local midW = math.min(maxW, math.max(0.3, 2 * (gx - 0.5) * mt.W / mt.H - gw - 0.03))
	-- NEXT bar on the bottom edge with WORKSHOP right of it (board v2-07; the pair centred, clear of FLAP's corner on
	-- touch), LEAVE right over the bar (on touch over WORKSHOP, off the trainee's own Workshop and its mat), the hint over it
	local nh = 0.071 * s
	local nw = math.min(0.826 * s, maxW)
	local wh = if mt.Touch then math.max(nh, UITheme.TOUCH_PX / mt.H) else 0.075
	local ww = 3 * wh
	local nx = 0.5 - UITheme.ux(mt, 0.02 + ww) / 2
	if mt.Touch then -- WORKSHOP stays left of the GUST tube in FLAP's corner
		nx -= math.max(0, nx + UITheme.ux(mt, nw / 2 + 0.02 + ww) - (gx - UITheme.ux(mt, gw / 2 + 0.02)))
	end
	el.Next.Size = UDim2.fromScale(nw, nh)
	el.Next.Position = UDim2.fromScale(nx, 0.967)
	el.Workshop.Size = UDim2.fromScale(ww, wh)
	el.Workshop.Position = UDim2.fromScale(nx + UITheme.ux(mt, nw / 2 + 0.02 + ww / 2), 0.967 + (wh - nh) / 2)
	local lh = if mt.Touch then math.max(0.07 * k, UITheme.TOUCH_PX / mt.H) else 0.093 -- a full tap on short phones (20:9 drew 43 px)
	local leaveBottom = 0.967 - (if mt.Touch then (nh + wh) / 2 else nh) - 0.016
	el.Leave.Size = UDim2.fromScale(if mt.Touch then 2.8 * lh else 0.26, lh)
	el.Leave.Position = UDim2.fromScale(if mt.Touch then el.Workshop.Position.X.Scale else nx, leaveBottom)
	el.Hint.Size = UDim2.fromScale(math.min(0.9 * s, midW), 0.055 * s)
	el.Hint.Position = UDim2.fromScale(nx, if mt.Touch then 0.967 - nh - 0.016 else leaveBottom - lh - 0.02)
	-- the MEGA GUST! banner: between the counter and the hint
	el.Burst.Size = UDim2.fromScale(math.min(0.95 * s, midW), 0.19 * s)
	el.Burst.Position = UDim2.fromScale(0.5, if mt.Touch then 0.455 else 0.36)
	el.FloatSize = UDim2.fromScale(0.22 * s, 0.07 * s)
end

local function hideCard()
	cardToken += 1
	if el.Upgrade then
		el.Upgrade.Visible = false
		el.Counter.Visible = true
	end
end

-- the card drops in over the counter and leaves by itself after CARD_SECONDS (or on its X)
local function showCard()
	cardToken += 1
	local tok = cardToken
	el.Upgrade.Visible = true
	el.Counter.Visible = false
	UITheme.pop(el.Upgrade.Card, 0.7, 0.3) -- the card, not the cluster: pop restores a gui's first size, and layout resizes the cluster
	el.Timer.Set(1)
	el.Timer.Set(0, CARD_SECONDS)
	task.delay(CARD_SECONDS, function()
		if cardToken == tok then
			hideCard()
		end
	end)
end

-- the tube at the level SetRush last asked for: orange, gold, then lime near the top (TFA-24's tube, bottom to top)
local function paintGauge(seconds)
	local g = math.clamp(rush.Gauge, 0, 1)
	el.Tube.SetKind(if g < 0.4 then "Orange" elseif g < 0.8 then "Gold" else "Lime")
	el.Tube.Set(g, seconds)
end

-- the stars at the count SetRush last asked for; a star that just lit pops
local function paintStars(pop)
	for i, star in el.Stars do
		local on = i <= rush.Stars
		if on ~= (star:GetAttribute("On") == true) then
			star:SetAttribute("On", on)
			star.TextColor3 = if on then STAR_ON else STAR_OFF
			if on and pop and gui.Enabled then
				UITheme.pop(star, 0.3, 0.35)
			end
		end
	end
end

function TrainingUI.Mount(playerGui, cb)
	cb = cb or {}
	if gui and gui.Parent then
		return gui
	end
	gui = UITheme.screenGui(playerGui, "TrainingUI", 21) -- over the HUD (10): nothing here covers the screen, taps pass
	gui:ClearAllChildren()
	gui.Enabled = false

	-- counter: "POWER: 5,013" with the wing icon, the Lift chip under it
	local counter = UITheme.cluster(gui, "Counter", Vector2.new(0.5, 0), "pinned under the top edge (training counter)", 5)
	el.Counter = counter
	-- the pop scales this inner frame: UITheme.pop keeps a gui's first size, and the cluster's size changes with layout
	local inner = UITheme.frame(counter, { Name = "Inner", Transparency = 1, ZIndex = 5 })
	el.CounterInner = inner
	el.Power = UITheme.label(inner, { Name = "Power", Text = powerText(0), Size = UDim2.fromScale(1, 0.6), Position = UDim2.fromScale(0.5, 0.32), ZIndex = 6, Stroke = 0.13 })
	UITheme.gradient(el.Power, POWER_TEXT, 90)
	strokeColor(el.Power, INK_BLUE)
	local picon = UITheme.icon(inner, "icon_wingpower", { Name = "PowerIcon", Size = UDim2.fromScale(0.14, 0.52), Position = UDim2.fromScale(0.3, 0.32), ZIndex = 7 })
	hug(el.Power, picon)
	-- the Lift chip: a charcoal pill with a thin light rim, the multiplier on the left and the bar to its next step
	local chip = UITheme.pill(inner, { Name = "Chip", Color = TRACK, Size = UDim2.fromScale(0.27, 0.32), Position = UDim2.fromScale(0.5, 0.83), ZIndex = 6, Stroke = 0.06, Gloss = false })
	strokeColor(chip, RIM)
	el.Chip = chip
	el.Line = UITheme.label(chip, { Name = "Label", Text = "", Size = UDim2.fromScale(0.4, 0.78), Position = UDim2.fromScale(0.24, 0.5), ZIndex = 9, Stroke = 0.12 })
	el.ChipBar = UITheme.progressBar(chip, { Name = "Bar", Kind = "Cyan", Size = UDim2.fromScale(0.46, 0.4), Position = UDim2.fromScale(0.71, 0.5), ZIndex = 8, TrackColor = Color3.fromRGB(8, 9, 14), Stroke = 0.08 })
	chip.Visible = false

	-- the GUST tube. Layout sizes the cluster, the pops scale Inner, and the tube, prize and stars are placed in Inner.
	local gust = UITheme.cluster(gui, "Gust", nil, nil, 5)
	el.Gust = gust
	local gi = UITheme.frame(gust, { Name = "Inner", Transparency = 1, ZIndex = 5 })
	el.GustInner = gi
	el.Prize = UITheme.label(gi, { Name = "Prize", Text = "", Color = C.Cyan, Size = UDim2.fromScale(1.3, 0.1), Position = UDim2.fromScale(0.5, 0.05), ZIndex = 9, Stroke = 0.13 })
	el.Tube = UITheme.progressBar(gi, { Name = "Tube", Vertical = true, Kind = "Orange", Size = UDim2.fromScale(0.5, 0.88), Position = UDim2.fromScale(0.3, 0.56), ZIndex = 5, TrackColor = TRACK, Stroke = 0.05 })
	el.Tube.Gradient.Rotation = 0 -- lit from the left along its length, like a glass tube
	local track = el.Tube.Frame
	for i = 1, 4 do -- five segments of three flaps
		UITheme.frame(track, { Name = "Notch" .. i, Color = TRACK, Size = UDim2.fromScale(1, 0.014), Position = UDim2.fromScale(0.5, i / 5), ZIndex = 8 })
	end
	UITheme.corner(UITheme.frame(track, { Name = "Shine", Color = C.White, Transparency = 0.74, Size = UDim2.fromScale(0.15, 0.9), Position = UDim2.fromScale(0.25, 0.5), ZIndex = 9 }), 0.5)
	el.TubeFlash = UITheme.frame(track, { Name = "Flash", Color = C.White, Transparency = 1, ZIndex = 10 })
	UITheme.corner(el.TubeFlash, 0.5)
	el.Stars = {}
	for i = 1, T.JackpotEvery do
		el.Stars[i] = UITheme.label(gi, { Name = "Star" .. i, Text = "\u{2605}", Color = STAR_OFF, Size = UDim2.fromScale(0.36, 0.12), Position = UDim2.fromScale(0.8, 0.5), ZIndex = 7, Stroke = 0.1 })
	end

	-- FLAP: the button form of "tap anywhere". It reports the press (hold = repeat; TrainingClient ends the hold when the
	-- touch or the mouse button lets go). Layout sizes the cluster and the button fills it: the press motion keeps the
	-- size a button was made with.
	local flap = UITheme.cluster(gui, "Flap", nil, nil, 5)
	el.Flap = flap
	el.FlapBtn = UITheme.candyButton(flap, { Name = "FlapButton", Text = "FLAP", Kind = "Lime", Size = UDim2.fromScale(1, 1), Corner = 0.24, ZIndex = 8 })
	UITheme.icon(el.FlapBtn, "icon_wingpower", { Name = "Icon", Size = UDim2.fromScale(0.56, 0.48), Position = UDim2.fromScale(0.5, 0.29), ZIndex = 10 })
	local flapLabel = el.FlapBtn:FindFirstChild("Label")
	if flapLabel then -- under the icon, still on the button's face
		flapLabel.Position, flapLabel.Size = UDim2.fromScale(0.5, 0.67), UDim2.fromScale(0.86, 0.3)
	end
	el.FlapBtn.InputBegan:Connect(function(input)
		local t = input.UserInputType
		if cb.FlapDown and (t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch) then
			cb.FlapDown(if t == Enum.UserInputType.Touch then input else "Mouse")
		end
	end)
	if UITheme.QAActions and cb.FlapDown then -- Studio's QAPress seam ("TrainingUI.Flap.FlapButton"): one flap
		UITheme.QAActions[el.FlapBtn] = function()
			cb.FlapDown("QA")
			if cb.FlapUp then
				cb.FlapUp("QA")
			end
		end
	end

	-- the banner of a Mega Gust; gold with turning rays behind it on a Jackpot
	local burst = UITheme.cluster(gui, "Burst", nil, nil, 12)
	el.Burst = burst
	burst.Visible = false
	local bi = UITheme.frame(burst, { Name = "Inner", Transparency = 1, ZIndex = 12 })
	el.BurstInner = bi
	el.BurstRays = if UITheme.rays then UITheme.rays(bi, { Color = STAR_ON, Alpha = 0.34, Size = 2.4, Spin = 9, ZIndex = 12 }) else nil -- nil until ui_rays is uploaded
	el.BurstTitle = UITheme.label(bi, { Name = "Title", Text = "", Glint = true, Size = UDim2.fromScale(1, 0.6), Position = UDim2.fromScale(0.5, 0.32), ZIndex = 14, Stroke = 0.14 })
	el.BurstGrad = UITheme.gradient(el.BurstTitle, MEGA_TEXT, 90)
	strokeColor(el.BurstTitle, INK_BLUE)
	el.BurstSub = UITheme.label(bi, { Name = "Sub", Text = "", Size = UDim2.fromScale(1, 0.36), Position = UDim2.fromScale(0.5, 0.8), ZIndex = 14, Stroke = 0.14 })

	-- the upgrade card (skin lock: a straight charcoal panel with its thin rim, a striped header with the red X in it, a
	-- lime UPGRADE). Shown only while affordable.
	local up = UITheme.cluster(gui, "Upgrade", Vector2.new(0.5, 0), "pinned under the top edge (training upgrade card)", 6)
	el.Upgrade = up
	up.Visible = false
	local card = UITheme.panel(up, { Name = "Card", Size = UDim2.fromScale(1, 1), ZIndex = 6, Corner = 0.08, Pattern = false })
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
	el.Level = UITheme.label(card, { Name = "Level", Text = "", Color = C.Cyan, XAlign = Enum.TextXAlignment.Left, Size = UDim2.fromScale(0.4, 0.14), Position = UDim2.fromScale(0.41, 0.8), ZIndex = 7, Stroke = 0.12 })
	-- one size for mouse and touch (46 px tall on a 20:9 phone): the press motion keeps the size a button was made with
	el.UpBtn = UITheme.candyButton(card, { Name = "UpgradeButton", Text = "UPGRADE", Kind = "Lime", Size = UDim2.fromScale(0.34, 0.34), Position = UDim2.fromScale(0.8, 0.66), Corner = 0.3, ZIndex = 8, OnActivated = function()
		if cb.Upgrade then
			cb.Upgrade()
		end
	end })
	el.Timer = UITheme.progressBar(card, { Name = "Timer", Kind = "Gold", Size = UDim2.fromScale(0.94, 0.05), Position = UDim2.fromScale(0.5, 0.95), ZIndex = 8, TrackColor = Color3.fromRGB(40, 42, 54), Stroke = 0.04 })

	-- LEAVE (skin lock: red)
	local leave = UITheme.cluster(gui, "Leave", Vector2.new(0.5, 1), "pinned over the NEXT bar (training)", 5)
	el.Leave = leave
	el.LeaveBtn = UITheme.candyButton(leave, { Name = "LeaveButton", Text = "LEAVE", Kind = "Red", Size = UDim2.fromScale(1, 1), Corner = 0.3, ZIndex = 8, OnActivated = function()
		if cb.Leave then
			cb.Leave()
		end
	end })

	-- NEXT bar: "NEXT UPGRADE: GLIDE 3" left, "1.2K / 1.6K" right, gold as on board v2-07
	local nx = UITheme.cluster(gui, "Next", Vector2.new(0.5, 1), "pinned to the bottom edge (training NEXT bar)", 5)
	el.Next = nx
	-- Day 17 (owner: "the bar shouldnt have the black border"): Stroke 0, no black outline round the NEXT bar
	el.Bar = UITheme.progressBar(nx, { Name = "Bar", Kind = "Gold", Size = UDim2.fromScale(1, 1), Position = UDim2.fromScale(0.5, 0.5), ZIndex = 5, TrackColor = Color3.fromRGB(25, 52, 96), Stroke = 0 })
	el.NextLabel = UITheme.label(nx, { Name = "Label", Text = "", XAlign = Enum.TextXAlignment.Left, Size = UDim2.fromScale(0.62, 0.7), Position = UDim2.fromScale(0.34, 0.5), ZIndex = 9, Stroke = 0.12 })
	el.NextNum = UITheme.label(nx, { Name = "Num", Text = "", XAlign = Enum.TextXAlignment.Right, Size = UDim2.fromScale(0.34, 0.7), Position = UDim2.fromScale(0.81, 0.5), ZIndex = 9, Stroke = 0.12 })

	-- WORKSHOP beside the NEXT bar (board v2-07): the Wing Workshop screen
	local ws = UITheme.cluster(gui, "Workshop", Vector2.new(0.5, 1), "pinned to the bottom edge beside the NEXT bar (training)", 5)
	el.Workshop = ws
	el.WorkshopBtn = UITheme.candyButton(ws, { Name = "WorkshopButton", Text = "WORKSHOP", Kind = "Purple", Size = UDim2.fromScale(1, 1), Corner = 0.3, ZIndex = 8, OnActivated = function()
		if cb.Workshop then
			cb.Workshop()
		end
	end })

	-- the hint line
	local hint = UITheme.cluster(gui, "Hint", Vector2.new(0.5, 1), "pinned over the LEAVE button (training hint)", 5)
	el.Hint = hint
	el.HintText = UITheme.label(hint, { Name = "Text", Text = "", Size = UDim2.fromScale(1, 1), ZIndex = 6, Stroke = 0.16 })
	hint.Visible = false

	layout()
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(layout)
	return gui
end

function TrainingUI.Show(on)
	if gui then
		gui.Enabled = on == true
		hideCard()
		cardFor = nil -- each session opens with the card when the next level is affordable
		burstToken += 1 -- a banner that was up is over
		el.Burst.Visible = false
		gaugeHold, starHold = 0, 0
		if on then
			layout() -- the input mode may have changed since Mount (Studio device emulation flips TouchEnabled late)
			UITheme.pop(el.CounterInner, 0.7, 0.3)
			UITheme.pop(el.GustInner, 0.7, 0.3)
		end
	end
end

function TrainingUI.SetPower(n)
	if not gui then
		return
	end
	n = tonumber(n) or 0
	if shownPower and n > shownPower and gui.Enabled then
		UITheme.countTo(el.Power, shownPower, n, 0.35, { Format = powerText })
	else
		el.Power.Text = powerText(n)
	end
	shownPower = n
end

-- lift = the row's multiplier (1 .. LiftMax), step = share of the way to its next +0.1, gauge = share of the GUST tube,
-- stars = Mega Gusts toward the Jackpot, prize = Wing Power the next Mega Gust adds. All of it as the server counted it.
function TrainingUI.SetRush(lift, step, gauge, stars, prize)
	if not gui then
		return
	end
	lift = tonumber(lift) or 1
	local heat = math.clamp((lift - 1) / math.max(T.LiftMax - 1, 1e-9), 0, 1)
	local text = "x" .. (string.gsub(string.format("%.1f", lift), "%.0$", ""))
	if el.Line.Text ~= text then
		el.Line.Text = text
		el.Line.TextColor3 = C.White:Lerp(STAR_ON, heat) -- the multiplier warms to gold as it climbs
		el.ChipBar.SetKind(if heat >= 1 then "Gold" else "Cyan")
		if lift > rush.Lift and gui.Enabled then
			UITheme.pop(el.Chip, 0.75, 0.25) -- a step up
		end
	end
	el.Chip.Visible = true
	el.ChipBar.Set(if heat >= 1 then 1 else step, 0.12)
	rush.Lift, rush.Gauge, rush.Stars = lift, tonumber(gauge) or 0, tonumber(stars) or 0
	prize = tonumber(prize) or 0
	el.Prize.Text = if prize > 0 then "+" .. fmtPay(prize) else ""
	local now = os.clock()
	if now >= gaugeHold then
		paintGauge(0.12)
	end
	if now >= starHold then
		paintStars(true)
	end
end

-- levelText "+8/s > +16/s POWER"; buttonText "BUY $9K" / "$3.2K / $9K" / "MAXED" (Kit.trainUpgrade); kind "Lime" /
-- "Slate"; nextName "THERMAL".
-- The card shows only while the button is live (affordable).
function TrainingUI.SetUpgrade(levelText, buttonText, kind, disabled, nextName)
	if not gui then
		return
	end
	el.Level.Text = levelText or ""
	el.NextName.Text = nextName or ""
	local wasOff = el.UpBtn:GetAttribute("Disabled") == true
	Kit.setButton(el.UpBtn, buttonText, kind, disabled == true)
	el.UpBtn:SetAttribute("Disabled", disabled == true)
	if disabled == true then
		if el.Upgrade.Visible then
			hideCard()
		end
	elseif cardFor ~= nextName and gui.Enabled then
		cardFor = nextName
		showCard()
	elseif wasOff and el.Upgrade.Visible then
		UITheme.pop(el.UpBtn, 0.8, 0.3) -- it just became affordable
	end
end

-- a "+N" that rises from the pinwheel (at = its screen point) or from under the counter. heat (0 .. 1) = how far the
-- Lift is up: the pop grows and warms from cyan to gold with it.
function TrainingUI.Gain(pay, heat, at)
	if not gui or not gui.Enabled or (tonumber(pay) or 0) <= 0 then
		return
	end
	heat = math.clamp(tonumber(heat) or 0, 0, 1)
	local size = el.FloatSize or UDim2.fromScale(0.15, 0.05)
	local grow = 1 + 0.4 * heat
	local x, y = 0.5, 0.52
	local abs, size0 = gui.AbsolutePosition, gui.AbsoluteSize
	if typeof(at) == "Vector2" and size0.X > 0 and size0.Y > 0 then
		-- start under the counter, so the rise never runs into the Lift chip
		local floor = el.Counter.Position.Y.Scale + el.Counter.Size.Y.Scale + 0.2 -- 0.16 rise + half a pop
		x, y = math.clamp((at.X - abs.X) / size0.X, 0.1, 0.9), math.clamp((at.Y - abs.Y) / size0.Y, math.min(floor, 0.6), 0.8)
	end
	UITheme.floatUp(gui, { Text = "+" .. fmtPay(pay), Color = C.Cyan:Lerp(STAR_ON, heat), Size = UDim2.fromScale(size.X.Scale * grow, size.Y.Scale * grow), Position = UDim2.fromScale(x + (math.random() - 0.5) * 0.09, y), Rise = if typeof(at) == "Vector2" then 0.16 else nil, ZIndex = 20, Stroke = 0.12 })
end

-- a Mega Gust (jackpot = every JackpotEvery-th one of a visit) that paid `pay`: the banner slams in and fades, the tube
-- flashes full and falls to what the server counts now, and on a Jackpot every star lights before the row starts again
function TrainingUI.Burst(jackpot, pay)
	if not gui or not gui.Enabled then
		return
	end
	jackpot = jackpot == true
	burstToken += 1
	local tok = burstToken
	local pair = if jackpot then JACKPOT_TEXT else MEGA_TEXT
	el.BurstTitle.Text = if jackpot then "JACKPOT GUST!" else "MEGA GUST!"
	el.BurstGrad.Color = ColorSequence.new(pair[1], pair[2])
	el.BurstSub.Text = "+" .. fmtPay(pay) .. " POWER"
	el.BurstSub.TextColor3 = if jackpot then STAR_ON else C.Cyan
	for _, l in { el.BurstTitle, el.BurstSub } do
		l.TextTransparency = 0
		local st = l:FindFirstChildOfClass("UIStroke")
		if st then
			st.Transparency = 0
		end
	end
	if el.BurstRays then
		el.BurstRays.Visible = jackpot
		el.BurstRays.ImageTransparency = 0.66
	end
	el.Burst.Visible = true
	UITheme.pop(el.BurstInner, 0.45, 0.3)
	-- the tube
	local now = os.clock()
	gaugeHold = now + 0.22
	el.Tube.SetKind("Lime")
	el.Tube.Set(1, 0.06)
	if not reduced() then
		el.TubeFlash.BackgroundTransparency = 0.05
		TweenService:Create(el.TubeFlash, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 1 }):Play()
	end
	UITheme.pop(el.GustInner, 0.86, 0.3)
	task.delay(0.22, function()
		if burstToken == tok then
			paintGauge(0.25)
		end
	end)
	if jackpot then
		starHold = now + 1.1
		for _, star in el.Stars do
			star:SetAttribute("On", true)
			star.TextColor3 = STAR_ON
			UITheme.pop(star, 0.3, 0.4)
		end
		task.delay(1.1, function()
			if burstToken == tok then
				paintStars(false)
			end
		end)
	end
	task.delay(if jackpot then 1.5 else 0.85, function()
		if burstToken ~= tok then
			return
		end
		if reduced() then
			el.Burst.Visible = false
			return
		end
		local info = TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		for _, l in { el.BurstTitle, el.BurstSub } do
			TweenService:Create(l, info, { TextTransparency = 1 }):Play()
			local st = l:FindFirstChildOfClass("UIStroke")
			if st then
				TweenService:Create(st, info, { Transparency = 1 }):Play()
			end
		end
		if el.BurstRays then
			TweenService:Create(el.BurstRays, info, { ImageTransparency = 1 }):Play()
		end
		task.delay(0.32, function()
			if burstToken == tok then
				el.Burst.Visible = false
			end
		end)
	end)
end

function TrainingUI.Hint(text)
	if not el.Hint then
		return
	end
	el.Hint.Visible = text ~= nil and text ~= ""
	el.HintText.Text = text or ""
end

-- label "NEXT: +6% FLIGHT TIME"; have / need / before = Wing Power now, at the next step and at the step before it
function TrainingUI.SetNext(label, have, need, before)
	if not el.Bar then
		return
	end
	el.NextLabel.Text = label or ""
	if not need then
		el.NextNum.Text = ""
		el.Bar.Set(1)
		return
	end
	-- board v2-07: "1.2K / 1.6K" while saving up; once the Wing Power covers it, READY (a full bar reading "4M / 1.1K"
	-- looked like a bug)
	el.NextNum.Text = if have >= need then "READY!" else UITheme.fmtShort(have) .. " / " .. UITheme.fmtShort(math.ceil(need))
	el.Bar.Set(math.clamp((have - (before or 0)) / math.max(need - (before or 0), 1e-9), 0, 1), 0.25)
end

return TrainingUI
