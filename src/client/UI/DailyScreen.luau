--!nocheck
-- DailyScreen. Day 22 rebuild (owner's north star, docs/NORTH_STAR.md: Tap Simulator REBORN's UI, layout and look;
-- TSR-04 is its daily timeline, ours is a flight). A sky scene holds the week as a flight path: seven round waypoints
-- arc over the clouds to the grand reward on the right (day 7: the pet, turning in a halo), joined by a dotted trail.
-- A waypoint is claimed (green, ticked), ready (red in its gold ring, lit and under a bobbing lime CLAIM! bubble), next
-- (blue, a clock over it) or locked (slate, a padlock). Under each: what the day gives. The countdown to the next day
-- is TSR's timer plaque in the window's top bar. Under the scene: the three Island Chests (1h / 6h / 24h) as slabs,
-- gold with CLAIM! or navy with their countdown. A claim pops the waypoint, stamps its tick, puffs feathers and counts
-- the amount up, and the trail to the next day turns gold.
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
local CHESTS = { { Key = "1h", Text = "HOURLY" }, { Key = "6h", Text = "6 HOURS" }, { Key = "24h", Text = "DAILY" } }
local CORE = { -- a waypoint's core by state (ready is TSR-04's red in its gold ring)
	ready = { hex("#FF7A5C"), hex("#E01E37") },
	done = { hex("#B6FF45"), hex("#27B81F") },
	next = { hex("#6FD2FF"), hex("#2A86F0") },
	locked = { hex("#5A6485"), hex("#343C57") },
}
local RING = { hex("#FFE96B"), hex("#F2A20C") }
local SKY = ColorSequence.new({ K(0, hex("#2C74F5")), K(0.55, hex("#63C0FF")), K(1, hex("#DDF6FF")) })
local CHEST_GOLD = { hex("#FFD84A"), hex("#F39A0A") }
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

