--!nocheck
-- DailyScreen. Day 22 rebuild (owner's north star, docs/NORTH_STAR.md: Tap Simulator REBORN's UI, layout and look;
-- TSR-04 is its daily timeline, ours is a flight). Day 23 art pass (owner: the daily icons "still look a little wierd
-- and unpolished"): each day is a tile in its reward's colour (blue, purple, pink as the cash grows) showing what it
-- gives: the cash picture (bills, a pile, a sack), the amount, a DAY n tag on its top edge and the luck it adds on a
-- clover pill over its foot. The streak (a flame) and the countdown are TSR's plaques in the window's top bar, their
-- icons bigger than the plaques. A claim pops the tile and counts the amount up.
-- Day 24 art pass (owner: the icons and the background "arent up to par"; art from tools/ui_daily_art.py): the sky is a
-- painted scene (floating temple islands over a cloud sea) with turning sunbeams and drifting feathers; each day shows a
-- bigger pile of cash from one six-step set; a thick rope joins the days; a locked day wears a bare tilted padlock.
-- Day 25 (owner: the menu "looks too linear for the top claim part"; and pets that "pop out and become 3D" as TSR-02's
-- shop pets do): days 1-6 are stops on a winding trail that climbs across the sky, each on its own cloud, low and high
-- in turn and a little bigger day by day, the rope a smooth curve between them; today's stop lifts and pulses under
-- its CLAIM! bubble; a claimed day is stamped with a tilted tick that slams down. Day 7 is the hero at the trail's end:
-- a big gold card whose pet turns on a cloud and rises out over the card's top edge, ringed in a dark outline
-- (Kit.popOut), with its own CLAIM / countdown / padlock row inside the card.
-- 2026-12-21 (owner: "The glow escapes the whole UI ... I like the background but the bottom should have the same level of
-- effort as that"; art from tools/art/ui_rewards_art.py): one painted scene fills the window. The sky runs down into a
-- marble terrace on the clouds, and on it stand three carved altars (wood, silver, gold) with the winged chests; the
-- name, boosts and CLAIM! or countdown are on the altar's panel. A ready chest stands before a turning gold sun with its
-- lid up, light rising out of it, sparkles and a hop now and then; a cooling one is shut, in blue shade and still.
-- Nothing leaves the window: all light and scenery is in one CanvasGroup (RewardFx says why), the claim burst in another.
-- 2026-12-22 (owner: "make sure no backgrounds are stale solids"): every day tile has a painted sky of its own that drifts
-- and rays that turn; the altars' panels are woven with winged suns.
-- 2026-12-22, evening (owner: "keep it more simple and traditional for the animated backgrounds"): the spiked gold suns behind
-- today's day and the ready chests are broad soft beams.
-- 2026-12-26 (owner: pets and boosts "instead of money", and a day 2 that "is really good"): from day 2 on a tile shows the
-- pet it gives in place of the cash, day 2's is the biggest of the six and turns from the first day on; beside a chest stands
-- the pet that is in it. The boosts are named with their minutes.
-- Streak rules mirror HubServer: CooldownHours between claims, back to day 1 after GraceHours, round again after day
-- 7. Amounts grow with the player (EventsConfig.Gift), so a gift is worth opening on day 1 and on day 60.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local Fx = require(script.Parent:WaitForChild("RewardFx"))

local DailyScreen = {}
DailyScreen.Window = { Look = "TSR", Size = { 0.76, 0.7 } }

local C = UITheme.Colors
local hex = Color3.fromHex
local K = ColorSequenceKeypoint.new
-- the chests rise in tiers: each one's pictures (rew_altar_, rew_chest_ and rew_lid_ + Art), its width / height, its area
-- against the others, and the whole chest that stands in until those are uploaded
local CHESTS = {
	{ Key = "1h", Text = "HOURLY", Art = "wood", Icon = "icon_chest", Aspect = 512 / 497, Area = 0.86 },
	{ Key = "6h", Text = "6 HOURS", Art = "silver", Icon = "icon_chest_silver", Aspect = 512 / 369, Area = 1 },
	{ Key = "24h", Text = "DAILY", Art = "gold", Icon = "icon_chest_gold", Aspect = 512 / 425, Area = 1.02 },
}
local WINNINGS = { "rew_bill", "rew_coin", "rew_bill", "vfx_feather", "rew_coin", "vfx_star4" } -- what flies out of a claim
local PRIZES = { "icon_luck", "vfx_feather", "vfx_star4" } -- and out of a chest
local RESTING, RESTING_ALTAR = hex("#A9B6DC"), hex("#B9C3E4") -- a cooling chest and its altar stand in blue shade
local TIER = { { hex("#86D8FF"), hex("#2F86F0") }, { hex("#D7A2FF"), hex("#8F45E8") }, { hex("#FF9FD6"), hex("#E0389F") } } -- days 1-2, 3-4, 5-6
local BOOST = { -- the boosts, in PlaytimeScreen's colours
	Potion = { Icon = "icon_potion", Pair = { hex("#FF7AC8"), hex("#B51FD0") } },
	Money = { Icon = "icon_cash_sack", Pair = { hex("#FFC83A"), hex("#F2560B") } },
	Train = { Icon = "icon_wingpower", Pair = { hex("#5FE3FF"), hex("#2450F0") } },
}
local GRAND = { hex("#FFE66B"), hex("#F59A0A") }
local DONE = { hex("#A8F56E"), hex("#2EB43A") }
local TAG = { hex("#3550A6"), hex("#1A2B66") }
local CHIP = { hex("#7BE65A"), hex("#25A532") }
local SKY = ColorSequence.new({ K(0, hex("#2C74F5")), K(0.55, hex("#63C0FF")), K(1, hex("#A8DEFF")) })
local LIT = hex("#FFE45B") -- the light of what is ready
local SUN = hex("#FFC93C") -- the soft beams behind it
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

local reduced, picture = Fx.reduced, Fx.picture

-- gradient text whose colours follow the state (repaints only on a change)
local function paint(label, pair)
	if label:GetAttribute("Paint") ~= pair then
		label:SetAttribute("Paint", pair)
		UITheme.gradText(label, pair)
	end
end

-- a see-through button over a whole piece: the piece lifts under the mouse and is the tap target (twin: a second frame of
-- the same place and size that moves with it, for a chest's art in the scene under its words). rects: its parts
local function hitOver(piece, rects, z, onTap, twin)
	local lifts = {}
	for _, p in { piece, twin } do
		local lift = Instance.new("UIScale")
		lift.Name = "PopScale" -- shared with UITheme.pop: one UIScale on a piece
		lift.Parent = p
		table.insert(lifts, lift)
	end
	local function to(scale, kick)
		for _, lift in lifts do
			UITheme.spring.set(lift, scale, kick)
		end
	end
	for _, rect in rects do
		local hit = Instance.new("TextButton")
		hit.Name, hit.Text, hit.AutoButtonColor, hit.BackgroundTransparency = "Hit", "", false, 1
		hit.AnchorPoint, hit.ZIndex = Kit.CENTER, z
		Kit.place(hit, rect[1], rect[2], rect[3], rect[4])
		hit.Parent = piece
		hit.MouseEnter:Connect(function()
			to(1.05, 2)
		end)
		hit.MouseLeave:Connect(function()
			to(1)
		end)
		hit.MouseButton1Down:Connect(function()
			to(0.95, -0.5)
		end)
		hit.MouseButton1Up:Connect(function()
			to(1)
		end)
		hit.Activated:Connect(onTap)
	end
end

-- a rounded pill with a gradient face, a dark edge and a light line inside (the day tags and luck chips)
local function pill(parent, name, rect, pair, z)
	return Kit.slab(parent, { Name = name, Rect = rect, Pair = pair, Foot = false, Corner = 0.5, Light = 0.45, ZIndex = z })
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

	------------------------------------------------------------------------------------------------ the scene
	-- One painting fills the body. In px: the terrace's rail stands at `rail`; `k` is the size of one px of its picture
	-- (1584 x 450, the rail at row 112, solid from row 96), as wide as the window, or wider where its floor would end over
	-- the window's foot; the sky hangs from the top and reaches in under the terrace's faded upper edge.
	local W, H = d.W, d.H
	local CORNER = 0.04
	local rail = (if phone then 0.6 else 0.625) * H
	local k = math.max(W / 1584, (H - rail) / 330)
	local skyH = math.max(W / 3.24, rail - 10 * k)
	local scene = Kit.slab(body, { Name = "Sky", Rect = { 0.5, 0.5, 1, 1 }, Pair = { C.White, C.White }, Foot = false, Corner = CORNER, Light = 0 })
	scene:FindFirstChildOfClass("UIGradient").Color = SKY
	local sz = scene.ZIndex
	local art = Fx.group(scene, "Art", CORNER, sz) -- everything painted or lit; it cuts at the window's edge
	Fx.edge(scene, CORNER, sz + 1, { LightAlpha = 0.95, Bevel = false })
	local painting = picture(art, "Scene", "ui_daily_sky", { 0.5, skyH / 2 / H, 1, skyH / H }, sz)
	if painting then
		painting.ScaleType = Enum.ScaleType.Crop
	end
	Fx.halves(art, "Terrace", "rew_terrace", { 0.5, (rail + 113 * k) / H, 1584 * k / W, 450 * k / H }, sz + 1)
	-- sunbeams that turn slowly from the top right, over the terrace too; feathers drifting down across the open places
	UITheme.rays(art, { Color = hex("#FFF1BF"), Alpha = 0.2, Size = 1.7, Position = UDim2.fromScale(0.93, -0.1), Spin = 70, ZIndex = sz + 1 })
	Fx.feathers(art, H / W, { { 0.3, 0.06, 0.06, 5.5, sz + 2 }, { 0.62, 0.04, 0.052, 6.8, sz + 2 }, { 0.335, 0.52, 0.055, 7.4, sz + 9 }, { 0.665, 0.5, 0.048, 6.1, sz + 9 } })
	-- two clouds lap over the foot of the scene, nearest of all
	for i, f in { { 0.02, "ui_cloud_b" }, { 0.985, "ui_cloud_a" } } do
		local cloud = picture(art, "Front" .. i, f[2], { f[1], 1, 0.2, 0.2 * 0.42 * W / H }, sz + 9, nil, 0.97)
		if cloud then
			Kit.loop(cloud, 6 + i, { Position = UDim2.fromScale(f[1] + 0.012, 1) })
		end
	end
	local burst = Fx.layer(scene, CORNER, sz + 40)

	------------------------------------------------------------------------------------------------ the days
	-- they climb across the sky's band, the top `band` of the window. The stops of days 1-6 (TileH: the base stop's height in
	-- the band, TileW: the most it may be as a share of the window's width; Ys: centres as shares of the
	-- band, low and high in turn and climbing; Grow: each day this much bigger than the one before; Lift: how far today's
	-- stop rises; Day2: how much bigger day 2 is, the pet to come back for), the text and pill sizes as shares of the base stop's
	-- height (one px size on every stop), and day 7's card: GTop / GBot in the band, its pieces in its own heights (Pop = how
	-- far a tap over its top edge still counts, Feet = where the pet stands, Pet = its frame, y and h: the preview keeps room
	-- round the pet, so the frame is half as tall again as the pet; Name / Amount / State = y, h; Lock = the padlock against
	-- its row). The low stops hang between
	-- the chests under them, the card over the gold one stops short of its wings.
	-- A phone's tiles are wider than high and its lines are a third of a tile, all in letters a child can read (2027-01-02: at 10 px "x2 30m" and
	-- "SAVE ALL 3!" lost their ends); GW = the most day 7's card may have of the width
	local S = if phone then { TileH = 0.45, TileW = 0.088, Aspect = 1.32, Grow = 0.012, Ys = { 0.57, 0.4, 0.57, 0.39, 0.56, 0.38 }, Day2 = 1.08, Lift = 0.02, Tag = 0.31, TagW = 0.74, Chip = 0.3, ChipW = 0.94, Amount = 0.29, Pic = 0.46, Bubble = 0.37, Badge = 0.3,
			GTop = 0.2, GBot = 0.75, GAspect = 1.5, GW = 0.165, TagW7 = 0.42, ChipW7 = 0.56, Pop = 0.27, Feet = 0.43, Pet = { -0.055, 1.06 }, Amount7 = { 0.55, 0.24 }, State7 = { 0.79, 0.24 }, Lock = 0.95 }
		else { TileH = 0.38, TileW = 0.115, Aspect = 0.78, Grow = 0.06, Ys = { 0.65, 0.47, 0.63, 0.4, 0.61, 0.41 }, Day2 = 1.25, Lift = 0.04, Tag = 0.16, TagW = 0.62, Chip = 0.16, Amount = 0.19, Pic = 0.58, Bubble = 0.25, Badge = 0.32,
			GTop = 0.175, GBot = 0.8, GAspect = 0.82, GW = 0.19, ChipW = 0.84, TagW7 = 0.46, ChipW7 = 0.54, Pop = 0.27, Feet = 0.5, Pet = { 0.095, 0.9 }, Name7 = { 0.6, 0.085 }, Amount7 = { 0.7, 0.11 }, State7 = { 0.84, 0.13 }, Lock = 1.25 }
	local band = if phone then 0.64 else 0.655
	local bh = band * H -- px
	local th0 = math.min(S.TileH * bh, S.TileW * W) -- the width decides on a tablet and a 16:9 phone, or the six stops touch
	local tagPx, chipPx, amountPx, bubPx = S.Tag * th0, S.Chip * th0, S.Amount * th0, S.Bubble * th0
	local gh = (S.GBot - S.GTop) * bh
	local gwid = math.min(S.GW * W, gh * S.GAspect)
	local GX, GY = 1 - 0.016 - gwid / 2 / W, (S.GTop + S.GBot) / 2 * band
	UITheme.glow(art, UDim2.fromScale(GX, GY - 0.07), UDim2.fromScale(0.8, 0.8), hex("#FFF6C8"), 0.75, sz)
	-- the light that turns behind today's stop (tick puts it there): one for the seven, in the scene's group
	local sun = picture(art, "TodaySun", "ray_soft", { 0.5, 0.5, 0, 0 }, sz + 3, SUN, 0.35)
	Fx.spin(sun, 48)

	-- the parts every day shares: its tile, the DAY tag, the luck and boost chips, the stamp, the claim payoff. `stop` is the frame
	-- that lifts and pulses (inside col, which takes the hover).
	local function makeDay(i, X, Y, w, h, grand)
		local r = rewards[i]
		local petGift, boostGift, saveGift = nil, nil, nil
		for _, d in r.Gifts do
			local g = EventsConfig.GiftFor(d, Fx.alwaysSaves())
			if g.Kind == "Pet" then
				petGift = g
			elseif d.Kind == "SaveAll" then
				saveGift = g -- the picture of a day without a pet (2x Luck for one whose pass always saves all three)
			else
				boostGift = g
			end
		end
		local col = Kit.box(scene, "Day" .. i, { X, Y, w / W, h / H }, sz + 2)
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
		-- the tile: the reward's colour (Day 7 gold, with its own rays), what it gives, then the dim and stamp of a state
		local pair = if grand then GRAND else TIER[math.min(#TIER, math.ceil(i / 2))]
		local corner = if grand then 0.1 else 0.14
		local face, rays = Kit.slab(stop, { Name = "Face", Rect = { 0.5, 0.5, 1, 1 }, Pair = pair, Corner = corner, Light = 0, ZIndex = z + 1, Rays = if grand then 0.55 else nil, RaysAt = { 0.5, 0.3 }, RaysSize = 0.95, RaysBy = "X", RaysSpin = 16 })
		-- its sky: the week is a flight from the morning wind over dusk and sunset to the golden sun, one cell each of
		-- rew_days (2 x 2 of 512 px), seen through a window that slides slowly along it
		local sky = picture(face, "Paint", "rew_days", { 0.5, 0.5, 1, 1 }, z + 1)
		if sky then
			UITheme.corner(sky, corner)
			local cell, tall = if grand then 3 else math.ceil(i / 2) - 1, k
			local sw, sh = math.min(440, 440 / tall), math.min(440, 440 * tall)
			local x, y = cell % 2 * 512 + 6, cell // 2 * 512 + (512 - sh) / 2
			sky.ImageRectSize, sky.ImageRectOffset = Vector2.new(sw, sh), Vector2.new(x, y)
			Kit.loop(sky, 11 + i, { ImageRectOffset = Vector2.new(x + 500 - sw, y) })
		end
		if rays then
			rays.ZIndex = z + 2
		end
		local edge = Fx.edge(face, corner, z + 4, { LightAlpha = 0.45 })
		UITheme.gloss(face, 0.16)
		local dim = UITheme.frame(face, { Name = "Dim", Color = hex("#1A2550"), Transparency = 0.45, ZIndex = z + 5 })
		UITheme.corner(dim, corner)
		local amountY = if grand then S.Amount7[1] else 1 - chipS / 2 - amountS / 2 - (if phone then 0 else 0.02)
		local amount = Kit.text(face, { Name = "Amount", Rect = { 0.5, amountY, 0.92, if grand then S.Amount7[2] else amountS }, ZIndex = z + 6, Stroke = 0.14 })
		local picY, petName, state7, saveView = nil, nil, nil, nil
		if grand then
			-- the hero: the pet stands on a cloud and rises out over the card's top edge; its name, the amount and a row
			-- for CLAIM! / the countdown / the padlock under it (a bubble over it would sit on the pet's head)
			if S.Name7 then
				petName = Kit.text(face, { Name = "PetName", Rect = { 0.5, S.Name7[1], 0.92, S.Name7[2] }, ZIndex = z + 6, Stroke = 0.14 })
				UITheme.gradText(petName, "White")
			end
			picture(face, "Cloud", "ui_cloud_a", { 0.5, S.Feet - 0.01, 0.86, 0.2 }, z + 2)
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
			state7.Lock = UITheme.icon(face, "icon_lock", { Name = "Lock", Size = UDim2.fromScale(sh7 * S.Lock * k, sh7 * S.Lock), Position = UDim2.fromScale(0.5, sy), ZIndex = z + 7 })
			state7.Lock.Rotation = 10
		else
			picY = tagS / 2 + S.Pic / 2 + 0.02
			local r = math.min(0.96, 1.96 * picY * k) -- a disc inside the tile, in its widths
			Fx.spin(picture(face, "Beams", "ray_soft", { 0.5, picY, r, r / k }, z + 2, nil, 0.35), 44 + i)
			UITheme.glow(face, UDim2.fromScale(0.5, picY), UDim2.fromScale(0.95, 0.95 / k), C.White, 0.45, z + 2)
			if saveGift and saveGift.Kind == "SaveAll" then
				saveView = Fx.saveAll(face, { 0.5, picY, 0.94, S.Pic }, if phone then z + 6 else z + 3, phone)
			elseif saveGift then
				UITheme.icon(face, "icon_potion", { Name = "Pic", Size = UDim2.fromScale(0.94, S.Pic), Position = UDim2.fromScale(0.5, picY), ZIndex = z + 3 })
			elseif not petGift then
				UITheme.icon(face, "icon_cash_fan", { Name = "Pic", Size = UDim2.fromScale(0.94, S.Pic), Position = UDim2.fromScale(0.5, picY), ZIndex = z + 3 })
			end
		end
		local mark = stamp(stop, 0.5, picY, if grand then 0.3 else S.Pic * 0.9, k, z + 12)
		-- on its edges: the DAY n tag on top and the luck it adds on its foot (day 7's side by side on its foot, so the
		-- pet's head has the top edge), the 2x boost and its minutes under that, and a padlock tilted on a locked stop's corner (Day 24: the navy disc round it
		-- read as clutter on six tiles)
		local tag = pill(stop, "Tag", if grand then { S.TagW7 / 2, 1, S.TagW7, tagS * (if phone then 1 else 1.15) } else { 0.5, 0, S.TagW, tagS }, TAG, z + 9)
		tag.Rotation = if grand then -4 else 0
		Kit.text(tag, { Name = "Label", Text = "DAY " .. i, Rect = { 0.5, 0.5, 0.92, 0.84 }, ZIndex = tag.ZIndex + 2, Stroke = 0.14 })
		local chipW = if grand then S.ChipW7 else S.ChipW
		local ck = chipS * k / chipW -- the chip's height as a share of its width
		local function chipAt(name, y, pair, icon, text)
			local p = pill(stop, name, { if grand then 1.005 - chipW / 2 else 0.5, y, chipW, chipS }, pair, z + 9)
			UITheme.icon(p, icon, { Name = "Icon", Size = UDim2.fromScale(ck * 1.35, 1.35), Position = UDim2.fromScale(ck * 0.42, 0.45), ZIndex = p.ZIndex + 2 })
			local cx0 = ck * 0.98
			Kit.text(p, { Name = "Value", Text = text, Rect = { (cx0 + 0.96) / 2, 0.5, 0.96 - cx0, 0.84 }, ZIndex = p.ZIndex + 2, Stroke = 0.14 })
			return p
		end
		local boost = chipAt("Boost", 1 + chipS * (if phone then 0.98 else 1.08), BOOST[boostGift.Kind].Pair, BOOST[boostGift.Kind].Icon, "x2 " .. boostGift.Minutes .. "m")
		local chip = chipAt("Luck", 1, CHIP, "icon_luck", "x" .. r.LuckX)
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
			local tail = UITheme.frame(bubble, { Name = "Tail", Color = UITheme.shade(UITheme.Gradients.Lime[2], -0.12), Size = UDim2.fromScale(0.42, 0.42), Position = UDim2.fromScale(0.5, 0.8), ZIndex = bubble.ZIndex })
			tail.SizeConstraint = Enum.SizeConstraint.RelativeYY
			tail.Rotation = 45
			UITheme.corner(tail, 0.2)
			UITheme.outline(tail, { LightAlpha = 0 })
			local btn = Kit.button(bubble, { Name = "Claim", Text = "CLAIM!", Kind = "Lime", Corner = 0.4, Rect = { 0.5, 0.42, 1, 0.84 }, ZIndex = bubble.ZIndex + 1, OnActivated = claimDay })
			btn.Active = false -- the tile's Hit takes the tap; this shows the state (and answers the Studio QAPress seam)
			if phone then
				btn.Label.Size = UDim2.fromScale(0.94, 0.88)
			end
			UITheme.shine(btn, { Alpha = 0.4, Every = 2.4 })
			Kit.loop(bubble, 0.55, { Position = UDim2.fromScale(0.5, slotY - bubS * 0.2) })
			soon = UITheme.icon(stop, "icon_timer", { Name = "Next", Size = UDim2.fromScale(bubS * k * 1.15, bubS * 1.15), Position = UDim2.fromScale(0.5, slotY + bubS * 0.05), ZIndex = z + 13 })
			Kit.loop(soon, 0.9, { Rotation = 10 })
		end
		local lift = S.Lift * bh / h -- today's rise, in this stop's heights
		-- Sun: where the light behind it stands while it is today's, and how wide it is (px)
		local day = { Reward = r, Money = if boostGift.Kind == "Money" then boostGift else nil, Boost = boost, Col = col, Face = face, Stamp = mark, Amount = amount, X = X, Y = Y, Grand = grand, Value = 0, Hold = 0, State = nil, State7 = state7,
			SunY = if grand then Y else Y - lift * h / H, Sun = h * (if grand then 1.5 else 1.75) }
		local view, species = nil, nil
		local function fade() -- a claimed pet fades back with its tile
			for _, v in if view then view:GetChildren() else {} do
				if v:IsA("ViewportFrame") then
					v.ImageTransparency = if day.State == "done" then 0.45 else 0
				end
			end
		end
		-- the pet the server gives that day, with its mutation; made again when it is another one (a new best section). Day 2's
		-- and day 7's turn all the time
		function day.Fit(zone)
			local id = petGift and EventsConfig.GiftPet(petGift, zone)
			if not id or id == species then
				return
			end
			species = id
			if view then
				view:Destroy()
			end
			local live = grand or (i == 2 and not phone)
			local rect = if grand then { 0.5, S.Pet[1], S.Pet[2] * 1.273, S.Pet[2] } elseif live then { 0.5, picY + 0.01, 1.08, S.Pic * 1.4 } else { 0.5, picY, 1.1, S.Pic * 1.15 }
			view = Fx.pet(stop, id, petGift.Mut, rect, z + 3, if live then "live" elseif phone then nil else "turn")
			if live then
				Kit.loop(view, 1.4, { Position = UDim2.fromScale(0.5, rect[2] - 0.015) })
			end
			if petName then
				petName.Text = string.upper(petGift.Size .. " " .. PetsConfig.Get(id).Name)
			end
			fade()
		end
		function day.Set(state)
			if day.State == state then
				return
			end
			day.State = state
			face:FindFirstChildOfClass("UIGradient").Color = Kit.slabSeq(if state == "done" then DONE else pair)
			if sky then
				sky.Visible = state ~= "done" -- a claimed day is green, its rays still turning
			end
			dim.Visible = state == "done" or (state == "locked" and not grand)
			dim.BackgroundTransparency = if state == "done" then 0.6 else 0.7
			mark.Visible, chip.Visible = state == "done", state ~= "done"
			if saveView then
				saveView.Visible = state ~= "done" -- its words shone through the stamp
			end
			if badge then
				badge.Visible = state == "locked"
			end
			if bubble then
				bubble.Visible, soon.Visible = state == "ready", state == "next"
			end
			if state7 then
				state7.Claim.Visible, state7.Wait.Visible, state7.Lock.Visible = state == "ready", state == "next", state == "locked"
			end
			fade()
			edge.OutlineLight.Color = if state == "ready" then LIT else C.White
			edge.OutlineLight.Transparency = if state == "ready" then 0 else 0.55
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
		local bottom = 1 + chipS * 1.6
		hitOver(col, { { 0.5, (top + bottom) / 2, if phone then 1 else 1.1, bottom - top } }, z + 30, function()
			if readyDay == i then
				claimDay()
			elseif day.State ~= "done" and UITheme.shake then
				UITheme.shake(col) -- not yet
				if saveGift and saveGift.Kind == "SaveAll" then
					Kit.Toast("Info", { Text = "On one landing you save all 3 pets!" })
				end
			end
		end)
		days[i] = day
	end

	-- the climb: days 1-6 evenly across the sky to day 7's card, each a little bigger than the one before, on its own
	-- cloud (behind the path)
	local size = {}
	for i = 1, n - 1 do
		local th = th0 * (if i == 2 then S.Day2 else 1 + S.Grow * (i - (n / 2)))
		size[i] = { th * S.Aspect, th }
	end
	local x1 = 0.022 + size[1][1] / 2 / W
	local x6 = GX - gwid / 2 / W - 0.03 - size[n - 1][1] / 2 / W
	for i = 1, n - 1 do
		local X, Y = x1 + (x6 - x1) * (i - 1) / math.max(n - 2, 1), S.Ys[i] * band
		local w, h = size[i][1], size[i][2]
		local cloud = picture(art, "Cloud" .. i, if i % 2 == 0 then "ui_cloud_b" else "ui_cloud_a", { X, Y + h * 0.42 / H, w * 1.7 / W, h * 0.5 / H }, sz + 2)
		if cloud then
			cloud.ScaleType = Enum.ScaleType.Fit
			cloud.ImageTransparency = 0.05
		end
		makeDay(i, X, Y, w, h, false)
	end
	makeDay(n, GX, GY, gwid, gh, true)

	-- the path (owner, 2026-12-22, on the zigzag rope before it: "doesnt look the best"): a stream of wind that swings from
	-- day to day behind the stops into day 7's card, gold and flowing as far as the player has come, pale and still for the
	-- days to come; feathers ride it all the way. One strip (rew_path: the gold row over the pale one, repeating every LOOP
	-- of its px) cut into short pieces along the curve, as the Sky Tree's boughs. In px, written as Scale.
	local LOOP, ROW = 128, 64
	local thick = math.max(bh * (if phone then 0.13 else 0.092), 9)
	local px, steps = ROW / thick, if phone then 22 else 30
	local way, run, flow = {}, 0, 0 -- way: every point of the path as { At, S (px from its start), Turn }
	local function aim(c)
		c.L.ImageRectOffset = if c.Lit then Vector2.new((c.X - flow) % LOOP, 0) else Vector2.new(c.X, ROW)
	end
	for i = 1, n - 1 do
		local a, b = Vector2.new(days[i].X * W, days[i].Y * H), Vector2.new(days[i + 1].X * W, days[i + 1].Y * H)
		if i == n - 1 then
			b = Vector2.new(b.X, (S.GTop + 0.45 * (S.GBot - S.GTop)) * bh)
		end
		-- it leaves a stop level and meets the next one level, a little inside their edges
		local out = a + Vector2.new(0.4 * size[i][1], 0)
		local into = b - Vector2.new(0.4 * (if i == n - 1 then gwid else size[i + 1][1]), 0)
		local bend = Vector2.new(0.55 * (into.X - out.X), 0)
		-- the curve in fine steps, then cut wherever its length and its turning add up to the next share: short pieces where
		-- it bends, so no corner shows
		local walk, sum, was = { out }, { 0 }, 0
		for s = 1, 160 do
			local u = s / 160
			local v = 1 - u
			walk[s + 1] = v * v * v * out + 3 * v * v * u * (out + bend) + 3 * v * u * u * (into - bend) + u * u * u * into
			local d = walk[s + 1] - walk[s]
			local turn = math.atan2(d.Y, d.X)
			sum[s + 1] = sum[s] + 0.35 * d.Magnitude / thick + math.abs(turn - was)
			was = turn
		end
		local pts, j = { a, out }, 1
		for s = 1, steps do
			local goal = sum[#sum] * s / steps
			while j < #walk - 1 and sum[j + 1] < goal do
				j += 1
			end
			table.insert(pts, walk[j]:Lerp(walk[j + 1], (goal - sum[j]) / (sum[j + 1] - sum[j])))
		end
		table.insert(pts, b)
		local function turnAt(s) -- radians from point s to the next; level before the first and after the last
			local d = if pts[s] and pts[s + 1] then pts[s + 1] - pts[s] else Vector2.xAxis
			return math.atan2(d.Y, d.X)
		end
		local leg = Kit.box(scene, "Path" .. i, { 0.5, 0.5, 1, 1 }, sz + 1)
		local pieces = {}
		for s = 1, #pts - 1 do
			local mid, len, turn = (pts[s] + pts[s + 1]) / 2, (pts[s + 1] - pts[s]).Magnitude, turnAt(s)
			-- longer by what closes the wedge at its sharper end and a hair: more would show as a notch in the outline
			local lap = thick * (math.tan(math.max(math.abs(turn - turnAt(s - 1)), math.abs(turn - turnAt(s + 1))) / 2) + 0.012)
			local im = picture(leg, "Piece", "rew_path", { mid.X / W, mid.Y / H, (len + lap) / W, thick / H }, s)
			if im then
				im.Rotation, im.ImageRectSize = math.deg(turn), Vector2.new(math.min((len + lap) * px, LOOP), ROW)
				table.insert(pieces, { L = im, X = (run - lap / 2) * px % LOOP })
			end
			table.insert(way, { At = mid, S = run + len / 2, Turn = math.deg(turn) })
			run += len
		end
		trail[i] = pieces
	end
	local function lightTrail(i, lit, now)
		local pieces = trail[i]
		if pieces.Lit == lit then
			return
		end
		pieces.Lit = lit
		for s, c in ipairs(pieces) do
			local function set()
				c.Lit = lit
				aim(c)
			end
			if lit and not now then -- the gold runs on to the next day
				task.delay(0.3 + 0.6 * s / #pieces, set)
			else
				set()
			end
		end
	end
	if not reduced() then
		local riders, clock = {}, 0
		for k = 1, 2 do
			local f = picture(scene, "Rider" .. k, "rew_path", { 0, 0, thick * 1.05 * 132 / ROW / W, thick * 1.05 / H }, sz + 1)
			if f then
				f.ImageRectOffset, f.ImageRectSize = Vector2.new(0, 2 * ROW), Vector2.new(132, ROW)
				table.insert(riders, f)
			end
		end
		bag.add(RunService.RenderStepped:Connect(function(dt)
			clock += dt
			flow = clock * 45 % LOOP
			for _, pieces in trail do
				if pieces.Lit then
					for _, c in ipairs(pieces) do
						aim(c)
					end
				end
			end
			for k, f in riders do
				local s, j = (clock / 15 + (k - 1) / #riders) % 1 * run, 2
				while j < #way and way[j].S < s do
					j += 1
				end
				local a, b = way[j - 1], way[j]
				local u = math.clamp((s - a.S) / (b.S - a.S), 0, 1)
				local at = a.At:Lerp(b.At, u)
				f.Position = UDim2.fromScale(at.X / W, (at.Y + math.sin(clock * 2.4 + k) * thick * 0.12) / H)
				f.Rotation = a.Turn + (b.Turn - a.Turn) * u + math.sin(clock * 1.7 + 2 * k) * 7
			end
		end))
	end

	------------------------------------------------------------------------------------------------ island chests
	-- One shrine per chest: the altar and, standing on it, the chest with its light and the pet that is in it beside it. The art is in the scene's group; the
	-- words and the button lie over it in a frame of the same place and size outside the group (a weak phone draws a group
	-- at half its size, which would blur them). In px: the altar is ah x aw, its foot just over the window's; its picture's
	-- empty panel (centre PY, PW x PH in its shares) takes the name over the boosts on the left and the button on the right.
	local PY, PW, PH = 0.5225, 0.76, 0.575
	local ah = math.min((if phone then 0.26 else 0.2) * H, W / 3 * 0.97 / 3.45)
	local aw = ah * 3.45
	local foot, stand = 0.996 * H, 0.88 * ah -- the altar's foot, and how high over it the chest stands
	local unit = (if phone then 0.25 else 0.274) * H -- a square of this side has a chest's area
	for i, c in CHESTS do
		local x = W * (2 * i - 1) / 6
		local ch = math.sqrt(unit * unit / c.Aspect * c.Area)
		local cw = ch * c.Aspect
		local box = stand + 1.25 * ch -- the height of the frame round both
		local rect = { x / W, (foot - box / 2) / H, aw / W, box / H }
		local shrine = Kit.box(art, "Shrine" .. c.Key, rect, sz + 4)
		local slab = Kit.box(scene, "Chest" .. c.Key, rect, sz + 4)
		local function at(dx, up, w, h) -- px right of its middle and over its foot, and a size, as shares of the frame
			return { 0.5 + dx / aw, 1 - up / box, w / aw, h / box }
		end
		local z = slab.ZIndex
		-- the chest and its light, behind the altar and before it: both move aside for a pet (e.Fit)
		local back, front = Kit.box(shrine, "Back", { 0.5, 0.5, 1, 1 }, 1), Kit.box(shrine, "Front", { 0.5, 0.5, 1, 1 }, 5)
		local pool = picture(back, "Shade", "vfx_glow", at(0, stand + 0.35 * ch, 1.1 * aw, 2 * ch), 1, hex("#203A8C"), 0.35)
		local glory = picture(back, "Sun", "ray_soft", at(0, stand + 0.55 * ch, 3.6 * ch, 3.6 * ch), 1, SUN, 0.25)
		local turn = Fx.spin(glory, 44 + 3 * i)
		local beam = picture(back, "Beam", "rew_beam", at(0, stand + 1.35 * ch, 1.35 * ch, 1.5 * ch), 2)
		if beam then
			Kit.loop(beam, 0.7 + i * 0.1, { ImageTransparency = 0.4 })
		end
		picture(shrine, "Shadow", "vfx_glow", at(0, 0.1 * ah, 1.12 * aw, 0.5 * ah), 3, hex("#1C2A66"), 0.55)
		local altar = picture(shrine, "Altar", "rew_altar_" .. c.Art, at(0, ah / 2, aw, ah), 4)
			or Kit.slab(shrine, { Name = "Altar", Rect = at(0, ah / 2, aw, ah), Pair = TIER[i], Corner = 0.16, ZIndex = 4 })
		picture(front, "Contact", "vfx_glow", at(0, stand + 0.03 * ch, 0.95 * cw, 0.18 * ch), 5, hex("#1B1030"), 0.75)
		-- the chest and its lid are one picture cut in two, laid on each other: shut is the lid in its place
		local rest = at(0, stand + ch / 2, cw, ch)
		local hop = Kit.box(front, "Hop", rest, 6)
		local chest = picture(hop, "Icon", "rew_chest_" .. c.Art, { 0.5, 0.5, 1, 1 }, 1)
		local lid = if chest then picture(hop, "Lid", "rew_lid_" .. c.Art, { 0.5, 0.5, 1, 1 }, 3) else nil
		if not chest then
			UITheme.icon(hop, c.Icon, { Name = "Icon", ZIndex = 1 })
		end
		local lit = {} -- what only a ready chest shows
		for _, g in { glory or false, beam or false } do
			if g then
				table.insert(lit, g)
			end
		end
		for j, p in { { -0.12, 0.15, 0.26 }, { 1.1, 0, 0.2 }, { 1, 0.8, 0.16 } } do
			local star = picture(hop, "Sparkle" .. j, "vfx_star4", { p[1], p[2], p[3], p[3] }, 4)
			if star then
				star.SizeConstraint = Enum.SizeConstraint.RelativeYY
				Kit.loop(star, 0.7 + j * 0.23, { ImageTransparency = 0.85, Size = UDim2.fromScale(p[3] * 0.4, p[3] * 0.4) }, j * 0.31)
				table.insert(lit, star)
			end
		end
		local pw, ph, mid = PW * aw, PH * ah, (1 - PY) * ah
		local title = Kit.text(slab, { Name = "Title", Text = c.Text, Rect = at(-0.25 * pw, mid + 0.25 * ph, 0.47 * pw, 0.44 * ph), ZIndex = z + 1, Stroke = 0.13 })
		UITheme.gradText(title, "White")
		local inside = Kit.box(slab, "Boosts", at(-0.25 * pw, mid - 0.25 * ph, 0.49 * pw, 0.44 * ph), z + 1)
		local btn, holder = Kit.button(slab, { Name = "Claim", Text = "CLAIM!", Kind = "Lime", TSR = true, Corner = 0.3, Rect = at(0.245 * pw, mid, 0.47 * pw, 0.88 * ph), ZIndex = z + 1, OnActivated = function()
			Kit.HubAction("ClaimChest", { Chest = c.Key })
		end })
		btn.Active = false -- the Hit takes the tap; this shows the state (and answers the Studio QAPress seam)
		UITheme.shine(btn, { Alpha = 0.4, Every = 2.8 + i * 0.5 })
		local wait = Kit.slab(slab, { Name = "Wait", Rect = at(0.245 * pw, mid, 0.47 * pw, 0.74 * ph), Pair = Kit.TSR.Well, Foot = false, Light = 0.12, Corner = 0.5, ZIndex = z + 1 })
		local wk = 0.74 * ph / (0.47 * pw)
		local beside = 0.9 - wk * 1.1 -- what the icon leaves for the time
		local roomy = beside * 0.47 * pw > 40 -- px: 23:59:59 in the smallest letters; most phones need the whole pill for it
		if roomy then
			UITheme.icon(wait, "icon_timer", { Name = "Icon", Size = UDim2.fromScale(wk * 1.2, 1.2), Position = UDim2.fromScale(wk * 0.55, 0.5), ZIndex = z + 2 })
		end
		local time = Kit.text(wait, { Name = "Time", Rect = if roomy then { (1 + wk * 1.1) / 2, 0.5, beside, 0.7 } else { 0.5, 0.5, 0.9, 0.7 }, ZIndex = z + 2, Stroke = 0.12 })
		local e = { Key = c.Key, Def = EventsConfig.Chests[c.Key], Slab = slab, Shrine = shrine, Time = time, Hold = 0, Open = nil, NextHop = 0, X = x / W, Y = (foot - stand - 0.55 * ch) / H, Sun = 3.2 * ch }
		local view, holds, resting = nil, nil, false
		-- what lies in it: the pet with its mutation, and each boost's picture and minutes. gift = tick's
		function e.Fit(zone, last, pays, gift)
			local pet, boosts, luck = nil, {}, 0
			for _, d in e.Def.Gifts do
				local g = EventsConfig.GiftFor(d, Fx.alwaysSaves())
				luck += if g.Kind == "Potion" then g.Minutes else 0
				if g.Kind == "Pet" then
					pet = g
				elseif g.Kind == "Potion" and luck > g.Minutes then -- the second one runs on after the first: one picture, both minutes
					for _, b in boosts do
						b[2] = if b[1] == BOOST.Potion.Icon then luck .. "m" else b[2]
					end
				else
					table.insert(boosts, { BOOST[g.Kind].Icon, if g.Kind == "Money" and pays then "+$" .. UITheme.fmtShort(gift(g, last)) else g.Minutes .. "m" })
				end
			end
			local id = if pet then EventsConfig.GiftPet(pet, zone) else nil
			local now = tostring(id)
			for _, b in boosts do
				now ..= b[2]
			end
			if now == holds then
				return
			end
			holds = now
			if view then
				view:Destroy()
				view = nil
			end
			local aside = UDim2.fromScale(if id then 0.45 else 0.5, 0.5)
			back.Position, front.Position = aside, aside
			if id then
				local tall = math.min(if phone then 0.85 * ch else ch, 0.36 * aw) -- px
				view = Fx.pet(slab, id, pet.Mut, at(0.3 * aw, stand + 0.47 * tall, tall, tall), z + 1, if phone then nil else "turn", true)
				view.View.ImageColor3 = if resting then RESTING else C.White
			end
			inside:ClearAllChildren()
			local share, tall = 1 / #boosts, 0.44 * ph / (0.49 * pw)
			local s = if phone and #boosts > 1 then 0.66 else 1.15 -- the icon: at full size two of them left a phone no room for "10m"
			for j, b in boosts do
				local x0 = if #boosts == 1 then 0.17 else (j - 1) * share -- one alone stands in the middle
				local wide = if #boosts == 1 then 0.66 else share
				UITheme.icon(inside, b[1], { Name = "Icon", Size = UDim2.fromScale(tall * s, s), Position = UDim2.fromScale(x0 + tall * 0.48 * s, 0.5), ZIndex = z + 2 })
				local l = Kit.text(inside, { Name = "Minutes", Text = b[2], Rect = { x0 + (tall * s + wide) / 2, 0.5, wide - tall * s - 0.01, 1 }, ZIndex = z + 2, Stroke = 0.13 })
				l.TextWrapped = false -- "20m" lost its m to a second line on a phone
				l.TextScaled = true -- TextWrapped off turns it off
				UITheme.gradText(l, "Gold")
			end
		end
		local function look(open)
			resting = not open
			if view then
				Fx.tint(view, if open then C.White else RESTING)
			end
			for _, g in lit do
				g.Visible = open
			end
			if pool then
				pool.Visible = not open
			end
			if turn then
				if open then
					turn:Play()
				else
					turn:Pause()
				end
			end
			for _, g in { chest or false, lid or false } do
				if g then
					g.ImageColor3 = if open then C.White else RESTING
				end
			end
			if altar:IsA("ImageLabel") then
				altar.ImageColor3 = if open then C.White else RESTING_ALTAR
			end
		end
		-- the lid: y (its share of the chest it stands over its place) and tilt
		local breath = nil
		local function swing(up, tilt, info)
			if not lid then
				return
			end
			if breath then
				breath:Cancel()
				breath = nil
			end
			local to = { Position = UDim2.fromScale(0.5, 0.5 - up), Rotation = tilt }
			if reduced() then
				lid.Position, lid.Rotation = to.Position, to.Rotation
			else
				TweenService:Create(lid, info, to):Play()
			end
		end
		local function openLid()
			swing(0.13, -5, TweenInfo.new(0.4, Enum.EasingStyle.Back, Enum.EasingDirection.Out))
			task.delay(0.42, function()
				if e.Open and lid and lid.Parent and not breath then
					breath = Kit.loop(lid, 0.8, { Position = UDim2.fromScale(0.5, 0.345), Rotation = -7 })
				end
			end)
		end
		function e.Set(open, paid)
			if e.Open == open then
				return
			end
			e.Open = open
			holder.Visible, wait.Visible = open, not open
			if open then
				look(true)
				openLid()
			elseif paid and not reduced() then -- the lid flies up as the winnings burst out, then falls shut and the chest rests
				swing(0.26, -13, TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out))
				task.delay(0.75, function()
					if not e.Open and slab.Parent then
						swing(0, 0, TweenInfo.new(0.4, Enum.EasingStyle.Bounce, Enum.EasingDirection.Out))
						look(false)
					end
				end)
			else
				look(false)
				swing(0, 0, TweenInfo.new(0))
			end
		end
		function e.Hop() -- two hops on the altar, the second lower
			for j, by in { 0.1, 0.045 } do
				task.delay((j - 1) * 0.32, function()
					if e.Open and hop.Parent then
						hop.Position = UDim2.fromScale(rest[1], rest[2])
						TweenService:Create(hop, TweenInfo.new(0.15, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, 0, true), { Position = UDim2.fromScale(rest[1], rest[2] - by * ch / box) }):Play()
					end
				end)
			end
		end
		-- the altar and what stands on it take the tap, not the corners beside that: the day tiles hang there
		local low = if phone then math.max(stand, UITheme.TOUCH_PX) else stand
		hitOver(slab, { at(0, low / 2, aw, low), if phone then at(0, stand + 0.5 * ch, 1.2 * cw, ch) else at(0.1 * aw, stand + 0.5 * ch, 0.76 * aw, ch) }, z + 30, function()
			if e.Open then
				Kit.HubAction("ClaimChest", { Chest = c.Key })
			elseif UITheme.shake then -- still cooling
				UITheme.shake(slab)
				UITheme.shake(shrine)
			end
		end, shrine)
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
		local pays = Fx.passOwner() -- then the 2x Money gifts are money
		local function gift(def, last)
			return math.floor(EventsConfig.Gift(def, zone, if last > 0 then perSec / m else 0) * m)
		end
		local lastDaily = tonumber(p.LastDailyClaimUnix) or 0
		for i, day in days do
			day.Fit(zone)
			local was = day.State
			local state = if i <= ticked then "done" elseif not loaded then "locked" elseif i ~= nextDay then "locked" elseif ready then "ready" else "next"
			day.Set(state)
			day.Boost.Visible = state ~= "done" and not (day.Money and pays)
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
				Fx.flash(day.Face, if day.Grand then 0.1 else 0.14, day.Face.ZIndex + 12)
				burst({ X = day.X, Y = day.Y, Size = day.Sun * 1.6, Bits = WINNINGS, Color = LIT, N = if day.Grand then 24 else 16 })
				UITheme.countTo(day.Amount, 0, day.Value, 0.7, { Prefix = "+$" })
				UITheme.pop(day.Amount, 1.5, 0.4)
				UITheme.pop(streak, 1.25, 0.4)
			end
			if os.clock() >= day.Hold then
				day.Amount.Visible = not (phone and state == "done") -- a phone's tile is too narrow for the word: the stamp says it
				if state == "done" then
					day.Amount.Text = "CLAIMED"
				else
					day.Value = gift(day.Reward, lastDaily) + (if day.Money and pays then gift(day.Money, lastDaily) else 0)
					day.Amount.Text = "+$" .. UITheme.fmtShort(day.Value)
				end
				paint(day.Amount, if state == "done" or day.Grand then "White" else "Gold") -- gold on the gold tile did not read
			end
			if day.State7 and state == "next" then
				day.State7.Time.Text = UITheme.fmtClock(left)
			end
		end
		local today = days[readyDay]
		if sun then
			sun.Visible = today ~= nil
			if today then
				Kit.place(sun, today.X, today.SunY, 1.5 * today.Sun / W, 1.5 * today.Sun / H)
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
			local open = wait <= 0 and loaded
			local paid = e.Open == true and not open -- claimed with the window open
			e.Set(open, paid)
			if paid then
				e.Hold = os.clock() + 1.4
				UITheme.pop(e.Slab, 1.1, 0.4)
				UITheme.pop(e.Shrine, 1.1, 0.4)
				burst({ X = e.X, Y = e.Y, Size = e.Sun, Bits = PRIZES, Color = LIT, N = 20 })
			end
			if os.clock() >= e.Hold then
				e.Fit(zone, last, pays, gift)
			end
			e.Time.Text = if loaded then UITheme.fmtClock(wait) else "..."
			if e.Open and not reduced() and os.clock() >= e.NextHop then
				e.NextHop = os.clock() + 2.7
				e.Hop()
			end
		end
		first = false
	end
	Kit.watch(bag, { "DailyStreak", "LastDailyClaimUnix", "IslandChestClaims", "MoneyBoostExpiresUnix" }, { "BestZone", "DataLoaded", "PenPerSec", "GiftMult", "PassesOwned" }, tick)
	tick()
	if not reduced() then -- the stops land one after another along the trail
		if sun then
			UITheme.pop(sun, 0.2, 0.6)
		end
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
