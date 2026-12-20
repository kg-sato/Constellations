--!nocheck
-- WorkshopScreen (Wing Workshop; board qa/canvas/9-training/v2-01-workshop-screen.html, spec
-- docs/superpowers/specs/2026-12-19-wing-workshop-design.md): Wing Power buys the wings' three stats here.
--   top bar          the Wing Power balance between the title and the X (it counts down on a buy)
--   three cards      thick cards (Kit.card3D) that land one after another: the stat in its colour, LV n / cap with 12
--                    pips (lit, open up to the cap, dark past it), the value now > next and what else it gives, the
--                    price, and UPGRADE (hovering it pulses the next pip); NEED X MORE when short, a lock and LOCKED
--                    UNTIL TIER N at the cap (a tap names the wings that raise it), MAXED at 12. A phone's short card
--                    puts the price on the button and keeps every line 12 px or more.
--   the effect track a thick strip under them: the five effects at the total of the levels (WorkshopConfig.Effects,
--                    counted to the cap as Flight/WorkshopFx does): a tap switches an unlocked one off or on; over the
--                    next locked one, the levels it still needs
--   the live card    beside the window (api.Side), turned 2 degrees: a hole in the window onto the pen's real wing
--                    stand with the player beside it acting (Cine/WorkshopBeat.Live, ScreenManager api.Hole), the
--                    wings' name and size under it; away from the own station, the own wings flapping in a viewport
-- Opened by the station's Upgrade prompt (WorldBillboards) and the training screen's WORKSHOP button (args.Train: the
-- window left training, and training starts again when the player closes it). A buy plays the upgrade beat at the
-- station (Cine/WorkshopBeat) when it may: the window slides aside, the scene closes it and opens it again with
-- args.Return; Reduced Motion, a repeat of the same stat within 25 s or a refused scene play the buy here instead: the
-- card's value flips, its new pip glows and the pill counts down.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig"))
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local WorkshopScreen = {}
-- board v2-01: the window about two thirds of the screen wide, the live frame beside it as tall as the window
WorkshopScreen.Window = { Look = "TSR", Size = { 0.64, 0.66 }, Side = { Aspect = 0.58 } }

local C = UITheme.Colors
local MAX = WorkshopConfig.MaxLevel
local STATS = WorkshopConfig.Stats
local STAT = { -- the card's colour (a UITheme.TSRButton kind), its icon and the line under the value
	WingSize = { Kind = "Gold", Icon = "icon_wings" },
	TopSpeed = { Kind = "Red", Icon = "icon_speed", Sub = "longer speed lines" },
	Glide = { Kind = "Sky", Icon = "icon_timer", Sub = "at 0 stamina" },
}
local PIP_ON, PIP_OPEN, PIP_LOCK = Color3.fromRGB(255, 208, 46), Color3.fromRGB(66, 34, 140), Color3.fromRGB(30, 14, 66)
local NEXT_HEX = "#61FF00" -- the next value in TSR's money lime (Kit.TEXT.Cash)
local S3 = Kit.CARD3D
local YAW, PITCH = 0.3, math.rad(-6) -- the wing shop's view of a wing (ScreenKit frameTight)

local function beatModule()
	local ok, m = pcall(function()
		return require(script.Parent.Parent:WaitForChild("Cine", 2):WaitForChild("WorkshopBeat", 2))
	end)
	return if ok and type(m) == "table" and type(m.Allowed) == "function" then m else nil
end

-- the line under a card's value, for its next level
local function subText(stat, nextLv)
	if stat == "WingSize" then
		return string.format("+%.1f %% stamina", WorkshopConfig.Value("WingSize", nextLv).StaminaPct)
	end
	return STAT[stat].Sub
end

