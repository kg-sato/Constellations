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
local TierScene = require(script.Parent:WaitForChild("TierScene"))
local WindowScene = require(script.Parent:WaitForChild("WindowScene"))
local Figures = require(script.Parent:WaitForChild("Figures"))
-- Day 21 (qa/canvas/15-pet-animations): a found pet's tile comes alive under the pointer and in turn (PetVisualController)
local function petLife(fn, ...)
	local pv = Kit.PV()
	if pv and type(pv[fn]) == "function" then
		pv[fn](...)
	end
end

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
		{ Icon = "icon_cash", Sign = "pat_coin", Text = "+$" .. UITheme.fmtShort(EventsConfig.IndexReward.Stardust[zoneId]) },
		if first then { Icon = "icon_pedestal", Sign = "pat_star", Text = "+1 PEN" } else { Icon = "icon_speed", Sign = "vfx_feather", Text = string.format("+%d%%", EventsConfig.IndexReward.SpeedPct) },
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
-- Day 25 (owner, 2026-12-19: "I dont like the white background for the index"): the white and pale boxes are gone. The
-- boxes take the window's look (Kit.slab's own box and well: in the slab look violet slabs standing on a foot and wells
-- sunk into the panel; in the glass look its blues), and the words on them are light, in TSR's ink outline.
local function lightBox(parent, o)
	return (Kit.slab(parent, { Name = o.Name, Rect = o.Rect, Pair = o.Pair, Foot = o.Foot, Corner = o.Corner, ZIndex = o.ZIndex }))
end

