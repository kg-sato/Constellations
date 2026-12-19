--!nocheck
-- DailyScreen. Day 22 rebuild (owner's north star, docs/NORTH_STAR.md: Tap Simulator REBORN's UI, layout and look;
-- TSR-04 is its daily timeline, ours is a flight). Day 23 art pass (owner: the daily icons "still look a little wierd
-- and unpolished"): each day is a tile in its reward's colour (blue, purple, pink as the cash grows) showing what it
-- gives: the cash picture (bills, a pile, a sack), the amount, a DAY n tag on its top edge and the luck it adds on a
-- clover pill over its foot. The streak (a flame) and the countdown are TSR's plaques in the window's top bar, their
-- icons bigger than the plaques. Under the sky: the three Island Chests (1h / 6h / 24h) as slabs in rising tiers with
-- CLAIM! or, navy, their countdown. A claim pops the tile, puffs feathers and counts the amount up.
-- Day 24 art pass (owner: the icons and the background "arent up to par", the chests "dont look the best, make them pop
-- out"; art from tools/ui_daily_art.py): the sky is a painted scene (floating temple islands over a cloud sea) with
-- turning sunbeams and drifting feathers; each day shows a bigger pile of cash from one six-step set; a thick rope
-- joins the days; a locked day wears a bare tilted padlock. Each chest is big and tilted and floats out of the top of
-- its card over a light burst, its shadow breathing under it as it bobs, sparkling with a lid glint while ready; the
-- cards take the day tiers' blue, purple and pink so the wood, silver and gold chests stand out on them.
-- Day 25 (owner: the menu "looks too linear for the top claim part"; and pets that "pop out and become 3D" as TSR-02's
-- shop pets do): days 1-6 are stops on a winding trail that climbs across the sky, each on its own cloud, low and high
-- in turn and a little bigger day by day, the rope a smooth curve between them; today's stop lifts and pulses under
-- its CLAIM! bubble; a claimed day is stamped with a tilted tick that slams down. Day 7 is the hero at the trail's end:
-- a big gold card whose Golden Robin turns on a cloud and rises out over the card's top edge, ringed in a dark outline
-- (Kit.popOut), with its own CLAIM / countdown / padlock row inside the card.
-- Streak rules mirror HubServer: CooldownHours between claims, back to day 1 after GraceHours, round again after day
-- 7. Amounts grow with the player (EventsConfig.Gift), so a gift is worth opening on day 1 and on day 60.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local DailyScreen = {}
DailyScreen.Window = { Look = "TSR", Size = { 0.76, 0.7 } }

local C = UITheme.Colors
local hex = Color3.fromHex
local K = ColorSequenceKeypoint.new
-- the chests rise in tiers: the big picture (its width / height; Icon stands in until it is uploaded), the card while
-- open, the light behind the chest, its area against the others, where its lid glints (shares of the picture), its
-- tilt (the gold one leans right so its right wing stays under day 7's luck pill)
local CHESTS = {
	{ Key = "1h", Text = "HOURLY", Art = "art_chest_wood", Icon = "icon_chest", Aspect = 1.028, Pair = { hex("#6FD0FF"), hex("#2C7BE8") }, Glow = hex("#E6F7FF"), Area = 1, Glint = { 0.28, 0.12 }, Tilt = -6 },
	{ Key = "6h", Text = "6 HOURS", Art = "art_chest_silver", Icon = "icon_chest_silver", Aspect = 1.38, Pair = { hex("#C58BFF"), hex("#7A35E0") }, Glow = hex("#F1E2FF"), Area = 1, Glint = { 0.42, 0.12 }, Tilt = -6 },
	{ Key = "24h", Text = "DAILY", Art = "art_chest_gold", Icon = "icon_chest_gold", Aspect = 1.202, Pair = { hex("#FF6FB8"), hex("#C8247E") }, Glow = hex("#FFF0B0"), Area = 1.08, Glint = { 0.38, 0.24 }, Tilt = 6 },
}
local TIER = { { hex("#86D8FF"), hex("#2F86F0") }, { hex("#D7A2FF"), hex("#8F45E8") }, { hex("#FF9FD6"), hex("#E0389F") } } -- days 1-2, 3-4, 5-6
local CASH = { "icon_cash_fan", "icon_cash_stack", "icon_cash_stacks", "icon_cash_heap", "icon_cash_sack", "icon_cash_hoard" } -- day by day
local GRAND = { hex("#FFE66B"), hex("#F59A0A") }
local DONE = { hex("#A8F56E"), hex("#2EB43A") }
local TAG = { hex("#3550A6"), hex("#1A2B66") }
local CHIP = { hex("#7BE65A"), hex("#25A532") }
local SKY = ColorSequence.new({ K(0, hex("#2C74F5")), K(0.55, hex("#63C0FF")), K(1, hex("#A8DEFF")) })
local LIT = hex("#FFE45B") -- the trail behind a claimed day
local STAMP = hex("#1E9E3A") -- a claimed day's stamp ring

-- next claimable day, whether it is ready, seconds left, days ticked in the current cycle
function DailyScreen.State(p, now)
	local daily = EventsConfig.Daily
	local last = tonumber(p.LastDailyClaimUnix) or 0
	local streak = tonumber(p.DailyStreak) or 0
	local cooldown = daily.CooldownHours * 3600
	local continuing = last > 0 and now - last <= daily.GraceHours * 3600
	local nextDay = if continuing then streak % #daily.Rewards + 1 else 1
	local ready = last <= 0 or now - last >= cooldown
	local ticked = if not continuing then 0 elseif ready and nextDay == 1 then 0 else streak
	return nextDay, ready, math.max(0, last + cooldown - now), ticked
end

local function reduced()
	return UITheme.Motion and UITheme.Motion.reduced
end

-- gradient text whose colours follow the state (repaints only on a change)
local function paint(label, pair)
	if label:GetAttribute("Paint") ~= pair then
		label:SetAttribute("Paint", pair)
		UITheme.gradText(label, pair)
	end
end

-- a see-through button over a whole piece: the piece lifts under the mouse and is the tap target
local function hitOver(piece, rect, z, onTap)
	local lift = Instance.new("UIScale")
	lift.Name = "PopScale" -- shared with UITheme.pop: one UIScale on a piece
	lift.Parent = piece
	local hit = Instance.new("TextButton")
	hit.Name, hit.Text, hit.AutoButtonColor, hit.BackgroundTransparency = "Hit", "", false, 1
	hit.AnchorPoint, hit.ZIndex = Kit.CENTER, z
	Kit.place(hit, rect[1], rect[2], rect[3], rect[4])
	hit.Parent = piece
	hit.MouseEnter:Connect(function()
		UITheme.spring.set(lift, 1.05, 2)
	end)
	hit.MouseLeave:Connect(function()
		UITheme.spring.set(lift, 1)
	end)
	hit.MouseButton1Down:Connect(function()
		UITheme.spring.set(lift, 0.95, -0.5)
	end)
	hit.MouseButton1Up:Connect(function()
		UITheme.spring.set(lift, 1)
	end)
	hit.Activated:Connect(onTap)
	return hit
end

-- a white sheet that swells out of a piece and fades (a claim's flash)
local function flash(piece, z)
	if reduced() then
		return
	end
	local f = UITheme.frame(piece, { Name = "Flash", Color = C.White, Transparency = 0.15, ZIndex = z })
	UITheme.corner(f, piece:FindFirstChildOfClass("UICorner") and piece:FindFirstChildOfClass("UICorner").CornerRadius.Scale or 0.5)
	TweenService:Create(f, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 1, Size = UDim2.fromScale(1.5, 1.5) }):Play()
	task.delay(0.5, function()
		f:Destroy()
	end)
end

-- a rounded pill with a gradient face, a dark edge and a light line inside (the day tags and luck chips)
local function pill(parent, name, rect, pair, z)
	return Kit.slab(parent, { Name = name, Rect = rect, Pair = pair, Foot = false, Corner = 0.5, Light = 0.45, ZIndex = z })
end

-- an uploaded picture; rect = { x, y, w, h }, centre and size in parent shares. nil while the name has no id
local function picture(parent, name, image, rect, z)
	local id = UITheme.image(image)
	if not id then
		return nil
	end
	local l = Instance.new("ImageLabel")
	l.Name, l.Image, l.BackgroundTransparency, l.AnchorPoint, l.ZIndex = name, id, 1, Kit.CENTER, z
	Kit.place(l, rect[1], rect[2], rect[3], rect[4])
	l.Parent = parent
	return l
end

-- a star that flashes open on a chest's lid and closes again (size s as a share of the chest's height)
local function glint(star, s)
	star.Size, star.Rotation = UDim2.fromScale(0, 0), 0
	TweenService:Create(star, TweenInfo.new(0.2, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = UDim2.fromScale(s, s), Rotation = 45 }):Play()
	task.delay(0.3, function()
		if star.Parent then
			TweenService:Create(star, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Size = UDim2.fromScale(0, 0), Rotation = 90 }):Play()
		end
	end)
end

-- a claimed day's stamp: a tilted green ring round the tick, square (side = h of parent's height, k = parent h / w)
local function stamp(parent, x, y, h, k, z)
	local s = Kit.box(parent, "Stamp", { x, y, h * k, h }, z)
	s.Rotation = -14
	local ring = UITheme.frame(s, { Name = "Ring", Color = hex("#D9FFC9"), Transparency = 0.3, ZIndex = z })
	UITheme.corner(ring, 0.5)
	UITheme.stroke(ring, 0.07, STAMP, Enum.ApplyStrokeMode.Border)
	UITheme.icon(s, "icon_check", { Name = "Tick", Size = UDim2.fromScale(0.86, 0.86), ZIndex = z + 1 })
	return s
