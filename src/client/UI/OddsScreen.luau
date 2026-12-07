--!nocheck
-- OddsScreen (S5, Wave 2; master prompt 4.3 boost pills + Paid Random Items policy): mode tabs LANDING / EGG and
-- section tabs 1..6 pick the key ("Zone<n>" / "Egg<n>") for the live GetDropRates table: one row per pet (picture,
-- name, rarity, chance via LuckMath.FormatChance). Right card: current luck, non-expiring pity bar "X / PityMax"
-- ("Guaranteed Legendary+ in N rolls") and the last 50 rolls as rarity-coloured dots, newest first. Refreshes on
-- open, on every tab change and every 5 s while open. args: { ZoneId?, Mode? = "Zone" | "Egg", Key? = "Egg3" }.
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
	local S = { Mode = "Zone", Zone = math.clamp(math.max(1, Kit.Num("BestZone", 1)), 1, #ZonesConfig.List), Token = 0 }
	if type(args) == "table" then
		local kind, num = string.match(tostring(args.Key or ""), "^(%a+)(%d+)$")
		if kind == "Egg" or kind == "Zone" then
			S.Mode, S.Zone = kind, math.clamp(tonumber(num) or 1, 1, #ZonesConfig.List)
		else
			if args.Mode == "Egg" then
				S.Mode = "Egg"
			end
			if tonumber(args.ZoneId) then
				S.Zone = math.clamp(math.floor(tonumber(args.ZoneId)), 1, #ZonesConfig.List)
			end
		end
	end

	local th = Kit.tap(d, 0.11)
	local refresh -- assigned below
	local narrow = d.W * 0.68 / 6 < 54 -- phones: section stepper instead of 6 tabs, so the mode tabs get more room
	local modeW = if narrow then 0.42 else 0.31
	local modeTabs = Kit.tabs(body, { { Key = "Zone", Text = "LANDING" }, { Key = "Egg", Text = "EGG" } }, { modeW / 2, th / 2, modeW, th }, function(key)
		S.Mode = key
		refresh()
	end)
	modeTabs.Set(S.Mode)
	-- one line on phones: cap the font at the single-line fit so TextScaled can't pick a bigger size by splitting
	-- "LANDING" over two lines (label = 0.86 of a tab that is 0.48 of the 0.31 row). The labels have no size
	-- constraint by default, so make one.
	local capPx = math.max(11, math.floor(modeW * 0.48 * 0.86 * d.W / (#"LANDING" * 0.72)))
	for _, b in modeTabs.Buttons do
		local l = b:FindFirstChild("Label")
		if l and l:IsA("TextLabel") then
			local c = l:FindFirstChildOfClass("UITextSizeConstraint") or Instance.new("UITextSizeConstraint")
			c.MinTextSize = math.min(c.MinTextSize, capPx)
			c.MaxTextSize = math.max(c.MinTextSize, capPx)
			c.Parent = l
		end
	end
	local zoneTabs = nil
	local stepLabel = nil
	if not narrow then
		local names = {}
		for _, z in ZonesConfig.List do
			table.insert(names, { Key = z.Id, Text = tostring(z.Id) })
		end
		zoneTabs = Kit.tabs(body, names, { 0.66, th / 2, 0.68, th }, function(key)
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
		Kit.button(body, { Name = "Prev", Text = "<", Kind = "Sky", Rect = { modeW + 0.02 + bw / 2, th / 2, bw, th }, OnActivated = function()
			step(-1)
		end })
		Kit.button(body, { Name = "Next", Text = ">", Kind = "Sky", Rect = { 1 - bw / 2, th / 2, bw, th }, OnActivated = function()
			step(1)
		end })
		stepLabel = Kit.text(body, { Name = "Zone", Text = "", Rect = { (modeW + 0.02 + 1) / 2, th / 2, 1 - modeW - 0.02 - 2 * bw - 0.03, th * 0.7 } })
	end

	-- left: rates table
	local top = th + 0.02
	local title = Kit.text(body, { Name = "Title", Text = "", Color = C.Gold, XAlign = Enum.TextXAlignment.Left, Rect = { LEFT_W / 2, top + 0.045, LEFT_W - 0.02, 0.08 } })
	local listBg = Kit.card(body, { Name = "Rates", Rect = { LEFT_W / 2, (top + 0.1 + 0.9) / 2, LEFT_W - 0.005, 0.9 - top - 0.1 }, Color = C.CharcoalDeep, Corner = 0.05, Stroke = 0.008 })
	local list = Kit.scroll(listBg, { Name = "List", Rect = { 0.5, 0.5, 0.97, 0.94 } })
	Kit.list(list)
	local status = Kit.text(listBg, { Name = "Status", Text = "Loading odds...", Rect = { 0.5, 0.5, 0.8, 0.14 } })
	Kit.text(body, { Name = "Foot", Text = if narrow then "Live server odds. More Luck, rarer pets." else "Chances update live from the server. More Luck moves the odds toward rarer pets.", Rect = { LEFT_W / 2, 0.955, LEFT_W - 0.02, 0.07 }, Stroke = 0.1 })

	-- right: luck, pity, history
	local rx, rw = LEFT_W + (1 - LEFT_W) / 2 + 0.005, 1 - LEFT_W - 0.012
	local side = Kit.card(body, { Name = "Side", Rect = { rx, (top + 1) / 2, rw, 1 - top }, Color = C.CharcoalDeep, Corner = 0.06, Stroke = 0.01 })
	Kit.text(side, { Name = "LuckHead", Text = "YOUR LUCK", Rect = { 0.5, 0.06, 0.9, 0.08 } })
	local luckText = Kit.text(side, { Name = "Luck", Text = "x1", Color = Color3.fromRGB(205, 120, 255), Rect = { 0.5, 0.15, 0.9, 0.11 }, Stroke = 0.12 })
	Kit.text(side, { Name = "PityHead", Text = "PITY", Rect = { 0.5, 0.26, 0.9, 0.07 } })
	local pity = UITheme.progressBar(side, { Name = "Pity", Kind = "Gold", ZIndex = side.ZIndex + 1, Stroke = 0.1 })
	Kit.place(pity.Frame, 0.5, 0.335, 0.88, 0.075)
	local pityText = Kit.text(pity.Frame, { Name = "Count", Text = "0 / 400", Rect = { 0.5, 0.5, 0.8, 0.8 }, ZIndex = pity.Frame.ZIndex + 4, Stroke = 0.12 })
	local pityNote = Kit.text(side, { Name = "PityNote", Text = "", Color = C.Gold, Rect = { 0.5, 0.415, 0.92, 0.07 }, Stroke = 0.1 })
	Kit.text(side, { Name = "HistHead", Text = "LAST 50 ROLLS", Rect = { 0.5, 0.5, 0.9, 0.07 } })
	local hist = Kit.box(side, "History", { 0.5, 0.75, 0.9, 0.4 })
	local rowsN = math.ceil(HISTORY / HISTORY_COLS)
	local dots = {}
	for i = 1, HISTORY do
		local c, r = (i - 1) % HISTORY_COLS, (i - 1) // HISTORY_COLS
		local dot = UITheme.frame(hist, { Name = "Roll" .. i, Color = C.CharcoalLight, ZIndex = hist.ZIndex + 1 })
		Kit.place(dot, (c + 0.5) / HISTORY_COLS, (r + 0.5) / rowsN, 0.8 / HISTORY_COLS, 0.8 / rowsN)
		UITheme.corner(dot, 0.5)
		UITheme.stroke(dot, 0.12, nil, Enum.ApplyStrokeMode.Border)
		dots[i] = dot
	end
	local histEmpty = Kit.text(side, { Name = "HistEmpty", Text = "No rolls yet", Rect = { 0.5, 0.75, 0.8, 0.08 }, ZIndex = side.ZIndex + 6 })
	local legend = Kit.text(side, { Name = "Legend", Text = "", Rect = { 0.5, 0.97, 0.94, 0.05 }, Stroke = 0.12 })
	legend.RichText = true
	do
		local UIText = require(script.Parent:WaitForChild("UIText"))
		local parts = {}
		for _, r in { "Rare", "Epic", "Legendary", "Mythic", "Secret" } do
			table.insert(parts, string.format('<font color="%s">●</font>%s', UIText.hex(PetsConfig.Rarities[r].Color), string.sub(r, 1, if narrow then 1 else 3)))
		end
		legend.Text = table.concat(parts, " ")
	end

	local rows = {}
	local function render(res)
		for _, r in rows do
			r:Destroy()
		end
		table.clear(rows)
		local rates = if type(res) == "table" and type(res.rates) == "table" then res.rates else {}
		status.Visible = #rates == 0
		status.Text = if res == nil then "Odds are not available right now." else "No pets in this table."
		local sorted = table.clone(rates)
		table.sort(sorted, function(a, b)
			return Kit.rarityTier(a.rarity) > Kit.rarityTier(b.rarity)
		end)
		for i, rate in sorted do
			local def = PetsConfig.Get(tostring(rate.speciesId))
			local ra = if narrow then 5 else 7.5 -- phones: taller rows, rarity sits under the name
			local row = Kit.row(list, "Rate" .. i, ra, i)
			table.insert(rows, row)
			local bg = Kit.card(row, { Name = "Bg", Rect = { 0.5, 0.5, 0.99, 0.88 }, Color = C.Charcoal, Corner = 0.3, Stroke = 0.02, Stud = false })
			local pic = UITheme.frame(bg, { Name = "Pic", ZIndex = bg.ZIndex + 1 })
			local pw = 0.95 / ra * 0.99
			Kit.place(pic, if narrow then 0.015 + pw / 2 else 0.06, 0.5, pw, 0.95)
			Kit.rarityFill(pic, rate.rarity)
			UITheme.corner(pic, 0.2)
			UITheme.stroke(pic, 0.06, nil, Enum.ApplyStrokeMode.Border)
			local vf = Kit.viewport(pic, "View", { 0.5, 0.5, 0.92, 0.92 })
			Kit.petPicture(vf, rate.speciesId, "Normal", "None", false)
			local nameText = if def then def.Name else tostring(rate.speciesId)
			local rarText = string.upper(tostring(rate.rarity))
			if narrow then
				local x0 = 0.03 + pw
				Kit.text(bg, { Name = "Name", Text = nameText, XAlign = Enum.TextXAlignment.Left, Rect = { x0 + 0.25, 0.31, 0.5, 0.42 }, Stroke = 0.12 })
				Kit.text(bg, { Name = "Rarity", Text = rarText, Color = Kit.rarityColor(rate.rarity), XAlign = Enum.TextXAlignment.Left, Rect = { x0 + 0.25, 0.72, 0.5, 0.36 }, Stroke = 0.12 })
			else
				Kit.text(bg, { Name = "Name", Text = nameText, XAlign = Enum.TextXAlignment.Left, Rect = { 0.33, 0.5, 0.36, 0.6 }, Stroke = 0.12 })
				Kit.text(bg, { Name = "Rarity", Text = rarText, Color = Kit.rarityColor(rate.rarity), Rect = { 0.62, 0.5, 0.2, 0.55 }, Stroke = 0.12 })
			end
			local p = tonumber(rate.chance) or 0
			-- phones: 2 decimals (3 significant digits under 1%) so "14.1343%" can't wrap its "%" off the row
			local chanceText = if narrow then string.format(if p >= 0.01 then "%.2f%%" else "%.3g%%", p * 100) else LuckMath.FormatChance(p)
			Kit.text(bg, { Name = "Chance", Text = chanceText, Color = C.Cash, XAlign = Enum.TextXAlignment.Right, Rect = { 0.855, 0.5, 0.25, 0.6 }, Stroke = 0.12 })
		end
		-- luck / pity
		local luck = if type(res) == "table" then tonumber(res.luck) else nil
		luckText.Text = string.format("x%s", tostring(math.floor((luck or Kit.Num("EffectiveLuck", 1)) * 100 + 0.5) / 100))
		local pityMax = (type(res) == "table" and tonumber(res.pityMax)) or EventsConfig.PityMax
		local remaining = if type(res) == "table" then tonumber(res.pityRemaining) else nil
		local count = if remaining then pityMax - remaining else Kit.Num("PityCounter", 0)
		count = math.clamp(count, 0, pityMax)
		pity.Set(count / math.max(pityMax, 1))
		pityText.Text = string.format("%d / %d", count, pityMax)
		pityNote.Text = string.format(if narrow then "Legendary+ in %d" else "Guaranteed Legendary+ in %d rolls", math.max(0, pityMax - count))
		-- history: newest first
		local h = if type(res) == "table" and type(res.rollHistory) == "table" then res.rollHistory else (Kit.Profile().RollHistory or {})
		local n = #h
		for i, dot in dots do
			local entry = h[n - i + 1]
			if type(entry) == "table" then
				dot.BackgroundColor3 = Kit.rarityColor(entry.Rarity)
				dot.BackgroundTransparency = 0
			else
				dot.BackgroundColor3 = C.CharcoalLight
				dot.BackgroundTransparency = 0.5
			end
		end
		histEmpty.Visible = n == 0
	end

	local function key()
		return S.Mode .. tostring(S.Zone)
	end

	refresh = function()
		S.Token += 1
		local tok = S.Token
		local z = ZonesConfig.Get(S.Zone)
		title.Text = (if S.Mode == "Egg" then "EGG: " else "LANDING: ") .. (if z then z.ShortName else "")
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
