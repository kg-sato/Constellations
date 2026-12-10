--!nocheck
-- IndexScreen (S5, Wave 2; REF-182, master prompt 4.3 "Pet Index Screen"): ONE section per page. Top: section tabs
-- 1..6 (accent-tinted; a < N. NAME > stepper when six tabs would be under 48 px). Main: section name, a 4-wide row
-- of big cells (found = static 3D picture + name on the rarity gradient; not found = dark #181A22 silhouette +
-- "???"), thick green stud progress bar "n/4". Rewards card (+1 Pedestal for the first section claimed, +10% Speed
-- after) with lime CLAIM! (HubAction ClaimIndexReward { ZoneId }) / slate CLAIMED: bottom of the right column, or
-- under the progress bar on short (phone) bodies. Right column: World / Limited ("Coming in Update 1") and the found
-- total with the index Stardust bonus. args.ZoneId opens that section.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local IndexScreen = {}

local C = UITheme.Colors
local MAIN_W = 0.66 -- main column share of the body width
local INDEX_SPEED_PCT = 10 -- HubServer: every section claimed after the first one
local REWARD_GREEN = Color3.fromRGB(22, 70, 34)

local function petsOf(zoneId)
	local out = {}
	for _, def in PetsConfig.List do
		if def.Section == zoneId then
			table.insert(out, def)
		end
	end
	table.sort(out, function(a, b)
		return Kit.rarityTier(a.Rarity) < Kit.rarityTier(b.Rarity)
	end)
	return out
end

local function paintTile(t, found)
	local state = if found then "Found" else "Locked"
	if t.State == state then
		return
	end
	t.State = state
	for _, ch in t.Cell:GetChildren() do
		if ch:IsA("ViewportFrame") or ch:IsA("TextLabel") then
			ch:Destroy()
		end
	end
	local vf = Kit.viewport(t.Cell, "View", if t.Small then { 0.5, 0.5, 0.92, 0.92 } else { 0.5, 0.44, 0.9, 0.7 })
	Kit.petPicture(vf, t.Def.Id, "Normal", "None", not found)
	if not t.Small then -- phone tiles are too small for a readable name: the picture / silhouette carries it
		Kit.text(t.Cell, { Name = "Name", Text = if found then t.Def.Name else "???", Rect = { 0.5, 0.86, 0.94, 0.24 }, Stroke = 0.12 })
	elseif not found then
		Kit.text(t.Cell, { Name = "Name", Text = "???", Rect = { 0.5, 0.5, 0.8, 0.4 }, Stroke = 0.12 })
	end
end

