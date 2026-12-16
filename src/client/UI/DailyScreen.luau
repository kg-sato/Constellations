--!nocheck
-- DailyScreen (Day 11, References/I_Steal_an_Egg/daily_1.jpg, an advent calendar): left the gold GRAND REWARD card (day
-- 7: the pet, its Stardust, "n/7 claimed" and the button), right the cards of days 1 to 6, each in its own colour with
-- what is inside, and a button that reads CLAIM! / CLAIMED / the countdown / LOCKED. Under them the three Island Chests
-- (1h / 6h / 24h), claimable from here. The cards pop in one after another. Streak rules mirror HubServer: CooldownHours
-- between claims, back to day 1 after GraceHours, round again after day 7. Amounts grow with the player
-- (EventsConfig.Gift), so a gift is worth opening on day 1 and on day 60.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local DailyScreen = {}

local C = UITheme.Colors
local hex = Color3.fromHex
local CHESTS = { { Key = "1h", Text = "HOURLY" }, { Key = "6h", Text = "6 HOURS" }, { Key = "24h", Text = "DAILY" } }
local COLORS = { -- head and face of a day card
	{ hex("#C24BFF"), hex("#7A21C9") },
	{ hex("#3E8BFF"), hex("#1B4FC4") },
	{ hex("#1FCBB4"), hex("#0C7F78") },
	{ hex("#FF4F63"), hex("#BE1F3E") },
	{ hex("#FF9A2E"), hex("#CC5A0C") },
	{ hex("#46D45A"), hex("#178A3C") },
}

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

