--!nocheck
-- IndexScreen (Day 11, References/I_Steal_an_Egg/index_1.jpg and J_Announcements/snipe_index.jpg): all sections (9 since Day 16) in
-- ONE list instead of a page each. A section = its gate in the section's colours, its four pets (found = picture, name
-- and the rarest "1 in N" the player rolled of it; not found = a dark shape, "???" and the rarity) and a green bar that
-- ends in the reward, which turns into CLAIM! when the four are found. Under the list: UNLOCKED n/24. Right: the
-- tapped pet big, with its best roll and what it earns, and its section's rewards with the claim button.
-- args.ZoneId opens the list at that section.
-- Day 22 (owner: "I also still cant scroll through the index"; north star: Tap Simulator REBORN's look, UI-08 / TSR-05):
-- the list's canvas is set in pixels (see the note at the rows), and the screen wears TSR's look: the TSR window, navy
-- boxes, saturated rarity tiles with rays, gradient outlined text, a deep blue bar track.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local IndexScreen = {}
-- Day 21 (owner: "the pet index is way too short. The width is better but is should stretch way more vertically"):
-- the panel 0.72 -> 0.8 of the screen tall (with the top bar about 0.9), and a one-line section row is 0.42 of the list (was 0.56), so the next section peeks in under the
-- one in view and a scroll shows every section's name and pets
IndexScreen.Window = { Size = { 0.72, 0.8 }, Look = "TSR" } -- TSR UI-08: about 70 % of the screen wide

local C = UITheme.Colors
local LEFT_W = 0.69 -- list share of the body width
local PIC_W = 0.2 -- section picture, share of a section row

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

-- the reward of a section: the first one claimed gives a pen space, later ones speed; always Stardust as well
local function rewardsOf(zoneId, claimed)
	local first = true
	for id, v in claimed do
		if v == true and id ~= tostring(zoneId) then
			first = false
		end
	end
	return {
		{ Icon = "icon_cash", Text = "+$" .. UITheme.fmtShort(EventsConfig.IndexReward.Stardust[zoneId]) },
		if first then { Icon = "icon_pedestal", Text = "+1 PEN" } else { Icon = "icon_speed", Text = string.format("+%d%%", EventsConfig.IndexReward.SpeedPct) },
	}
end

-- "GIANT GOLDEN", "GIANT", "GOLDEN" or nil for a plain pet
local function kindOf(best)
	local parts = {}
	if best.SizeTier and best.SizeTier ~= "Normal" then
		table.insert(parts, string.upper(best.SizeTier))
	end
	if best.MutMod and best.MutMod ~= "None" then
		table.insert(parts, string.upper(PetsConfig.MutLabel(best.MutMod)))
	end
	return if #parts > 0 then table.concat(parts, " ") else nil
end

-- a word whose colour follows the state (Kit.TEXT style; repaints only on a change)
local function tint(label, style)
	if label:GetAttribute("TextStyle") ~= style then
		Kit.textStyle(label, style)
	end
end

-- Day 24 (owner, 2026-12-18: the index "looks too generic"; do it the way TSR does). TSR's own Pet Index (UI-08,
-- measured): a pale well (#E0F6FA) inside the blue frame, saturated tiles, white boxes with dark navy words (#0C243C,
-- grey-blue #6C849C under them), a blue rewards box (#09B7FE) round white reward tiles, a grey button once claimed.
-- The window stays the glass panel; only what is inside it went light.
local PALE = { Color3.fromRGB(236, 249, 253), Color3.fromRGB(220, 239, 248) }
local WHITE = { Color3.fromRGB(255, 255, 255), Color3.fromRGB(236, 243, 251) }
local BLUE = { Color3.fromRGB(43, 195, 255), Color3.fromRGB(10, 158, 242) }
local SOFT_EDGE = Color3.fromRGB(127, 166, 207) -- a white card's edge on the pale well
local GREEN = Color3.fromRGB(30, 150, 60) -- UI-08's "4 / 4 found" green, darkened to read on white
local function lightBox(parent, o)
	local f = Kit.slab(parent, { Name = o.Name, Rect = o.Rect, Pair = o.Pair or WHITE, Foot = false, Light = 0, Corner = o.Corner, ZIndex = o.ZIndex })
	local e = f:FindFirstChild("OutlineDark")
	if e then
		e.Color = o.Edge or Kit.TSR.Edge
	end
	return f
end

function IndexScreen.Build(body, args, api)
	local d = api.Dims
	local SHORT = { Common = "COM", Uncommon = "UNC", Rare = "RARE", Epic = "EPIC", Legendary = "LEG", Mythic = "MYTH", Sacred = "SACR", Divine = "DIV", Celestial = "CEL", Eternal = "ETER", Cosmic = "COSM", Supreme = "SUPR", Secret = "???" }
	local bag = Kit.bag()
	local alive = true
	bag.add(function()
		alive = false
	end)
	local S = { Pet = nil }
	local tiles, sections = {}, {} -- species id -> tile; zone id -> { Bar, Count, Claim, Icon, N, All }
	local refresh, select -- assigned below

	local function claimZone(id)
		Kit.HubAction("ClaimIndexReward", { ZoneId = id })
	end

	------------------------------------------------------------------------------------------------ the list
	local footH = math.max(0.115, 26 / d.H)
	local listH = 1 - footH - 0.03
	local listPx = LEFT_W * d.W
	local tray = lightBox(body, { Name = "Tray", Rect = { LEFT_W / 2, listH / 2, LEFT_W, listH }, Pair = PALE, Corner = 0.03 })
	tray.BackgroundTransparency = 0.06 -- a breath of the glass behind it
	local scroll = Kit.scroll(tray, { Name = "List", Rect = { 0.5, 0.5, 0.985, 0.975 } })
	scroll.ScrollBarImageColor3 = Color3.fromRGB(64, 120, 180) -- the white bar was lost on the pale well
	Kit.list(scroll)
	local rowPx = math.max(listH * d.H * 0.42, d.T * d.H * 2.4)
	local rowW = listPx * 0.985 - 6
	-- Day 20 (owner: "The index is broken and only the first 4 pets are shown"): a section held four pets when this was
	-- built and sections hold 7 to 8 now, so every pet past the fourth was placed off the card. Now a section's pets
	-- wrap onto as many lines as they need (cols a line, at least 4, more where a tile keeps 150 px), and the row grows
	-- with them, as in TSR's index (UI-08).
	local x0 = PIC_W + 0.024
	local barShare = math.max(0.2, d.T * d.H / rowPx) -- of a one-line row, as before
	local linePx = rowPx * (1 - barShare - 0.1)
	local barPx = rowPx * barShare
	local cols = math.clamp(math.floor(rowW * (1 - x0 - 0.006) / 150), 4, 6)
	-- Day 22 (owner: "I also still cant scroll through the index"): measured in Play, the list's automatic canvas stayed
	-- the window's 633 px over 5,602 px of rows, so the wheel, a drag and CanvasPosition all had nowhere to go. The rows
	-- took their height from Scale 1 and an aspect constraint (Kit.row); with what is in them the automatic canvas did
	-- not count them (emptied rows, or pixel-high ones, made the same list's canvas grow and scroll). The canvas is now
	-- set in pixels from the rows' own heights and every row is a share of it, as Kit.cellGrid does for the Pets grid.
	local heights, canvasPx = {}, 0
	for _, z in ZonesConfig.List do
		local lines = math.max(1, math.ceil(#petsOf(z.Id) / cols))
		heights[z.Id] = lines * linePx + barPx + rowPx * 0.1
		canvasPx += heights[z.Id]
	end
	canvasPx = math.max(canvasPx, listH * d.H) -- never under the window: a row's share is of the larger of the two
	scroll.AutomaticCanvasSize = Enum.AutomaticSize.None
	scroll.CanvasSize = UDim2.new(0, 0, 0, canvasPx)
	local topPx = 0
	for _, z in ZonesConfig.List do
		local pets = petsOf(z.Id)
		local secPx = heights[z.Id]
		local row = UITheme.frame(scroll, { Name = "Section" .. z.Id, Transparency = 1, Size = UDim2.fromScale(1, secPx / canvasPx), ZIndex = scroll.ZIndex + 1, LayoutOrder = z.Id })
		local rowTop = topPx
		topPx += secPx
		local sec = lightBox(row, { Name = "Section", Rect = { 0.5, 0.5, 0.985, 0.95 }, Corner = 0.05, Edge = SOFT_EDGE })
		local zi = sec.ZIndex + 1

		local pic = UITheme.frame(sec, { Name = "Place", ZIndex = zi })
		Kit.place(pic, 0.012 + PIC_W / 2, 0.5, PIC_W, 0.94)
		UITheme.gradient(pic, { z.Colors.Sky, UITheme.shade(z.Colors.Accent, -0.1) }, 90)
		UITheme.corner(pic, 0.07)
		UITheme.outline(pic, { Dark = UITheme.shade(z.Colors.Accent, -0.62), LightAlpha = 0.35 })
		UITheme.glow(pic, UDim2.fromScale(0.5, 0.6), UDim2.fromScale(1.5, 1.5), C.White, 0.55, zi)
		-- two lines at most, broken at the space nearest the middle (Day 16: three-word names clipped on phones)
		local nm, cut, best = z.ShortName, nil, math.huge
		for i in string.gmatch(nm, "() ") do
			if math.abs(i - #nm / 2) < best then
				cut, best = i, math.abs(i - #nm / 2)
			end
		end
		nm = if cut then string.sub(nm, 1, cut - 1) .. "\n" .. string.sub(nm, cut + 1) else nm
		Kit.textStyle(Kit.text(pic, { Name = "Name", Text = nm, Rect = { 0.5, 0.19, 0.94, 0.32 }, ZIndex = zi + 3, Stroke = 0.11 }), "Name")
		local pct = Kit.textStyle(Kit.text(pic, { Name = "Percent", Text = "0%", Rect = { 0.5, 0.9, 0.9, 0.15 }, ZIndex = zi + 3, Stroke = 0.12 }), "Gold")

		local cw = (1 - x0 - 0.006) / cols
		local barH = barPx / secPx
		local cellH = linePx / secPx
		for i, def in pets do
			local col, line = (i - 1) % cols, (i - 1) // cols
			local cell = Instance.new("TextButton")
			cell.Name = "Pet_" .. def.Id
			cell.AnchorPoint = Kit.CENTER
			cell.Text = ""
			cell.AutoButtonColor = false
			cell.BorderSizePixel = 0
			cell.ZIndex = zi
			Kit.place(cell, x0 + (col + 0.5) * cw, 0.03 + (line + 0.5) * cellH, cw * 0.94, cellH * 0.94)
			cell.Parent = sec
			-- Day 24: the Pets screen's TSR tile (Kit.tsrTile); its rays stay inside the face's shorter side, so they never
			-- cross its round corners (a list cannot clip them)
			local tt = Kit.tsrTile(cell, def.Rarity, { Corner = 0.1, Bezel = 0.05, RaysBy = if cw * rowW < cellH * secPx then "X" else nil })
			tiles[def.Id] = {
				Cell = cell, Def = def, Stroke = tt.Edge, Light = tt.Light, Edge = tt.Tone.Edge, State = nil,
				Name = Kit.text(cell, { Name = "Name", Rect = { 0.5, 0.12, 0.96, 0.2 }, ZIndex = zi + 4, Stroke = 0.13 }),
				Odds = Kit.text(cell, { Name = "Odds", Rect = { 0.5, 0.89, 0.96, 0.18 }, ZIndex = zi + 4, Stroke = 0.13 }),
			}
			cell.Activated:Connect(function()
				Kit.Sfx("UIClick")
				select(def.Id)
			end)
		end

		local barY = 1 - 0.03 - barH / 2
		local bar = UITheme.progressBar(sec, { Name = "Progress", Kind = "LimeTSR", TrackColor = Kit.TSR.Track, ZIndex = zi, Corner = 0.3, Stroke = 0.05 })
		Kit.place(bar.Frame, (x0 + 0.988) / 2, barY, 0.988 - x0, barH)
		local count = Kit.textStyle(Kit.text(bar.Frame, { Name = "Count", Text = "0/" .. #pets, Rect = { 0.45, 0.5, 0.5, 0.82 }, ZIndex = zi + 5, Stroke = 0.12 }), "Name")
		local icon = UITheme.icon(bar.Frame, "icon_speed", { Name = "Reward", Size = UDim2.fromScale(0.2, 1.1), Position = UDim2.fromScale(0.94, 0.5), ZIndex = zi + 5 })
		local claim = Kit.button(bar.Frame, { Name = "Claim", Text = "CLAIM!", Kind = "Gold", TSR = true, Corner = 0.18, Rect = { 0.79, 0.5, 0.4, 1 }, ZIndex = zi + 6, OnActivated = function()
			claimZone(z.Id)
		end })
		-- Day 21 (owner: "see the name of each section and the type of pets there, except theyre just going to be black /
		-- covered until they get there"): a section the player has not reached yet sits under a dark cover; its name, the
		-- silhouettes and the rarities still show through
		local cover = UITheme.frame(sec, { Name = "Cover", Color = Color3.fromRGB(6, 7, 12), Transparency = 0.38, ZIndex = zi + 8, Visible = false })
		Kit.place(cover, (x0 + 0.988) / 2, 0.5, 0.988 - x0 + 0.004, 0.94)
		UITheme.corner(cover, 0.05)
		local coverText = Kit.textStyle(Kit.text(cover, { Name = "Reach", Text = "REACH " .. string.upper(z.Name) .. " TO DISCOVER", Rect = { 0.5, 0.5, 0.86, 0.12 }, ZIndex = zi + 9, Stroke = 0.12 }), "Name")
		UITheme.icon(coverText, "icon_lock", { Name = "Lock", Size = UDim2.fromScale(0.12, 2.2), Position = UDim2.fromScale(0.5, -1.4), ZIndex = zi + 9 })
		sections[z.Id] = { Row = row, Top = rowTop, Pic = pic, Percent = pct, Bar = bar, Count = count, Icon = icon, Claim = claim, Cover = cover, N = 0, All = #pets, Order = z.Id }
	end

	-- the pictures come in a row of four at a time, so the window opens at once
	local function paint(t, found)
		if t.State == found then
			return
		end
		t.State = found
		local old = t.Cell:FindFirstChild("View")
		if old then
			old:Destroy()
		end
		Kit.petPicture(Kit.viewport(t.Cell, "View", { 0.5, 0.52, 0.94, 0.8 }, t.Cell.ZIndex + 2), t.Def.Id, "Normal", "None", not found)
	end
	local function unlockedIds()
		local p = Kit.Profile()
		return if type(p.UnlockedIndexIds) == "table" then p.UnlockedIndexIds else {}
	end
	local painted = false
	local function paintAll()
		local start = if type(args) == "table" then tonumber(args.ZoneId) else nil
		local order = {}
		for id in sections do
			table.insert(order, id)
		end
		table.sort(order, function(a, b)
			if (a == start) ~= (b == start) then
				return a == start
			end
			return a < b
		end)
		for _, id in order do
			if not alive then
				return
			end
			for _, def in petsOf(id) do
				paint(tiles[def.Id], unlockedIds()[def.Id] == true)
			end
			Kit.assetPicture(Kit.viewport(sections[id].Pic, "Gate", { 0.5, 0.58, 1.06, 0.6 }, sections[id].Pic.ZIndex + 1), "CorridorProps", "ArchGate_" .. id, 0.35)
			task.wait()
		end
		painted = true
	end

	------------------------------------------------------------------------------------------------ under the list
	local total = UITheme.progressBar(body, { Name = "Unlocked", Kind = "Sky", TrackColor = Kit.TSR.Track, ZIndex = body.ZIndex + 1, Corner = 0.3, Stroke = 0.05 })
	Kit.place(total.Frame, LEFT_W / 2 + 0.02, 1 - footH / 2, LEFT_W - 0.04, footH)
	local totalText = Kit.textStyle(Kit.text(total.Frame, { Name = "Count", Text = "", Rect = { 0.5, 0.5, 0.8, 0.74 }, ZIndex = total.Frame.ZIndex + 4, Stroke = 0.11 }), "Name")
	UITheme.icon(body, "icon_index", { Name = "Book", Size = UDim2.fromScale(0.12, footH * 1.3), Position = UDim2.fromScale(0.032, 1 - footH / 2), ZIndex = total.Frame.ZIndex + 6 })

	------------------------------------------------------------------------------------------------ the tapped pet
	local rw = 1 - LEFT_W - 0.014
	local rx = 1 - rw / 2
	local claimPx = math.max(0.13, d.T)
	local rewardH = claimPx + 0.24
	local cardH = 1 - rewardH - 0.025
	-- UI-08's right box: white, the picture on a rarity tile at its top (the slow rays behind the pet) and dark words
	local detail = lightBox(body, { Name = "Detail", Rect = { rx, cardH / 2, rw, cardH }, Corner = 0.05 })
	local picTile = UITheme.frame(detail, { Name = "PetTile", ZIndex = detail.ZIndex + 1 })
	Kit.place(picTile, 0.5, 0.29, 0.9, 0.53)
	local dTile = Kit.tsrTile(picTile, "Common", { Corner = 0.08, Bezel = 0.035, Rays = 0.24, RaysBy = "X", Spin = 28, Glow = 0.5 })
	local dz = detail.ZIndex + 4
	local dName = Kit.text(detail, { Name = "PetName", Rect = { 0.5, 0.63, 0.94, 0.11 }, ZIndex = dz, Stroke = 0.11 })
	local dRarity = Kit.text(detail, { Name = "Rarity", Rect = { 0.5, 0.72, 0.9, 0.075 }, ZIndex = dz, Stroke = 0.12 })
	local dOdds = Kit.text(detail, { Name = "Odds", Rect = { 0.5, 0.82, 0.94, 0.1 }, ZIndex = dz, Stroke = 0.11 })
	local dLine = Kit.text(detail, { Name = "Line", Rect = { 0.5, 0.92, 0.94, 0.075 }, ZIndex = dz, Stroke = 0.12 })
	if cardH * d.H < 150 then -- a short phone card: four lines fell under 12 px and overlapped, so name and odds only (the fill shows the rarity)
		dRarity.Visible, dLine.Visible = false, false
		Kit.place(dName, 0.5, 0.7, 0.94, 0.17)
		Kit.place(dOdds, 0.5, 0.88, 0.94, 0.15)
	end

	local rewards = lightBox(body, { Name = "Rewards", Rect = { rx, 1 - rewardH / 2, rw, rewardH }, Pair = BLUE, Corner = 0.07 })
	local rz = rewards.ZIndex + 2
	Kit.textStyle(Kit.text(rewards, { Name = "Head", Text = "REWARDS", Rect = { 0.5, 0.11, 0.9, 0.16 }, ZIndex = rz, Stroke = 0.12 }), "Name")
	local rTop, rBottom = 0.2, 1 - (claimPx + 0.03) / rewardH
	local rIcons = {}
	for i = 1, 2 do
		local box = lightBox(rewards, { Name = "Gift" .. i, Rect = { if i == 1 then 0.28 else 0.72, (rTop + rBottom) / 2, 0.4, (rBottom - rTop) * 0.92 }, Corner = 0.14, ZIndex = rz })
		rIcons[i] = { Box = box, Text = Kit.textStyle(Kit.text(box, { Name = "Text", Rect = { 0.5, 0.8, 0.98, 0.38 }, ZIndex = rz + 4, Stroke = 0.13 }), "Dark") }
	end
	local claim = Kit.button(rewards, { Name = "Claim", Text = "", Kind = "Slate", TSR = true, Rect = { 0.5, 1 - (claimPx / 2 + 0.018) / rewardH, 0.9, claimPx / rewardH }, ZIndex = rz, OnActivated = function()
		if S.Pet then
			claimZone(tiles[S.Pet].Def.Section)
		end
	end })

	local stopPreview, shownKey, shownZone = nil, nil, nil
	bag.add(function()
		if stopPreview then
			stopPreview()
		end
	end)

	local function showDetail()
		local t = S.Pet and tiles[S.Pet]
		if not t then
			return
		end
		local def, z = t.Def, ZonesConfig.Get(t.Def.Section)
		local p = Kit.Profile()
		local found = unlockedIds()[def.Id] == true
		local best = if type(p.IndexBest) == "table" then p.IndexBest[def.Id] else nil
		local key = def.Id .. tostring(found)
		if shownKey ~= key then
			shownKey = key
			if stopPreview then
				stopPreview()
				stopPreview = nil
			end
			local old = detail:FindFirstChild("View")
			if old then
				old:Destroy()
			end
			local tone = Kit.tsrTilePaint(dTile, def.Rarity)
			-- the rarity's word in its own hue, dark enough to read on the white box
			dRarity.TextColor3 = UITheme.shade(tone.Hue, if 0.299 * tone.Hue.R + 0.587 * tone.Hue.G + 0.114 * tone.Hue.B > 0.55 then -0.5 else -0.25)
			local vf = Kit.viewport(detail, "View", { 0.5, 0.29, 0.96, 0.56 }, dz - 1)
			if found then
				stopPreview = Kit.petPreview(vf, def.Id, "Normal", "None")
			else
				Kit.petPicture(vf, def.Id, "Normal", "None", true, 1)
			end
		end
		dName.Text = if found then def.Name else "???"
		dRarity.Text = string.upper(def.Rarity)
		local oneIn = if type(best) == "table" then tonumber(best.OneIn) else nil
		if found then
			local kind = if type(best) == "table" then kindOf(best) else nil
			dOdds.Text = if oneIn then "1 in " .. LuckMath.FormatOneIn(LuckMath.ShownOneIn(oneIn, { SpeciesId = def.Id, SizeTier = best.SizeTier, MutMod = best.MutMod })) else "FOUND"
			dLine.Text = if kind then "BEST: " .. kind else string.format("+%s/s in your pen", UITheme.fmtShort(LuckMath.PedestalIncome({ SpeciesId = def.Id })))
		else
			dOdds.Text = "NOT FOUND YET"
			dLine.Text = "Land in " .. z.Name
		end
		dOdds.TextColor3 = if found then Kit.TEXT.Dark[1] else Kit.TEXT.Sub[1]
		dLine.TextColor3 = if found then GREEN else Kit.TEXT.Sub[1]
		local claimed = if type(p.ClaimedIndexRewards) == "table" then p.ClaimedIndexRewards else {}
		local s = sections[z.Id]
		local isClaimed = claimed[tostring(z.Id)] == true
		local zoneKey = z.Id .. tostring(next(claimed) ~= nil)
		if shownZone ~= zoneKey then
			shownZone = zoneKey
			for i, r in rewardsOf(z.Id, claimed) do
				local g = rIcons[i]
				local old = g.Box:FindFirstChild("Icon")
				if old then
					old:Destroy()
				end
				UITheme.icon(g.Box, r.Icon, { Name = "Icon", Size = UDim2.fromScale(0.9, 0.78), Position = UDim2.fromScale(0.5, 0.4), ZIndex = rz + 1 })
				g.Text.Text = r.Text
			end
		end
		if isClaimed then
			Kit.setButton(claim, "CLAIMED!", "Slate", true)
		elseif s.N >= s.All then
			Kit.setButton(claim, "CLAIM!", "Lime", false)
		else
			Kit.setButton(claim, string.format("FIND %d MORE", s.All - s.N), "Slate", true)
		end
	end

	select = function(id)
		if S.Pet and tiles[S.Pet] then
			local o = tiles[S.Pet]
			o.Stroke.Color, o.Light.Transparency = o.Edge, 1
		end
		S.Pet = id
		tiles[id].Stroke.Color, tiles[id].Light.Transparency = C.White, 0
		showDetail()
	end

	tint(dName, "Dark")
	Kit.textStyle(dRarity, "Dark") -- showDetail gives it the rarity's hue
	tint(dOdds, "Dark")
	tint(dLine, "Sub")

	refresh = function()
		local p = Kit.Profile()
		local unlocked = unlockedIds()
		local claimed = if type(p.ClaimedIndexRewards) == "table" then p.ClaimedIndexRewards else {}
		local bests = if type(p.IndexBest) == "table" then p.IndexBest else {}
		local found = 0
		for _, s in sections do
			s.N, s.All = 0, 0
		end
		for id, t in tiles do
			local s = sections[t.Def.Section]
			local f = unlocked[id] == true
			local need = PetsConfig.NeededForIndexClear(t.Def) -- the Secret is a bonus: not in the section's count
			s.All += if need then 1 else 0
			if f then
				s.N += if need then 1 else 0
				found += 1
			end
			if painted then
				paint(t, f)
			end
			local best = bests[id]
			local oneIn = if type(best) == "table" then tonumber(best.OneIn) else nil
			t.Name.Text = if f then t.Def.Name else "???"
			t.Odds.Text = if f and oneIn then "1 in " .. LuckMath.FormatOneIn(LuckMath.ShownOneIn(oneIn, { SpeciesId = id, SizeTier = best.SizeTier, MutMod = best.MutMod }))
				elseif d.Touch then SHORT[t.Def.Rarity] or string.upper(t.Def.Rarity) -- phone cells fit about six letters at 12 px
				else string.upper(t.Def.Rarity)
			tint(t.Name, "Name")
			tint(t.Odds, if f and oneIn then "Gold" else "Name")
		end
		local reached = math.max(1, Kit.Num("BestZone", 0) + 1) -- the next section is the one a player is flying for
		for id, s in sections do
			s.Cover.Visible = id > reached and s.N == 0
			local isClaimed = claimed[tostring(id)] == true
			local ready = not isClaimed and s.All > 0 and s.N >= s.All
			s.Bar.Set(s.N / math.max(s.All, 1))
			s.Count.Text = if isClaimed then "COMPLETE!" else string.format("%d/%d", s.N, s.All)
			s.Count.Position = UDim2.fromScale(if ready then 0.3 else 0.45, 0.5)
			s.Percent.Text = string.format("%d%%", math.floor(s.N / math.max(s.All, 1) * 100 + 0.5))
			s.Claim.Parent.Visible = ready
			s.Icon.Visible = not ready
		end
		total.Set(found / #PetsConfig.List)
		totalText.Text = string.format("UNLOCKED: %d/%d  (+%s%% money)", found, #PetsConfig.List, tostring(math.floor(found * PetsConfig.IndexStardustPctPerPet * 10 + 0.5) / 10))
		showDetail()
	end

	-- where to start: the section asked for, else one that can be claimed, else the furthest one with a pet missing
	local want = if type(args) == "table" then tonumber(args.ZoneId) else nil
	refresh()
	if not (want and sections[want]) then
		want = nil
		local claimed = Kit.Profile().ClaimedIndexRewards or {}
		for id, s in sections do
			if s.N >= s.All and claimed[tostring(id)] ~= true then
				want = math.min(want or id, id)
			end
		end
		want = want or math.clamp(Kit.Num("BestZone", 1), 1, #ZonesConfig.List)
	end
	local pick = nil
	for _, def in petsOf(want) do -- the rarest one found there, else the first
		if not pick or unlockedIds()[def.Id] then
			pick = def.Id
		end
	end
	select(pick)
	task.spawn(paintAll)
	if want > 1 then
		task.delay(0.05, function() -- the list needs one layout pass before it has positions
			if api.IsCurrent() then
				scroll.CanvasPosition = Vector2.new(0, sections[want].Top)
			end
		end)
	end
	Kit.watch(bag, { "UnlockedIndexIds", "ClaimedIndexRewards", "IndexBest" }, { "BestZone" }, refresh)
	return bag.clear
end

return IndexScreen