function IndexScreen.Build(body, args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local compact = d.H < 300 -- phone body: the rewards card stacks under the progress bar
	local nZones = #ZonesConfig.List
	local S = { Zone = math.clamp(math.max(1, Kit.Num("BestZone", 1)), 1, nZones) }
	if type(args) == "table" and tonumber(args.ZoneId) then
		S.Zone = math.clamp(math.floor(tonumber(args.ZoneId)), 1, nZones)
	end
	local refresh -- assigned below

	-- main column: section picker
	local th = Kit.tap(d, 0.11)
	local main = Kit.box(body, "Main", { MAIN_W / 2, 0.5, MAIN_W, 1 })
	local zoneTabs, stepLabel = nil, nil
	if d.W * MAIN_W / nZones >= 50 then -- a tab is ~0.9 of its slot: 48 px slots gave 43 px tabs on phone 19:9 (< 44 px)
		local names = {}
		for _, z in ZonesConfig.List do
			table.insert(names, { Key = z.Id, Text = tostring(z.Id) })
		end
		zoneTabs = Kit.tabs(main, names, { 0.5, th / 2, 1, th }, function(key)
			S.Zone = key
			refresh()
		end)
		zoneTabs.Set(S.Zone)
		for id, b in zoneTabs.Buttons do
			local z = ZonesConfig.Get(id)
			local l = b:FindFirstChild("Label")
			if z and l then
				l.TextColor3 = UITheme.shade(z.Colors.Accent, 0.35)
			end
		end
	else -- narrow phones: < N > stepper keeps both targets >= 46 px
		local bw = th / (d.A * MAIN_W)
		local function step(dir)
			S.Zone = (S.Zone - 1 + dir) % nZones + 1
			refresh()
		end
		Kit.button(main, { Name = "Prev", Text = "<", Kind = "Sky", Rect = { bw / 2, th / 2, bw, th }, OnActivated = function()
			step(-1)
		end })
		Kit.button(main, { Name = "Next", Text = ">", Kind = "Sky", Rect = { 1 - bw / 2, th / 2, bw, th }, OnActivated = function()
			step(1)
		end })
		stepLabel = Kit.text(main, { Name = "Step", Text = "", Rect = { 0.5, th / 2, 1 - 2 * bw - 0.04, th * 0.7 } })
	end

	-- section title, 4 big cells, progress bar (body-height fractions; the main box spans the full height)
	local title = Kit.text(main, { Name = "Title", Text = "", XAlign = Enum.TextXAlignment.Left, Rect = { 0.5, th + 0.05, 0.98, 0.07 } })
	title.Visible = stepLabel == nil -- the < N. NAME > stepper already names the section: phones showed it twice
	local barH = 0.075
	local rewardH = Kit.tap(d, 0.12) + 0.05
	local gridTop = th + (if stepLabel then 0.03 else 0.1)
	local stackBottom = 1 - 0.02 - (if compact then rewardH + 0.025 else 0)
	local cellW = 1 / 4 -- main-box width fraction
	local cellH = math.min(stackBottom - gridTop - 0.025 - barH, cellW * MAIN_W * d.A / 0.64) -- Day 6: portrait cells (w / 0.64, was w / 0.8), so the four pets fill the room under the tabs
	local cellsTop = gridTop + (stackBottom - gridTop - (cellH + 0.025 + barH)) / 2 -- cells + bar centred in the room left
	local cellsBox = Kit.box(main, "Cells", { 0.5, cellsTop + cellH / 2, 1, cellH })
	local barY = cellsTop + cellH + 0.025 + barH / 2
	local bar = UITheme.progressBar(main, { Name = "Progress", Kind = "Lime", ZIndex = main.ZIndex + 1, Corner = 0.4, Stroke = 0.06 })
	Kit.place(bar.Frame, 0.5, barY, 0.98, barH)
	local barText = Kit.text(bar.Frame, { Name = "Count", Text = "0/4", Rect = { 0.5, 0.5, 0.5, 0.8 }, ZIndex = bar.Frame.ZIndex + 4, Stroke = 0.12 })

	-- right column: World / Limited, found total
	local rx, rw = MAIN_W + (1 - MAIN_W) / 2, (1 - MAIN_W) * 0.92
	local limited = Kit.card(body, { Name = "Limited", Rect = { MAIN_W / 2, 0.5, MAIN_W, 1 }, Color = C.CharcoalDeep, ZIndex = body.ZIndex + 8 })
	limited.Visible = false
	UITheme.icon(limited, "icon_timer", { Name = "Icon", Size = UDim2.fromScale(0.2, 0.3), Position = UDim2.fromScale(0.5, 0.32), ZIndex = limited.ZIndex + 1 })
	Kit.text(limited, { Name = "Soon", Text = "LIMITED PETS", Color = C.Gold, Rect = { 0.5, 0.6, 0.8, 0.14 } })
	Kit.text(limited, { Name = "Info", Text = "Coming in Update 1!", Rect = { 0.5, 0.76, 0.8, 0.1 } })
	local tabsH = th * 2 + 0.03
	local rewards -- created below; hidden with the section page on the Limited tab
	local tabs = Kit.tabs(body, { { Key = "World", Text = "World" }, { Key = "Limited", Text = "Limited" } }, { rx, tabsH / 2, rw, tabsH }, function(key)
		limited.Visible = key == "Limited"
		main.Visible = key ~= "Limited"
		rewards.Visible = key ~= "Limited"
	end)
	local wb, lb = tabs.Buttons.World.Parent, tabs.Buttons.Limited.Parent -- stack the two tabs vertically
	Kit.place(wb, 0.5, th / 2 / tabsH, 1, th / tabsH)
	Kit.place(lb, 0.5, 1 - th / 2 / tabsH, 1, th / tabsH)
	tabs.Set("World")
	local totalTop = tabsH + 0.03
	local totalH = if compact then 1 - totalTop else math.min(0.26, 1 - totalTop - 0.03 - rewardH * 1.9)
	local total = Kit.card(body, { Name = "Total", Rect = { rx, totalTop + totalH / 2, rw, totalH }, Color = C.CharcoalDeep, Corner = 0.12 })
	Kit.text(total, { Name = "Head", Text = "FOUND", Color = C.Gold, Rect = { 0.5, 0.2, 0.9, 0.26 } })
	local totalText = Kit.text(total, { Name = "Count", Text = "0/24", Rect = { 0.5, 0.5, 0.9, 0.32 } })
	local bonusText = Kit.text(total, { Name = "Bonus", Text = "", Color = C.Cash, Rect = { 0.5, 0.8, 0.92, 0.24 } })

	-- rewards card: right column bottom (CLAIM under the text), or a wide row under the bar (CLAIM on its right)
	local rewardText, claim
	local claimFn = function()
		Kit.HubAction("ClaimIndexReward", { ZoneId = S.Zone })
	end
	if compact then
		local ry = barY + barH / 2 + 0.025 + rewardH / 2
		rewards = Kit.card(main, { Name = "Rewards", Rect = { 0.5, ry, 0.98, rewardH }, Color = REWARD_GREEN, Corner = 0.14, Stroke = 0.02, Stud = false })
		Kit.text(rewards, { Name = "Head", Text = "Rewards:", XAlign = Enum.TextXAlignment.Left, Rect = { 0.18, 0.5, 0.28, 0.5 }, Stroke = 0.12 })
		rewardText = Kit.text(rewards, { Name = "Reward", Text = "", Color = C.Gold, XAlign = Enum.TextXAlignment.Left, Rect = { 0.5, 0.5, 0.3, 0.5 }, Stroke = 0.12 }) -- a gap after "Rewards:" (the boxes touched); 0.3 keeps "+1 Pedestal" on one line
		local bh = (rewardH - 0.05) / rewardH
		claim = Kit.button(rewards, { Name = "Claim", Text = "CLAIM!", Kind = "Slate", Rect = { 0.82, 0.5, 0.33, bh }, OnActivated = claimFn })
	else
		local rTop = totalTop + totalH + 0.03
		local rH = 1 - rTop
		rewards = Kit.card(body, { Name = "Rewards", Rect = { rx, rTop + rH / 2, rw, rH }, Color = REWARD_GREEN, Corner = 0.1, Stroke = 0.015, Stud = false })
		local bh = Kit.tap(d, 0.12) / rH
		Kit.text(rewards, { Name = "Head", Text = "Rewards:", Rect = { 0.5, 0.14, 0.9, 0.18 }, Stroke = 0.12 })
		rewardText = Kit.text(rewards, { Name = "Reward", Text = "", Color = C.Gold, Rect = { 0.5, (0.24 + 1 - 0.06 - bh) / 2, 0.92, math.min(0.26, 1 - 0.06 - bh - 0.26) }, Stroke = 0.12 })
		claim = Kit.button(rewards, { Name = "Claim", Text = "CLAIM!", Kind = "Slate", Rect = { 0.5, 1 - 0.05 - bh / 2, 0.86, bh }, OnActivated = claimFn })
	end

	local shownZone, tiles = nil, {}
	local function buildCells(z)
		cellsBox:ClearAllChildren()
		table.clear(tiles)
		for i, def in petsOf(z.Id) do
			if i > 4 then
				break
			end
			local cell = UITheme.frame(cellsBox, { Name = "Pet_" .. def.Id, ZIndex = cellsBox.ZIndex + 1 })
			Kit.place(cell, (i - 0.5) * cellW, 0.5, cellW * 0.94, 0.96)
			Kit.rarityFill(cell, def.Rarity)
			UITheme.corner(cell, 0.1)
			Kit.cellArt(cell)
			UITheme.stroke(cell, 0.03, nil, Enum.ApplyStrokeMode.Border)
			tiles[def.Id] = { Cell = cell, Def = def, State = nil, Small = compact }
		end
	end

	refresh = function()
		local p = Kit.Profile()
		local unlocked = if type(p.UnlockedIndexIds) == "table" then p.UnlockedIndexIds else {}
		local claimed = if type(p.ClaimedIndexRewards) == "table" then p.ClaimedIndexRewards else {}
		local found = 0
		for _, def in PetsConfig.List do
			if unlocked[def.Id] == true then
				found += 1
			end
		end
		totalText.Text = string.format("%d/%d", found, #PetsConfig.List)
		bonusText.Text = string.format("+%s%% Stardust", tostring(math.floor(found * PetsConfig.IndexStardustPctPerPet * 10 + 0.5) / 10))

		local z = ZonesConfig.Get(S.Zone)
		if not z then
			return
		end
		if shownZone ~= z.Id then
			shownZone = z.Id
			buildCells(z)
		end
		if zoneTabs then
			zoneTabs.Set(z.Id)
		end
		if stepLabel then
			stepLabel.Text = string.format("%d. %s", z.Id, z.ShortName)
			stepLabel.TextColor3 = UITheme.shade(z.Colors.Accent, 0.35)
		end
		title.Text = string.upper(z.Name)
		title.TextColor3 = UITheme.shade(z.Colors.Accent, 0.35)
		local n, all = 0, 0
		for id, t in tiles do
			all += 1
			local f = unlocked[id] == true
			if f then
				n += 1
			end
			paintTile(t, f)
		end
		bar.Set(if all > 0 then n / all else 0)
		barText.Text = string.format("%d/%d", n, all)
		rewardText.Text = if next(claimed) ~= nil then string.format("+%d%% Speed", INDEX_SPEED_PCT) else "+1 Pedestal"
		if claimed[tostring(z.Id)] == true then
			Kit.setButton(claim, "CLAIMED", "Slate", true)
			rewardText.Text = "Claimed!"
		elseif all > 0 and n >= all then
			Kit.setButton(claim, "CLAIM!", "Lime", false)
		else
			Kit.setButton(claim, string.format("%d/%d", n, all), "Slate", true)
		end
	end
	Kit.watch(bag, { "UnlockedIndexIds", "ClaimedIndexRewards" }, nil, refresh)
	refresh()
	return bag.clear
end

return IndexScreen