-- a white disc that swells out of a piece and fades (a claim's flash)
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

	------------------------------------------------------------------------------------------------ the countdown
	-- TSR-04's timer plaque, in the window's top bar between the title and the X (ScreenManager's Dims.Tabs, body px)
	local t = d.Tabs
	local pw = math.min(t.W * 0.78, t.H * 6.6)
	local plaque = Kit.slab(body, { Name = "Clock", Rect = { (t.X0 + t.W / 2) / d.W, t.CY / d.H, pw / d.W, t.H / d.H }, Corner = 0.5, ZIndex = body.ZIndex + 6 })
	UITheme.outline(plaque, { Light = C.Gold, LightAlpha = 0.9 })
	local pk = t.H / pw -- the plaque's height as a share of its width
	UITheme.icon(plaque, "icon_timer", { Name = "Icon", Size = UDim2.fromScale(pk * 0.84, 0.84), Position = UDim2.fromScale(pk * 0.6, 0.5), ZIndex = plaque.ZIndex + 1 })
	local clock = Kit.text(plaque, { Name = "Time", Rect = { (1 + pk * 0.9) / 2, 0.5, 0.92 - pk * 0.9, 0.66 }, ZIndex = plaque.ZIndex + 1, Stroke = 0.12 })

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
	local GX = 0.872 -- the grand reward's column
	UITheme.glow(art, UDim2.fromScale(GX, 0.36), UDim2.fromScale(1.2, 1.2), hex("#FFF6C8"), 0.8, sz)
	UITheme.rays(art, { Color = hex("#FFFBE0"), Alpha = 0.5, Size = 1.3, Position = UDim2.fromScale(GX, 0.36), Spin = 40, ZIndex = sz })
	local function puff(parent, x, y, s, alpha) -- a white disc; s = its side as a share of the parent's height
		local p = UITheme.frame(parent, { Name = "Puff", Color = C.White, Transparency = alpha, Size = UDim2.fromScale(s, s), Position = UDim2.fromScale(x, y), ZIndex = sz })
		p.SizeConstraint = Enum.SizeConstraint.RelativeYY
		UITheme.corner(p, 0.5)
		return p
	end
	local rng = Random.new(7)
	UITheme.frame(art, { Name = "Bank", Color = C.White, Size = UDim2.fromScale(1, 0.06), Position = UDim2.fromScale(0.5, 0.975), ZIndex = sz })
	for i = 1, 14 do -- the cloud bank along the foot, drifting; its tops stay under the days' lines
		local s, x = rng:NextNumber(0.16, 0.26), (i - 0.5) / 14 + rng:NextNumber(-0.015, 0.015)
		local p = puff(art, x, 1.1 - s * 0.3, s, 0.04)
		Kit.loop(p, rng:NextNumber(3, 4.6), { Position = UDim2.fromScale(x + 0.01, 1.09 - s * 0.3) }, rng:NextNumber(0, 1.5))
	end
	for i, c in { { 0.3, 0.13, 0.17 }, { 0.56, 0.21, 0.13 }, { 0.06, 0.3, 0.11 } } do -- three clouds higher up
		local cloud = Kit.box(art, "Cloud" .. i, { c[1], c[2], c[3] * 2.5 * sh / sw, c[3] }, sz)
		puff(cloud, 0.24, 0.64, 0.7, 0.22)
		puff(cloud, 0.5, 0.5, 1, 0.22)
		puff(cloud, 0.78, 0.68, 0.62, 0.22)
		Kit.loop(cloud, 5 + i, { Position = UDim2.fromScale(c[1] + 0.02, c[2]) })
	end

	------------------------------------------------------------------------------------------------ the waypoints
	-- a day's column in scene shares (W, H) and its pieces as { centre, height } shares of the column
	local L = if phone then { W = 0.118, H = 0.7, Slot = { 0.135, 0.27 }, Node = { 0.52, 0.46 }, Amount = { 0.9, 0.18 }, Hit = { 0.39, 0.78 } }
		else { W = 0.118, H = 0.56, Slot = { 0.12, 0.24 }, Node = { 0.46, 0.4 }, Amount = { 0.78, 0.15 }, Luck = { 0.92, 0.1 }, Hit = { 0.33, 0.66 } }
	local G = if phone then { W = 0.2, H = 0.96, Slot = { 0.09, 0.17 }, Pet = { 0.33, 0.42 }, Node = { 0.68, 0.33 }, Amount = { 0.925, 0.13 }, Hit = { 0.5, 1 } }
		else { W = 0.2, H = 0.96, Slot = { 0.068, 0.115 }, Pet = { 0.33, 0.48 }, Node = { 0.7, 0.27 }, Amount = { 0.885, 0.085 }, Luck = { 0.96, 0.064 }, Hit = { 0.5, 1 } }

	local function makeDay(i, cx, nodeY, lay)
		local r = rewards[i]
		local cy = nodeY + (0.5 - lay.Node[1]) * lay.H
		local col = Kit.box(scene, "Day" .. i, { cx, cy, lay.W, lay.H }, sz + 2)
		local z = col.ZIndex
		local nk = lay.Node[2]
		-- lit while ready: a halo and turning rays behind the waypoint
		local halo = UITheme.glow(col, UDim2.fromScale(0.5, lay.Node[1]), UDim2.fromScale(nk * 2, nk * 2), hex("#FFF3A6"), 0.95, z)
		if halo then
			halo.SizeConstraint = Enum.SizeConstraint.RelativeYY
			Kit.loop(halo, 0.8, { ImageTransparency = 0.45 })
		end
		local rays = UITheme.rays(col, { Color = C.White, Alpha = 0.95, Size = nk * 2.9, Position = UDim2.fromScale(0.5, lay.Node[1]), Spin = 9, ZIndex = z })
		local ping = UITheme.frame(col, { Name = "Ping", Transparency = 1, Size = UDim2.fromScale(nk, nk), Position = UDim2.fromScale(0.5, lay.Node[1]), ZIndex = z })
		ping.SizeConstraint = Enum.SizeConstraint.RelativeYY
		UITheme.corner(ping, 0.5)
		local pingLine = UITheme.stroke(ping, 0.07, C.White, Enum.ApplyStrokeMode.Border)
		if not reduced() then -- a ring swells out of the waypoint and fades, again and again
			local ti = TweenInfo.new(1.1, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, -1)
			local grow, fade = TweenService:Create(ping, ti, { Size = UDim2.fromScale(nk * 1.8, nk * 1.8) }), TweenService:Create(pingLine, ti, { Transparency = 1 })
			grow:Play()
			fade:Play()
			ping.Destroying:Connect(function()
				grow:Cancel()
				fade:Cancel()
			end)
		end
		-- the waypoint: a gold ring round a core in the state's colour, the day's number on it
		local ring = UITheme.frame(col, { Name = "Ring", Size = UDim2.fromScale(nk, nk), Position = UDim2.fromScale(0.5, lay.Node[1]), ZIndex = z + 1 })
		ring.SizeConstraint = Enum.SizeConstraint.RelativeYY
		UITheme.gradient(ring, RING, 90)
		UITheme.corner(ring, 0.5)
		UITheme.outline(ring, { LightAlpha = 0.65 })
		local core = UITheme.frame(ring, { Name = "Core", Size = UDim2.fromScale(0.76, 0.76), ZIndex = z + 2 })
		local coreGrad = UITheme.gradient(core, CORE.locked, 90)
		UITheme.corner(core, 0.5)
		UITheme.stroke(core, 0.04, UITheme.shade(RING[2], -0.5), Enum.ApplyStrokeMode.Border)
		local shine = UITheme.frame(core, { Name = "Shine", Color = C.White, Transparency = 0.62, Size = UDim2.fromScale(0.46, 0.2), Position = UDim2.fromScale(0.42, 0.24), ZIndex = z + 3 })
		UITheme.corner(shine, 0.5)
		local num = Kit.text(core, { Name = "Number", Text = tostring(i), Rect = { 0.5, 0.52, 0.7, 0.68 }, ZIndex = z + 4, Stroke = 0.14 })
		UITheme.gradText(num, "White")
		local tick = UITheme.icon(core, "icon_check", { Name = "Tick", Size = UDim2.fromScale(0.8, 0.8), ZIndex = z + 4 })
		local lock = UITheme.icon(ring, "icon_lock", { Name = "Lock", Size = UDim2.fromScale(0.44, 0.44), Position = UDim2.fromScale(0.86, 0.86), ZIndex = z + 5 })
		-- over it: the CLAIM! bubble with its tail (ready), a clock (next), the grand reward's name (day 7, else)
		local slot = Kit.box(col, "Slot", { 0.5, lay.Slot[1], 1, lay.Slot[2] }, z + 6)
		local bubble = Kit.box(slot, "Bubble", { 0.5, 0.5, 0.96, 1 }, slot.ZIndex)
		local tail = UITheme.frame(bubble, { Name = "Tail", Color = UITheme.Gradients.Lime[2], Size = UDim2.fromScale(0.42, 0.42), Position = UDim2.fromScale(0.5, 0.8), ZIndex = bubble.ZIndex })
		tail.SizeConstraint = Enum.SizeConstraint.RelativeYY
		tail.Rotation = 45
		UITheme.corner(tail, 0.2)
		UITheme.outline(tail, { LightAlpha = 0 })
		local btn = Kit.button(bubble, { Name = "Claim", Text = "CLAIM!", Kind = "Lime", Corner = 0.4, Rect = { 0.5, 0.42, 1, 0.84 }, ZIndex = bubble.ZIndex + 1, OnActivated = claimDay })
		btn.Active = false -- the column's Hit takes the tap; this shows the state (and answers the Studio QAPress seam)
		UITheme.shine(btn, { Alpha = 0.4, Every = 2.4 })
		Kit.loop(bubble, 0.55, { Position = UDim2.fromScale(0.5, 0.36) })
		local soon = UITheme.icon(slot, "icon_timer", { Name = "Next", Size = UDim2.fromScale(0.9, 0.9), Position = UDim2.fromScale(0.5, 0.52), ZIndex = slot.ZIndex })
		Kit.loop(soon, 0.9, { Rotation = 10 })
		local grand = nil
		if lay.Pet then
			local def = PetsConfig.Get(r.PetSpeciesId)
			grand = UITheme.pill(slot, { Name = "Grand", Kind = "Gold", Text = string.upper(if def then def.Name else "GRAND REWARD"), Size = UDim2.fromScale(1, 0.9), ZIndex = slot.ZIndex, TextStroke = 0.12 })
			local view = Kit.viewport(col, "Pet", { 0.5, lay.Pet[1], 1.3, lay.Pet[2] }, z + 3)
			bag.add(Kit.petPreview(view, r.PetSpeciesId, "Normal", "None"))
			Kit.loop(view, 1.5, { Position = UDim2.fromScale(0.5, lay.Pet[1] - 0.015) })
		end
		-- under it: what the day gives
		local amount = Kit.text(col, { Name = "Amount", Rect = { 0.5, lay.Amount[1], 1, lay.Amount[2] }, ZIndex = z + 6, Stroke = 0.14 })
		local luck = if lay.Luck then Kit.text(col, { Name = "Luck", Text = string.format("+%d%% LUCK %dm", math.floor(r.LuckAdd * 100 + 0.5), r.LuckMinutes), Rect = { 0.5, lay.Luck[1], 0.9, lay.Luck[2] }, ZIndex = z + 6, Stroke = 0.12 }) else nil
		local day = { Reward = r, Col = col, Ring = ring, Tick = tick, Amount = amount, Luck = luck, X = cx, Y = nodeY, R = nk * lay.H * sh / 2, Value = 0, Hold = 0, State = nil }
		function day.Set(state)
			if day.State == state then
				return
			end
			day.State = state
			coreGrad.Color = ColorSequence.new(CORE[state][1], CORE[state][2])
			num.Visible, tick.Visible, lock.Visible = state ~= "done", state == "done", state == "locked"
			num.TextTransparency = if state == "locked" then 0.3 else 0
			bubble.Visible, soon.Visible = state == "ready", state == "next"
			if grand then
				grand.Visible = state == "locked" or state == "done"
			end
			if halo then
				halo.Visible = state == "ready"
			end
			if rays then
				rays.Visible = state == "ready"
			end
			ping.Visible = state == "ready" and not reduced()
		end
		hitOver(col, { 0.5, lay.Hit[1], 1, lay.Hit[2] }, z + 30, function()
			if readyDay == i then
				claimDay()
			elseif day.State ~= "done" and UITheme.shake then
				UITheme.shake(col) -- not yet
			end
		end)
		days[i] = day
	end
	for i = 1, n - 1 do
		local k = (i - 1) / (n - 2)
		makeDay(i, 0.07 + (i - 1) * 0.123, (if phone then 0.625 else 0.6) - (if phone then 0.1 else 0.15) * math.sin(k * math.pi), L)
	end
	makeDay(n, GX, 0.5 + (G.Node[1] - 0.5) * G.H, G)

	-- the dotted trail from each waypoint's rim to the next one's (placed in px, written as Scale)
	for i = 1, n - 1 do
		local a, b = days[i], days[i + 1]
		local p0, p1 = Vector2.new(a.X * sw, a.Y * sh), Vector2.new(b.X * sw, b.Y * sh)
		local dir = (p1 - p0).Unit
		local from, to = p0 + dir * (a.R + sh * 0.02), p1 - dir * (b.R + sh * 0.02)
		local count = math.clamp(math.floor((to - from).Magnitude / (sh * 0.045)), 2, 6)
		local dots = {}
		for k = 1, count do
			local at = from:Lerp(to, (k - 0.5) / count)
			local dot = UITheme.frame(scene, { Name = "Trail" .. i, Color = C.White, Transparency = 0.4, Size = UDim2.fromScale(0.028, 0.028), Position = UDim2.fromScale(at.X / sw, at.Y / sh), ZIndex = sz + 1 })
			dot.SizeConstraint = Enum.SizeConstraint.RelativeYY
			UITheme.corner(dot, 0.5)
			dots[k] = dot
		end
		trail[i] = { Dots = dots, Lit = false }
	end
	local function lightTrail(i, lit, now)
		local tr = trail[i]
		if tr.Lit == lit then
			return
		end
		tr.Lit = lit
		for k, dot in tr.Dots do
			task.delay(if lit and not now then 0.3 + k * 0.07 else 0, function()
				if dot.Parent then
					dot.BackgroundColor3, dot.BackgroundTransparency = if lit then LIT else C.White, if lit then 0 else 0.4
					if lit and not now then
						UITheme.pop(dot, 2, 0.3)
					end
				end
			end)
		end
	end

	-- the streak, top left of the sky
	local stW = if phone then 0.21 else 0.17
	local stH = if phone then 0.15 else 0.115
	local streak = Kit.slab(scene, { Name = "Streak", Rect = { 0.014 + stW / 2, 0.035 + stH / 2, stW, stH }, Corner = 0.5, ZIndex = sz + 8 })
	local sk = stH * sh / (stW * sw)
	UITheme.icon(streak, "icon_wings", { Name = "Icon", Size = UDim2.fromScale(sk * 0.9, 0.9), Position = UDim2.fromScale(sk * 0.62, 0.5), ZIndex = streak.ZIndex + 1 })
	local streakText = Kit.text(streak, { Name = "Count", Rect = { (1 + sk * 0.95) / 2, 0.5, 0.9 - sk * 0.95, 0.66 }, ZIndex = streak.ZIndex + 1, Stroke = 0.12 })

	------------------------------------------------------------------------------------------------ island chests
	local footY, cgap = sceneH + gap, 0.014
	local footH = 1 - footY
	local cw = (1 - 2 * cgap) / 3
	for i, c in CHESTS do
		local x = (i - 1) * (cw + cgap) + cw / 2
		local w, h = cw * d.W, footH * d.H -- px
		local iw = 0.8 * h / w
		local slab, rays = Kit.slab(body, { Name = "Chest" .. c.Key, Rect = { x, footY + footH / 2, cw, footH }, Pair = CHEST_GOLD, Corner = 0.16, Rays = 0.35, RaysAt = { 0.03 + iw / 2, 0.5 }, RaysSize = 0.9, RaysSpin = 14 })
		local z = slab.ZIndex + 2
		local icon = UITheme.icon(slab, "icon_chest", { Name = "Icon", Size = UDim2.fromScale(iw, 0.8), Position = UDim2.fromScale(0.03 + iw / 2, 0.5), ZIndex = z })
		local x0 = 0.05 + iw
		local tw = 0.965 - x0
		local title = Kit.text(slab, { Name = "Title", Text = c.Text, Rect = { x0 + tw / 2, 0.2, tw, 0.25 }, ZIndex = z, Stroke = 0.13 })
		UITheme.gradText(title, "White")
		local amount = Kit.text(slab, { Name = "Amount", Rect = { x0 + tw / 2, 0.45, tw, 0.23 }, ZIndex = z, Stroke = 0.13 })
		local btn, holder = Kit.button(slab, { Name = "Claim", Text = "CLAIM!", Kind = "Lime", Corner = 0.3, Rect = { x0 + tw / 2, 0.78, tw, 0.32 }, ZIndex = z, OnActivated = function()
			Kit.HubAction("ClaimChest", { Chest = c.Key })
		end })
		btn.Active = false -- the slab is the tap target
		UITheme.shine(btn, { Alpha = 0.4, Every = 2.8 + i * 0.5 })
		local wait = Kit.slab(slab, { Name = "Wait", Rect = { x0 + tw / 2, 0.78, tw, 0.3 }, Pair = Kit.TSR.Well, Foot = false, Light = 0.12, Corner = 0.5, ZIndex = z })
		local wk = 0.3 * h / (tw * w)
		UITheme.icon(wait, "icon_timer", { Name = "Icon", Size = UDim2.fromScale(wk * 0.9, 0.9), Position = UDim2.fromScale(wk * 0.7, 0.5), ZIndex = z + 1 })
		local time = Kit.text(wait, { Name = "Time", Rect = { (1 + wk) / 2, 0.5, 0.9 - wk, 0.7 }, ZIndex = z + 1, Stroke = 0.12 })
		local e = { Key = c.Key, Def = EventsConfig.Chests[c.Key], Slab = slab, Amount = amount, Time = time, Value = 0, Hold = 0, Open = nil, At = UDim2.fromScale(x, footY + footH / 2) }
		function e.Set(open)
			if e.Open == open then
				return
			end
			e.Open = open
			slab:FindFirstChildOfClass("UIGradient").Color = Kit.slabSeq(if open then CHEST_GOLD else Kit.TSR.Box, open)
			slab.OutlineLight.Transparency = if open then 0.45 else 0.86
			holder.Visible, wait.Visible = open, not open
			paint(amount, if open then "White" else "Gold") -- gold text on the gold slab did not read
			if rays then
				rays.Visible = open
			end
		end
		if icon then
			Kit.loop(icon, 1.1 + i * 0.15, { Rotation = 5 })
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
				UITheme.pop(day.Ring, 1.5, 0.45)
				UITheme.pop(day.Tick, 0.2, 0.45)
				flash(day.Ring, day.Ring.ZIndex + 8)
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
				paint(day.Amount, if state == "done" then "Cash" else "Gold")
				if day.Luck then
					day.Luck.Visible = state ~= "done"
				end
			end
		end
		for i in trail do
			lightTrail(i, i <= ticked, first)
		end
		streakText.Text = string.format("STREAK %d/%d", ticked, n)
		clock.Text = if not loaded then "..." elseif ready then string.format("DAY %d IS READY!", nextDay) else "NEXT DAY IN " .. UITheme.fmtClock(left)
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
		end
		first = false
	end
	Kit.watch(bag, { "DailyStreak", "LastDailyClaimUnix", "IslandChestClaims" }, { "BestZone", "DataLoaded", "PenPerSec" }, tick)
	tick()
	if not reduced() then -- the waypoints land one after another along the path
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
