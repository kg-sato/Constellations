--!nocheck
-- PlaytimeScreen: the playtime gifts of this visit (EventsConfig.Playtime, HubAction "ClaimPlaytime").
-- Day 22 rebuild (owner's north star, docs/NORTH_STAR.md: Tap Simulator REBORN's UI, layout and look; TSR-03's pass
-- cards). A navy bar on top: the countdown to the next gift, how many are open on a lime bar, and OPEN ALL. Under it
-- the twelve gifts as slabs in the colour of what is inside, six a row, each with its minute mark on a tilted tag over
-- its corner, a picture and the amount. A gift is ready (lit by turning rays, the picture bobs, a lime OPEN! key),
-- next (its countdown on a dark pill), later (dimmed, a padlock) or opened (navy, a green tick). Opening one pops it,
-- flashes, puffs feathers and stamps the tick. The clock counts from the server's GiftStart attribute and restarts
-- when the player leaves, which the bar says. The slabs land one after another (not under Reduced Motion).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local PlaytimeScreen = {}
PlaytimeScreen.Window = { Look = "TSR", Size = { 0.78, 0.7 } }

local C = UITheme.Colors
local hex = Color3.fromHex
local LOOK = { -- slab face (top, bottom) and the icon of each kind
	Stardust = { hex("#8CF56B"), hex("#17A44F"), "icon_cash" },
	Overdrive = { hex("#6FDCFF"), hex("#2A6CF0"), "icon_overdrive" },
	Potion = { hex("#FF8FCB"), hex("#E0307F"), "icon_potion" },
	Pet = { hex("#DD7BFF"), hex("#7A2BD6"), "icon_pets" },
}

-- seconds played this visit (server clock), and the set of opened gifts
function PlaytimeScreen.State()
	local start = Kit.Num("GiftStart", 0)
	local played = if start > 0 then workspace:GetServerTimeNow() - start else 0
	local opened = {}
	for n in string.gmatch(tostring(Kit.Attr("GiftsClaimed") or ""), "%d+") do
		opened[tonumber(n)] = true
	end
	return played, opened
end

-- how many gifts can open now, and seconds to the next one (nil when every gift is out)
function PlaytimeScreen.Ready()
	local played, opened = PlaytimeScreen.State()
	local ready, wait = 0, nil
	for i, def in EventsConfig.Playtime do
		if not opened[i] then
			local left = def.At * 60 - played
			if left <= 0 then
				ready += 1
			elseif not wait or left < wait then
				wait = left
			end
		end
	end
	return ready, wait
end

-- what a gift holds, as the card's line ("+$1.2K", "3 MIN", "+25%", "EPIC+")
function PlaytimeScreen.Text(def)
	if def.Kind == "Stardust" then
		local m = math.max(1, Kit.Num("GiftMult", 1))
		return "+$" .. UITheme.fmtShort(math.floor(EventsConfig.Gift(def, Kit.Num("BestZone", 1), Kit.Num("PenPerSec", 0) / m) * m))
	elseif def.Kind == "Overdrive" then
		return if def.Pct >= EventsConfig.Overdrive.Max then "FULL!" else "+" .. def.Pct .. "%"
	elseif def.Kind == "Potion" then
		return def.Minutes .. " MIN"
	end
	local r = PetsConfig.RarityOrder[def.MinTier] or "Rare"
	return string.upper(r) .. (if def.MinTier < 5 then "+" else "!")
end

local WORD = { Stardust = "MONEY", Overdrive = "OVERDRIVE", Potion = "x2 LUCK", Pet = "PET" }

-- a money gift's amount as a number (the count-up when it opens); nil for the other kinds
local function money(def)
	if def.Kind ~= "Stardust" then
		return nil
	end
	local m = math.max(1, Kit.Num("GiftMult", 1))
	return math.floor(EventsConfig.Gift(def, Kit.Num("BestZone", 1), Kit.Num("PenPerSec", 0) / m) * m)
end

local function reduced()
	return UITheme.Motion and UITheme.Motion.reduced
end