-- the levels the stats fly at: each counted to the cap of the equipped tier (a lower tier equipped later)
local function state()
	local lp = Players.LocalPlayer
	local tier = math.clamp(Kit.Num("EquippedWingTier", 1), 1, #WingsConfig.List)
	local cap = WorkshopConfig.Cap(tier)
	local lv = WorkshopConfig.Levels(lp:GetAttribute("Workshop"))
	local total = 0
	for _, s in STATS do
		total += math.min(lv[s], cap)
	end
	return lv, tier, cap, total
end

-- where the bar's fill reaches for a total: the medallions stand evenly at 0.1, 0.3 .. 0.9 of the bar, so the fill runs
-- in steps between their levels
local function fillAt(total)
	local prev, x = 0, 0
	for i, e in WorkshopConfig.Effects do
		local at = 0.2 * i - 0.1
		if total < e.At then
			return x + (at - x) * (total - prev) / (e.At - prev)
		end
		prev, x = e.At, at
	end
	return 1
end

-- the own wings at `scale` in a viewport, flapping, the camera set for the largest size so a bigger one shows
local function showWings(vf, tier, scale, aspect)
	vf:ClearAllChildren()
	local def = WingsConfig.List[tier]
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local folder = assets and assets:FindFirstChild("Wings")
	local src = def and folder and folder:FindFirstChild(def.Id)
	if not (src and src:IsA("Model")) then
		return Kit.wingPicture(vf, tier, aspect)
	end
	local model = src:Clone()
	model:PivotTo(CFrame.new())
	local _, size = model:GetBoundingBox()
	if scale ~= 1 then
		model:ScaleTo(model:GetScale() * scale)
	end
	local cf = model:GetBoundingBox()
	model.Parent = vf
	local cam = Instance.new("Camera")
	cam.FieldOfView = 30
	cam.Parent = vf
	vf.CurrentCamera = cam
	local big = size * (WorkshopConfig.Value("WingSize", MAX).Scale or 1)
	local dist = Kit.fitDistance(big, YAW, PITCH, aspect, 30) * 1.04
	cam.CFrame = CFrame.new(cf.Position) * CFrame.Angles(0, YAW, 0) * CFrame.Angles(PITCH, 0, 0) * CFrame.new(0, 0, dist)
	return Kit.flapWings(vf, model)
end

function WorkshopScreen.Build(body, args, api)
	local d = api.Dims
	args = if type(args) == "table" then args else {}
	local lp = Players.LocalPlayer
	local bag = Kit.bag()
	local alive = true
	bag.add(function()
		alive = false
	end)
	local Beat = beatModule()
	local zb = body.ZIndex + 1

	------------------------------------------------------------------------------------------------ the balance
	local tabs = d.TabsArea
	local pw = math.min(1, d.Tabs.H * 3.4 / math.max(d.Tabs.W, 1))
	local pill = Kit.slab(tabs, { Name = "Power", Rect = { 0.5, 0.5, pw, 0.86 }, Pair = Kit.TSR.Well, Foot = false, Corner = 0.5, ZIndex = tabs.ZIndex + 1 })
	UITheme.icon(pill, "icon_wingpower", { Name = "Icon", Size = UDim2.fromScale(0.3, 0.9), Position = UDim2.fromScale(0.17, 0.5), ZIndex = pill.ZIndex + 2 })
	local power = Kit.textStyle(Kit.text(pill, { Name = "Count", Rect = { 0.6, 0.5, 0.64, 0.68 }, ZIndex = pill.ZIndex + 2, Stroke = 0.12 }), "Name")
	local shownPower = Kit.Num("WingPower", 0)
	power.Text = UITheme.fmtShort(shownPower)

	------------------------------------------------------------------------------------------------ the cards
	-- board v2-01: three thick straight cards (Kit.card3D; the face is S3.W x S3.H of each card) over a thick effect strip
	local calm = UITheme.Motion and UITheme.Motion.reduced
	-- back from the upgrade beat the window only slides back and the new pip glows (board v2-02): no entrance again
	local entrance = not calm and type(args.Return) ~= "table"
	local trackH = math.max(0.19, (d.T + 0.075) / S3.H) -- the strip's face keeps a full tap on each medallion
	local cardsH = 1 - trackH - 0.02
	local faceW, faceH = d.W / 3 * S3.W, cardsH * d.H * S3.H -- a card's face in px
	local bh = math.max(0.15, d.T * d.H / faceH) -- the button's share of the face: a full tap on phones
	-- a phone's short card: no icon plate and no price pill (the price rides on the button), the words bigger
	local compact = bh > 0.25
	local btnAspect = (if compact then 0.9 else 0.88) * faceW / (bh * faceH)
	local cards, press, hover = {}, nil, nil
	for i, stat in STATS do
		local look = STAT[stat]
		local pal = UITheme.tsrButtonPal(look.Kind)
		local card = Kit.card3D(body, { Name = "Card" .. stat, Rect = { (2 * i - 1) / 6, cardsH / 2, 1 / 3, cardsH }, Aspect = (d.W / 3) / (cardsH * d.H), Tilt = 0, ZIndex = zb })
		card.Paint(Kit.slabSeq(Kit.TSR.Box, false), UITheme.Look.Wall)
		local face, cz = card.Face, 3
		local band = Kit.slab(face, { Name = "Band", Rect = if compact then { 0.5, 0.07, 0.9, 0.11 } else { 0.5, 0.075, 0.9, 0.1 }, Pair = { pal[1], pal[2] }, Foot = false, Corner = 0.3, ZIndex = cz })
		local name = Kit.textStyle(Kit.text(band, { Name = "Name", Text = string.upper(WorkshopConfig.Names[stat]), Rect = { 0.5, 0.5, 0.9, 0.74 }, ZIndex = band.ZIndex + 2, Stroke = 0.12 }), "Name")
		name:FindFirstChildOfClass("UIStroke").Color = pal[3] -- TSR: a word on a colour is outlined in that colour's edge
		if not compact then
			local plate = Kit.slab(face, { Name = "IconPlate", Rect = { 0.5, 0.205, 0.34, 0.13 }, Pair = Kit.TSR.Well, Foot = false, Corner = 0.3, ZIndex = cz })
			UITheme.icon(plate, look.Icon, { Name = "Icon", Size = UDim2.fromScale(0.9, 0.86), ZIndex = plate.ZIndex + 2 })
		end
		local level = Kit.textStyle(Kit.text(face, { Name = "Level", Rect = if compact then { 0.5, 0.185, 0.86, 0.09 } else { 0.5, 0.315, 0.86, 0.075 }, ZIndex = cz, Stroke = 0.12 }), "Name")
		local row = Kit.box(face, "Pips", { 0.5, if compact then 0.255 else 0.385, 0.86, 0.036 }, cz)
		local pips = {}
		for k = 1, MAX do
			local p = UITheme.frame(row, { Name = "Pip" .. k, Size = UDim2.fromScale(0.07, 1), Position = UDim2.fromScale((k - 0.5) / MAX, 0.5), Color = PIP_OPEN, ZIndex = cz + 1 })
			UITheme.aspect(p, 1)
			UITheme.corner(p, 0.5)
			pips[k] = p
		end
		local well = Kit.slab(face, { Name = "Values", Rect = if compact then { 0.5, 0.35, 0.92, 0.13 } else { 0.5, 0.468, 0.9, 0.09 }, Pair = Kit.TSR.Well, Foot = false, Corner = 0.3, ZIndex = cz })
		local value = Kit.textStyle(Kit.text(well, { Name = "Text", Rect = { 0.5, 0.5, 0.92, 0.72 }, ZIndex = well.ZIndex + 2, Stroke = 0.12 }), "Name")
		value.RichText = true
		local costY = 1 - 0.035 - bh - 0.014 - 0.04
		-- the line under the value: two lines on a phone so it stays 12 px or more (labels wrap)
		local sub = Kit.textStyle(Kit.text(face, { Name = "Sub", Rect = if compact then { 0.5, 0.48, 0.9, 0.11 } else { 0.5, math.min(0.55, costY - 0.082), 0.86, 0.06 }, ZIndex = cz }), "Tag")
		local cost, price = nil, nil
		if not compact then
			cost = Kit.slab(face, { Name = "Cost", Rect = { 0.5, costY, 0.62, 0.08 }, Pair = Kit.TSR.Well, Foot = false, Corner = 0.5, ZIndex = cz })
			UITheme.icon(cost, "icon_wingpower", { Name = "Icon", Size = UDim2.fromScale(0.3, 0.9), Position = UDim2.fromScale(0.16, 0.5), ZIndex = cost.ZIndex + 2 })
			price = Kit.textStyle(Kit.text(cost, { Name = "Price", Rect = { 0.6, 0.5, 0.64, 0.7 }, ZIndex = cost.ZIndex + 2, Stroke = 0.12 }), "Gold")
		end
		local btn, holder = Kit.button(face, { Name = "Upgrade", Text = "UPGRADE", Kind = "Lime", TSR = true, Corner = 0.22, Rect = { 0.5, 1 - (if compact then 0.03 else 0.035) - bh / 2, if compact then 0.9 else 0.88, bh }, ZIndex = cz, OnActivated = function()
			press(stat)
		end })
		btn.MouseEnter:Connect(function()
			hover(stat, true)
		end)
		btn.MouseLeave:Connect(function()
			hover(stat, false)
		end)
		cards[stat] = { Card = card, Level = level, Pips = pips, Values = well, Value = value, Sub = sub, Cost = cost, Price = price, Btn = btn, Holder = holder, Mode = "buy", N = 0 }
		-- the cards land one after another, 0.2 s apart (board v2-01)
		if entrance then
			local sc = Instance.new("UIScale")
			sc.Scale = 0.01
			sc.Parent = card.Frame
			task.delay(0.08 + 0.2 * (i - 1), function()
				TweenService:Create(sc, TweenInfo.new(0.45, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
			end)
		end
	end

	------------------------------------------------------------------------------------------------ the effect track
	local strip = Kit.card3D(body, { Name = "Effects", Rect = { 0.5, 1 - trackH / 2, 1, trackH }, Aspect = d.W / (trackH * d.H), Tilt = 0, Idle = false, ZIndex = zb })
	strip.Paint(Kit.slabSeq(Kit.TSR.Well, false), UITheme.Look.Wall)
	local track, tz = strip.Face, 2
	Kit.textStyle(Kit.text(track, { Name = "Head", Text = "EFFECTS", Rect = { 0.075, 0.36, 0.12, 0.24 }, ZIndex = tz, Stroke = 0.12 }), "Name")
	local count = Kit.textStyle(Kit.text(track, { Name = "Count", Rect = { 0.075, 0.62, 0.12, 0.24 }, ZIndex = tz, Stroke = 0.12 }), "Gold")
	local x0, x1, medY = 0.165, 0.985, 0.4
	local medH = math.min(0.74, math.max(0.5, if d.Touch then 48 / (trackH * d.H * S3.H) else 0)) -- a full tap on phones
	local bar = UITheme.progressBar(track, { Name = "Bar", Kind = "Gold", TrackColor = Kit.TSR.Track, Size = UDim2.fromScale(x1 - x0, 0.12), Position = UDim2.fromScale((x0 + x1) / 2, medY), ZIndex = tz, Corner = 0.5, Stroke = 0.05 })
	local meds = {}
	local fxPending = nil -- os.clock() of a switch the server has not answered: one at a time, as press() does
	for i, e in WorkshopConfig.Effects do
		local x = x0 + (x1 - x0) * (0.2 * i - 0.1)
		local b, h = Kit.button(track, { Name = "Fx" .. e.Id, Text = "", Kind = "Slate", TSR = true, Corner = 0.5, Rect = { x, medY, 0.16, medH }, ZIndex = tz + 2, OnActivated = function()
			local m = meds[e.Id]
			if m.Open then
				if fxPending then
					return
				end
				local at = os.clock()
				fxPending = at
				task.delay(5, function() -- no answer: the switches are live again
					if fxPending == at then
						fxPending = nil
					end
				end)
				Kit.HubAction("WorkshopFx", { Id = e.Id, On = not m.On })
			else
				Kit.Sfx("UIError")
				Kit.Toast("Info", { Text = string.format("%s unlocks at %d Workshop levels", e.Name, e.At) })
			end
		end })
		UITheme.aspect(h, 1)
		local lock = UITheme.icon(b, "icon_lock", { Name = "Lock", Size = UDim2.fromScale(0.62, 0.62), ZIndex = b.ZIndex + 5 })
		local label = Kit.textStyle(Kit.text(track, { Name = "Label" .. e.Id, Text = e.Short .. " " .. e.At, Rect = { x, 0.88, 0.16, 0.18 }, ZIndex = tz }), "Name")
		meds[e.Id] = { Btn = b, Holder = h, Lock = lock, Label = label, X = x, Open = false, On = false }
	end
	-- over the next locked effect: the levels it still needs
	local more = Kit.tsrPill(track, { Name = "More", Kind = "Pink", Text = "", Size = UDim2.fromScale(0.11, 0.2), Position = UDim2.fromScale(0.5, 0.07), ZIndex = tz + 8, Visible = false })
	if entrance then -- the strip rises after the cards (board v2-01)
		strip.Frame.Position = UDim2.fromScale(0.5, 1.6)
		task.delay(0.55, function()
			TweenService:Create(strip.Frame, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = UDim2.fromScale(0.5, 0.5) }):Play()
		end)
	end

	------------------------------------------------------------------------------------------------ the live card
	local live = nil
	if api.Side then
		local card = Kit.card3D(api.Side, { Name = "Live", Rect = { 0.5, 0.5, 1, 1 }, Aspect = math.max(d.SW, 1) / math.max(d.SH, 1), Tilt = 2, Window = true, ZIndex = api.Side.ZIndex + 1 })
		card.Paint(Kit.slabSeq(Kit.TSR.Box, false), UITheme.Look.Wall)
		local face = card.Face
		-- the stand-in for the hole away from the own station: the own wings flapping in a viewport over rays
		local view = Kit.slab(card.Hole, { Name = "View", Rect = { 0.5, 0.5, 1, 1 }, Pair = Kit.TSR.Well, Foot = false, Corner = 0.02, ZIndex = 1 })
		UITheme.rays(view, { Alpha = 0.2, Size = 0.95, Position = UDim2.fromScale(0.5, 0.42), Spin = 40, ZIndex = view.ZIndex + 1 })
		local vf = Kit.viewport(view, "Wings", { 0.5, 0.42, 1, 0.8 }, view.ZIndex + 3)
		Kit.tsrPill(face, { Name = "LiveTag", Kind = "Red", Text = "LIVE", Size = UDim2.fromScale(0.3, 0.065), Position = UDim2.fromScale(0.25, 0.085), ZIndex = 6 })
		-- the caption on a dark glass plate over the view: the wings' name, their trained size
		-- (a phone's narrow card gives the name two lines)
		local cap = card.Row("Caption", if compact then 0.86 else 0.875, if compact then 0.2 else 0.15, if compact then 0.9 else 0.86)
		cap.BackgroundColor3, cap.BackgroundTransparency, cap.ZIndex = Color3.fromRGB(16, 10, 40), 0.22, 5
		UITheme.corner(cap, 0.2)
		local wingName = Kit.textStyle(Kit.text(cap, { Name = "WingName", Rect = if compact then { 0.5, 0.36, 0.94, 0.6 } else { 0.5, 0.33, 0.92, 0.46 }, ZIndex = 2, Stroke = 0.12 }), "Name")
		local sizeText = Kit.textStyle(Kit.text(cap, { Name = "Size", Rect = if compact then { 0.5, 0.82, 0.8, 0.28 } else { 0.5, 0.76, 0.8, 0.36 }, ZIndex = 2, Stroke = 0.12 }), "Gold")
		live = { Vf = vf, View = view, Hole = card.Hole, Name = wingName, Size = sizeText, Key = nil, Stop = nil, Act = function() end }
		bag.add(function()
			if live.Stop then
				live.Stop()
			end
		end)
		if entrance then -- the card slides in from the right (board v2-01)
			card.Frame.Position = UDim2.fromScale(1.7, 0.5)
			TweenService:Create(card.Frame, TweenInfo.new(0.4, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = UDim2.fromScale(0.5, 0.5) }):Play()
		end
	end

	------------------------------------------------------------------------------------------------ painting
	-- the button's icon: the lock at the cap, the Wing Power icon before a phone's price
	local function setIcon(c, icon)
		if c.Icon ~= icon then
			c.Icon = icon
			if icon then
				Kit.buttonIcon(c.Btn, icon, nil, btnAspect)
			else
				Kit.clearButtonIcon(c.Btn)
			end
		end
	end

	local function refresh()
		local lv, tier, cap, total = state()
		local wp = Kit.Num("WingPower", 0)
		local owned = Kit.Num("WingTier", 1) -- the best wings owned: above `tier` when a lower tier is worn for its look
		for _, stat in STATS do
			local c = cards[stat]
			local stored = lv[stat]
			local n = math.min(stored, cap)
			c.N = n
			c.Level.Text = string.format("LV %d / %d", n, cap)
			for k, p in c.Pips do
				p.BackgroundColor3 = if k <= n then PIP_ON elseif k <= cap then PIP_OPEN else PIP_LOCK
			end
			local nxt = math.min(n + 1, MAX)
			local costV = WorkshopConfig.Cost(stat, stored + 1)
			c.Mode = if n >= MAX then "max" elseif stored >= cap then "locked" elseif wp >= costV then "buy" else "short"
			if c.Mode == "max" then
				c.Value.Text = WorkshopConfig.Shown(stat, MAX) .. "  MAX"
			elseif c.Mode == "locked" then -- board v2-08: the value as it is; the next one waits for the tier
				c.Value.Text = WorkshopConfig.Shown(stat, n)
			else
				c.Value.Text = string.format('%s  \u{203A}  <font color="%s">%s</font>', WorkshopConfig.Shown(stat, n), NEXT_HEX, WorkshopConfig.Shown(stat, nxt))
			end
			c.Sub.Text = subText(stat, if c.Mode == "buy" or c.Mode == "short" then nxt else n)
			if c.Price then
				c.Price.Text = UITheme.fmtShort(costV)
			end
			if c.Mode == "max" then
				setIcon(c, nil)
				Kit.setButton(c.Btn, "MAXED", "Gold", true)
			elseif c.Mode == "locked" then -- board v2-08: a lock and the tier that lifts the cap (worn below the best: equipping the best)
				c.LockTier = if owned > tier then owned else stored + 1
				setIcon(c, "icon_lock")
				Kit.setButton(c.Btn, (if owned > tier then "EQUIP TIER " elseif compact then "TIER " else "LOCKED UNTIL TIER ") .. c.LockTier, "Slate", false)
			elseif c.Mode == "buy" then
				setIcon(c, if compact then "icon_wingpower" else nil)
				Kit.setButton(c.Btn, if compact then UITheme.fmtShort(costV) else "UPGRADE", "Lime", false)
			else
				setIcon(c, nil)
				Kit.setButton(c.Btn, "NEED " .. UITheme.fmtShort(costV - wp) .. " MORE", "Slate", true)
			end
			if c.Cost then
				c.Cost.Visible = c.Mode == "buy" or c.Mode == "short"
			end
		end
		-- the track
		count.Text = total .. "/" .. (#STATS * MAX)
		bar.Set(fillAt(total))
		local off = string.split(tostring(lp:GetAttribute("WorkshopFxOff") or ""), ",")
		local nextLocked = nil
		for _, e in WorkshopConfig.Effects do
			local m = meds[e.Id]
			m.Open = total >= e.At
			m.On = m.Open and not table.find(off, e.Id)
			m.Lock.Visible = not m.Open
			if m.Open then
				Kit.setButton(m.Btn, if m.On then "ON" else "OFF", if m.On then "Lime" else "Slate", false)
			else
				Kit.setButton(m.Btn, "", "Slate", false)
				nextLocked = nextLocked or e
			end
		end
		more.Visible = nextLocked ~= nil
		if nextLocked then
			local need = nextLocked.At - total
			-- every stat at the cap of a lower tier than the player owns (worn for its look): levels come back by
			-- equipping the best wings, not by buying
			local stuck = owned > tier
			for _, s in STATS do
				stuck = stuck and cards[s].Mode == "locked"
			end
			-- on a phone the pill fits about 8 letters
			more.Label.Text = if stuck then (if compact then "EQUIP " else "EQUIP TIER ") .. owned else need .. " MORE"
			more.Size = UDim2.fromScale(if stuck then 0.18 else 0.11, 0.2)
			more.Position = UDim2.fromScale(meds[nextLocked.Id].X, 0.07)
		end
		-- the live card (the viewport only stands in for the hole)
		if live then
			local def = WingsConfig.List[tier]
			local n = math.min(lv.WingSize, cap)
			live.Name.Text = string.upper(def.Name)
			live.Size.Text = "SIZE " .. WorkshopConfig.Shown("WingSize", n)
			local key = tier .. ":" .. n
			if live.View.Visible and live.Key ~= key then
				live.Key = key
				if live.Stop then
					live.Stop()
				end
				local a = live.Vf.AbsoluteSize
				live.Stop = showWings(live.Vf, tier, WorkshopConfig.Value("WingSize", n).Scale or 1, if a.Y > 0 then a.X / a.Y else 1)
			end
		end
		return total
	end

	-- the balance counts to its new value while the window shows
	bag.add(lp:GetAttributeChangedSignal("WingPower"):Connect(function()
		local wp = Kit.Num("WingPower", 0)
		if wp ~= shownPower then
			UITheme.countTo(power, shownPower, wp, 0.45)
			shownPower = wp
		end
	end))
	Kit.watch(bag, nil, { "Workshop", "WorkshopFxOff", "WingPower", "EquippedWingTier" }, refresh)

	-- a level just bought, shown here: the value flips, its pip glows, a newly unlocked effect pops with NEW EFFECT!
	local function playHere(stat, level)
		if not alive then
			return
		end
		local total = refresh()
		local c = cards[stat]
		if live then
			live.Act("fist")
		end
		UITheme.pop(c.Values, 0.55, 0.4)
		local p = c.Pips[math.clamp(level, 1, MAX)]
		if p then
			UITheme.pop(p, 2.6, 0.5)
			p.BackgroundColor3 = C.White
			TweenService:Create(p, TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundColor3 = PIP_ON }):Play()
		end
		for _, e in WorkshopConfig.Effects do
			if e.At == total then -- this level reached it (one level a buy)
				local m = meds[e.Id]
				UITheme.pop(m.Holder, 0.4, 0.5)
				local chip = Kit.tsrPill(track, { Name = "NewEffect", Kind = "Pink", Text = "NEW EFFECT!", Size = UDim2.fromScale(0.2, 0.3), Position = UDim2.fromScale(m.X, 0.07), ZIndex = tz + 9 })
				chip.Rotation = -6
				UITheme.pop(chip, 1.8, 0.4)
				Kit.Sfx("Fanfare")
				task.delay(1.8, function()
					chip:Destroy()
				end)
			end
		end
	end

	------------------------------------------------------------------------------------------------ buying
	-- the upgrade beat: the panel slides off left and the live frame off right, the scene closes the window and opens it
	-- again with Return (a new Build); false = play the buy here
	local win = body:FindFirstAncestor("Window")
	local rest = {}
	if win then
		for _, g in win:GetChildren() do
			if g:IsA("GuiObject") then
				rest[g] = g.Position
			end
		end
	end
	local function slide(out, secs)
		if UITheme.Motion and UITheme.Motion.reduced then
			return
		end
		for g, at in rest do
			local dx = if g == api.Side then 1.2 else -1.2
			TweenService:Create(g, TweenInfo.new(secs, if out then Enum.EasingStyle.Quad else Enum.EasingStyle.Back, if out then Enum.EasingDirection.In else Enum.EasingDirection.Out), { Position = if out then at + UDim2.fromScale(dx, 0) else at }):Play()
		end
	end
	local beating = false
	local function beat(stat, level)
		if beating or not Beat or not Beat.Allowed(stat) then
			return false
		end
		beating = true
		slide(true, 0.22)
		local waiting = {
			Alive = function()
				return alive
			end,
			Resume = function() -- the brief form or a dropped request: the window never closed, so it plays the buy
				if not beating then
					return
				end
				beating = false
				Beat.Hold(false)
				slide(false, 0.28)
				task.delay(0.2, function()
					playHere(stat, level)
				end)
			end,
		}
		task.delay(0.16, function()
			if alive and not Beat.Play(stat, level, waiting, args.Train == true) then
				waiting.Resume()
			end
		end)
		task.delay(4, function() -- the scene failed before Finished: the window is still here, so it plays the buy
			if alive and beating then
				waiting.Resume()
			end
		end)
		return true
	end

	-- hovering UPGRADE (board v2-01): the next pip pulses and the player leans in. One pulse at a time: every enter or
	-- leave ends the last one, and a touch (no MouseLeave) ends it after a few beats
	local hovered, hoverRun = nil, 0
	hover = function(stat, on)
		local c = cards[stat]
		hoverRun += 1
		local run = hoverRun
		if not on then
			if hovered == stat then
				hovered = nil
				if live then
					live.Act("look")
				end
			end
			return
		end
		if c.Mode ~= "buy" or beating then
			return
		end
		hovered = stat
		if live then
			live.Act("lean")
		end
		task.spawn(function()
			local stop = os.clock() + (if d.Touch then 2.4 else math.huge)
			while alive and hoverRun == run and c.Mode == "buy" and os.clock() < stop do
				local p = c.Pips[math.clamp(c.N + 1, 1, MAX)]
				if p and not calm then
					p.BackgroundColor3 = C.White
					UITheme.pop(p, 1.7, 0.3)
					TweenService:Create(p, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundColor3 = PIP_OPEN }):Play()
				end
				task.wait(0.6)
			end
			if alive and hoverRun == run and hovered == stat then -- the touch's time ran out: the player looks back
				hovered = nil
				if live then
					live.Act("look")
				end
			end
		end)
	end

	local pending = {} -- stat -> os.clock() of a press the server has not answered
	press = function(stat)
		local c = cards[stat]
		if beating or pending[stat] then
			return
		end
		if c.Mode == "locked" then
			local def = WingsConfig.List[c.LockTier]
			if live then
				live.Act("sigh") -- board v2-08: a look at the lock and a shrug
			end
			Kit.Sfx("UIError")
			local verb = if c.LockTier <= Kit.Num("WingTier", 1) then "Equip" else "Buy"
			Kit.Toast("Info", { Text = if def then string.format("%s %s (tier %d) to raise every cap to %d", verb, def.Name, c.LockTier, c.LockTier) else "Locked" })
			return
		elseif c.Mode ~= "buy" then
			return
		end
		UITheme.pop(c.Holder, 0.86, 0.3)
		local at = os.clock()
		pending[stat] = at
		task.delay(5, function() -- no answer: the button is live again
			if pending[stat] == at then
				pending[stat] = nil
				if Beat and not beating then
					Beat.Hold(false)
				end
			end
		end)
		if Beat and Beat.Allowed(stat) then -- the server's "level n!" comes before its answer: it waits for the beat
			Beat.Hold(true)
		end
		Kit.HubAction("WorkshopBuy", { Stat = stat })
	end

	local st = Kit.State()
	if st and st.Signals and st.Signals.HubActionResult then
		bag.add(st.Signals.HubActionResult:Connect(function(action, ok, info)
			if action == "WorkshopFx" then
				fxPending = nil
			end
			if action ~= "WorkshopBuy" or not alive then
				return
			end
			info = if type(info) == "table" then info else {}
			local stat = if ok then info.Stat else nil
			if not ok then -- a refusal names no stat: it answers the oldest press
				local first = math.huge
				for s, at in pending do
					if at < first then
						stat, first = s, at
					end
				end
			end
			if not stat or not pending[stat] then
				return -- not a press of this window
			end
			pending[stat] = nil
			if ok and beat(stat, tonumber(info.Level) or 0) then
				return -- the beat lets the toasts go at its end
			end
			if Beat and not beating then
				Beat.Hold(false)
			end
			if ok then
				playHere(stat, tonumber(info.Level) or 0)
			end
		end))
	end

	local total0 = refresh()
	if entrance then -- the effect fill runs once the strip is up
		bar.Set(0)
		task.delay(0.95, function()
			if alive then
				bar.Set(fillAt(total0), 0.5)
			end
		end)
	end
	if type(args.Return) == "table" and cards[args.Return.Stat] then -- back from the upgrade beat: slides back, then the pip
		if not calm then
			for g, at in rest do
				g.Position = at + UDim2.fromScale(if g == api.Side then 1.2 else -1.2, 0)
			end
			slide(false, 0.28)
		end
		task.delay(if calm then 0.12 else 0.3, function()
			playHere(args.Return.Stat, tonumber(args.Return.Level) or 0)
		end)
	else -- the player points at the stand once the cards land
		task.delay(if calm then 0.2 else 1.05, function()
			if alive and live and not beating then
				live.Act("point")
			end
		end)
	end

	-- last in Build: the cut-out holds the player still (speed, jump, camera, pose) until cut.Stop, and ScreenManager
	-- only gets the cleanup that runs it from a Build that returns. At the own station the hole shows the real stand and
	-- the player beside it, acting (Cine/WorkshopBeat.Live)
	local cut = live and Beat and type(Beat.Live) == "function" and api.Hole and Beat.Live(live.Hole) or nil
	if cut then
		bag.add(cut.Stop)
		live.Act = cut.Act
		live.View.Visible = false
		api.Hole(live.Hole)
	end

	return function()
		bag.clear()
		if Beat and not (beating and st and st.CineBusy) then -- toasts held for a beat that will not play
			Beat.Hold(false)
		end
		-- opened from training: training goes on once the player closes the window, unless a scene took it (the upgrade
		-- beat opens the window again, still with Train) or the player stepped off the vent
		if args.Train and not (st and st.CineBusy) and lp:GetAttribute("Training") ~= true then
			local spot = Kit.trainSpot()
			local root = lp.Character and lp.Character:FindFirstChild("HumanoidRootPart")
			if spot and root and ((root.Position - spot) * Vector3.new(1, 0, 1)).Magnitude <= WorldConfig.Train.Ring + 0.8 then
				Kit.HubAction("Train", { On = true })
			end
		end
	end
end

return WorkshopScreen