end

-- a point on the Catmull-Rom curve through p1..p2 (p0, p3 its neighbours), t in 0..1
local function curve(p0, p1, p2, p3, t)
	local t2, t3 = t * t, t * t * t
	return 0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (3 * p1 - p0 - 3 * p2 + p3) * t3)
end

function DailyScreen.Build(body, _args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local rewards = EventsConfig.Daily.Rewards
	local n = #rewards
	local phone = d.Phone == true
	local readyDay = 0 -- the day a tap claims (tick sets it)
	local days, trail, chests = {}, {}, {}

	local function claimDay()
		Kit.HubAction("ClaimDaily", nil)
	end

	------------------------------------------------------------------------------------------------ the top bar
	-- TSR-04's timer plaque in the window's top bar between the title and the X (ScreenManager's Dims.Tabs, body px),
	-- the streak plaque beside it. Each icon is half again as tall as its plaque and hangs over its left end.
	local t = d.Tabs
	local gw = math.min(t.W * 0.96, t.H * (if phone then 8.6 else 11))
	local sW, pW = gw * (if phone then 0.3 else 0.35), gw * (if phone then 0.64 else 0.6)
	local gx = t.X0 + (t.W - gw) / 2 -- the pair's left edge
	local function plaque(name, x, w, iconName)
		local p = Kit.slab(body, { Name = name, Rect = { x / d.W, t.CY / d.H, w / d.W, t.H / d.H }, Corner = 0.5, ZIndex = body.ZIndex + 6 })
		UITheme.outline(p, { Light = C.Gold, LightAlpha = 0.9 })
		local k = t.H / w -- the plaque's height as a share of its width
		UITheme.icon(p, iconName, { Name = "Icon", Size = UDim2.fromScale(k * 1.4, 1.4), Position = UDim2.fromScale(k * 0.3, 0.46), ZIndex = p.ZIndex + 2 })
		local x0 = k * 1.02
		return p, Kit.text(p, { Name = "Text", Rect = { (x0 + 0.95) / 2, 0.5, 0.95 - x0, 0.66 }, ZIndex = p.ZIndex + 1, Stroke = 0.12 })
	end
	local streak, streakText = plaque("Streak", gx + sW / 2, sW, "icon_streak")
	local _, clock = plaque("Clock", gx + gw - pW / 2, pW, "icon_timer")

	------------------------------------------------------------------------------------------------ the sky
	local sceneH = if phone then 0.64 else 0.655
	local gap = 0.03
	local sw, sh = d.W, sceneH * d.H -- px
	local scene = Kit.slab(body, { Name = "Sky", Rect = { 0.5, sceneH / 2, 1, sceneH }, Pair = { C.White, C.White }, Foot = false, Corner = 0.06, Light = 0.95 })
	scene:FindFirstChildOfClass("UIGradient").Color = SKY
	local sz = scene.ZIndex
	-- the moving art is clipped by a CanvasGroup with the scene's corner (ClipsDescendants cuts square)
	local art = Instance.new("CanvasGroup")
	art.Name = "Art"
	art.AnchorPoint, art.Position, art.Size = Kit.CENTER, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1)
	art.BackgroundTransparency = 1
	art.ZIndex = sz
	UITheme.corner(art, 0.06)
	art.Parent = scene
	-- the painted scene (cut for the PC panel; a phone's wider panel crops its top and foot), sunbeams that turn slowly
	-- from the top right over day 7, and two feathers drifting across
	local painting = picture(art, "Scene", "ui_daily_sky", { 0.5, 0.5, 1, 1 }, sz)
	if painting then
		painting.ScaleType = Enum.ScaleType.Crop
	end
	local beams = UITheme.rays(art, { Color = hex("#FFF1BF"), Alpha = 0.2, Size = 2.4, Position = UDim2.fromScale(0.93, -0.15), Spin = 70, ZIndex = sz })
	if beams then
		beams:SetAttribute("Bleed", true) -- clipped by the sky; on a phone it passes the screen edge
	end
	for i, f in { { 0.3, 0.1, 0.09, 5.5 }, { 0.62, 0.06, 0.08, 6.8 } } do -- in the open sky over the climb
		local feather = picture(art, "Feather" .. i, "vfx_feather", { f[1], f[2], f[3] * sh / sw, f[3] }, sz)
		if feather then
			feather.ImageTransparency, feather.Rotation = 0.15, -30
			Kit.loop(feather, f[4], { Position = UDim2.fromScale(f[1] + 0.04, f[2] + 0.12), Rotation = 25 }, i)
		end
	end

	------------------------------------------------------------------------------------------------ the days
	-- the stops of days 1-6 (Ys: centres as shares of the sky's height, low and high in turn and climbing; Grow: each day
	-- this much bigger than the one before; Lift: how far today's stop rises), the text and pill sizes as shares of the
	-- base stop's height (one px size on every stop), and day 7's card: GTop / GBot in the sky, its pieces in its own
	-- heights (Pop = how far the robin rises over its top edge, Feet = where it stands, Name / Amount / State = y, h)
	local S = if phone then { TileH = 0.47, Aspect = 0.92, Grow = 0.032, Ys = { 0.65, 0.47, 0.64, 0.46, 0.63, 0.46 }, Lift = 0.02, Tag = 0.2, TagW = 0.7, Chip = 0.2, Amount = 0.22, Pic = 0.46, Bubble = 0.3, Badge = 0.3,
			GTop = 0.27, GBot = 0.93, GAspect = 1.15, Pop = 0.27, Feet = 0.5, Amount7 = { 0.63, 0.15 }, State7 = { 0.82, 0.2 } }
		else { TileH = 0.34, Aspect = 0.78, Grow = 0.06, Ys = { 0.71, 0.45, 0.68, 0.41, 0.65, 0.39 }, Lift = 0.05, Tag = 0.16, TagW = 0.62, Chip = 0.16, Amount = 0.19, Pic = 0.58, Bubble = 0.25, Badge = 0.32,
			GTop = 0.25, GBot = 0.92, GAspect = 0.82, Pop = 0.27, Feet = 0.5, Name7 = { 0.6, 0.085 }, Amount7 = { 0.7, 0.11 }, State7 = { 0.84, 0.13 } }
	local th0 = S.TileH * sh
	local tagPx, chipPx, amountPx, bubPx = S.Tag * th0, S.Chip * th0, S.Amount * th0, S.Bubble * th0
	local gh = (S.GBot - S.GTop) * sh
	local gwid = math.min(0.19 * sw, gh * S.GAspect)
	local GX, GY = 1 - 0.016 - gwid / 2 / sw, (S.GTop + S.GBot) / 2
	local sun = UITheme.glow(art, UDim2.fromScale(GX, GY - 0.1), UDim2.fromScale(1.2, 1.2), hex("#FFF6C8"), 0.75, sz)
	if sun then
		sun:SetAttribute("Bleed", true)
	end

	-- the parts every day shares: its tile, the lit halo and rays and ping behind it while ready, the DAY tag, the luck
	-- chip, the stamp, the claim payoff. `stop` is the frame that lifts and pulses (inside col, which takes the hover).
	local function makeDay(i, X, Y, w, h, grand)
		local r = rewards[i]
		local col = Kit.box(scene, "Day" .. i, { X, Y, w / sw, h / sh }, sz + 2)
		local z = col.ZIndex
		local k = h / w -- a square is sized by it
		local stop = Kit.box(col, "Stop", { 0.5, 0.5, 1, 1 }, z)
		local pulse = Instance.new("UIScale")
		pulse.Name = "Pulse"
		pulse.Parent = stop
		local beat = Kit.loop(pulse, if grand then 0.9 else 0.6, { Scale = if grand then 1.03 else 1.07 })
		if beat then
			beat:Pause()
		end
		local tagS, chipS, bubS = tagPx / h, chipPx / h, bubPx / h
		local amountS = amountPx / h
		-- lit while ready: a halo and turning rays behind the tile, and a rounded ring that swells off it
		local hk = if grand then 1.25 else 1.9
		local halo = UITheme.glow(stop, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(hk * k, hk), hex("#FFF3A6"), 0.95, z)
		if halo then
			halo:SetAttribute("Bleed", true) -- soft light round a tile at the sky's edge
			Kit.loop(halo, 0.8, { ImageTransparency = 0.45 })
		end
		local rays = UITheme.rays(stop, { Color = C.White, Alpha = 0.9, Size = if grand then 1.3 else 2.2, Position = UDim2.fromScale(0.5, 0.5), Spin = 9, ZIndex = z })
		if rays then
			rays:SetAttribute("Bleed", true)
		end
		local ping = UITheme.frame(stop, { Name = "Ping", Transparency = 1, ZIndex = z })
		UITheme.corner(ping, 0.14)
		local pingLine = UITheme.stroke(ping, 0.03, C.White, Enum.ApplyStrokeMode.Border)
		if not reduced() then
			local ti = TweenInfo.new(1.1, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, -1)
			local grow, fade = TweenService:Create(ping, ti, { Size = UDim2.fromScale(1 + 0.24 * k * (if grand then 0.5 else 1), 1 + 0.24 * (if grand then 0.5 else 1)) }), TweenService:Create(pingLine, ti, { Transparency = 1 })
			grow:Play()
			fade:Play()
			ping.Destroying:Connect(function()
				grow:Cancel()
				fade:Cancel()
			end)
		end
		-- the tile: the reward's colour (Day 7 gold, with its own rays), what it gives, then the dim and stamp of a state
		local pair = if grand then GRAND else TIER[math.min(#TIER, math.ceil(i / 2))]
		local face = Kit.slab(stop, { Name = "Face", Rect = { 0.5, 0.5, 1, 1 }, Pair = pair, Corner = if grand then 0.1 else 0.14, Light = 0.45, ZIndex = z + 1, Rays = if grand then 0.55 else nil, RaysAt = { 0.5, 0.3 }, RaysSize = 0.95, RaysBy = "X", RaysSpin = 16 })
		UITheme.gloss(face, 0.16)
		local dim = UITheme.frame(face, { Name = "Dim", Color = hex("#1A2550"), Transparency = 0.45, ZIndex = z + 5 })
		UITheme.corner(dim, if grand then 0.1 else 0.14)
		local amountY = if grand then S.Amount7[1] else 1 - chipS / 2 - amountS / 2 - 0.02
		local amount = Kit.text(face, { Name = "Amount", Rect = { 0.5, amountY, 0.92, if grand then S.Amount7[2] else amountS }, ZIndex = z + 6, Stroke = 0.14 })
		local picY, view, state7 = nil, nil, nil
		if grand then
			-- the hero: the pet stands on a cloud and rises out over the card's top edge; its name, the amount and a row
			-- for CLAIM! / the countdown / the padlock under it (a bubble over it would sit on the pet's head)
			if S.Name7 then
				local def = PetsConfig.Get(r.PetSpeciesId)
				local name = Kit.text(face, { Name = "PetName", Text = string.upper(if def then def.Name else "Grand reward"), Rect = { 0.5, S.Name7[1], 0.92, S.Name7[2] }, ZIndex = z + 6, Stroke = 0.14 })
				UITheme.gradText(name, "White")
			end
			picture(face, "Cloud", "ui_cloud_a", { 0.5, S.Feet - 0.01, 0.86, 0.2 }, z + 2)
			local top = -S.Pop
			view = Kit.box(stop, "Pet", { 0.5, (top + S.Feet) / 2, 0.98, S.Feet - top }, z + 3)
			local vf = Kit.viewport(view, "View", { 0.5, 0.5, 1, 1 }, z + 5)
			bag.add(Kit.petPreview(vf, r.PetSpeciesId, "Normal", "None"))
			if Kit.popOut then -- the 3D-look helper's Day 25 outline and shadow (ScreenKit); without it the pet turns bare
				Kit.popOut(vf, { Shadow = 0.55, Grow = 0.04 }) -- TSR's thick dark rim
			end
			Kit.loop(view, 1.4, { Position = UDim2.fromScale(0.5, (top + S.Feet) / 2 - 0.015) })
			picY = S.Feet - 0.12
			local sy, sh7 = S.State7[1], S.State7[2]
			state7 = { Claim = nil, Wait = nil, Lock = nil, Time = nil }
			local btn, holder = Kit.button(face, { Name = "Claim", Text = "CLAIM!", Kind = "Lime", TSR = true, Corner = 0.3, Rect = { 0.5, sy, 0.86, sh7 }, ZIndex = z + 7, OnActivated = claimDay })
			btn.Active = false -- the card's Hit takes the tap; this shows the state (and answers the Studio QAPress seam)
			UITheme.shine(btn, { Alpha = 0.4, Every = 2.4 })
			state7.Claim = holder
			local wait = Kit.slab(face, { Name = "Wait", Rect = { 0.5, sy, 0.86, sh7 }, Pair = Kit.TSR.Well, Foot = false, Light = 0.12, Corner = 0.5, ZIndex = z + 7 })
			local wk = sh7 * h / (0.86 * w)
			UITheme.icon(wait, "icon_timer", { Name = "Icon", Size = UDim2.fromScale(wk * 1.15, 1.15), Position = UDim2.fromScale(wk * 0.55, 0.5), ZIndex = z + 8 })
			state7.Time = Kit.text(wait, { Name = "Time", Rect = { (1 + wk * 1.1) / 2, 0.5, 0.92 - wk * 1.1, 0.7 }, ZIndex = z + 8, Stroke = 0.12 })
			state7.Wait = wait
			state7.Lock = UITheme.icon(face, "icon_lock", { Name = "Lock", Size = UDim2.fromScale(sh7 * 1.25 * k, sh7 * 1.25), Position = UDim2.fromScale(0.5, sy), ZIndex = z + 7 })
			state7.Lock.Rotation = 10
		else
			picY = tagS / 2 + S.Pic / 2 + 0.02
			UITheme.glow(face, UDim2.fromScale(0.5, picY), UDim2.fromScale(0.95, 0.95 / k), C.White, 0.45, z + 2)
			local cash = CASH[math.min(#CASH, i)]
			UITheme.icon(face, if UITheme.image(cash) then cash else "icon_cash", { Name = "Pic", Size = UDim2.fromScale(0.94, S.Pic), Position = UDim2.fromScale(0.5, picY), ZIndex = z + 3 })
		end
		local mark = stamp(stop, 0.5, picY, if grand then 0.3 else S.Pic * 0.9, k, z + 12)
		-- on its edges: the DAY n tag on top and the luck it adds on its foot (day 7's side by side on its foot, so the
		-- robin's head has the top edge), and a padlock tilted on a locked stop's corner (Day 24: the navy disc round it
		-- read as clutter on six tiles)
		local tagW = if grand then 0.5 else S.TagW
		local tag = pill(stop, "Tag", if grand then { 0.25, 1, tagW, tagS * 1.15 } else { 0.5, 0, tagW, tagS }, TAG, z + 9)
		tag.Rotation = if grand then -4 else 0
		Kit.text(tag, { Name = "Label", Text = "DAY " .. i, Rect = { 0.5, 0.5, 0.86, 0.84 }, ZIndex = tag.ZIndex + 2, Stroke = 0.14 })
		local chipW = if grand then 0.48 else 0.84
		local chip = pill(stop, "Luck", { if grand then 0.76 else 0.5, 1, chipW, chipS }, CHIP, z + 9)
		local ck = chipS * k / chipW -- the chip's height as a share of its width
		UITheme.icon(chip, "icon_luck", { Name = "Icon", Size = UDim2.fromScale(ck * 1.35, 1.35), Position = UDim2.fromScale(ck * 0.42, 0.45), ZIndex = chip.ZIndex + 2 })
		local cx0 = ck * 1.02
		Kit.text(chip, { Name = "Value", Text = string.format("+%d%%", math.floor(r.LuckAdd * 100 + 0.5)), Rect = { (cx0 + 0.94) / 2, 0.5, 0.94 - cx0, 0.84 }, ZIndex = chip.ZIndex + 2, Stroke = 0.14 })
		local badge = nil
		if not grand then
			local bs = S.Badge * th0 * S.Aspect / w -- its side as a share of this tile's width (one size on every tile)
			badge = UITheme.icon(stop, "icon_lock", { Name = "LockBadge", Size = UDim2.fromScale(bs, bs / k), Position = UDim2.fromScale(0.98, 0.01), ZIndex = z + 11 })
			badge.Rotation = 14
		end
		-- over a small tile: the CLAIM! bubble with its tail (ready) or a clock (next)
		local slotY = -tagS / 2 - bubS / 2 - 0.012
		local bubble, soon = nil, nil
		if not grand then
			bubble = Kit.box(stop, "Bubble", { 0.5, slotY, 1.12 * th0 * S.Aspect / w, bubS }, z + 13)
			local tail = UITheme.frame(bubble, { Name = "Tail", Color = UITheme.Gradients.Lime[2], Size = UDim2.fromScale(0.42, 0.42), Position = UDim2.fromScale(0.5, 0.8), ZIndex = bubble.ZIndex })
			tail.SizeConstraint = Enum.SizeConstraint.RelativeYY
			tail.Rotation = 45
			UITheme.corner(tail, 0.2)
			UITheme.outline(tail, { LightAlpha = 0 })
			local btn = Kit.button(bubble, { Name = "Claim", Text = "CLAIM!", Kind = "Lime", Corner = 0.4, Rect = { 0.5, 0.42, 1, 0.84 }, ZIndex = bubble.ZIndex + 1, OnActivated = claimDay })
			btn.Active = false -- the tile's Hit takes the tap; this shows the state (and answers the Studio QAPress seam)
			UITheme.shine(btn, { Alpha = 0.4, Every = 2.4 })
			Kit.loop(bubble, 0.55, { Position = UDim2.fromScale(0.5, slotY - bubS * 0.2) })
			soon = UITheme.icon(stop, "icon_timer", { Name = "Next", Size = UDim2.fromScale(bubS * k * 1.15, bubS * 1.15), Position = UDim2.fromScale(0.5, slotY + bubS * 0.05), ZIndex = z + 13 })
			Kit.loop(soon, 0.9, { Rotation = 10 })
		end
		local lift = S.Lift * sh / h -- today's rise, in this stop's heights
		local day = { Reward = r, Col = col, Face = face, Stamp = mark, Amount = amount, X = X, Y = Y, W = w / sw, Grand = grand, Value = 0, Hold = 0, State = nil, State7 = state7 }
		function day.Set(state)
			if day.State == state then
				return
			end
			day.State = state
			face:FindFirstChildOfClass("UIGradient").Color = Kit.slabSeq(if state == "done" then DONE else pair)
			dim.Visible = state == "done" or (state == "locked" and not grand)
			dim.BackgroundTransparency = if state == "done" then 0.6 else 0.7
			mark.Visible, chip.Visible = state == "done", state ~= "done"
			if badge then
				badge.Visible = state == "locked"
			end
			if bubble then
				bubble.Visible, soon.Visible = state == "ready", state == "next"
			end
			if state7 then
				state7.Claim.Visible, state7.Wait.Visible, state7.Lock.Visible = state == "ready", state == "next", state == "locked"
			end
			if view then -- a claimed robin fades back with its card
				for _, v in view:GetChildren() do
					if v:IsA("ViewportFrame") then
						v.ImageTransparency = if state == "done" then 0.45 else 0
					end
				end
			end
			face.OutlineLight.Color = if state == "ready" then LIT else C.White
			face.OutlineLight.Transparency = if state == "ready" then 0 else 0.55
			if halo then
				halo.Visible = state == "ready"
			end
			if rays then
				rays.Visible = state == "ready"
			end
			ping.Visible = state == "ready" and not reduced()
			-- today: lifted and pulsing; every other stop rests on its cloud
			local at = UDim2.fromScale(0.5, if state == "ready" and not grand then 0.5 - lift else 0.5)
			if reduced() then
				stop.Position = at
			else
				TweenService:Create(stop, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = at }):Play()
			end
			if beat then
				if state == "ready" then
					beat:Play()
				else
					beat:Pause()
					pulse.Scale = 1
				end
			end
		end
		local top = if grand then -S.Pop else slotY - bubS / 2 - lift
		local bottom = 1 + chipS / 2
		hitOver(col, { 0.5, (top + bottom) / 2, 1.1, bottom - top }, z + 30, function()
			if readyDay == i then
				claimDay()
			elseif day.State ~= "done" and UITheme.shake then
				UITheme.shake(col) -- not yet
			end
		end)
		days[i] = day
	end

	-- the climb: days 1-6 evenly across the sky to day 7's card, each a little bigger than the one before, on its own
	-- cloud (behind the rope)
	local size = {}
	for i = 1, n - 1 do
		local th = th0 * (1 + S.Grow * (i - (n / 2)))
		size[i] = { th * S.Aspect, th }
	end
	local x1 = 0.016 + size[1][1] / 2 / sw
	local x6 = GX - gwid / 2 / sw - 0.03 - size[n - 1][1] / 2 / sw
	for i = 1, n - 1 do
		local X, Y = x1 + (x6 - x1) * (i - 1) / math.max(n - 2, 1), S.Ys[i]
		local w, h = size[i][1], size[i][2]
		local cloud = picture(art, "Cloud" .. i, if i % 2 == 0 then "ui_cloud_b" else "ui_cloud_a", { X, Y + h * 0.42 / sh, w * 1.7 / sw, h * 0.5 / sh }, sz)
		if cloud then
			cloud.ScaleType = Enum.ScaleType.Fit
			cloud.ImageTransparency = 0.05
		end
		makeDay(i, X, Y, w, h, false)
	end
	makeDay(n, GX, GY, gwid, gh, true)

	-- the trail: one thick rope along a smooth curve through the stops into day 7's card (placed in px, written as
	-- Scale; the tiles hide its ends): a navy edge, a white core with twists that turns gold once the day before it is
	-- claimed. Each leg is short straight pieces that overlap, so the bends show no seams.
	local rope = math.max(sh * (if phone then 0.07 else 0.048), 7)
	local pts = {}
	for i = 1, n - 1 do
		pts[i] = Vector2.new(days[i].X * sw, days[i].Y * sh)
	end
	pts[n] = Vector2.new((GX - gwid / 2 / sw + 0.02) * sw, (S.GTop + 0.45 * (S.GBot - S.GTop)) * sh)
	local function piece(parent, name, a, b, thick, color, z)
		local mid, len = (a + b) / 2, (b - a).Magnitude + thick * 0.5
		local f = UITheme.frame(parent, { Name = name, Color = color, Size = UDim2.fromScale(len / sw, thick / sh), Position = UDim2.fromScale(mid.X / sw, mid.Y / sh), ZIndex = z })
		f.Rotation = math.deg(math.atan2(b.Y - a.Y, b.X - a.X))
		UITheme.corner(f, 0.5)
		return f
	end
	for i = 1, n - 1 do
		local p0, p1, p2, p3 = pts[math.max(1, i - 1)], pts[i], pts[i + 1], pts[math.min(n, i + 2)]
		local leg = Kit.box(scene, "Trail" .. i, { 0.5, 0.5, 1, 1 }, sz + 1)
		local cores, twists = {}, {}
		local steps = 10
		local prev = p1
		for s = 1, steps do
			local q = curve(p0, p1, p2, p3, s / steps)
			piece(leg, "Edge", prev, q, rope, TAG[2], 1) -- every edge under every core, so the joins show no dark seams
			table.insert(cores, piece(leg, "Core", prev, q, rope * 0.6, C.White, 2))
			-- a twist across the core every other piece
			if s % 2 == 0 then
				local dir = (q - prev).Unit
				local tw = UITheme.frame(leg, { Name = "Twist", Color = hex("#A9D6FF"), Size = UDim2.fromScale(rope * 0.62 / sw, rope * 0.16 / sh), Position = UDim2.fromScale(q.X / sw, q.Y / sh), ZIndex = 3 })
				tw.Rotation = math.deg(math.atan2(dir.Y, dir.X)) + 60
				table.insert(twists, tw)
			end
			prev = q
		end
		trail[i] = { Leg = leg, Cores = cores, Twists = twists, Lit = nil }
	end
	local function lightTrail(i, lit, now)
		local tr = trail[i]
		if tr.Lit == lit then
			return
		end
		tr.Lit = lit
		task.delay(if lit and not now then 0.3 else 0, function()
			if tr.Leg.Parent then
				for _, f in tr.Cores do
					f.BackgroundColor3 = if lit then LIT else C.White
				end
				for _, f in tr.Twists do
					f.BackgroundColor3 = if lit then hex("#F2A516") else hex("#A9D6FF")
				end
			end
		end)
	end

	------------------------------------------------------------------------------------------------ island chests
	local footY, cgap = sceneH + gap, 0.014
	local footH = 1 - footY
	local cw = (1 - 2 * cgap) / 3
	local w, h = cw * d.W, footH * d.H -- one card in px
	-- every chest gets about the silver one's area (its wings make it the widest: at most 0.56 of a card); the tallest
	-- float out of the card's top by up to the gap over it on a phone, a little more on PC
	local unit = math.min(0.56 * w, (if phone then 0.94 else 0.885) * h * 1.38)
	local boxes, widest = {}, 0
	for i, c in CHESTS do
		local ch = math.min(math.sqrt(unit * unit / 1.38 * c.Area / c.Aspect), (if phone then 1.05 else 1.12) * h)
		boxes[i] = { ch * c.Aspect / w, ch / h }
		widest = math.max(widest, boxes[i][1])
	end
	local cx, cy = 0.025 + widest / 2, if phone then 0.48 else 0.36 -- the chest's centre, high so it floats
	local x0 = 0.04 + widest -- the text column starts at the same place on every card
	local txw = 0.965 - x0
	for i, c in CHESTS do
		local x = (i - 1) * (cw + cgap) + cw / 2
		local bw, bh = boxes[i][1], boxes[i][2]
		-- over the sky (sibling ZIndex), so a chest that floats out of its card is drawn over the sky's foot
		local slab, rays = Kit.slab(body, { Name = "Chest" .. c.Key, Rect = { x, footY + footH / 2, cw, footH }, Pair = c.Pair, Corner = 0.16, Rays = 0.5, RaysAt = { cx, 0.5 }, RaysSize = 0.98, RaysSpin = 14, ZIndex = sz + 2 })
		local z = slab.ZIndex + 2
		local light = UITheme.glow(slab, UDim2.fromScale(cx, cy), UDim2.fromScale(1.15 * h / w, 1.15), c.Glow, 0.6, z - 1)
		local shadow = UITheme.glow(slab, UDim2.fromScale(cx, 0.9), UDim2.fromScale(bw * 0.8, 0.15), hex("#1B1030"), 0.5, z)
		if shadow then
			shadow.Name = "Shadow"
			shadow:FindFirstChildOfClass("UIAspectRatioConstraint"):Destroy() -- a flat ellipse, not a disc
		end
		local icon = picture(slab, "Icon", c.Art, { cx, cy, bw, bh }, z + 1)
			or UITheme.icon(slab, c.Icon, { Name = "Icon", Size = UDim2.fromScale(bw, bh), Position = UDim2.fromScale(cx, cy), ZIndex = z + 1 })
		icon.Rotation = c.Tilt
		local sparkles = {}
		for j, p in { { 0.06, 0.22, 0.26 }, { 0.97, 0.38, 0.2 }, { 0.86, 0.95, 0.16 } } do
			local star = picture(icon, "Sparkle" .. j, "vfx_star4", { p[1], p[2], p[3], p[3] }, z + 2)
			if star then
				star.SizeConstraint = Enum.SizeConstraint.RelativeYY
				Kit.loop(star, 0.7 + j * 0.23, { ImageTransparency = 0.85, Size = UDim2.fromScale(p[3] * 0.4, p[3] * 0.4) }, j * 0.31)
				sparkles[j] = star
			end
		end
		local lid = picture(icon, "Glint", "vfx_star4", { c.Glint[1], c.Glint[2], 0, 0 }, z + 3)
		if lid then
			lid.SizeConstraint = Enum.SizeConstraint.RelativeYY
		end
		-- the bob: up and down with a slow sway; the shadow shrinks and fades as the chest rises
		Kit.loop(icon, 1.5 + i * 0.15, { Position = UDim2.fromScale(cx, cy - 0.05) })
		Kit.loop(icon, 2.3 + i * 0.2, { Rotation = c.Tilt + 5 })
		if shadow then
			Kit.loop(shadow, 1.5 + i * 0.15, { Size = UDim2.fromScale(bw * 0.62, 0.12), ImageTransparency = 0.65 })
		end
		local title = Kit.text(slab, { Name = "Title", Text = c.Text, Rect = { x0 + txw / 2, 0.2, txw, 0.25 }, ZIndex = z, Stroke = 0.13 })
		UITheme.gradText(title, "White")
		local amount = Kit.text(slab, { Name = "Amount", Rect = { x0 + txw / 2, 0.45, txw, 0.23 }, ZIndex = z, Stroke = 0.13 })
		local btn, holder = Kit.button(slab, { Name = "Claim", Text = "CLAIM!", Kind = "Lime", Corner = 0.3, Rect = { x0 + txw / 2, 0.78, txw, 0.32 }, ZIndex = z, OnActivated = function()
			Kit.HubAction("ClaimChest", { Chest = c.Key })
		end })
		btn.Active = false -- the slab is the tap target
		UITheme.shine(btn, { Alpha = 0.4, Every = 2.8 + i * 0.5 })
		local wait = Kit.slab(slab, { Name = "Wait", Rect = { x0 + txw / 2, 0.78, txw, 0.3 }, Pair = Kit.TSR.Well, Foot = false, Light = 0.12, Corner = 0.5, ZIndex = z })
		local wk = 0.3 * h / (txw * w)
		UITheme.icon(wait, "icon_timer", { Name = "Icon", Size = UDim2.fromScale(wk * 1.2, 1.2), Position = UDim2.fromScale(wk * 0.55, 0.5), ZIndex = z + 1 })
		local time = Kit.text(wait, { Name = "Time", Rect = { (1 + wk * 1.1) / 2, 0.5, 0.9 - wk * 1.1, 0.7 }, ZIndex = z + 1, Stroke = 0.12 })
		local e = { Key = c.Key, Def = EventsConfig.Chests[c.Key], Slab = slab, Amount = amount, Time = time, Value = 0, Hold = 0, Open = nil, Lid = lid, NextGlint = 0, At = UDim2.fromScale(x + (cx - 0.5) * cw, footY + cy * footH) }
		function e.Set(open)
			if e.Open == open then
				return
			end
			e.Open = open
			-- cooling: a deep shade of the card's own colour (the glass look's Box is the hourly card's blue)
			slab:FindFirstChildOfClass("UIGradient").Color = Kit.slabSeq(if open then c.Pair else { UITheme.shade(c.Pair[2], -0.3), UITheme.shade(c.Pair[2], -0.5) }, open)
			slab.OutlineLight.Transparency = if open then 0.45 else 0.86
			holder.Visible, wait.Visible = open, not open
			paint(amount, if open then "White" else "Gold") -- gold text on the gold slab did not read
			-- a cooling chest rests a little grey, without its light, burst and sparkles
			for _, fx in { rays, light, lid, sparkles[1], sparkles[2], sparkles[3] } do
				fx.Visible = open
			end
			if icon:IsA("ImageLabel") then
				icon.ImageColor3 = if open then C.White else hex("#B4BED6")
			end
		end
		hitOver(slab, { 0.5, 0.5, 1, 1 }, z + 30, function()
			if e.Open then
				Kit.HubAction("ClaimChest", { Chest = c.Key })
			elseif UITheme.shake then
				UITheme.shake(slab) -- still cooling
			end
		end)
		chests[i] = e
	end

	------------------------------------------------------------------------------------------------ state
	local first = true
	local alive = true
	bag.add(function()
		alive = false
	end)
	local function tick()
		if not alive then -- a refresh queued as the window closed
			return
		end
		local p = Kit.Profile()
		local now = workspace:GetServerTimeNow()
		local loaded = Kit.Attr("DataLoaded") == true
		local nextDay, ready, left, ticked = DailyScreen.State(p, now)
		readyDay = if ready and loaded then nextDay else 0
		local zone, perSec = Kit.Num("BestZone", 1), Kit.Num("PenPerSec", 0)
		local m = math.max(1, Kit.Num("GiftMult", 1)) -- the x2 money pass: PenPerSec holds it, the claim applies it once
		local function gift(def, last)
			return math.floor(EventsConfig.Gift(def, zone, if last > 0 then perSec / m else 0) * m)
		end
		local lastDaily = tonumber(p.LastDailyClaimUnix) or 0
		for i, day in days do
			local was = day.State
			local state = if i <= ticked then "done" elseif not loaded then "locked" elseif i ~= nextDay then "locked" elseif ready then "ready" else "next"
			day.Set(state)
			if was == "ready" and state == "done" then -- claimed with the window open: the payoff, the stamp slams down
				day.Hold = os.clock() + 1.4
				UITheme.pop(day.Face, 1.3, 0.45)
				UITheme.pop(day.Stamp, 2.4, 0.3)
				if UITheme.shake then
					task.delay(0.25, function()
						if day.Col.Parent then
							UITheme.shake(day.Col)
						end
					end)
				end
				flash(day.Face, day.Face.ZIndex + 12)
				Kit.feathers(scene, UDim2.fromScale(day.X, day.Y), LIT, 12)
				UITheme.countTo(day.Amount, 0, day.Value, 0.7, { Prefix = "+$" })
				UITheme.pop(day.Amount, 1.5, 0.4)
				UITheme.pop(streak, 1.25, 0.4)
			end
			if os.clock() >= day.Hold then
				day.Amount.Visible = not (phone and state == "done") -- a phone's tile is too narrow for the word: the stamp says it
				if state == "done" then
					day.Amount.Text = "CLAIMED"
				else
					day.Value = gift(day.Reward, lastDaily)
					day.Amount.Text = "+$" .. UITheme.fmtShort(day.Value)
				end
				paint(day.Amount, if state == "done" or day.Grand then "White" else "Gold") -- gold on the gold tile did not read
			end
			if day.State7 and state == "next" then
				day.State7.Time.Text = UITheme.fmtClock(left)
			end
		end
		for i in trail do
			lightTrail(i, i <= ticked, first)
		end
		streakText.Text = if phone then string.format("%d/%d", ticked, n) else string.format("STREAK %d/%d", ticked, n)
		clock.Text = if not loaded then "..." elseif ready then string.format(if phone then "DAY %d READY!" else "DAY %d IS READY!", nextDay)
			elseif phone then UITheme.fmtClock(left) else "NEXT DAY IN " .. UITheme.fmtClock(left)
		paint(clock, if ready and loaded then "Cash" else "Gold")
		local claims = if type(p.IslandChestClaims) == "table" then p.IslandChestClaims else {}
		for _, e in chests do
			local last = tonumber(claims[e.Key]) or 0
			local wait = last + e.Def.CooldownSeconds - now
			local was = e.Open
			e.Set(wait <= 0 and loaded)
			if was == true and not e.Open then -- claimed with the window open
				e.Hold = os.clock() + 1.4
				UITheme.pop(e.Slab, 1.12, 0.4)
				flash(e.Slab, e.Slab.ZIndex + 8)
				Kit.feathers(body, e.At, LIT, 10)
				UITheme.countTo(e.Amount, 0, e.Value, 0.7, { Prefix = "+$" })
			end
			if os.clock() >= e.Hold then
				e.Value = gift(e.Def, last)
				e.Amount.Text = "+$" .. UITheme.fmtShort(e.Value)
			end
			e.Time.Text = if loaded then UITheme.fmtClock(wait) else "..."
			if e.Open and e.Lid and not reduced() and os.clock() >= e.NextGlint then -- a ready chest's lid glints now and then
				e.NextGlint = os.clock() + 2.6
				glint(e.Lid, 0.34)
			end
		end
		first = false
	end
	Kit.watch(bag, { "DailyStreak", "LastDailyClaimUnix", "IslandChestClaims" }, { "BestZone", "DataLoaded", "PenPerSec" }, tick)
	tick()
	if not reduced() then -- the stops land one after another along the trail
		for i, day in days do
			day.Col.Visible = false
			task.delay(0.1 + 0.06 * i, function()
				if day.Col.Parent then
					day.Col.Visible = true
					UITheme.pop(day.Col, 0.4, 0.32)
				end
			end)
		end
	end
	task.spawn(function()
		while alive do
			task.wait(1)
			if alive then
				local ok, err = pcall(tick)
				if not ok then
					warn("[DailyScreen] tick failed: " .. tostring(err))
				end
			end
		end
	end)
	return bag.clear
end

return DailyScreen