function PlaytimeScreen.Build(body, _args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local list = EventsConfig.Playtime
	local phone = d.Phone == true
	local cols = 6
	local rows = math.ceil(#list / cols)
	local heroH = math.max(0.2, d.T + 0.045)
	local gap = 0.02
	local gapX = gap * d.H / d.W
	local cw, rh = (1 + gapX) / cols, (1 - heroH) / rows
	local cards = {}

	------------------------------------------------------------------------------------------------ the bar
	local hero = Kit.slab(body, { Name = "Bar", Rect = { 0.5, heroH / 2, 1, heroH }, Corner = 0.24 })
	local hz = hero.ZIndex + 2
	local hk = heroH * d.H / d.W -- the bar's height as a share of its width
	local gift = UITheme.icon(hero, "icon_gift", { Name = "Icon", Size = UDim2.fromScale(hk * 0.86, 0.86), Position = UDim2.fromScale(hk * 0.62, 0.5), ZIndex = hz })
	if gift then
		Kit.loop(gift, 1.2, { Rotation = 7 })
	end
	local x0 = hk * 1.2
	local allW = if phone then 0.26 else 0.22
	local textW = (1 - allW - 0.03 - x0) * 0.46
	local head = Kit.text(hero, { Name = "Next", Rect = { x0 + textW / 2, 0.5, textW, 0.5 }, ZIndex = hz, Stroke = 0.13 })
	local barX0 = x0 + textW + 0.015
	local barW = 1 - allW - 0.03 - barX0
	local bar = UITheme.progressBar(hero, { Name = "Opened", Kind = "Lime", TrackColor = Kit.TSR.Track, ZIndex = hz, Corner = 0.5, Stroke = 0.07 })
	Kit.place(bar.Frame, barX0 + barW / 2, 0.36, barW, 0.36)
	local barText = Kit.text(bar.Frame, { Name = "Count", Rect = { 0.5, 0.5, 0.9, 0.86 }, ZIndex = hz + 4, Stroke = 0.13 })
	Kit.text(hero, { Name = "Info", Text = if phone then "Restarts when you leave!" else "The clock starts again when you leave!", Rect = { barX0 + barW / 2, 0.78, barW, 0.3 }, ZIndex = hz, Stroke = 0.12 })
	local all = Kit.button(hero, { Name = "OpenAll", Text = "OPEN ALL", Kind = "Lime", TSR = true, Corner = 0.3, Rect = { 1 - 0.012 - allW / 2, 0.5, allW, math.max(0.74, d.T / heroH) }, ZIndex = hz, OnActivated = function()
		Kit.HubAction("ClaimPlaytime", {})
	end })
	UITheme.shine(all, { Alpha = 0.4, Every = 3 })

	------------------------------------------------------------------------------------------------ the gifts
	-- a slab's pieces as { x, y, w, h } shares of it: a phone's slab is wide and short, a PC's about square
	local L = if phone then { Tag = { 0.31, 0.15, 0.58, 0.26 }, Icon = { 0.76, 0.3, 0.52 }, Amount = { 0.5, 0.59, 0.94, 0.23 }, State = { 0.5, 0.85, 0.9, 0.27 } }
		else { Tag = { 0.25, 0.05, 0.5, 0.135 }, Icon = { 0.5, 0.38, 0.46 }, Word = { 0.5, 0.645, 0.9, 0.09 }, Amount = { 0.5, 0.76, 0.92, 0.14 }, State = { 0.5, 0.905, 0.88, 0.145 } }
	for i, def in list do
		local col, line = (i - 1) % cols, (i - 1) // cols
		local w, h = cw - gapX, rh - gap
		local wpx, hpx = w * d.W, h * d.H
		local look = LOOK[def.Kind] or LOOK.Stardust
		local x, y = col * cw + w / 2, heroH + gap + line * rh + h / 2
		local slab, rays = Kit.slab(body, { Name = "Gift" .. i, Rect = { x, y, w, h }, Pair = look, Corner = 0.12, Rays = 0.4, RaysAt = { L.Icon[1], L.Icon[2] }, RaysSize = if phone then 0.8 else 0.9, RaysSpin = 12 })
		local z = slab.ZIndex + 2
		local ik = L.Icon[3] * hpx / wpx
		local icon = UITheme.icon(slab, look[3], { Name = "Icon", Size = UDim2.fromScale(ik, L.Icon[3]), Position = UDim2.fromScale(L.Icon[1], L.Icon[2]), ZIndex = z, Fallback = { Glyph = "🎁", Kind = "Gold" } })
		-- later gifts sit under a dim veil; the minute tag, the amount and the lock stay bright over it
		local veil = UITheme.frame(slab, { Name = "Veil", Color = Kit.TSR.Well[2], Transparency = Kit.TSR.Veil, ZIndex = z + 1, Visible = false })
		UITheme.corner(veil, 0.12)
		local tag = UITheme.pill(slab, { Name = "Mark", Color = Kit.TSR.Well[2], Text = def.At .. " MIN", Size = UDim2.fromScale(L.Tag[3], L.Tag[4]), Position = UDim2.fromScale(L.Tag[1], L.Tag[2]), ZIndex = z + 2, Gloss = false, TextStroke = 0.12 })
		tag.Rotation = -4
		UITheme.gradText(tag.Label, "Gold")
		if L.Word then
			Kit.text(slab, { Name = "Word", Text = WORD[def.Kind] or "", Rect = L.Word, ZIndex = z + 2, Stroke = 0.13 })
		end
		local amount = Kit.text(slab, { Name = "Amount", Rect = L.Amount, ZIndex = z + 2, Stroke = 0.14 })
		UITheme.gradText(amount, if def.Kind == "Stardust" then "Gold" else "White")
		local btn, holder = Kit.button(slab, { Name = "Open", Text = "OPEN!", Kind = "Lime", TSR = true, Corner = 0.3, Rect = L.State, ZIndex = z + 2, OnActivated = function()
			Kit.HubAction("ClaimPlaytime", { Index = i })
		end })
		btn.Active = false -- the slab is the tap target; this shows the state (and answers the Studio QAPress seam)
		UITheme.shine(btn, { Alpha = 0.4, Every = 2.6 + (i % 3) * 0.6 })
		local wait = Kit.slab(slab, { Name = "Wait", Rect = L.State, Pair = Kit.TSR.Well, Foot = false, Light = 0.14, Corner = 0.5, ZIndex = z + 2 })
		local wk = L.State[4] * hpx / (L.State[3] * wpx)
		UITheme.icon(wait, "icon_timer", { Name = "Icon", Size = UDim2.fromScale(wk * 0.9, 0.9), Position = UDim2.fromScale(wk * 0.7, 0.5), ZIndex = wait.ZIndex + 1 })
		local time = Kit.text(wait, { Name = "Time", Rect = { (1 + wk) / 2, 0.5, 0.9 - wk, 0.72 }, ZIndex = wait.ZIndex + 1, Stroke = 0.12 })
		local lock = UITheme.icon(slab, "icon_lock", { Name = "Lock", Size = UDim2.fromScale(L.State[4] * 1.15 * hpx / wpx, L.State[4] * 1.15), Position = UDim2.fromScale(L.State[1], L.State[2]), ZIndex = z + 2 })
		local done = Kit.box(slab, "Opened", L.State, z + 2)
		local dk = L.State[4] * hpx / (L.State[3] * wpx)
		local tick = UITheme.icon(done, "icon_check", { Name = "Tick", Size = UDim2.fromScale(dk * 1.2, 1.2), Position = UDim2.fromScale(dk * 0.8, 0.5), ZIndex = z + 3 })
		local word = Kit.text(done, { Name = "Word", Text = "OPENED", Rect = { (1 + dk * 1.3) / 2, 0.5, 0.94 - dk * 1.3, 0.72 }, ZIndex = z + 3, Stroke = 0.12 })
		UITheme.gradText(word, "Cash")
		local bob = if icon then Kit.loop(icon, 0.6, { Position = UDim2.fromScale(L.Icon[1], L.Icon[2] - 0.05) }) else nil
		if bob then
			bob:Pause()
		end
		local c = { Def = def, Slab = slab, Amount = amount, Time = time, Tick = tick, State = nil, Hold = 0, At = UDim2.fromScale(x, y) }
		function c.Set(state)
			if c.State == state then
				return
			end
			c.State = state
			slab:FindFirstChildOfClass("UIGradient").Color = Kit.slabSeq(if state == "done" then Kit.TSR.Box else look, state ~= "done")
			slab.OutlineLight.Transparency = if state == "ready" then 0.1 elseif state == "done" then 0.86 else 0.45
			veil.Visible = state == "later"
			holder.Visible, wait.Visible, lock.Visible, done.Visible = state == "ready", state == "next", state == "later", state == "done"
			if rays then
				rays.Visible = state == "ready"
			end
			if icon then
				icon.Position = UDim2.fromScale(L.Icon[1], L.Icon[2])
			end
			if bob then
				if state == "ready" then
					bob:Play()
				else
					bob:Pause()
				end
			end
		end
		-- the whole slab is the tap target: it lifts under the mouse and squashes on a press
		local lift = Instance.new("UIScale")
		lift.Name = "PopScale" -- shared with UITheme.pop: one UIScale on a piece
		lift.Parent = slab
		local hit = Instance.new("TextButton")
		hit.Name, hit.Text, hit.AutoButtonColor, hit.BackgroundTransparency = "Hit", "", false, 1
		hit.AnchorPoint, hit.Position, hit.Size, hit.ZIndex = Kit.CENTER, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1), z + 30
		hit.Parent = slab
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
		hit.Activated:Connect(function()
			if c.State == "ready" then
				Kit.HubAction("ClaimPlaytime", { Index = i })
			elseif c.State ~= "done" and UITheme.shake then
				UITheme.shake(slab) -- not yet
			end
		end)
		cards[i] = c
	end

	------------------------------------------------------------------------------------------------ state
	local headPaint = nil
	local function tick()
		local played, opened = PlaytimeScreen.State()
		local loaded = Kit.Attr("DataLoaded") == true and Kit.Num("GiftStart", 0) > 0
		local ready, out, nextAt, wait = 0, 0, nil, nil
		for i, c in cards do -- the next gift = the first one still closed and not ready
			local left = c.Def.At * 60 - played
			if not opened[i] and left > 0 and (not wait or left < wait) then
				nextAt, wait = i, left
			end
		end
		for i, c in cards do
			if os.clock() >= c.Hold then
				c.Amount.Text = PlaytimeScreen.Text(c.Def)
			end
			local left = c.Def.At * 60 - played
			local was = c.State
			local state = if opened[i] then "done" elseif not loaded then "later" elseif left <= 0 then "ready" elseif i == nextAt then "next" else "later"
			c.Set(state)
			if state == "next" then
				c.Time.Text = UITheme.fmtClock(left)
			elseif state == "ready" then
				ready += 1
			elseif state == "done" then
				out += 1
			end
			if was == "ready" and state == "done" then -- opened with the window open: the payoff
				UITheme.pop(c.Slab, 1.18, 0.4)
				UITheme.pop(c.Tick, 0.2, 0.45)
				if not reduced() then
					local f = UITheme.frame(c.Slab, { Name = "Flash", Color = C.White, Transparency = 0.2, ZIndex = c.Slab.ZIndex + 40 })
					UITheme.corner(f, 0.12)
					TweenService:Create(f, TweenInfo.new(0.4), { BackgroundTransparency = 1 }):Play()
					task.delay(0.45, function()
						f:Destroy()
					end)
				end
				Kit.feathers(body, c.At, c.Def.Kind == "Pet" and hex("#E9A6FF") or hex("#FFE45B"), 9)
				local v = money(c.Def)
				if v then -- the money counts up into place
					c.Hold = os.clock() + 1.2
					UITheme.countTo(c.Amount, 0, v, 0.7, { Prefix = "+$" })
					UITheme.pop(c.Amount, 1.4, 0.4)
				end
			end
		end
		bar.Set(out / #list, 0.4)
		barText.Text = string.format("%d/%d OPENED", out, #list)
		head.Text = if not loaded then "..." elseif ready > 0 then (if ready > 1 then ready .. " GIFTS READY!" else "GIFT READY!") elseif wait then "NEXT GIFT " .. UITheme.fmtClock(wait) else "ALL OPENED!"
		local want = if ready > 0 and loaded then "Cash" elseif wait then "Gold" else "White"
		if headPaint ~= want then
			headPaint = want
			UITheme.gradText(head, want)
		end
		Kit.setButton(all, if ready > 1 then "OPEN ALL (" .. ready .. ")" else "OPEN ALL", if ready > 0 then "Lime" else "Slate", ready == 0)
	end
	Kit.watch(bag, {}, { "GiftStart", "GiftsClaimed", "BestZone", "DataLoaded", "PenPerSec" }, tick)
	tick()
	if not reduced() then
		for i, c in cards do
			c.Slab.Visible = false
			task.delay(0.035 * i, function()
				if c.Slab.Parent then
					c.Slab.Visible = true
					UITheme.pop(c.Slab, 0.6, 0.28)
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
					warn("[PlaytimeScreen] tick failed: " .. tostring(err))
				end
			end
		end
	end)
	return bag.clear
end

return PlaytimeScreen
