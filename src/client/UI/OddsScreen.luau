--!nocheck
-- OddsScreen (S5, Wave 2; master prompt 4.3 boost pills + Paid Random Items policy): landing odds only (no eggs since
-- Day 2 P1). Section tabs 1..6 pick the key "Zone<n>" for the live GetDropRates table: one row per pet (picture,
-- name, rarity, chance via LuckMath.FormatChance), then the pet size, variant and sky-event modifier odds straight from
-- PetsConfig / EventsConfig, behind a PETS / BONUSES switch beside the title (under the pet rows they only showed
-- after scrolling the whole list). Right card: current luck, non-expiring pity bar "X / PityMax"
-- ("Guaranteed Legendary+ in N rolls") and the last 50 rolls as rarity-coloured dots, newest first. Refreshes on
-- open, on every tab change and every 5 s while open. args: { ZoneId?, Key? = "Zone3" }.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local OddsScreen = {}

local C = UITheme.Colors
local REFRESH_SECONDS = 5
local RATE_DEBOUNCE = 0.35
local HISTORY = EventsConfig.RollHistoryCap
local HISTORY_COLS = 10
local LEFT_W = 0.62

function OddsScreen.Build(body, args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local S = { Zone = math.clamp(math.max(1, Kit.Num("BestZone", 1)), 1, #ZonesConfig.List), Token = 0, View = "Pets", Res = nil, Loaded = false }
	if type(args) == "table" then
		local kind, num = string.match(tostring(args.Key or ""), "^(%a+)(%d+)$")
		if kind == "Zone" then
			S.Zone = math.clamp(tonumber(num) or 1, 1, #ZonesConfig.List)
		elseif tonumber(args.ZoneId) then
			S.Zone = math.clamp(math.floor(tonumber(args.ZoneId)), 1, #ZonesConfig.List)
		end
	end

	local th = Kit.tap(d, 0.11)
	local refresh -- assigned below
	local narrow = d.W / #ZonesConfig.List < 54 -- phones: section stepper instead of one tab per section
	local stacked = narrow or d.W < 600 -- rate rows: rarity under the name (a 12 px "UNCOMMON" did not fit beside it on phones)
	local zoneTabs = nil
	local stepLabel = nil
	if not narrow then
		local names = {}
		for _, z in ZonesConfig.List do
			table.insert(names, { Key = z.Id, Text = tostring(z.Id) })
		end
		zoneTabs = Kit.tabs(body, names, { 0.5, th / 2, 1, th }, function(key)
			S.Zone = key
			refresh()
		end)
		zoneTabs.Set(S.Zone)
		-- tint each section tab's label with its accent so the numbers read as places
		for id, b in zoneTabs.Buttons do
			local z = ZonesConfig.Get(id)
			local l = b:FindFirstChild("Label")
			if z and l then
				l.TextColor3 = UITheme.shade(z.Colors.Accent, 0.35)
			end
		end
	else -- narrow phones: < 1..6 > stepper keeps every target >= 46 px with real gaps
		local bw = th / d.A
		local function step(dir)
			S.Zone = (S.Zone - 1 + dir) % #ZonesConfig.List + 1
			refresh()
		end
		Kit.button(body, { Name = "Prev", Text = "<", Kind = "Sky", Rect = { bw / 2, th / 2, bw, th }, OnActivated = function()
			step(-1)
		end })
		Kit.button(body, { Name = "Next", Text = ">", Kind = "Sky", Rect = { 1 - bw / 2, th / 2, bw, th }, OnActivated = function()
			step(1)
		end })
		stepLabel = Kit.text(body, { Name = "Zone", Text = "", Rect = { 0.5, th / 2, 1 - 2 * bw - 0.04, th * 0.7 } })
	end

	-- left: rates table
	local top = th + 0.02
	local titleW = LEFT_W * 0.44
	local title = Kit.text(body, { Name = "Title", Text = "", Color = C.Gold, XAlign = Enum.TextXAlignment.Left, Rect = { titleW / 2 + 0.005, top + th / 2, titleW - 0.01, if stacked then th else math.min(0.08, th) }, MaxText = if stacked then 15 else nil }) -- phones: 2 lines for "RAINBOW CLOUDLANDS"; 15 px keeps "BREEZE VALLEY" from outgrowing the switch
	local render, list -- assigned below
	local viewTabs = Kit.tabs(body, { { Key = "Pets", Text = "PETS" }, { Key = "Bonus", Text = "BONUSES" } }, { (titleW + LEFT_W) / 2, top + th / 2, LEFT_W - titleW - 0.01, th }, function(k)
		S.View = k
		list.CanvasPosition = Vector2.zero -- only on a switch: the 5 s refresh keeps the reader's scroll
		if S.Loaded then
			render(S.Res)
		end
	end)
	viewTabs.Set(S.View)
	viewTabs.Buttons.Pets.Parent.Parent.Name = "ViewTabs" -- the section tabs are already "Tabs"
	-- phones give the footnote's line to the list: the switch row took about a row of rates
	local lt, lb = top + th + 0.015, if stacked then 0.995 else 0.9
	local listBg = Kit.card(body, { Name = "Rates", Rect = { LEFT_W / 2, (lt + lb) / 2, LEFT_W - 0.005, lb - lt }, Tone = "Well", Corner = 0.05, Stroke = 0.008 })
	list = Kit.scroll(listBg, { Name = "List", Rect = { 0.5, 0.5, 0.97, 0.94 } })
	Kit.list(list)
	local status = Kit.text(listBg, { Name = "Status", Text = "Loading odds...", Rect = { 0.5, 0.5, 0.8, 0.14 } })
	if not stacked then
		Kit.text(body, { Name = "Foot", Text = "Live server odds. More Luck, rarer pets.", Rect = { LEFT_W / 2, 0.955, LEFT_W - 0.02, 0.07 }, Stroke = 0.1 })
	end

	-- right: luck, pity, history
	local rx, rw = LEFT_W + (1 - LEFT_W) / 2 + 0.005, 1 - LEFT_W - 0.012
	local side = Kit.card(body, { Name = "Side", Rect = { rx, (top + 1) / 2, rw, 1 - top }, Tone = "Row", Corner = 0.06, Stroke = 0.01 })
	-- a short phone panel (about 130 px) keeps four lines, not eight: the 0.07 lines fell under 12 px and overlapped
	local compact = (1 - top) * d.H < 200
	local luckHead = Kit.text(side, { Name = "LuckHead", Text = "YOUR LUCK", Rect = { 0.5, 0.06, 0.9, 0.08 } })
	local luckText = Kit.text(side, { Name = "Luck", Text = "x1", Color = Color3.fromRGB(205, 120, 255), Rect = { 0.5, 0.15, 0.9, 0.11 }, Stroke = 0.12 })
	local pityHead = Kit.text(side, { Name = "PityHead", Text = "PITY", Rect = { 0.5, 0.26, 0.9, 0.07 } })
	local pity = UITheme.progressBar(side, { Name = "Pity", Kind = "Gold", ZIndex = side.ZIndex + 1, Stroke = 0.1 })
	Kit.place(pity.Frame, 0.5, 0.335, 0.88, 0.075)
	local pityText = Kit.text(pity.Frame, { Name = "Count", Text = "0 / 400", Rect = { 0.5, 0.5, 0.8, 0.8 }, ZIndex = pity.Frame.ZIndex + 4, Stroke = 0.12 })
	local pityNote = Kit.text(side, { Name = "PityNote", Text = "", Color = C.Gold, Rect = { 0.5, 0.415, 0.92, 0.07 }, Stroke = 0.1 })
	local histHead = Kit.text(side, { Name = "HistHead", Text = "LAST 50 ROLLS", Rect = { 0.5, 0.5, 0.9, 0.07 } })
	local hist = Kit.box(side, "History", if compact then { 0.5, 0.71, 0.9, 0.5 } else { 0.5, 0.75, 0.9, 0.4 })
	if compact then
		luckHead.Visible, pityHead.Visible, histHead.Visible = false, false, false
		Kit.place(luckText, 0.5, 0.085, 0.92, 0.14)
		Kit.place(pity.Frame, 0.5, 0.24, 0.9, 0.13)
		Kit.place(pityNote, 0.5, 0.375, 0.94, 0.1)
	end
	local rowsN = math.ceil(HISTORY / HISTORY_COLS)
	local dots = {}
	local accent = UITheme.accentOf(body)
	local idleDot = if accent then UITheme.shade(accent, -0.25) else C.CharcoalLight -- Day 13: empty slots in the window hue
	for i = 1, HISTORY do
		local c, r = (i - 1) % HISTORY_COLS, (i - 1) // HISTORY_COLS
		local dot = UITheme.frame(hist, { Name = "Roll" .. i, Color = idleDot, ZIndex = hist.ZIndex + 1 })
		Kit.place(dot, (c + 0.5) / HISTORY_COLS, (r + 0.5) / rowsN, 0.8 / HISTORY_COLS, 0.8 / rowsN)
		UITheme.corner(dot, 0.5)
		UITheme.stroke(dot, 0.12, nil, Enum.ApplyStrokeMode.Border)
		dots[i] = dot
	end
	local histEmpty = Kit.text(side, { Name = "HistEmpty", Text = "No rolls yet", Rect = { 0.5, if compact then 0.71 else 0.75, 0.8, if compact then 0.12 else 0.08 }, ZIndex = side.ZIndex + 6 })
	local legend = Kit.text(side, { Name = "Legend", Text = "", Rect = { 0.5, 0.965, 0.98, 0.06 }, Stroke = 0.12 })
	legend.Visible = not compact -- under 12 px and cut on a short phone panel
	legend.RichText = true
	-- Day 17: the legend follows the section shown: its window's rarities from Rare up, and Secret
	local UIText = require(script.Parent:WaitForChild("UIText"))
	local function legendFor(zone: number): string
		local parts = {}
		for _, r in PetsConfig.RarityOrder do
			if PetsConfig.Rarities[r].Tier >= PetsConfig.Rarities.Rare.Tier and PetsConfig.InWindow(zone, r) then
				table.insert(parts, string.format('<font color="%s">●</font>%s', UIText.hex(PetsConfig.Rarities[r].Color), string.sub(r, 1, if narrow or d.W < 520 then 2 else 3)))
			end
		end
		return table.concat(parts, " ")
	end

	-- size, variant and sky-event odds: the same config the server rolls from (PetsConfig / EventsConfig)
	local function bonusLines()
		local out = { { Head = "PET SIZE (every pet)" } }
		for _, id in PetsConfig.SizeOrder do
			local sz = PetsConfig.Sizes[id]
			table.insert(out, { Name = string.upper(id), Note = string.format("x%s size", tostring(sz.Scale)), Chance = sz.Chance, Color = C.White })
		end
		table.insert(out, { Head = "VARIANTS (every pet)" })
		for i = #PetsConfig.Variants, 1, -1 do -- commonest first
			local v = PetsConfig.Variants[i]
			local m = PetsConfig.Mutations[v.Id]
			table.insert(out, { Name = string.upper(PetsConfig.MutLabel(v.Id)), Note = string.format("x%d income", m.IncomeMult), Chance = v.Chance, Color = UITheme.shade(m.Color, 0.25) })
		end
		table.insert(out, { Head = "SKY EVENTS (only while active)" })
		for _, e in EventsConfig.Major do
			table.insert(out, { Name = e.Name, Note = string.format("x%d income", e.Mult), Chance = EventsConfig.ModifierRollChance, Color = e.Color })
		end
		return out
	end

	local rows = {}
	render = function(res)
		S.Res, S.Loaded = res, true
		for _, r in rows do
			r:Destroy()
		end
		table.clear(rows)
		local rates = if type(res) == "table" and type(res.rates) == "table" then res.rates else {}
		local pets = S.View == "Pets"
		status.Visible = pets and #rates == 0
		status.Text = if res == nil then "Odds are not available right now." else "No pets in this table."
		local sorted = table.clone(rates)
		table.sort(sorted, function(a, b)
			return Kit.rarityTier(a.rarity) > Kit.rarityTier(b.rarity)
		end)
		for i, rate in if pets then sorted else {} do
			local def = PetsConfig.Get(tostring(rate.speciesId))
			local ra = if stacked then 5 else 7.5 -- phones: taller rows, rarity sits under the name
			local row = Kit.row(list, "Rate" .. i, ra, i)
			table.insert(rows, row)
			local bg = Kit.card(row, { Name = "Bg", Rect = { 0.5, 0.5, 0.99, 0.88 }, Tone = "Row", Corner = 0.3, Stroke = 0.02, Stud = false })
			local pic = UITheme.frame(bg, { Name = "Pic", ZIndex = bg.ZIndex + 1 })
			local pw = 0.95 / ra * 0.99
			Kit.place(pic, if stacked then 0.015 + pw / 2 else 0.06, 0.5, pw, 0.95)
			Kit.rarityFill(pic, rate.rarity)
			UITheme.corner(pic, 0.2)
			Kit.cellArt(pic, { Glow = 0.25, Shade = 0.3 })
			UITheme.stroke(pic, 0.06, nil, Enum.ApplyStrokeMode.Border)
			local vf = Kit.viewport(pic, "View", { 0.5, 0.5, 0.92, 0.92 })
			Kit.petPicture(vf, rate.speciesId, "Normal", "None", false)
			local nameText = if def then def.Name else tostring(rate.speciesId)
			local rarText = string.upper(tostring(rate.rarity))
			if stacked then
				-- the name takes the whole top line, rarity and chance share the bottom one: beside the chance, "Rainbow
				-- Pegasus" was cut to "Rainbow" on phones
				local x0 = 0.03 + pw
				Kit.text(bg, { Name = "Name", Text = nameText, XAlign = Enum.TextXAlignment.Left, Rect = { (x0 + 0.98) / 2, 0.26, 0.98 - x0, 0.47 }, Stroke = 0.12 })
				-- each line 0.47 of the row: a phone row is about 26 px tall, and under the 12 px text floor "UNCOMMON" lost
				-- its last letter
				Kit.text(bg, { Name = "Rarity", Text = rarText, Color = Kit.rarityColor(rate.rarity), XAlign = Enum.TextXAlignment.Left, Rect = { x0 + 0.25, 0.745, 0.5, 0.47 }, Stroke = 0.12 })
			else
				Kit.text(bg, { Name = "Name", Text = nameText, XAlign = Enum.TextXAlignment.Left, Rect = { 0.33, 0.5, 0.36, 0.6 }, Stroke = 0.12 })
				Kit.text(bg, { Name = "Rarity", Text = rarText, Color = Kit.rarityColor(rate.rarity), Rect = { 0.62, 0.5, 0.2, 0.55 }, Stroke = 0.12 })
			end
			local p = tonumber(rate.chance) or 0
			-- phones: 2 decimals (3 significant digits under 1%) so "14.1343%" can't wrap its "%" off the row
			-- stacked (phones): two significant digits under 1 %; three ("0.0647%") ran past the row on a 20:9 phone
			local chanceText = if stacked then string.format(if p >= 0.01 then "%.2f%%" else "%.2g%%", p * 100) else LuckMath.FormatChance(p)
			Kit.text(bg, { Name = "Chance", Text = chanceText, Color = C.Cash, XAlign = Enum.TextXAlignment.Right, Rect = if stacked then { 0.845, 0.745, 0.27, 0.47 } else { 0.855, 0.5, 0.25, 0.6 }, Stroke = 0.12 })
		end
		if not pets then
			local order = 0
			for _, line in bonusLines() do
				order += 1
				local row = Kit.row(list, "Bonus" .. order, if line.Head then 11 else (if narrow then 7 else 10), order)
				table.insert(rows, row)
				if line.Head then
					Kit.text(row, { Name = "Head", Text = line.Head, Color = C.Gold, XAlign = Enum.TextXAlignment.Left, Rect = { 0.5, 0.55, 0.96, 0.8 }, Stroke = 0.12 })
				else
					local bg = Kit.card(row, { Name = "Bg", Rect = { 0.5, 0.5, 0.99, 0.86 }, Tone = "Row", Corner = 0.3, Stroke = 0.02, Stud = false })
					Kit.text(bg, { Name = "Name", Text = line.Name, Color = line.Color, XAlign = Enum.TextXAlignment.Left, Rect = { 0.3, 0.5, 0.54, 0.62 }, Stroke = 0.12 })
					Kit.text(bg, { Name = "Note", Text = line.Note, Rect = { 0.66, 0.5, 0.26, 0.55 }, Stroke = 0.12 })
					Kit.text(bg, { Name = "Chance", Text = string.format("%.1f%%", line.Chance * 100), Color = C.Cash, XAlign = Enum.TextXAlignment.Right, Rect = { 0.885, 0.5, 0.19, 0.6 }, Stroke = 0.12 })
				end
			end
		end
		-- luck / pity
		local luck = if type(res) == "table" then tonumber(res.luck) else nil
		luckText.Text = (if compact then "LUCK " else "") .. string.format("x%s", tostring(math.floor((luck or Kit.Num("EffectiveLuck", 1)) * 100 + 0.5) / 100))
		local pityMax = (type(res) == "table" and tonumber(res.pityMax)) or EventsConfig.PityMax
		local remaining = if type(res) == "table" then tonumber(res.pityRemaining) else nil
		local count = if remaining then pityMax - remaining else Kit.Num("PityCounter", 0)
		count = math.clamp(count, 0, pityMax)
		pity.Set(count / math.max(pityMax, 1))
		pityText.Text = (if compact then "PITY " else "") .. string.format("%d / %d", count, pityMax)
		local rung = PetsConfig.RarityOrder[PetsConfig.RareTier(S.Zone)] -- Day 17: pity guarantees the section's rare rung
		pityNote.Text = string.format(if stacked then "%s+ in %d" else "Guaranteed %s+ in %d rolls", rung, math.max(0, pityMax - count))
		legend.Text = legendFor(S.Zone)
		-- history: newest first
		local h = if type(res) == "table" and type(res.rollHistory) == "table" then res.rollHistory else (Kit.Profile().RollHistory or {})
		local n = #h
		for i, dot in dots do
			local entry = h[n - i + 1]
			if type(entry) == "table" then
				dot.BackgroundColor3 = Kit.rarityColor(entry.Rarity)
				dot.BackgroundTransparency = 0
			else
				dot.BackgroundColor3 = idleDot
				dot.BackgroundTransparency = 0.5
			end
		end
		histEmpty.Visible = n == 0
	end

	local function key()
		return "Zone" .. tostring(S.Zone)
	end

	refresh = function()
		S.Token += 1
		local tok = S.Token
		local z = ZonesConfig.Get(S.Zone)
		-- phones: the name alone fits beside the switch; narrow phones already name it in the < 1..6 > stepper
		title.Text = if narrow then "LANDING" elseif stacked then (if z then z.ShortName else "") else "LANDING: " .. (if z then z.ShortName else "")
		if stepLabel then
			stepLabel.Text = string.format("%d. %s", S.Zone, if z then z.ShortName else "")
			stepLabel.TextColor3 = if z then UITheme.shade(z.Colors.Accent, 0.35) else C.White
		end
		local remote = Kit.Remote("GetDropRates")
		if not remote then
			render(nil)
			return
		end
		local k = key()
		task.spawn(function()
			task.wait(RATE_DEBOUNCE) -- fast tab taps send one request (server limit: 4 GetDropRates per second)
			if S.Token ~= tok or not api.IsCurrent() then
				return
			end
			local ok, res = pcall(function()
				return remote:InvokeServer(k)
			end)
			if S.Token ~= tok or not api.IsCurrent() then
				return
			end
			render(if ok then res else nil)
		end)
	end
	bag.add(function()
		S.Token += 1
	end)
	refresh()
	-- live refresh while open
	local alive = true
	bag.add(function()
		alive = false
	end)
	task.spawn(function()
		while alive do
			task.wait(REFRESH_SECONDS)
			if alive and api.IsCurrent() then
				refresh()
			end
		end
	end)
	return bag.clear
end

return OddsScreen