function DailyScreen.Build(body, _args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local rewards = EventsConfig.Daily.Rewards
	local n = #rewards
	local popped = {} -- cards in the order they pop in

	local function claimDay()
		Kit.HubAction("ClaimDaily", nil)
	end
	local readyDay = 0 -- the day card a tap on its face claims (tick sets it)

	-- coloured card with a head band. Returns (card, face box, z)
	local function dayCard(name, rect, pair, title, headH, w, h)
		local card = UITheme.frame(body, { Name = name, ZIndex = body.ZIndex + 1 })
		Kit.place(card, rect[1], rect[2], rect[3], rect[4])
		card.ClipsDescendants = true
		UITheme.gradient(card, { UITheme.shade(pair[1], -0.05), pair[2] }, 90)
		UITheme.corner(card, 0.05)
		UITheme.stroke(card, 0.02, C.Black, Enum.ApplyStrokeMode.Border)
		-- Day 13: the wing cards' stars tile and gloss (was a stud tile at 0.16 * h / w)
		UITheme.tile(card, UITheme.Images.Stars, 0.14, 0.2, card.ZIndex)
		UITheme.gloss(card, 0.12)
		UITheme.rays(card, { Alpha = 0.24, Size = 1.7, Position = UDim2.fromScale(0.5, 0.48), Spin = 0, ZIndex = card.ZIndex })
		local head = UITheme.frame(card, { Name = "Head", ZIndex = card.ZIndex + 1 })
		Kit.place(head, 0.5, headH / 2, 1, headH)
		UITheme.gradient(head, { UITheme.shade(pair[1], 0.22), pair[1] }, 90)
		Kit.text(head, { Name = "Title", Text = title, Rect = { 0.5, 0.52, 0.9, 0.8 }, ZIndex = card.ZIndex + 3, Stroke = 0.11 })
		table.insert(popped, card)
		return card, card.ZIndex + 2
	end

	-- the dark veil and green tick of a claimed day
	local function veil(card, z)
		local v = UITheme.frame(card, { Name = "Claimed", Color = C.Black, Transparency = 0.45, ZIndex = z + 6, Visible = false })
		Kit.text(v, { Name = "Tick", Text = "✓", Color = C.EquippedLime, Rect = { 0.5, 0.44, 0.7, 0.56 }, ZIndex = z + 7, Stroke = 0.1 })
		Kit.text(v, { Name = "Word", Text = "CLAIMED", Rect = { 0.5, 0.86, 0.9, 0.2 }, ZIndex = z + 7, Stroke = 0.12 })
		return v
	end

	local footH = math.max(0.27, d.T + 0.13)
	local gap = 0.016
	local topH = 1 - footH - gap * d.A * 0.6
	local days = {}

	------------------------------------------------------------------------------------------------ day 7
	local gw = 0.26
	-- a phone's narrow card cut "GRAND REWARD" to "GRAND": the short word is the whole title there
	local grand, gz = dayCard("Grand", { gw / 2, 0.5, gw, 1 }, { hex("#FFD640"), hex("#F09A12") }, if gw * d.W < 150 then "GRAND" else "GRAND REWARD", 0.13, gw * d.W, d.H)
	local last = rewards[n]
	local gbh = math.max(0.13, d.T)
	local petDef = PetsConfig.Get(last.PetSpeciesId)
	UITheme.glow(grand, UDim2.fromScale(0.5, 0.36), UDim2.fromScale(1.2, 1.2), C.White, 0.55, gz - 1)
	local grandView = Kit.viewport(grand, "Pet", { 0.5, 0.36, 0.98, 0.42 }, gz)
	local stopPet = Kit.petPreview(grandView, last.PetSpeciesId, "Normal", "None")
	bag.add(function()
		stopPet()
	end)
	Kit.text(grand, { Name = "PetName", Text = petDef.Name, Rect = { 0.5, 0.585, 0.94, 0.07 }, ZIndex = gz + 3, Stroke = 0.12 })
	local function dust(parent, rect, z)
		local box = Kit.box(parent, "Dust", rect, z)
		local aspect = rect[3] * parent.Size.X.Scale * d.W / (rect[4] * parent.Size.Y.Scale * d.H)
		local iw = math.min(0.4, 1 / aspect)
		UITheme.icon(box, "icon_stardust", { Name = "Icon", Size = UDim2.fromScale(iw, 1.05), Position = UDim2.fromScale(iw * 0.6, 0.5), ZIndex = z })
		return Kit.text(box, { Name = "Amount", Rect = { (1 + iw * 1.15) / 2, 0.5, 1 - iw * 1.15, 0.9 }, XAlign = Enum.TextXAlignment.Left, ZIndex = z + 1, Stroke = 0.12 })
	end
	local grandDust = dust(grand, { 0.5, 0.665, 0.7, 0.08 }, gz + 3)
	local bar = UITheme.progressBar(grand, { Name = "Progress", Kind = "Lime", TrackColor = UITheme.shade(hex("#F09A12"), -0.62), ZIndex = gz + 2, Corner = 0.25, Stroke = 0.08 })
	Kit.place(bar.Frame, 0.5, 0.765, 0.88, 0.075)
	local barText = Kit.text(bar.Frame, { Name = "Count", Text = "", Rect = { 0.5, 0.5, 0.9, 0.84 }, ZIndex = gz + 7, Stroke = 0.12 })
	local grandBtn = Kit.button(grand, { Name = "Claim", Text = "", Kind = "Slate", Corner = 0.14, Rect = { 0.5, 1 - 0.025 - gbh / 2, 0.88, gbh }, ZIndex = gz + 2, OnActivated = claimDay })
	days[n] = { Card = grand, Button = grandBtn, Dust = grandDust, Reward = last }

	------------------------------------------------------------------------------------------------ days 1 to 6
	local x0 = gw + gap
	local cw = (1 - x0 + gap) / 3
	local rh = topH / 2
	for i = 1, n - 1 do
		local r = rewards[i]
		local col, line = (i - 1) % 3, (i - 1) // 3
		local w, h = cw - gap, rh - gap * d.A * 0.6
		local card, z = dayCard("Day" .. i, { x0 + col * cw + w / 2, line * rh + h / 2, w, h }, COLORS[i], "DAY " .. i, 0.21, w * d.W, h * d.H)
		-- a full tap height covered the DAY head and the amount on phones: the button stays small, the whole card claims
		local bh = math.clamp(d.T / h, 0.25, 0.34)
		local mid = (0.21 + 1 - bh - 0.04) / 2
		local midH = 1 - bh - 0.04 - 0.21
		-- a short phone card (two lines under 12 px overlapped): the Stardust line alone, the luck as a short tag after it
		local short = midH * h * d.H < 40
		local label = dust(card, if short then { 0.5, mid, 0.9, midH * 0.9 } else { 0.5, mid - midH * 0.16, 0.8, midH * 0.52 }, z)
		local luck = Kit.text(card, { Name = "Luck", Text = string.format("+%d%% luck, %d min", math.floor(r.LuckAdd * 100 + 0.5), r.LuckMinutes), Rect = { 0.5, mid + midH * 0.31, 0.92, midH * 0.32 }, ZIndex = z + 1, Stroke = 0.12 })
		luck.Visible = not short
		local btn = Kit.button(card, { Name = "Claim", Text = "", Kind = "Slate", Corner = 0.14, Rect = { 0.5, 1 - 0.04 - bh / 2, 0.92, bh }, ZIndex = z, OnActivated = claimDay })
		-- Day 16: the whole card is the tap target, laid over the button (a phone button was 18 px tall); the button only shows
		-- the state, so it takes no input of its own
		btn.Active = false
		local hit = Instance.new("TextButton")
		hit.Name, hit.Text, hit.AutoButtonColor, hit.BackgroundTransparency = "Hit", "", false, 1
		hit.AnchorPoint, hit.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5)
		hit.Size, hit.ZIndex = UDim2.fromScale(1, 1), z + 30
		hit.Activated:Connect(function()
			if readyDay == i then
				claimDay()
			end
		end)
		hit.Parent = card
		days[i] = { Card = card, Button = btn, Dust = label, Reward = r, Veil = veil(card, z), Aspect = 0.92 * w * d.W / (bh * h * d.H) }
	end

	------------------------------------------------------------------------------------------------ island chests
	local chests = {}
	local accent = UITheme.accentOf(body) or UITheme.accent("HeaderRed")
	for i, c in CHESTS do
		local w = cw - gap
		local card = Kit.card(body, { Name = "Chest" .. c.Key, Rect = { x0 + (i - 1) * cw + w / 2, 1 - footH / 2, w, footH }, Tone = "Silver", Corner = 0.08, Stroke = 0.02 })
		UITheme.stars(card, 0.14, 0.2, card.ZIndex) -- Day 13: the wing cards' stars instead of studs
		table.insert(popped, card)
		local z = card.ZIndex + 2
		local bh = math.max(0.4, d.T / footH)
		local top = 1 - bh - 0.07
		local iw = math.min(0.34, 1.15 * top * footH / (w * d.A))
		UITheme.icon(card, "icon_chest", { Name = "Icon", Size = UDim2.fromScale(iw, top * 1.1), Position = UDim2.fromScale(0.03 + iw / 2, top * 0.52), ZIndex = z, Fallback = { Glyph = "🎁", Kind = "Gold" } })
		local tx, tw = (0.06 + iw + 0.98) / 2, 0.92 - iw
		local title = Kit.text(card, { Name = "Title", Text = c.Text, Rect = { tx, top * 0.31, tw, top * 0.46 }, ZIndex = z, Stroke = 0.12 })
		local amount = Kit.text(card, { Name = "Amount", Color = C.Gold, Rect = { tx, top * 0.76, tw, top * 0.48 }, ZIndex = z, Stroke = 0.12 })
		if top * footH * d.H < 36 then -- a phone: no chest picture, title and amount side by side (stacked they overlapped)
			local ic = card:FindFirstChild("Icon")
			if ic then
				ic.Visible = false
			end
			Kit.place(title, 0.33, top * 0.52, 0.6, top * 0.9)
			Kit.place(amount, 0.8, top * 0.52, 0.36, top * 0.9)
		end
		local btn = Kit.button(card, { Name = "Claim", Text = "CLAIM!", Kind = "Lime", Corner = 0.14, Rect = { 0.5, 1 - 0.05 - bh / 2, 0.92, bh }, ZIndex = z, OnActivated = function()
			Kit.HubAction("ClaimChest", { Chest = c.Key })
		end })
		chests[c.Key] = { Button = btn, Amount = amount, Def = EventsConfig.Chests[c.Key], Grad = card:FindFirstChildOfClass("UIGradient"), Stroke = card:FindFirstChildOfClass("UIStroke") }
	end

	------------------------------------------------------------------------------------------------ state
	local function tick()
		local p = Kit.Profile()
		local now = workspace:GetServerTimeNow()
		local loaded = Kit.Attr("DataLoaded") == true
		local nextDay, ready, left, ticked = DailyScreen.State(p, now)
		readyDay = if ready and loaded then nextDay else 0
		local zone, perSec = Kit.Num("BestZone", 1), Kit.Num("PenPerSec", 0)
		local m = math.max(1, Kit.Num("GiftMult", 1)) -- the x2 Stardust pass: PenPerSec holds it, the claim applies it once
		local function giftText(def, last)
			return "+" .. UITheme.fmtShort(math.floor(EventsConfig.Gift(def, zone, if last > 0 then perSec / m else 0) * m))
		end
		for i, day in days do
			day.Dust.Text = giftText(day.Reward, tonumber(p.LastDailyClaimUnix) or 0)
			local claimed = i <= ticked
			if day.Veil then
				day.Veil.Visible = claimed
				day.Button.Parent.Visible = not claimed
			end
			local clock = not claimed and i == nextDay and loaded and not ready
			local locked = not claimed and i ~= nextDay
			if day.Aspect and day.Locked ~= locked then -- the padlock sits beside LOCKED
				day.Locked = locked
				if locked then
					Kit.buttonIcon(day.Button, "icon_lock", nil, day.Aspect)
				else
					Kit.clearButtonIcon(day.Button)
				end
			end
			if claimed then
				Kit.setButton(day.Button, "CLAIMED!", "Slate", true)
			elseif not loaded then
				Kit.setButton(day.Button, "...", "Slate", true)
			elseif i == nextDay and ready then
				Kit.setButton(day.Button, "CLAIM!", "Lime", false)
			elseif clock then
				Kit.setButton(day.Button, UITheme.fmtClock(left), "Slate", true)
			else
				Kit.setButton(day.Button, "LOCKED", "Slate", true)
			end
		end
		bar.Set(ticked / n)
		barText.Text = string.format("%d/%d CLAIMED", ticked, n)
		local claims = if type(p.IslandChestClaims) == "table" then p.IslandChestClaims else {}
		for key, c in chests do
			local last = tonumber(claims[key]) or 0
			c.Amount.Text = giftText(c.Def, last)
			local wait = last + c.Def.CooldownSeconds - now
			local open = wait <= 0 and loaded
			local face = UITheme.Gradients.CardGold -- a chest that is ready turns gold
			-- Day 13: a cooling chest is a deep tint of the window hue instead of grey
			c.Grad.Color = if open then ColorSequence.new(face[1], face[2]) else UITheme.tintSeq(accent, "Row")
			c.Stroke.Color = if open then C.Black else UITheme.tintRim(accent, "Row")
			if open then
				Kit.setButton(c.Button, "CLAIM!", "Lime", false)
			else
				Kit.setButton(c.Button, if loaded then UITheme.fmtClock(wait) else "...", "Slate", true)
			end
		end
	end
	Kit.watch(bag, { "DailyStreak", "LastDailyClaimUnix", "IslandChestClaims" }, { "BestZone", "DataLoaded", "PenPerSec" }, tick)
	tick()
	if not UITheme.Motion.reduced then
		for i, card in popped do
			card.Visible = false
			task.delay(0.04 * i, function()
				if card.Parent then
					card.Visible = true
					UITheme.pop(card, 0.6, 0.28)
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
