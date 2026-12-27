--!nocheck
-- OddsCard (owner, 2026-12-27: "Small ODDS button", as in Throw Food For Animals: References/H_Lobby_UI_Lock TFA-07 and TFA-15):
-- the real chances behind everything that raises luck or sells hidden pets, to be read before it is bought. Roblox asks for them
-- (create.roblox.com/docs/production/monetization/paid-random-items): every outcome in percent, 100 together, rounded to four or
-- more places after the first digit that counts, a word on the button, and always at the luck he has now.
--   Pill(parent, rect, z, onTap)   the blue word ODDS; the tap target is at least 48 x 44 px
--   Open(body, key, zone)          the list over `body` (a window's body or a frame as big as the screen). key = a ShopConfig pass
--                                  or product, or "Luck" (the Lucky Charm); zone = the section it opens at (default: his best)
-- The luck comes from the server (GetDropRates) and the chances from LuckMath.Outcomes, the tables the server rolls with. The
-- "1 in N" on cards and signs is another number on purpose (owner, Day 16); only this list tells the true chances.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local OddsCard = {}

local C = UITheme.Colors
local BLUE = Color3.fromHex("#2FA4FF")
local LEFT = Enum.TextXAlignment.Left
local ALL3 = { SaveAllThree = true, MultiPet = true } -- these hand over all three pets of a landing
local TITLE = { Luck = "Lucky Charm", MultiPet = "Save All 3", SaveAllThree = "Save All 3", ServerSkyEvent = "Sky Event", LuckPotion15 = "2x Luck" }

function OddsCard.Pill(parent, rect, z, onTap)
	local p = Kit.tsrPill(parent, { Name = "Odds", Color = BLUE, Text = "ODDS", Size = UDim2.fromScale(rect[3], rect[4]), Position = UDim2.fromScale(rect[1], rect[2]), ZIndex = z })
	local hit = Instance.new("TextButton")
	hit.Name, hit.Text, hit.AutoButtonColor, hit.BackgroundTransparency = "Hit", "", false, 1
	hit.AnchorPoint, hit.Position, hit.Size = Kit.CENTER, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1)
	hit.ZIndex = z + 5
	local least = Instance.new("UISizeConstraint")
	least.MinSize = Vector2.new(48, 44)
	least.Parent = hit
	hit.Parent = p
	hit.Activated:Connect(function()
		Kit.Sfx("UIClick")
		onTap()
	end)
	return p
end

-- the luck this item would add for him now (0: he has it, or it adds none)
local function gain(key)
	local p = Kit.Profile()
	if key == "LuckPotion15" then
		return if (tonumber(p.PotionLuckExpiresUnix) or 0) > os.time() then 0 else ShopConfig.LuckPotion.LuckAdd
	elseif key == "Luck" then
		local now, _, _, after = ShopConfig.LadderValue("Luck", p.Levels)
		return if after then after - now else 0
	end
	local perk = ShopConfig.PassPerks[key]
	local has = string.find("," .. (Kit.Attr("PassesOwned") or "") .. ",", "," .. key .. ",", 1, true) ~= nil
	return if perk and perk.LuckAdd and not has then perk.LuckAdd else 0
end

-- the list's columns: how it is now, and how it would be with the item (a Sky Event: with each event it can bring)
local function columns(key, luck, event)
	local cols = { { Name = "NOW", Luck = luck, Event = event } }
	local function add(name, more, ev, color)
		table.insert(cols, { Name = name, Luck = math.min(luck + more, EventsConfig.LuckCap), Event = ev, Color = color })
	end
	if key == "ServerSkyEvent" then
		if not event or event == "Frost" then -- while another event is on, a bought one only makes it last longer
			for _, m in EventsConfig.Major do
				if m.Weight > 0 then
					add(m.Name, m.LuckAdd, m.Id, m.Color)
				end
			end
		end
	elseif gain(key) > 0 then
		add("WITH IT", gain(key), event, Color3.fromRGB(97, 255, 0))
	end
	return cols
