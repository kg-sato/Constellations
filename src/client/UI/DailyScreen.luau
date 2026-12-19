--!nocheck
-- DailyScreen. Day 22 rebuild (owner's north star, docs/NORTH_STAR.md: Tap Simulator REBORN's UI, layout and look;
-- TSR-04 is its daily timeline, ours is a flight). Day 23 art pass (owner: the daily icons "still look a little wierd
-- and unpolished"): each day is a tile in its reward's colour (blue, purple, pink as the cash grows) showing what it
-- gives: the cash picture (bills, a pile, a sack), the amount, a DAY n tag on its top edge and the luck it adds on a
-- clover pill over its foot. Days 1-6 climb left to right over a painted sky to day 7's big gold tile, where the pet
-- turns on a plinth. A tile is claimed (green, ticked, dimmed), ready (lit, rays, under a bobbing lime CLAIM! bubble),
-- next (a clock over it) or locked (dimmed, a padlock on its corner). The streak (a flame) and the countdown are TSR's
-- plaques in the window's top bar, their icons bigger than the plaques. Under the sky: the three Island Chests
-- (1h / 6h / 24h) as slabs in rising tiers with CLAIM! or, navy, their countdown. A claim pops the tile, stamps its
-- tick, puffs feathers and counts the amount up, and the rope to the next day turns gold.
-- Day 24 art pass (owner: the icons and the background "arent up to par", the chests "dont look the best, make them pop
-- out"; art from tools/ui_daily_art.py): the sky is a painted scene (floating temple islands over a cloud sea) with
-- turning sunbeams and drifting feathers; each day shows a bigger pile of cash from one six-step set; a thick rope
-- replaces the dotted trail; a locked day wears a bare tilted padlock. Each chest is big and tilted and floats out of
-- the top of its card over a light burst, its shadow breathing under it as it bobs, sparkling with a lid glint while
-- ready; the cards take the day tiers' blue, purple and pink so the wood, silver and gold chests stand out on them.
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
	for i, f in { { 0.14, 0.1, 0.1, 5.5 }, { 0.55, 0.05, 0.08, 6.8 } } do -- in the open sky over the climb
		local feather = picture(art, "Feather" .. i, "vfx_feather", { f[1], f[2], f[3] * sh / sw, f[3] }, sz)
		if feather then
			feather.ImageTransparency, feather.Rotation = 0.15, -30
			Kit.loop(feather, f[4], { Position = UDim2.fromScale(f[1] + 0.04, f[2] + 0.12), Rotation = 25 }, i)
		end
	end

	------------------------------------------------------------------------------------------------ the days
	-- px sizes shared by every tile; the shares under S are of a small tile's height
	-- (TagW of a tile's width, Aspect = width / height, GAspect the grand tile's, Plinth and Badge of a tile's width)
	local S = if phone then { TileH = 0.6, Aspect = 0.92, Tag = 0.2, TagW = 0.7, Chip = 0.2, Amount = 0.22, Pic = 0.46, Bubble = 0.3, Low = 0.615, High = 0.57, GTop = 0.1, GBot = 0.93, GAspect = 1.15, Plinth = 0.26, Badge = 0.3 }
		else { TileH = 0.4, Aspect = 0.76, Tag = 0.16, TagW = 0.62, Chip = 0.16, Amount = 0.19, Pic = 0.58, Bubble = 0.25, Low = 0.6, High = 0.39, GTop = 0.17, GBot = 0.9, GAspect = 0.82, Plinth = 0.36, Badge = 0.32 } -- GBot 0.9: the gold chest's wing rises ~44 px over its card
	local th = S.TileH * sh
	local tw = th * S.Aspect
	local tagPx, chipPx, amountPx, bubPx = S.Tag * th, S.Chip * th, S.Amount * th, S.Bubble * th
	local gh = (S.GBot - S.GTop) * sh
	local gwid = math.min(0.19 * sw, gh * S.GAspect)
	local GX, GY = 1 - 0.016 - gwid / 2 / sw, (S.GTop + S.GBot) / 2
	local sun = UITheme.glow(art, UDim2.fromScale(GX, GY), UDim2.fromScale(1.2, 1.2), hex("#FFF6C8"), 0.75, sz)
	if sun then
		sun:SetAttribute("Bleed", true)
	end

	local function makeDay(i, X, Y, w, h, grand)
		local r = rewards[i]
		local col = Kit.box(scene, "Day" .. i, { X, Y, w / sw, h / sh }, sz + 2)
		local z = col.ZIndex
		local k = h / w -- a square is sized by it
		local tagS, chipS, bubS = tagPx / h, chipPx / h, bubPx / h
		local amountS = amountPx * (if grand then 1.2 else 1) / h
		-- lit while ready: a halo and turning rays behind the tile, and a rounded ring that swells off it
		local hk = if grand then 1.25 else 1.9
		local halo = UITheme.glow(col, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(hk * k, hk), hex("#FFF3A6"), 0.95, z)
		if halo then
			halo:SetAttribute("Bleed", true) -- soft light round a tile at the sky's edge
			Kit.loop(halo, 0.8, { ImageTransparency = 0.45 })
		end
		local rays = UITheme.rays(col, { Color = C.White, Alpha = 0.9, Size = if grand then 1.3 else 2.2, Position = UDim2.fromScale(0.5, 0.5), Spin = 9, ZIndex = z })
		if rays then
			rays:SetAttribute("Bleed", true)
		end
		local ping = UITheme.frame(col, { Name = "Ping", Transparency = 1, ZIndex = z })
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
		-- the tile: the reward's colour (Day 7 gold, with its own rays), what it gives, then the dim and tick of a state
		local pair = if grand then GRAND else TIER[math.min(#TIER, math.ceil(i / 2))]
		local face = Kit.slab(col, { Name = "Face", Rect = { 0.5, 0.5, 1, 1 }, Pair = pair, Corner = 0.14, Light = 0.45, ZIndex = z + 1, Rays = if grand then 0.55 else nil, RaysAt = { 0.5, 0.4 }, RaysSize = 0.95, RaysBy = "X", RaysSpin = 16 })
		UITheme.gloss(face, 0.16)
		local amountY = 1 - chipS / 2 - amountS / 2 - 0.02
		local picY, view = nil, nil
		if grand then
			-- the grand prize stands on a plinth: the pet turns on the marble pedestal, its name over it
			local nameS = if phone then 0 else amountPx * 0.85 / h
			if nameS > 0 then
				local def = PetsConfig.Get(r.PetSpeciesId)
				local name = Kit.text(face, { Name = "PetName", Text = string.upper(if def then def.Name else "Grand reward"), Rect = { 0.5, tagS / 2 + nameS / 2 + 0.015, 0.92, nameS }, ZIndex = z + 6, Stroke = 0.14 })
				UITheme.gradText(name, "White")
			end
			local top, foot = tagS / 2 + nameS + 0.03, amountY - amountS / 2 - 0.01 -- the space for pet and plinth
			local ps = S.Plinth
			local pedY = foot - ps / k / 2
			UITheme.glow(face, UDim2.fromScale(0.5, (top + pedY) / 2), UDim2.fromScale(1.1, 1.1 / k), C.White, 0.6, z + 2)
			UITheme.icon(face, "icon_pedestal", { Name = "Plinth", Size = UDim2.fromScale(ps, ps / k), Position = UDim2.fromScale(0.5, pedY), ZIndex = z + 3 })
			local petBot = pedY - ps / k * 0.08 -- the picture's frame ends inside the plinth's top, so the feet stand on it
			local petY = (top + petBot) / 2
			view = Kit.viewport(face, "Pet", { 0.5, petY, 1, petBot - top }, z + 4)
			Kit.petPicture(view, r.PetSpeciesId, "Normal", "None", false, 1)
			Kit.loop(view, 1.4, { Position = UDim2.fromScale(0.5, petY - 0.012) })
			picY = (top + pedY) / 2
		else
			picY = tagS / 2 + S.Pic / 2 + 0.02
			UITheme.glow(face, UDim2.fromScale(0.5, picY), UDim2.fromScale(0.95, 0.95 / k), C.White, 0.45, z + 2)
			local cash = CASH[math.min(#CASH, i)]
			UITheme.icon(face, if UITheme.image(cash) then cash else "icon_cash", { Name = "Pic", Size = UDim2.fromScale(0.94, S.Pic), Position = UDim2.fromScale(0.5, picY), ZIndex = z + 3 })
		end
		local dim = UITheme.frame(face, { Name = "Dim", Color = hex("#1A2550"), Transparency = 0.45, ZIndex = z + 5 })
		UITheme.corner(dim, 0.14)
		local tick = UITheme.icon(face, "icon_check", { Name = "Tick", Size = UDim2.fromScale(0.8, if grand then 0.4 else S.Pic), Position = UDim2.fromScale(0.5, picY), ZIndex = z + 6 })
		local amount = Kit.text(face, { Name = "Amount", Rect = { 0.5, amountY, 0.92, amountS }, ZIndex = z + 6, Stroke = 0.14 })
		-- on its edges: the DAY n tag, the luck it adds, and a lock badge on the corner while locked
		local tag = pill(col, "Tag", { 0.5, 0, if grand then 0.5 else S.TagW, tagS }, TAG, z + 7)
		Kit.text(tag, { Name = "Label", Text = "DAY " .. i, Rect = { 0.5, 0.5, 0.86, 0.84 }, ZIndex = tag.ZIndex + 2, Stroke = 0.14 })
		local chipW = if grand then 0.62 else 0.84
		local chip = pill(col, "Luck", { 0.5, 1, chipW, chipS }, CHIP, z + 7)
		local ck = chipS * k / chipW -- the chip's height as a share of its width
		UITheme.icon(chip, "icon_luck", { Name = "Icon", Size = UDim2.fromScale(ck * 1.35, 1.35), Position = UDim2.fromScale(ck * 0.42, 0.45), ZIndex = chip.ZIndex + 2 })
		local cx0 = ck * 1.02
		Kit.text(chip, { Name = "Value", Text = string.format("+%d%%", math.floor(r.LuckAdd * 100 + 0.5)), Rect = { (cx0 + 0.94) / 2, 0.5, 0.94 - cx0, 0.84 }, ZIndex = chip.ZIndex + 2, Stroke = 0.14 })
		-- the padlock alone, tilted on the corner (Day 24: the navy disc round it read as clutter on six tiles)
		local bs = S.Badge * tw / w -- its side as a share of this tile's width (one size on every tile)
		local badge = UITheme.icon(col, "icon_lock", { Name = "LockBadge", Size = UDim2.fromScale(bs, bs / k), Position = UDim2.fromScale(0.98, 0.01), ZIndex = z + 9 })
		badge.Rotation = 14
		-- over the tile: the CLAIM! bubble with its tail (ready) or a clock (next)
		local slotY = if grand and phone then 0.02 else -tagS / 2 - bubS / 2 - 0.012
		local bubble = Kit.box(col, "Bubble", { 0.5, slotY, if grand then 0.7 else 1.12, bubS }, z + 11)
		local tail = UITheme.frame(bubble, { Name = "Tail", Color = UITheme.Gradients.Lime[2], Size = UDim2.fromScale(0.42, 0.42), Position = UDim2.fromScale(0.5, 0.8), ZIndex = bubble.ZIndex })
		tail.SizeConstraint = Enum.SizeConstraint.RelativeYY
		tail.Rotation = 45
		UITheme.corner(tail, 0.2)
		UITheme.outline(tail, { LightAlpha = 0 })
		local btn = Kit.button(bubble, { Name = "Claim", Text = "CLAIM!", Kind = "Lime", Corner = 0.4, Rect = { 0.5, 0.42, 1, 0.84 }, ZIndex = bubble.ZIndex + 1, OnActivated = claimDay })
		btn.Active = false -- the tile's Hit takes the tap; this shows the state (and answers the Studio QAPress seam)
		UITheme.shine(btn, { Alpha = 0.4, Every = 2.4 })
		Kit.loop(bubble, 0.55, { Position = UDim2.fromScale(0.5, slotY - bubS * 0.2) })
		local soon = UITheme.icon(col, "icon_timer", { Name = "Next", Size = UDim2.fromScale(bubS * k * 1.15, bubS * 1.15), Position = UDim2.fromScale(0.5, slotY + bubS * 0.05), ZIndex = z + 11 })
		Kit.loop(soon, 0.9, { Rotation = 10 })
		local day = { Reward = r, Col = col, Face = face, Tick = tick, Amount = amount, X = X, Y = Y, W = w / sw, Grand = grand, Value = 0, Hold = 0, State = nil }
		function day.Set(state)
			if day.State == state then
				return
			end
			day.State = state
			face:FindFirstChildOfClass("UIGradient").Color = Kit.slabSeq(if state == "done" then DONE else pair)
			dim.Visible = state == "done" or (state == "locked" and not grand)
			dim.BackgroundTransparency = if state == "done" then 0.6 else 0.7
			tick.Visible, badge.Visible, chip.Visible = state == "done", state == "locked", state ~= "done"
			bubble.Visible, soon.Visible = state == "ready", state == "next"
			face.OutlineLight.Color = if state == "ready" then LIT else C.White
			face.OutlineLight.Transparency = if state == "ready" then 0 else 0.55
			if halo then
				halo.Visible = state == "ready"
			end
			if rays then
				rays.Visible = state == "ready"
			end
			ping.Visible = state == "ready" and not reduced()
		end
		local top, bottom = slotY - bubS / 2, 1 + chipS / 2
		hitOver(col, { 0.5, (top + bottom) / 2, 1.1, bottom - top }, z + 30, function()
			if readyDay == i then
				claimDay()
			elseif day.State ~= "done" and UITheme.shake then
				UITheme.shake(col) -- not yet
			end
		end)
		days[i] = day
	end
	local x1 = 0.016 + tw / 2 / sw
	local x6 = GX - gwid / 2 / sw - 0.03 - tw / 2 / sw
	for i = 1, n - 1 do -- the climb: an eased rise from the first day to the last small one
		local k = (i - 1) / math.max(n - 2, 1)
		makeDay(i, x1 + (x6 - x1) * k, S.Low + (S.High - S.Low) * (1 - math.cos(k * math.pi)) / 2, tw, th, false)
	end
	makeDay(n, GX, GY, gwid, gh, true)

	-- the trail: a thick twisted rope from each tile's centre to the next (placed in px, written as Scale; the tiles hide
	-- its ends, so only the gaps show), white on a navy edge, gold once the day before it is claimed; the last leg runs
	-- level into day 7's big tile. Day 24: it was a line of dots, too thin to read on a phone
	local rope = math.max(sh * (if phone then 0.07 else 0.048), 7)
	for i = 1, n - 1 do
		local a, b = days[i], days[i + 1]
		local p0 = Vector2.new(a.X * sw, a.Y * sh)
		local p1 = Vector2.new(b.X * sw, (if b.Grand then a.Y else b.Y) * sh)
		local mid, len = (p0 + p1) / 2, (p1 - p0).Magnitude
		local seg = UITheme.frame(scene, { Name = "Trail" .. i, Color = C.White, Size = UDim2.fromScale(len / sw, rope / sh), Position = UDim2.fromScale(mid.X / sw, mid.Y / sh), ZIndex = sz + 1 })
		seg.Rotation = math.deg(math.atan2(p1.Y - p0.Y, p1.X - p0.X))
		UITheme.stroke(seg, 0.16, TAG[2], Enum.ApplyStrokeMode.Border)
		local twist = picture(seg, "Twist", "stripes_tile", { 0.5, 0.5, 1, 1 }, sz + 1)
		if twist then
			twist.ScaleType, twist.TileSize = Enum.ScaleType.Tile, UDim2.fromScale(1.3 * rope / len, 1.3)
			twist.ImageTransparency = 0.25
		end
		trail[i] = { Seg = seg, Twist = twist, Lit = nil }
	end
	local function lightTrail(i, lit, now)
		local tr = trail[i]
		if tr.Lit == lit then
			return
		end
		tr.Lit = lit
		task.delay(if lit and not now then 0.3 else 0, function()
			if tr.Seg.Parent then
				tr.Seg.BackgroundColor3 = if lit then LIT else C.White
				if tr.Twist then
					tr.Twist.ImageColor3 = if lit then hex("#F2A516") else hex("#A9D6FF")
				end
				if lit and not now then
					UITheme.pop(tr.Seg, 1.3, 0.35)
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
	local function tick()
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
			if was == "ready" and state == "done" then -- claimed with the window open: the payoff
				day.Hold = os.clock() + 1.4
				UITheme.pop(day.Face, 1.3, 0.45)
				UITheme.pop(day.Tick, 0.2, 0.45)
				flash(day.Face, day.Face.ZIndex + 12)
				Kit.feathers(scene, UDim2.fromScale(day.X, day.Y), LIT, 12)
				UITheme.countTo(day.Amount, 0, day.Value, 0.7, { Prefix = "+$" })
				UITheme.pop(day.Amount, 1.5, 0.4)
				UITheme.pop(streak, 1.25, 0.4)
			end
			if os.clock() >= day.Hold then
				if state == "done" then
					day.Amount.Text = "CLAIMED"
				else
					day.Value = gift(day.Reward, lastDaily)
					day.Amount.Text = "+$" .. UITheme.fmtShort(day.Value)
				end
				paint(day.Amount, if state == "done" or day.Grand then "White" else "Gold") -- gold on the gold tile did not read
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
	if not reduced() then -- the tiles land one after another along the path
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
	local alive = true
	bag.add(function()
		alive = false
	end)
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