function IndexScreen.Build(body, args, api)
	local d = api.Dims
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
	local tray = lightBox(body, { Name = "Tray", Rect = { LEFT_W / 2, listH / 2, LEFT_W, listH }, Pair = Kit.TSR.Well, Foot = false, Corner = 0.03 })
	tray.BackgroundTransparency = 0.45 -- 2026-12-22: the library behind the window (WindowScene) shows through its boxes
	local scroll = Kit.scroll(tray, { Name = "List", Rect = { 0.5, 0.5, 0.985, 0.975 } })
	local rowPx = math.max(listH * d.H * 0.42, d.T * d.H * 2.55)
	local rowW = listPx * 0.985 - 6
	-- Day 20 (owner: "The index is broken and only the first 4 pets are shown"): a section held four pets when this was
	-- built and sections hold 7 to 8 now, so every pet past the fourth was placed off the card. Now a section's pets
	-- wrap onto as many lines as they need (cols a line, at least 4, more where a tile keeps 150 px), and the row grows
	-- with them, as in TSR's index (UI-08).
	local x0 = PIC_W + 0.024
	local barShare = math.max(0.2, d.T * d.H / rowPx) -- of a one-line row, as before
	local linePx = rowPx * (1 - barShare - 0.1)
	local wordH = math.clamp(14.5 / (0.94 * linePx), 0.19, 0.3) -- a tile's two lines: on a phone its name and its whole rarity stand in letters one can read
	local barPx = rowPx * barShare
	local cols = math.clamp(math.floor(rowW * (1 - x0 - 0.006) / 150), 4, 6)
	local cellPx = rowW * (1 - x0 - 0.006) / cols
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
	Kit.list(scroll) -- after the canvas: it keeps this one
	local topPx = 0
	for _, z in ZonesConfig.List do
		local row = UITheme.frame(scroll, { Name = "Section" .. z.Id, Transparency = 1, Size = UDim2.fromScale(1, heights[z.Id] / canvasPx), ZIndex = scroll.ZIndex + 1, LayoutOrder = z.Id })
		sections[z.Id] = { Zone = z, Row = row, Top = topPx, Px = heights[z.Id], N = 0, All = 0 }
		topPx += heights[z.Id]
	end

	-- What is in a section is made when the list comes near it (2026-12-22). All twelve at once were 5,800 gui pieces, and
	-- each frame of the window's opening laid them out again: 60 ms a time, 7 frames a second for over a second.
	local left = {} -- what is still to make: { At = its middle down the list, Half = half its height, Run }
	local wake = os.clock() + 0.7 -- the window has settled by then: the tiles' worlds (TierScene) cost its opening nothing
	local dress, paint -- assigned below
	local function build(s)
		if s.Built then
			return
		end
		s.Built = true
		local z, row, rowTop, secPx = s.Zone, s.Row, s.Top, s.Px
		local pets = petsOf(z.Id)
		local sec = lightBox(row, { Name = "Section", Rect = { 0.5, 0.5, 0.985, 0.95 }, Corner = 0.05 })
		sec.BackgroundTransparency = 0.35
		local zi = sec.ZIndex + 1

		local pic = UITheme.frame(sec, { Name = "Place", ZIndex = zi })
		Kit.place(pic, 0.012 + PIC_W / 2, 0.5, PIC_W, 0.94)
		UITheme.gradient(pic, { z.Colors.Sky, UITheme.shade(z.Colors.Accent, -0.1) }, 90)
		UITheme.corner(pic, 0.07)
		WindowScene.Section(pic, z.Id, 0.07) -- the place itself behind its name
		WindowScene.Veil(pic, UITheme.shade(z.Colors.Accent, -0.55), 0.07, 90, { 0, 0.4, 0.4, 0.75, 0.75, 0.7, 1, 0.4 })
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
			-- Day 24: the Pets screen's TSR tile (Kit.tsrTile). Day 27: every rarity's own moving world (TierScene) fills it in
			-- place of the rays and the halo, found or not (a silhouette in a world of its own is a pet worth flying for)
			local tt = Kit.tsrTile(cell, def.Rarity, { Corner = 0.1, Bezel = 0.05, Bare = true })
			TierScene.Mount(tt.Face, def.Rarity, { Species = def.Id, Front = cell, FrontZIndex = zi + 4, Corner = 0.056, Edge = tt.Rim, Focus = Vector2.new(0.5, 0.52), After = wake })
			tiles[def.Id] = {
				Cell = cell, Def = def, Stroke = tt.Edge, Light = tt.Light, Edge = tt.Tone.Edge, State = nil,
				Name = Kit.text(cell, { Name = "Name", Rect = { 0.5, 0.02 + wordH / 2, 0.98, wordH }, ZIndex = zi + 5, Stroke = 0.13 }), -- over the world's front layers
				Odds = Kit.text(cell, { Name = "Odds", Rect = { 0.5, 0.98 - wordH / 2, 0.98, wordH }, ZIndex = zi + 5, Stroke = 0.13 }),
			}
			cell.Activated:Connect(function()
				Kit.Sfx("UIClick")
				select(def.Id)
			end)
			local function live(on)
				local v = cell:FindFirstChild("View")
				if v and v:IsA("ViewportFrame") and tiles[def.Id].State == true then
					petLife("LiveTile", v, on)
				end
			end
			cell.MouseEnter:Connect(function()
				live(true)
			end)
			cell.MouseLeave:Connect(function()
				live(false)
			end)
			table.insert(left, { At = rowTop + (line + 0.5) * linePx, Half = linePx / 2, Run = function()
				paint(tiles[def.Id])
			end })
		end

		local barY = 1 - 0.03 - barH / 2
		local bar = UITheme.progressBar(sec, { Name = "Progress", Kind = "LimeTSR", TrackColor = Kit.TSR.Track, ZIndex = zi, Corner = 0.3, Stroke = 0.05 })
		Kit.place(bar.Frame, (x0 + 0.988) / 2, barY, 0.988 - x0, barH)
		local count = Kit.textStyle(Kit.text(bar.Frame, { Name = "Count", Text = "0/" .. #pets, Rect = { 0.45, 0.5, 0.5, 0.82 }, ZIndex = zi + 5, Stroke = 0.12 }), "Name")
		local icon = UITheme.icon(bar.Frame, "icon_speed", { Name = "Reward", Size = UDim2.fromScale(0.2, 1.1), Position = UDim2.fromScale(0.94, 0.5), ZIndex = zi + 5 })
		local claim = Kit.button(bar.Frame, { Name = "Claim", Text = "CLAIM!", Kind = "Gold", TSR = true, Corner = 0.18, Rect = { 0.79, 0.5, 0.4, 1.08 } --[[ 46 px on a phone; the bar is 43 ]], ZIndex = zi + 6, OnActivated = function()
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
		table.insert(left, { At = rowTop + linePx / 2, Half = linePx / 2, Run = function()
			Kit.assetPicture(Kit.viewport(pic, "Gate", { 0.5, 0.58, 1.06, 0.6 }, pic.ZIndex + 1), "CorridorProps", "ArchGate_" .. z.Id, 0.35)
		end })
		s.Percent, s.Bar, s.Count, s.Icon, s.Claim, s.Cover = pct, bar, count, icon, claim, cover
		dress(s)
	end

	local function unlockedIds()
		local p = Kit.Profile()
		return if type(p.UnlockedIndexIds) == "table" then p.UnlockedIndexIds else {}
	end
	paint = function(t)
		local found = unlockedIds()[t.Def.Id] == true
		if t.State == found then
			return
		end
		t.State = found
		local old = t.Cell:FindFirstChild("View")
		if old then
			old:Destroy()
		end
		local pop = TierScene.Pop(t.Def.Rarity)
		local vf = Kit.viewport(t.Cell, "View", { 0.5, 0.52, 0.94 * pop, 0.8 * pop }, t.Cell.ZIndex + 3)
		Kit.petPicture(vf, t.Def.Id, "Normal", "None", not found)
		Kit.popOut(vf, { Grow = 0.03, Shadow = 0.3 }) -- Day 25: TSR-05's ink outline round every pet
		if found then
			petLife("RegisterTile", vf)
		end
	end
	for _, s in sections do
		table.insert(left, { At = s.Top + s.Px / 2, Half = s.Px / 2, Run = function()
			build(s)
		end })
	end
	-- the nearest to what is in view first, as many as fit in a few milliseconds a frame, and nothing further off than reach
	local viewPx, reach, working = listH * d.H, 0, false
	local function work()
		if working then
			return
		end
		working = true
		local from = os.clock()
		while alive do
			local at, near, far = scroll.CanvasPosition.Y + viewPx / 2, nil, viewPx / 2 + reach
			for i, x in left do
				local off = math.abs(x.At - at) - x.Half
				if off < far then
					near, far = i, off
				end
			end
			if not near then
				break
			end
			table.remove(left, near).Run()
			if os.clock() - from > 0.003 then
				task.wait()
				from = os.clock()
			end
		end
		working = false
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
	-- UI-08's right box: the picture at its top (the slow rays behind the pet) and the words under it.
	-- Day 25 v4 (owner, 2026-12-19: "Make the Index view card on the right side 3d like our pets menu"): the box is the
	-- Pets screen's stat card (Kit.card3D: one turned slab with a thick side and a contact shadow, lit from the top left)
	-- as wide as the column, its face the rarity's world like the Pets card (TierScene), the pet standing out of it, the
	-- name and the rarity pill straight on the face and the odds in a row of the rarity's deep shade
	local card = Kit.card3D(body, { Name = "Detail", Rect = { rx, cardH / 2, rw, cardH }, Aspect = math.clamp(rw * d.W / (cardH * d.H), 0.55, 1.2), ZIndex = body.ZIndex + 1 })
	local NAVY = Kit.slabSeq(Kit.TSR.Box, false)
	card.Paint(NAVY, UITheme.Look.Wall)
	local detail = card.Face
	local dz = 4
	TierScene.Card(card.Fill)
	local world = TierScene.Mount(card.Fill, nil, { Group = true, Corner = 0.05, Focus = Vector2.new(0.5, 0.31), Front = detail, FrontZIndex = dz - 1 })
	local dName = Kit.text(detail, { Name = "PetName", Rect = { 0.5, 0.635, 0.92, 0.1 }, ZIndex = dz, Stroke = 0.11 })
	local dRarity = Kit.tsrPill(detail, { Name = "Rarity", Kind = "Slate", Text = "", Size = UDim2.fromScale(0.5, 0.068), Position = UDim2.fromScale(0.5, 0.722), ZIndex = dz })
	local dBox = card.Row("Info", 0.865, 0.19, 0.9)
	dBox.BackgroundColor3, dBox.BackgroundTransparency, dBox.ZIndex = Color3.fromRGB(8, 10, 18), 0.25, dz
	UITheme.corner(dBox, 0.22)
	local dOdds = Kit.text(dBox, { Name = "Odds", Rect = { 0.5, 0.31, 0.94, 0.44 }, ZIndex = 2, Stroke = 0.11 })
	local dLine = Kit.text(dBox, { Name = "Line", Rect = { 0.5, 0.73, 0.94, 0.34 }, ZIndex = 2, Stroke = 0.12 })
	if cardH * d.H < 150 then -- a short phone card: four lines fell under 12 px and overlapped, so name and odds only (the fill shows the rarity)
		dRarity.Visible, dLine.Visible = false, false
		Kit.place(dName, 0.5, 0.69, 0.94, 0.16)
		Kit.place(dBox, 0.5, 0.875, 0.9, 0.19)
		Kit.place(dOdds, 0.5, 0.5, 0.94, 0.8)
	end

	local rewards = lightBox(body, { Name = "Rewards", Rect = { rx, 1 - rewardH / 2, rw, rewardH }, Pair = Kit.TSR.Well, Foot = false, Corner = 0.07 })
	rewards.BackgroundTransparency = 0.4
	local rz = rewards.ZIndex + 2
	Kit.textStyle(Kit.text(rewards, { Name = "Head", Text = "REWARDS", Rect = { 0.5, 0.11, 0.9, 0.16 }, ZIndex = rz, Stroke = 0.12 }), "Name")
	local rTop, rBottom = 0.2, 1 - (claimPx + 0.03) / rewardH
	local rIcons = {}
	for i = 1, 2 do
		local box = lightBox(rewards, { Name = "Gift" .. i, Rect = { if i == 1 then 0.28 else 0.72, (rTop + rBottom) / 2, 0.4, (rBottom - rTop) * 0.92 }, Corner = 0.14, ZIndex = rz })
		local px, py = 0.4 * rw * d.W, (rBottom - rTop) * 0.92 * rewardH * d.H
		rIcons[i] = { Box = box, W = px, H = py, Text = Kit.textStyle(Kit.text(box, { Name = "Text", Rect = if d.Phone then { 0.66, 0.5, 0.64, 0.84 } else { 0.5, 0.8, 0.98, 0.38 }, ZIndex = rz + 4, Stroke = 0.13 }), "Name") }
	end
	local claim = Kit.button(rewards, { Name = "Claim", Text = "", Kind = "Slate", TSR = true, Rect = { 0.5, 1 - (claimPx / 2 + 0.018) / rewardH, 0.9, claimPx / rewardH }, ZIndex = rz, OnActivated = function()
		if S.Pet then
			claimZone(tiles[S.Pet].Def.Section)
		end
	end })

	local shownKey, shownZone = nil, nil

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
			local old = detail:FindFirstChild("View")
			-- the card is the rarity (TSR-05, as the Pets card): its fill, its side in the deep shade, the pill in the hue
			local tone = Kit.tsrTone(def.Rarity)
			card.Paint(tone.Card, tone.Edge)
			dBox.BackgroundColor3 = tone.Deep
			Kit.tsrPillPaint(dRarity, nil, UITheme.readable(tone.Hue))
			world.Set(def.Rarity, def.Id)
			card.Sheen()
			local pop = TierScene.Pop(def.Rarity)
			local vf = Kit.viewport(detail, "View", { 0.5, 0.31, 1.14 * pop, 0.62 * pop }, dz - 2)
			if found then
				Kit.petAlive(vf, def.Id, "Normal", "None")
			else
				Kit.petPicture(vf, def.Id, "Normal", "None", true, 1)
			end
			Kit.popOut(vf, { Grow = 0.024 })
			if old then
				petLife("SwapPet", old, vf)
			end
		end
		dName.Text = if found then def.Name else "???"
		dRarity.Label.Text = string.upper(def.Rarity)
		local oneIn = if type(best) == "table" then tonumber(best.OneIn) else nil
		if found then
			local kind = if type(best) == "table" then kindOf(best) else nil
			dOdds.Text = if oneIn then "1 in " .. LuckMath.FormatOneIn(LuckMath.ShownOneIn(oneIn, { SpeciesId = def.Id, SizeTier = best.SizeTier, MutMod = best.MutMod, Zone = best.Zone })) else "FOUND"
			dLine.Text = if kind then "BEST: " .. kind else string.format("+%s/s in your pen", UITheme.fmtShort(Kit.PetIncome({ SpeciesId = def.Id }, 0)))
		else
			dOdds.Text = "NOT FOUND YET"
			dLine.Text = "Land in " .. z.Name
		end
		dOdds.TextColor3 = if found then Kit.TEXT.Gold[1] else Kit.TEXT.Tag[1]
		dLine.TextColor3 = if found then Kit.TEXT.Cash[1] else Kit.TEXT.Tag[1]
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
				UITheme.icon(g.Box, r.Icon, { Name = "Icon", Size = if d.Phone then UDim2.fromScale(0.32, 0.9) else UDim2.fromScale(0.9, 0.78), Position = if d.Phone then UDim2.fromScale(0.17, 0.5) else UDim2.fromScale(0.5, 0.4), ZIndex = rz + 1 })
				if g.Art then
					g.Art:Destroy()
				end
				g.Art = Kit.artLayer(g.Box, 0.14)
				Figures.Ground(g.Art, { W = g.W, H = g.H, Y = 0.4, Light = C.White, Sign = r.Sign })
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

	tint(dName, "Name")
	tint(dOdds, "Name") -- showDetail colours odds and line
	tint(dLine, "Name")

	-- the words, the bar and the cover of a section that is made
	dress = function(s)
		local p = Kit.Profile()
		local unlocked = unlockedIds()
		local claimed = if type(p.ClaimedIndexRewards) == "table" then p.ClaimedIndexRewards else {}
		local bests = if type(p.IndexBest) == "table" then p.IndexBest else {}
		local zone = s.Zone.Id
		for _, def in petsOf(zone) do
			local id, t = def.Id, tiles[def.Id]
			local f = unlocked[id] == true
			if t.State ~= nil then
				paint(t)
			end
			local best = bests[id]
			local oneIn = if type(best) == "table" then tonumber(best.OneIn) else nil
			t.Name.Text = if f then t.Def.Name else "???"
			local wide, high = 0.92 * cellPx, wordH * 0.94 * linePx
			local lines = if high * math.min(1, wide / UITheme.wide(t.Name.Text, high)) < 12 then 1.8 else 1 -- "Clover Ladybug" lost its second word on a phone
			t.Name.Size, t.Name.Position = UDim2.fromScale(0.98, lines * wordH), UDim2.fromScale(0.5, 0.02 + lines * wordH / 2)
			t.Odds.Text = if f and oneIn then "1 in " .. LuckMath.FormatOneIn(LuckMath.ShownOneIn(oneIn, { SpeciesId = id, SizeTier = best.SizeTier, MutMod = best.MutMod, Zone = best.Zone }))
				else string.upper(t.Def.Rarity)
			tint(t.Name, "Name")
			tint(t.Odds, if f and oneIn then "Gold" else "Name")
		end
		s.Cover.Visible = zone > math.max(1, Kit.Num("BestZone", 0) + 1) and s.N == 0 -- the next section is the one a player is flying for
		local isClaimed = claimed[tostring(zone)] == true
		local ready = not isClaimed and s.All > 0 and s.N >= s.All
		s.Bar.Set(s.N / math.max(s.All, 1))
		s.Count.Text = if isClaimed then "COMPLETE!" else string.format("%d/%d", s.N, s.All)
		s.Count.Position = UDim2.fromScale(if ready then 0.3 else 0.45, 0.5)
		s.Percent.Text = string.format("%d%%", math.floor(s.N / math.max(s.All, 1) * 100 + 0.5))
		s.Claim.Parent.Visible = ready
		s.Icon.Visible = not ready
	end

	refresh = function()
		local unlocked = unlockedIds()
		local found = 0
		for id, s in sections do
			s.N, s.All = 0, 0
			for _, def in petsOf(id) do
				local need = PetsConfig.NeededForIndexClear(def) -- the section's rarest is a bonus: not in the section's count
				s.All += if need then 1 else 0
				if unlocked[def.Id] == true then
					s.N += if need then 1 else 0
					found += 1
				end
			end
			if s.Built then
				dress(s)
			end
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
	local top0 = math.min(sections[want].Top, math.max(canvasPx - viewPx, 0))
	for _, s in sections do
		if s.Top < top0 + viewPx and s.Top + s.Px > top0 then -- what the window opens on is there at once
			build(s)
		end
	end
	select(pick)
	task.delay(0.05, function() -- the list needs one layout pass before it has positions
		if api.IsCurrent() then
			scroll.CanvasPosition = Vector2.new(0, sections[want].Top)
			work()
		end
	end)
	task.delay(0.8, function() -- once the window has settled, one screen ahead both ways
		reach = viewPx
		work()
	end)
	bag.add(scroll:GetPropertyChangedSignal("CanvasPosition"):Connect(work))
	Kit.watch(bag, { "UnlockedIndexIds", "ClaimedIndexRewards", "IndexBest" }, { "BestZone" }, refresh)
	if game:GetService("RunService"):IsStudio() then -- Studio-only QA seam: LocalPlayer QAIndexSelect = a species id picks it and scrolls to its section
		local lp = game:GetService("Players").LocalPlayer
		bag.add(lp:GetAttributeChangedSignal("QAIndexSelect"):Connect(function()
			local id = lp:GetAttribute("QAIndexSelect")
			local def = if type(id) == "string" then PetsConfig.Get(id) else nil
			if def and sections[def.Section] then
				build(sections[def.Section])
				select(id)
				scroll.CanvasPosition = Vector2.new(0, sections[def.Section].Top)
			end
		end))
	end
	return bag.clear
end

return IndexScreen