end

-- which of the three pets of a landing he gets (PetGachaServer.DrawOrder), by how many he may pick
local function pickRows(picks)
	local r = PetsConfig.Rescue
	local rest = 1 - r.Low
	if picks == 1 then
		return { { "The best of the 3", rest * r.Best }, { "The middle one", rest * (1 - r.Best) }, { "The lowest one", r.Low } }
	elseif picks == 2 then
		return { { "The best and the middle one", rest }, { "The best and the lowest one", r.Low * r.Best }, { "The middle and the lowest one", r.Low * (1 - r.Best) } }
	end
	return {}
end

function OddsCard.Open(body, key, zone)
	local old = body:FindFirstChild("OddsList")
	if old then
		old:Destroy()
	end
	local W, H = body.AbsoluteSize.X, body.AbsoluteSize.Y
	local small = H < 480
	local share = if small then { math.min(0.96, 1.9 * H / W), 0.94 } else { math.min(0.9, 1.05 * H / W), 0.86 }
	local box, close, dim = Kit.overlay(body, { Name = "OddsList", W = share[1], H = share[2], TapOutside = true })
	local bw, bh = 1.04 * share[1] * W, 1.04 * share[2] * H -- the box in px (Kit.overlay)
	local function rect(x, y, w, h)
		return { (x + w / 2) / bw, (y + h / 2) / bh, w / bw, h / bh }
	end
	zone = math.clamp(zone or Kit.Num("BestZone", 1), 1, #ZonesConfig.List)
	local m, bar = 0.024 * bh, math.max(0.1 * bh, 44)
	local function textRow(name, text, x, y, w, h, align)
		local l = Kit.text(box, { Name = name, Text = text, XAlign = align, Rect = rect(x, y, w, h), Stroke = 0.12 })
		return l
	end

	-- the head: what it is about, the section with its two arrows, the X
	textRow("Title", "ODDS: " .. string.upper(TITLE[key] or (function()
		for _, def in ShopConfig.Passes do
			if def.Key == key then
				return def.Name
			end
		end
		return ""
	end)()), 2 * m, m + 0.1 * bar, bw * 0.4 - 3.5 * m, 0.8 * bar, LEFT)
	Kit.button(box, { Name = "Close", Text = "X", Kind = "Red", TSR = true, Rect = rect(bw - m - bar, m, bar, bar), OnActivated = close })
	local sx, sw = bw * 0.4, bw - m - 1.25 * bar - bw * 0.4
	local where = textRow("Section", "", sx + 1.16 * bar, m + 0.14 * bar, sw - 2.32 * bar, 0.72 * bar)
	local load -- below
	for side = -1, 1, 2 do
		Kit.button(box, { Name = if side < 0 then "Prev" else "Next", Text = if side < 0 then "<" else ">", Kind = "Sky", TSR = true,
			Rect = rect(if side < 0 then sx else sx + sw - bar, m, bar, bar), OnActivated = function()
				zone = (zone - 1 + side) % #ZonesConfig.List + 1
				load()
			end })
	end

	-- what the numbers mean, the columns' names, the list, the small print
	local lineH = math.max(0.046 * bh, 15)
	local y = m + bar + 0.6 * m
	local what = if ALL3[key] then "All 3 pets of the landing are yours. Each one is rolled with these chances:" else "Every landing has 3 pets. Each one is rolled with these chances:"
	if not small then
		textRow("What", what, 2 * m, y, bw - 4 * m, lineH, LEFT)
		y += lineH + 0.5 * m
	end
	local headY = y
	y += lineH + 0.4 * m
	local footH = if small then 0 else 2 * lineH + 0.3 * m -- a phone reads the small print in the list, which needs the room for its pets
	local lw, lh = bw - 2 * m, bh - y - footH - 1.6 * m
	local well = Kit.card(box, { Name = "Well", Rect = rect(m, y, lw, lh), Tone = "Well", Corner = 0.03 })
	local list = Kit.scroll(well, { Name = "List", Rect = { 0.5, 0.5, 0.985, 0.97 } })
	Kit.list(list)
	local ROUNDED = "Percentages are rounded. Luck you catch in the air comes on top."
	local sure = if small then nil else textRow("Sure", "", 2 * m, bh - footH - 0.8 * m, bw - 4 * m, lineH, LEFT)
	if not small then
		textRow("Rounded", ROUNDED, 2 * m, bh - lineH - 0.6 * m, bw - 4 * m, lineH, LEFT)
	end
	local status = Kit.text(well, { Name = "Status", Text = "Loading...", Rect = { 0.5, 0.5, 0.8, math.min(0.2, 30 / lh) } })

	local rowW, rowPx = 0.985 * lw - 6, math.max(0.075 * bh, 34)
	local made, heads = {}, {}
	local function render(res)
		for _, group in { made, heads } do
			for _, g in group do
				g:Destroy()
			end
			table.clear(group)
		end
		status.Visible = res == nil
		if not res then
			status.Text = "The odds could not be loaded. Close this and try again."
			return
		end
		local cols = columns(key, res.luck, res.event)
		local n = #cols
		local colW = math.min(0.66 / n, 0.2) -- share of the row's width
		local function colX(c)
			return 1 - 0.012 - (n - c + 0.5) * colW
		end
		for c, col in cols do
			local l = textRow("Col" .. c, col.Name, m + 0.0075 * lw + (colX(c) - colW / 2) * rowW, headY, colW * rowW * 0.94, lineH)
			l.TextColor3 = col.Color or C.White
			table.insert(heads, l)
		end
		local order = 0
		local function row(h)
			order += 1
			local r = Kit.row(list, "Row" .. order, rowW / h, order)
			table.insert(made, r)
			return r
		end
		local function head(text)
			Kit.textStyle(Kit.text(row(0.8 * rowPx), { Name = "Head", Text = text, XAlign = LEFT, Rect = { 0.5, 0.58, 0.976, 0.66 }, Stroke = 0.12 }), "Gold")
		end
		local function line(name, color, values, species, under)
			local r = row(rowPx)
			local bg = Kit.card(r, { Name = "Bg", Rect = { 0.5, 0.5, 0.996, 0.9 }, Tone = "Row", Corner = 0.24 })
			local x0 = 0.014
			if species then
				local pw = rowPx / rowW
				Kit.petPicture(Kit.viewport(bg, "Pet", { x0 + pw / 2, 0.5, pw, 0.98 }), species, "Normal", "None", false)
				x0 += 1.15 * pw
			end
			local tw = 1 - 0.012 - n * colW - x0 - 0.01
			Kit.text(bg, { Name = "Name", Text = name, Color = if under then C.White else color, XAlign = LEFT, Rect = { x0 + tw / 2, if under then 0.32 else 0.5, tw, if under then 0.5 else 0.6 }, Stroke = 0.12 })
			if under then
				Kit.text(bg, { Name = "Under", Text = under, Color = color:Lerp(C.White, 0.4), XAlign = LEFT, Rect = { x0 + tw / 2, 0.75, tw, 0.38 }, Stroke = 0.1 }) -- lighter: an Epic's violet on a violet row
			end
			for c in cols do
				Kit.text(bg, { Name = "Chance" .. c, Text = LuckMath.FormatChance(values[c]), Color = cols[c].Color, Rect = { colX(c), 0.5, colW * 0.92, 0.5 }, Stroke = 0.12 })
			end
		end

		local function note(text)
			Kit.text(row(1.1 * rowPx), { Name = "Note", Text = text, XAlign = LEFT, Rect = { 0.5, 0.5, 0.976, 0.86 }, Stroke = 0.12 })
		end
		if small then
			note(what)
		end
		if key == "ServerSkyEvent" and n > 1 then
			head("WHICH EVENT COMES")
			local sum = 0
			for _, e in EventsConfig.Major do
				sum += e.Weight
			end
			for i, e in EventsConfig.Major do
				if e.Weight > 0 then
					local v = table.create(n, 0)
					for c, col in cols do
						v[c] = if col.Event == e.Id then e.Weight / sum else 0
					end
					line(e.Name, e.Color, v)
				end
			end
		end
		-- each column's three lists; rows in the order of the first column, commonest first
		local pets, sizes, looks = {}, {}, {}
		for c, col in cols do
			local p, s, l = LuckMath.Outcomes(zone, col.Luck, col.Event)
			for into, from in { [pets] = p, [sizes] = s, [looks] = l } do
				for _, o in from do
					local id = o.speciesId or o.Id
					if not into[id] then
						into[id] = table.create(n, 0)
					end
					into[id][c] = o.chance or o.Chance
				end
			end
		end
		local function sorted(map)
			local ids = {}
			for id in map do
				table.insert(ids, id)
			end
			table.sort(ids, function(a, b)
				if map[a][1] ~= map[b][1] then
					return map[a][1] > map[b][1]
				end
				return a < b
			end)
			return ids
		end
		head("PET")
		for _, id in sorted(pets) do
			local def = PetsConfig.Get(id)
			line(def.Name, Kit.rarityColor(def.Rarity), pets[id], id, string.upper(def.Rarity))
		end
		head("ITS SIZE")
		for _, id in PetsConfig.SizeOrder do
			line(id, PetsConfig.Sizes[id].Pair[1], sizes[id])
		end
		head("ITS LOOK")
		for _, id in sorted(looks) do
			local mut = PetsConfig.Mutations[id]
			line(if id == "None" then "No effect" else PetsConfig.MutLabel(id), if mut and mut.Color and id ~= "None" then UITheme.shade(mut.Color, 0.25) else C.White, looks[id])
		end
		if not ALL3[key] then
			local rows = pickRows(res.picks)
			if #rows > 0 then
				head(if res.picks == 1 then "WHICH OF THE 3 YOU SAVE" else "WHICH 2 OF THE 3 YOU SAVE")
				for _, r in rows do
					line(r[1], C.White, table.create(n, r[2]))
				end
			end
		end
		local rung = PetsConfig.RarityOrder[math.max(PetsConfig.RareTier(zone), 1)]
		local promise
		if res.sureTier and res.sureTier > 0 then
			promise = string.format("Your next landing has a pet of rarity %s or better for sure.", PetsConfig.RarityOrder[res.sureTier])
		elseif res.pityRemaining <= 0 then
			promise = string.format("Your next landing has a pet of rarity %s or better for sure.", rung)
		else
			promise = string.format("After %d more pets below %s, the next landing has one of rarity %s or better for sure.", res.pityRemaining, rung, rung)
		end
		if sure then
			sure.Text = promise
		else
			note(promise)
			note(ROUNDED)
		end
	end

	local token = 0
	load = function()
		token += 1
		local mine = token
		where.Text = string.format("%d. %s", zone, ZonesConfig.Get(zone).ShortName)
		task.delay(if mine == 1 then 0 else 0.3, function() -- quick taps on the arrows ask once (GetDropRates: 4 a second)
			if token ~= mine or not dim.Parent then
				return
			end
			local remote = Kit.Remote("GetDropRates")
			local ok, res = pcall(function()
				return remote:InvokeServer("Zone" .. zone)
			end)
			if token == mine and dim.Parent then
				render(if ok and type(res) == "table" and type(res.luck) == "number" then res else nil)
			end
		end)
	end
	load()
	-- a change of his luck, or a pass bought meanwhile, changes the list at once
	local links = {}
	for _, name in { "EffectiveLuck", "PassesOwned" } do
		table.insert(links, Players.LocalPlayer:GetAttributeChangedSignal(name):Connect(load))
	end
	dim.Destroying:Connect(function()
		token += 1
		for _, l in links do
			l:Disconnect()
		end
	end)
	return close
end

return OddsCard
