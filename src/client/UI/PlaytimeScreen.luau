--!nocheck
-- PlaytimeScreen (Day 12): the playtime gifts of this visit (EventsConfig.Playtime, HubAction "ClaimPlaytime"). Twelve
-- coloured gift cards in a 4 x 3 grid, each with its minute mark, what is inside (Stardust that grows with the pen,
-- Overdrive, the luck potion, a pet of the best section at a guaranteed rarity) and a button: the countdown, OPEN! or
-- the green tick. OPEN ALL in the footer. The clock counts from the server's GiftStart attribute and restarts when the
-- player leaves, which the footer says. The cards pop in one after another (not under Reduced Motion).
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local PlaytimeScreen = {}

local C = UITheme.Colors
local hex = Color3.fromHex
local LOOK = { -- card face and the icon of each kind
	Stardust = { hex("#6BEA6B"), hex("#12985A"), "icon_cash" }, -- Day 20: money green
	Overdrive = { hex("#58D6FF"), hex("#2C78F5"), "icon_overdrive" },
	Potion = { hex("#7DF27A"), hex("#12A86A"), "icon_potion" },
	Pet = { hex("#C24BFF"), hex("#7A21C9"), "icon_pets" },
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

-- what a gift holds, as the card's line ("+1.2K", "x2 LUCK 3 MIN", "+25%", "EPIC+ PET")
function PlaytimeScreen.Text(def)
	if def.Kind == "Stardust" then
		local m = math.max(1, Kit.Num("GiftMult", 1))
		return "+" .. UITheme.fmtShort(math.floor(EventsConfig.Gift(def, Kit.Num("BestZone", 1), Kit.Num("PenPerSec", 0) / m) * m))
	elseif def.Kind == "Overdrive" then
		return if def.Pct >= EventsConfig.Overdrive.Max then "FULL!" else "+" .. def.Pct .. "%"
	elseif def.Kind == "Potion" then
		return def.Minutes .. " MIN"
	end
	local r = PetsConfig.RarityOrder[def.MinTier] or "Rare"
	return string.upper(r) .. (if def.MinTier < 5 then "+" else "!")
end

local WORD = { Stardust = "MONEY", Overdrive = "OVERDRIVE", Potion = "x2 LUCK", Pet = "PET" }
local SHORT = { Overdrive = "CHARGE" } -- phone cards are too narrow for OVERDRIVE at the smallest text size

function PlaytimeScreen.Build(body, _args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local list = EventsConfig.Playtime
	local cols = 4
	local rows = math.ceil(#list / cols)
	local footH = math.max(0.13, d.T + 0.03)
	local gap = 0.014
	local gridH = 1 - footH - gap * 2
	local cw, rh = 1 / cols, gridH / rows
	local cards, popped = {}, {}

	for i, def in list do
		local col, line = (i - 1) % cols, (i - 1) // cols
		local w, h = cw - gap, rh - gap * d.A * 0.6
		local look = LOOK[def.Kind] or LOOK.Stardust
		local card = UITheme.frame(body, { Name = "Gift" .. i, ZIndex = body.ZIndex + 1 })
		Kit.place(card, col * cw + cw / 2, line * rh + rh / 2, w, h)
		card.ClipsDescendants = true
		UITheme.gradient(card, { UITheme.shade(look[1], -0.05), look[2] }, 90)
		UITheme.corner(card, 0.08)
		UITheme.stroke(card, 0.02, C.Black, Enum.ApplyStrokeMode.Border)
		-- Day 13: the wing cards' stars tile and gloss (was a stud tile at 0.16 * h * d.H / (w * d.W))
		UITheme.tile(card, UITheme.Images.Stars, 0.14, 0.2, card.ZIndex)
		UITheme.gloss(card, 0.12)
		UITheme.rays(card, { Alpha = 0.22, Size = 1.6, Position = UDim2.fromScale(0.3, 0.42), Spin = 0, ZIndex = card.ZIndex })
		local z = card.ZIndex + 2
		local bh = math.clamp(d.T / h, 0.26, 0.36)
		local top = 1 - bh - 0.06
		-- left: the gift's picture; right: minute mark over the word and the amount
		local iw = math.min(0.42, 0.95 * top * h * d.H / (w * d.W))
		UITheme.icon(card, look[3], { Name = "Icon", Size = UDim2.fromScale(iw, top * 0.95), Position = UDim2.fromScale(0.04 + iw / 2, top * 0.52), ZIndex = z, Fallback = { Glyph = "🎁", Kind = "Gold" } })
		local tx, tw = (0.08 + iw + 0.97) / 2, 0.93 - iw
		Kit.text(card, { Name = "Mark", Text = def.At .. " MIN", Color = C.Gold, Rect = { tx, top * 0.2, tw, top * 0.3 }, ZIndex = z, Stroke = 0.12 })
		Kit.text(card, { Name = "Word", Text = (d.Touch and SHORT[def.Kind]) or WORD[def.Kind] or "", Rect = { tx, top * 0.5, tw, top * 0.26 }, ZIndex = z, Stroke = 0.12 })
		local amount = Kit.text(card, { Name = "Amount", Rect = { tx, top * 0.79, tw, top * 0.34 }, ZIndex = z, Stroke = 0.12 })
		local btn = Kit.button(card, { Name = "Open", Text = "", Kind = "Slate", Corner = 0.16, Rect = { 0.5, 1 - 0.04 - bh / 2, 0.92, bh }, ZIndex = z, OnActivated = function()
			Kit.HubAction("ClaimPlaytime", { Index = i })
		end })
		local v = UITheme.frame(card, { Name = "Opened", Color = C.Black, Transparency = 0.45, ZIndex = z + 6, Visible = false })
		Kit.text(v, { Name = "Tick", Text = "✓", Color = C.EquippedLime, Rect = { 0.5, 0.44, 0.7, 0.56 }, ZIndex = z + 7, Stroke = 0.1 })
		Kit.text(v, { Name = "Word", Text = "OPENED", Rect = { 0.5, 0.86, 0.9, 0.2 }, ZIndex = z + 7, Stroke = 0.12 })
		cards[i] = { Def = def, Button = btn, Amount = amount, Veil = v }
		table.insert(popped, card)
	end

	-- footer: how it works and OPEN ALL
	local foot = Kit.card(body, { Name = "Foot", Rect = { 0.5, 1 - footH / 2, 1, footH }, Tone = "Row", Corner = 0.2, Stroke = 0.02 }) -- Day 13: a deep green row, not light grey
	local fz = foot.ZIndex + 2
	Kit.text(foot, { Name = "Info", Text = "A new gift every few minutes you play. The clock starts again when you leave!", Rect = { 0.36, 0.5, 0.68, 0.7 }, ZIndex = fz, Stroke = 0.12 })
	local all = Kit.button(foot, { Name = "OpenAll", Text = "OPEN ALL", Kind = "Lime", Corner = 0.2, Rect = { 0.85, 0.5, 0.27, 0.82 }, ZIndex = fz, OnActivated = function()
		Kit.HubAction("ClaimPlaytime", {})
	end })

	local function tick()
		local played, opened = PlaytimeScreen.State()
		local loaded = Kit.Attr("DataLoaded") == true and Kit.Num("GiftStart", 0) > 0
		local ready = 0
		for i, c in cards do
			c.Amount.Text = PlaytimeScreen.Text(c.Def)
			local left = c.Def.At * 60 - played
			c.Veil.Visible = opened[i] == true
			c.Button.Parent.Visible = not opened[i]
			if not loaded then
				Kit.setButton(c.Button, "...", "Slate", true)
			elseif opened[i] then
				Kit.setButton(c.Button, "OPENED", "Slate", true)
			elseif left <= 0 then
				ready += 1
				Kit.setButton(c.Button, "OPEN!", "Lime", false)
			else
				Kit.setButton(c.Button, UITheme.fmtClock(left), "Slate", true)
			end
		end
		Kit.setButton(all, if ready > 1 then "OPEN ALL (" .. ready .. ")" else "OPEN ALL", if ready > 0 then "Lime" else "Slate", ready == 0)
	end
	Kit.watch(bag, {}, { "GiftStart", "GiftsClaimed", "BestZone", "DataLoaded", "PenPerSec" }, tick)
	tick()
	if not UITheme.Motion.reduced then
		for i, card in popped do
			card.Visible = false
			task.delay(0.035 * i, function()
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
					warn("[PlaytimeScreen] tick failed: " .. tostring(err))
				end
			end
		end
	end)
	return bag.clear
end

return PlaytimeScreen
