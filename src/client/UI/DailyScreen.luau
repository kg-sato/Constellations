--!nocheck
-- DailyScreen (S5, Wave 2; Day 2 P8 REF-183 milestone track): a sky / star banner with 7 glowing day nodes on a path
-- (Stardust amount, luck boost + minutes, day 7 hero pet picture); the path fills lime up to the streak, claimed nodes
-- are ticked, the next one glows with a green "Claim!" bubble over it; CLAIM (HubAction ClaimDaily) or a live
-- countdown to the next claim. Below: the 3 Island Chests (1h / 6h / 24h) with their Stardust (base x best-section multiplier)
-- and CLAIM (HubAction ClaimChest { Chest }) or a countdown from IslandChestClaims. Streak rules mirror HubServer:
-- CooldownHours between claims, back to day 1 after GraceHours, wraps after day 7.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local DailyScreen = {}

local C = UITheme.Colors
local CHESTS = { "1h", "6h", "24h" }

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
	local claimH = Kit.tap(d, 0.12)
	local chestBtnH = Kit.tap(d, 0.11)
	local chestH = chestBtnH + 0.13
	local headH = 0.07
	local dayH = 1 - headH - claimH - chestH - 0.1
	local dayY = headH + 0.02 + dayH / 2
	local claimY = headH + 0.04 + dayH + claimH / 2
	local chestY = 1 - chestH / 2

	local streakText = Kit.text(body, { Name = "Streak", Text = "", Color = C.Gold, Rect = { 0.5, headH / 2, 0.8, headH } })

	-- REF-183 scenic banner: sky-to-space gradient with a star overlay, holding the path and the day nodes
	local banner = UITheme.frame(body, { Name = "Track", ZIndex = body.ZIndex + 1 })
	Kit.place(banner, 0.5, dayY, 1, dayH)
	UITheme.gradient(banner, { Color3.fromRGB(86, 170, 255), Color3.fromRGB(70, 48, 160) }, 90)
	UITheme.corner(banner, 0.08)
	local bs = UITheme.stroke(banner, 0.012, C.Edge, Enum.ApplyStrokeMode.Border)
	bs.Transparency = 0.3
	UITheme.tile(banner, UITheme.Images.Stars, 0.22, 0.16, banner.ZIndex)
	UITheme.gloss(banner, 0.1)
	local n = #rewards
	local cw = 1 / n
	local nodeY, nodeH = 0.5, 0.4
	-- the path: a dark track between the first and last node that fills lime up to the streak (the streak bar)
	local pathL, pathR = cw / 2, 1 - cw / 2
	local path = UITheme.frame(banner, { Name = "Path", Color = C.Navy, Transparency = 0.15, ZIndex = banner.ZIndex + 2 })
	Kit.place(path, 0.5, nodeY, pathR - pathL, 0.07)
	UITheme.corner(path, 0.5)
	UITheme.stroke(path, 0.1, C.Black, Enum.ApplyStrokeMode.Border)
	local fill = UITheme.frame(path, { Name = "Fill", Anchor = Vector2.new(0, 0.5), AnchorReason = "streak fill grows from the path start", Size = UDim2.fromScale(0, 1), Position = UDim2.fromScale(0, 0.5), ZIndex = path.ZIndex + 1 })
	UITheme.gradient(fill, UITheme.Gradients.Lime, 90)
	UITheme.corner(fill, 0.5)
	local days = {}
	for i, r in rewards do
		local x = (i - 0.5) * cw
		local hero = i == n
		local glow = UITheme.glow(banner, UDim2.fromScale(x, nodeY), UDim2.fromScale(cw * 1.6, nodeH * 1.7), C.EquippedLime, 0.9, banner.ZIndex + 3)
		if glow then
			glow.Visible = false
		end
		local card = UITheme.frame(banner, { Name = "Day" .. i, ZIndex = banner.ZIndex + 4 })
		Kit.place(card, x, nodeY, cw * 0.86, if hero then nodeH * 1.15 else nodeH)
		UITheme.aspect(card, 1)
		UITheme.gradient(card, if hero then UITheme.Gradients.Gold else UITheme.Gradients.Sky, 90)
		UITheme.corner(card, 0.5)
		local stroke = UITheme.stroke(card, 0.06, nil, Enum.ApplyStrokeMode.Border)
		UITheme.gloss(card, 0.2)
		if r.PetSpeciesId then
			local pic = Kit.viewport(card, "Pet", { 0.5, 0.5, 0.9, 0.9 })
			Kit.petPicture(pic, r.PetSpeciesId, "Normal", "None", false)
		else
			UITheme.icon(card, "icon_stardust", { Name = "Icon", Size = UDim2.fromScale(0.72, 0.72), ZIndex = card.ZIndex + 2 })
		end
		local dayLabel = Kit.text(banner, { Name = "DayLabel" .. i, Text = "DAY " .. i, Rect = { x, 0.13, cw * 0.92, 0.14 }, ZIndex = banner.ZIndex + 5, Stroke = 0.12 })
		Kit.text(banner, { Name = "Amount" .. i, Text = UITheme.fmtShort(r.Stardust), Color = C.Cash, Rect = { x, 0.8, cw * 0.92, 0.13 }, ZIndex = banner.ZIndex + 5, Stroke = 0.14 })
		if dayH * d.H >= 150 then -- too small to read on phones: the luck line only shows on taller banners
			Kit.text(banner, { Name = "Luck" .. i, Text = string.format("+%d%% %dm", math.floor(r.LuckAdd * 100 + 0.5), r.LuckMinutes), Rect = { x, 0.92, cw * 0.92, 0.09 }, ZIndex = banner.ZIndex + 5, Stroke = 0.14 })
		end
		local check = UITheme.frame(card, { Name = "Claimed", Color = C.Black, Transparency = 0.45, Size = UDim2.fromScale(1, 1), ZIndex = card.ZIndex + 6, Visible = false })
		UITheme.corner(check, 0.5)
		Kit.text(check, { Name = "Tick", Text = "✓", Color = C.EquippedLime, Rect = { 0.5, 0.5, 0.7, 0.6 }, ZIndex = check.ZIndex + 1, Stroke = 0.12 })
		days[i] = { Card = card, Stroke = stroke, Check = check, Glow = glow, Label = dayLabel, X = x }
	end
	-- green "Claim!" speech bubble over today's node (shown when the claim is ready)
	local bubble = UITheme.pill(banner, { Name = "ClaimBubble", Kind = "Lime", Text = "Claim!", Size = UDim2.fromScale(cw * 1.1, 0.16), Position = UDim2.fromScale(0.5, 0.13), ZIndex = banner.ZIndex + 8, Visible = false })
	local tail = UITheme.frame(bubble, { Name = "Tail", Color = UITheme.Gradients.Lime[2], Size = UDim2.fromScale(0.16, 0.5), Position = UDim2.fromScale(0.5, 0.95), ZIndex = bubble.ZIndex - 1 })
	UITheme.aspect(tail, 1)
	tail.Rotation = 45

	-- claim button / countdown
	local claim = Kit.button(body, { Name = "Claim", Text = "CLAIM!", Kind = "Lime", Rect = { 0.5, claimY, 0.36, claimH }, OnActivated = function()
		Kit.HubAction("ClaimDaily", nil)
	end })

	-- island chests
	local cgap = 0.02
	local chw = (1 - cgap * 2) / 3
	local chests = {}
	for i, key in CHESTS do
		local def = EventsConfig.Chests[key]
		local x = (i - 1) * (chw + cgap) + chw / 2
		local card = Kit.card(body, { Name = "Chest" .. key, Rect = { x, chestY, chw, chestH }, Tone = "Silver", Corner = 0.14, Stroke = 0.02 })
		local textH = 0.12 / chestH
		local ty = 0.04 + textH / 2
		local iconW = textH * chestH / (chw * d.A) * 1.1
		UITheme.icon(card, "glyph_chest", { Name = "Icon", Size = UDim2.fromScale(iconW, textH * 1.1), Position = UDim2.fromScale(0.04 + iconW / 2, ty), ZIndex = card.ZIndex + 2, Fallback = { Glyph = "🎁", Kind = "Gold" } })
		local title = Kit.text(card, { Name = "Title", Text = "", XAlign = Enum.TextXAlignment.Left, Rect = { 0.08 + iconW + (0.9 - iconW) / 2, ty, 0.88 - iconW, textH * 0.8 }, Stroke = 0.12 })
		title.RichText = true
		local bh = chestBtnH / chestH
		local btn = Kit.button(card, { Name = "Claim", Text = "CLAIM!", Kind = "Lime", Rect = { 0.5, 1 - 0.04 - bh / 2, 0.9, bh }, OnActivated = function()
			if Kit.near(Kit.Hub().DailyChest) then
				Kit.HubAction("ClaimChest", { Chest = key })
			else
				Kit.Toast("Info", { Text = "Walk to the Island Chests to claim" })
			end
		end })
		chests[key] = { Title = title, Button = btn, Def = def, Grad = card:FindFirstChildOfClass("UIGradient") }
	end

	local UIText = require(script.Parent:WaitForChild("UIText"))
	local function tick()
		local p = Kit.Profile()
		local now = workspace:GetServerTimeNow()
		local nextDay, ready, left, ticked = DailyScreen.State(p, now)
		for i, day in days do
			day.Check.Visible = i <= ticked
			local isNext = i == nextDay
			day.Stroke.Color = if isNext then C.EquippedLime else C.Black
			day.Stroke.Thickness = if isNext then 0.1 else 0.06
			if day.Glow then
				day.Glow.Visible = isNext
			end
			day.Label.Visible = not (isNext and ready)
		end
		fill.Size = UDim2.fromScale(math.clamp((ticked - 1) / math.max(n - 1, 1), 0, 1), 1)
		bubble.Visible = ready and Kit.Attr("DataLoaded") == true
		bubble.Position = UDim2.fromScale(days[nextDay].X, 0.13)
		local loaded = Kit.Attr("DataLoaded") == true
		if ready and loaded then
			Kit.setButton(claim, "CLAIM DAY " .. nextDay .. "!", "Lime", false)
		else
			Kit.setButton(claim, if loaded then "NEXT IN " .. UITheme.fmtClock(left) else "LOADING...", "Slate", true)
		end
		streakText.Text = if ticked > 0 then string.format("STREAK: %d DAY%s", ticked, if ticked == 1 then "" else "S") else "CLAIM EVERY DAY FOR BIGGER GIFTS!"
		local zoneMult = EventsConfig.ChestZoneMult[math.clamp(Kit.Num("BestZone", 1), 1, #EventsConfig.ChestZoneMult)]
		local claims = if type(p.IslandChestClaims) == "table" then p.IslandChestClaims else {}
		for key, c in chests do
			local amount = c.Def.BaseStardust * zoneMult
			-- phones (body < 540 px wide): the chest icon already says "chest", and the long title wrapped its reward away
			c.Title.Text = string.format('%s%s  <font color="%s">+%s</font>', string.upper(key), if d.W < 540 then "" else " CHEST", UIText.hex(C.Cash), UITheme.fmtShort(amount))
			local last = tonumber(claims[key]) or 0
			local wait = last + c.Def.CooldownSeconds - now
			local face = UITheme.Gradients[if wait <= 0 and loaded then "CardGold" else "CardSilver"] -- a chest that is ready turns gold
			c.Grad.Color = ColorSequence.new(face[1], face[2])
			if wait <= 0 and loaded then
				Kit.setButton(c.Button, "CLAIM!", "Lime", false)
			else
				Kit.setButton(c.Button, if loaded then UITheme.fmtClock(wait) else "...", "Slate", true)
			end
		end
	end
	Kit.watch(bag, { "DailyStreak", "LastDailyClaimUnix", "IslandChestClaims" }, { "BestZone", "DataLoaded" }, tick)
	tick()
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
