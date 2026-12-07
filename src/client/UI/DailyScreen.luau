--!nocheck
-- DailyScreen (S5, Wave 2; REF-183): 7 glowing day cards (Stardust amount, luck boost + minutes, day 7 hero pet
-- picture), claimed days ticked, the next day highlighted lime; CLAIM (HubAction ClaimDaily) or a live countdown to
-- the next claim. Below: the 3 Island Chests (1h / 6h / 24h) with their Stardust (base x best-section multiplier)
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

	-- day cards
	local n = #rewards
	local gap = 0.012
	local cw = (1 - gap * (n - 1)) / n
	local days = {}
	for i, r in rewards do
		local x = (i - 1) * (cw + gap) + cw / 2
		local card = UITheme.frame(body, { Name = "Day" .. i, ZIndex = body.ZIndex + 1 })
		Kit.place(card, x, dayY, cw, dayH)
		UITheme.gradient(card, if i == n then UITheme.Gradients.Gold else UITheme.Gradients.Sky, 90)
		UITheme.corner(card, 0.12)
		local stroke = UITheme.stroke(card, 0.04, nil, Enum.ApplyStrokeMode.Border)
		UITheme.tile(card, UITheme.Images.Stripes, 0.08, 0.5, card.ZIndex)
		UITheme.gloss(card, 0.16)
		Kit.text(card, { Name = "Day", Text = "DAY " .. i, Rect = { 0.5, 0.1, 0.9, 0.15 }, Stroke = 0.12 })
		if r.PetSpeciesId then
			local pic = Kit.viewport(card, "Pet", { 0.5, 0.42, 0.95, 0.42 })
			Kit.petPicture(pic, r.PetSpeciesId, "Normal", "None", false)
		else
			UITheme.icon(card, "icon_stardust", { Name = "Icon", Size = UDim2.fromScale(0.8, 0.32), Position = UDim2.fromScale(0.5, 0.38), ZIndex = card.ZIndex + 2 })
		end
		Kit.text(card, { Name = "Amount", Text = UITheme.fmtShort(r.Stardust), Color = C.Cash, Rect = { 0.5, 0.7, 0.9, 0.15 }, Stroke = 0.12 })
		if dayH * d.H >= 80 then -- too small to read on phones: the luck line only shows on taller cards
			Kit.text(card, { Name = "Luck", Text = string.format("+%d%% %dm", math.floor(r.LuckAdd * 100 + 0.5), r.LuckMinutes), Rect = { 0.5, 0.86, 0.92, 0.12 }, Stroke = 0.12 })
		end
		local check = UITheme.frame(card, { Name = "Claimed", Color = C.Black, Transparency = 0.45, Size = UDim2.fromScale(1, 1), ZIndex = card.ZIndex + 6, Visible = false })
		UITheme.corner(check, 0.12)
		Kit.text(check, { Name = "Tick", Text = "✓", Color = C.EquippedLime, Rect = { 0.5, 0.5, 0.8, 0.4 }, ZIndex = check.ZIndex + 1, Stroke = 0.12 })
		days[i] = { Card = card, Stroke = stroke, Check = check }
	end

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
		local card = Kit.card(body, { Name = "Chest" .. key, Rect = { x, chestY, chw, chestH }, Color = C.CharcoalDeep, Corner = 0.14, Stroke = 0.02 })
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
		chests[key] = { Title = title, Button = btn, Def = def }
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
			day.Stroke.Thickness = if isNext then 0.07 else 0.04
		end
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
