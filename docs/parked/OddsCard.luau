--!nocheck
-- PARKED 2026-12-27 (owner: "Nothing in our game needs that menu currently"): not in the game. The Winter Egg has its own short list since
-- the same day (src/client/UI/OddsCard.luau, made from this one). This one, with every section and the player's luck, is for the day luck
-- itself is sold for Robux (docs/SHOP_CHOICES.md, "Do not make these yet").
-- OddsCard (owner, 2026-12-27: "Make it higher quality like the rest of our UI", and no ODDS button on every card): the one list
-- of the real chances, behind the one ODDS button in the Shop's top bar. Roblox asks for it where luck is sold for Robux
-- (create.roblox.com/docs/production/monetization/paid-random-items): every outcome in percent, 100 together, rounded to four or
-- more places after the first digit that counts, a word on the button, and always at the luck he has now.
--   Pill(parent, rect, z, onTap)   the blue word ODDS; the tap target is at least 48 x 44 px
--   Open(owner)                    the window, on a layer of its own; it goes when `owner` (the Shop's body) goes
-- A section's pets, the sizes and the looks stand on cards as everywhere else (the rarity's moving world, the sizes' and looks'
-- own colours). Below: the section, and what the chances would be with each luck item.
-- The luck comes from the server (GetDropRates) and the chances from LuckMath.Outcomes, the tables the server rolls with. The
-- "1 in N" on cards and signs is another number on purpose (owner, Day 16); only this list tells the true chances.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local TierScene = require(script.Parent:WaitForChild("TierScene"))

local OddsCard = {}

local C = UITheme.Colors
local BLUE = Color3.fromHex("#2FA4FF")
local PAIR = { Color3.fromHex("#4CCBFF"), Color3.fromHex("#5A49F2") }
local INK = Color3.fromRGB(14, 16, 58)
local GOLD = Color3.fromRGB(252, 228, 84)
local MORE, LESS = Color3.fromRGB(142, 255, 122), Color3.fromRGB(255, 168, 160)
local CORNER = 0.1
local TABS = { { Key = "Pets", Text = "PETS" }, { Key = "Sizes", Text = "SIZES" }, { Key = "Looks", Text = "LOOKS" }, { Key = "Info", Text = "INFO" } }

local function calm()
	return UITheme.Motion ~= nil and UITheme.Motion.reduced == true
end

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

-- his luck now, and with each luck item that would add some. Events: what a bought Sky Event can bring
local function modes(res)
	local list = { { Key = "Now", Text = "NOW", Add = 0 } }
	local p, owned = Kit.Profile(), "," .. (Kit.Attr("PassesOwned") or "") .. ","
	if (tonumber(p.PotionLuckExpiresUnix) or 0) <= os.time() then
		table.insert(list, { Key = "LuckPotion15", Text = "2X LUCK", Add = ShopConfig.LuckPotion.LuckAdd })
	end
	local has, _, _, after = ShopConfig.LadderValue("Luck", p.Levels)
	if after then -- the Sky Tree's Lucky Charm: its money can come from a cash pack
		table.insert(list, { Key = "Luck", Text = "CHARM", Add = after - has })
	end
	for _, def in ShopConfig.Passes do
		local perk = ShopConfig.PassPerks[def.Key]
		if def.On and perk and perk.LuckAdd and not string.find(owned, "," .. def.Key .. ",", 1, true) then
			table.insert(list, { Key = def.Key, Text = string.upper(def.Name), Add = perk.LuckAdd })
		end
	end
	if not res.event or res.event == "Frost" then -- while another event is on, a bought one only makes it last longer
		table.insert(list, { Key = "ServerSkyEvent", Text = "SKY EVENT", Add = 0, Events = true })
	end
	return list
end

-- the sky events a bought one can be: { { Def, Share } }
local function eventShares()
	local sum, list = 0, {}
	for _, e in EventsConfig.Major do
		sum += e.Weight
	end
	for _, e in EventsConfig.Major do
		if e.Weight > 0 then
			table.insert(list, { Def = e, Share = e.Weight / sum })
		end
	end
	return list
end

-- the three lists of one mode: id -> chance, each 1 together (a Sky Event's are the mean over the events it can be)
local function chances(zone, res, mode)
	local runs = {}
	if mode.Events then
		for _, e in eventShares() do
			table.insert(runs, { e.Share, res.luck + e.Def.LuckAdd, e.Def.Id })
		end
	else
		runs[1] = { 1, res.luck + mode.Add, res.event }
	end
	local out = { Pets = {}, Sizes = {}, Looks = {} }
	for _, r in runs do
		local pets, sizes, looks = LuckMath.Outcomes(zone, math.min(r[2], EventsConfig.LuckCap), r[3])
		for key, list in { Pets = pets, Sizes = sizes, Looks = looks } do
			for _, o in list do
				local id = o.speciesId or o.Id
				out[key][id] = (out[key][id] or 0) + r[1] * (o.chance or o.Chance)
			end
		end
	end
	return out
end

-- what the numbers mean, in rows of an icon and a sentence
local function info(res, zone)
	local r = PetsConfig.Rescue
	local rows = { { "icon_pets", "Every landing hides 3 pets. Each one is rolled with the chances shown here." } }
	local function pct(x)
		return LuckMath.FormatChance(x)
	end
	if res.picks == 1 then
		table.insert(rows, { "icon_check", string.format("You save one of them: the best %s, the middle one %s, the lowest %s.", pct((1 - r.Low) * r.Best), pct((1 - r.Low) * (1 - r.Best)), pct(r.Low)) })
	elseif res.picks == 2 then
		table.insert(rows, { "icon_check", string.format("You save two of them: best and middle %s, best and lowest %s, middle and lowest %s.", pct(1 - r.Low), pct(r.Low * r.Best), pct(r.Low * (1 - r.Best))) })
	else
		table.insert(rows, { "icon_check", "You save all 3 of them." })
	end
	local rung = PetsConfig.RarityOrder[math.max(PetsConfig.RareTier(zone), 1)]
	local sure = if res.sureTier and res.sureTier > 0 then PetsConfig.RarityOrder[res.sureTier] elseif res.pityRemaining <= 0 then rung else nil
	table.insert(rows, { "icon_luck", if sure then string.format("Your next landing has a pet of rarity %s or better for sure.", sure)
		else string.format("After %d more pets below %s, the next landing has one of rarity %s or better for sure.", res.pityRemaining, rung, rung) })
	local names = {}
	for _, e in eventShares() do
		table.insert(names, string.format("%s %s", e.Def.Name, pct(e.Share)))
	end
	table.insert(rows, { "icon_star", "A Sky Event from the Shop is one of these: " .. table.concat(names, ", ") .. "." })
	table.insert(rows, { "icon_potion", "Luck you catch in the air comes on top." })
	return rows
end

function OddsCard.Open(owner)
	local pg = Players.LocalPlayer:WaitForChild("PlayerGui")
	local old = pg:FindFirstChild("OddsUI")
	if old then
		old:Destroy()
	end
	local gui = UITheme.screenGui(pg, "OddsUI", 42) -- over the windows' own layer (40)
	local body = UITheme.frame(gui, { Name = "Body", Transparency = 1 })
	local W, H = gui.AbsoluteSize.X, gui.AbsoluteSize.Y
	local small = H < 480
	local h = if small then 0.95 * H else math.min(0.8 * H, 0.6 * W)
	local wide = math.min((if small then 0.97 else 0.9) * W, (if small then 2.5 else 1.62) * h)
	local box, close, dim = Kit.overlay(body, { Name = "OddsList", W = wide / W / 1.04, H = h / H / 1.04, TapOutside = true })
	local function rect(x, y, w, hh)
		return { (x + w / 2) / wide, (y + hh / 2) / h, w / wide, hh / h }
	end
	box.UIGradient.Color = Kit.slabSeq(PAIR)
	Kit.ownEdge(box, PAIR)
	Kit.featherTile(Kit.artLayer(box, 0.04), wide, h, (if small then 0.24 else 0.13) * h, "pat_luck", 0.84)

	local m = 0.024 * h
	local bar, foot = math.max(0.095 * h, 44), math.max(0.085 * h, 44)
	local print = math.max(0.032 * h, 13)
	local top = 2 * m + bar
	local gh = h - top - foot - print - 2.6 * m
	local zone = math.clamp(Kit.Num("BestZone", 1), 1, #ZonesConfig.List)
	local tab, mode = "Pets", "Now"
	local res, tiles, scenes, picked = nil, {}, {}, nil
	local token, build = 0, 0
	local load, draw, numbers

	-- the head: the word, what is shown, the X
	local tw = 2.7 * bar
	Kit.text(box, { Name = "Title", Text = "ODDS", XAlign = Enum.TextXAlignment.Left, Rect = rect(2 * m, m + 0.02 * bar, tw, 0.96 * bar), Stroke = 0.13 }):SetAttribute("SculptGlow", true)
	local tabs = Kit.tabs(box, TABS, rect(2 * m + tw, m + 0.08 * bar, math.min(wide - tw - bar - 5 * m, 12.5 * bar), 0.84 * bar), function(key)
		tab = key
		draw()
	end, box.ZIndex + 4)
	tabs.Set(tab)
	Kit.button(box, { Name = "Close", Text = "X", Kind = "Red", TSR = true, Rect = rect(wide - m - bar, m, bar, bar), OnActivated = close })

	local grid = UITheme.frame(box, { Name = "Grid", Transparency = 1, ZIndex = box.ZIndex + 3 })
	Kit.place(grid, table.unpack(rect(m, top, wide - 2 * m, gh)))
	local status = Kit.text(box, { Name = "Status", Text = "Loading...", Rect = rect(0.1 * wide, top + gh / 2 - 0.6 * bar / 2, 0.8 * wide, 0.6 * bar) })

	-- the foot: the section between its two arrows, then the luck
	local fy = top + gh + 0.8 * m
	local sw = 0.3 * wide
	local plate = UITheme.frame(box, { Name = "Section", Color = INK, Transparency = 0.45, ZIndex = box.ZIndex + 3 })
	Kit.place(plate, table.unpack(rect(m, fy, sw, foot)))
	UITheme.corner(plate, 0.5)
	local where = Kit.text(box, { Name = "Where", Text = "", Rect = rect(m + 1.1 * foot, fy + 0.14 * foot, sw - 2.2 * foot, 0.72 * foot), Stroke = 0.12 })
	where.ZIndex = plate.ZIndex + 2
	for side = -1, 1, 2 do
		Kit.button(box, { Name = if side < 0 then "Prev" else "Next", Text = if side < 0 then "<" else ">", Kind = "Sky", TSR = true, Corner = 0.5, ZIndex = plate.ZIndex + 2,
			Rect = rect(if side < 0 then m else m + sw - foot, fy, foot, foot), OnActivated = function()
				zone = (zone - 1 + side) % #ZonesConfig.List + 1
				load()
			end })
	end
	Kit.text(box, { Name = "Rounded", Text = "Percentages are rounded.", Rect = rect(m, h - print - 0.45 * m, wide - 2 * m, print), Stroke = 0.1 })
	local lucks = nil
	local function luckRow()
		if lucks then
			lucks:Destroy()
		end
		local list, still = modes(res), false
		for _, x in list do
			still = still or x.Key == mode
		end
		mode = if still then mode else "Now"
		lucks = UITheme.frame(box, { Name = "Luck", Transparency = 1, ZIndex = box.ZIndex + 3 })
		local lw = wide - sw - 3 * m
		local use = math.min(lw, #list * 4 * foot)
		Kit.place(lucks, table.unpack(rect(2 * m + sw + lw - use, fy, use, foot)))
		Kit.tabs(lucks, list, { 0.5, 0.5, 1, 1 }, function(key)
			mode = key
			draw()
		end).Set(mode)
	end

	-- one card: a picture over a name, a second line and the chance
	local function tile(i, n, o)
		local cols = math.clamp(math.ceil(n / 2), 4, 5)
		local gap = 0.75 * m
		local gw = wide - 2 * m
		local cw, ch = (gw - (cols - 1) * gap) / cols, (gh - gap) / 2
		local col, row = (i - 1) % cols, (i - 1) // cols
		local inRow = math.min(cols, n - row * cols)
		local x = (gw - inRow * cw - (inRow - 1) * gap) / 2 + col * (cw + gap)
		local t = UITheme.frame(grid, { Name = o.Id, Color = C.White, ZIndex = grid.ZIndex + 1 })
		local home = UDim2.fromScale((x + cw / 2) / gw, (row * (ch + gap) + ch / 2) / gh)
		t.Position, t.Size = home, UDim2.fromScale(cw / gw, ch / gh)
		local z = t.ZIndex
		local face = Kit.tsrTile(t, o.Rarity, { Corner = CORNER, Bezel = 0.03, Rays = 0.2, Glow = 0.3, EdgeShare = 0.0034, Bare = o.Rarity ~= nil })
		if o.Rarity then
			table.insert(scenes, TierScene.Mount(face.Face, o.Rarity, { Species = o.Species, Edge = face.Rim, Corner = CORNER, Focus = Vector2.new(0.5, 0.36), ZIndex = z + 2 }))
		else -- a size or a look in its own colours
			face.FaceGrad.Color = ColorSequence.new(o.Pair[1], o.Pair[2])
			face.Rim.Color = ColorSequence.new(UITheme.shade(o.Pair[1], -0.1), UITheme.shade(o.Pair[2], -0.3))
			face.Edge.Color = UITheme.shade(o.Pair[2], -0.7)
		end
		local veil = UITheme.frame(face.Face, { Name = "Veil", Color = if o.Rarity then face.Tone.Edge else UITheme.shade(o.Pair[2], -0.72), ZIndex = z + 16 })
		UITheme.corner(veil, CORNER)
		local g = Instance.new("UIGradient")
		g.Rotation = 90
		g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.42, 1), NumberSequenceKeypoint.new(0.62, 0.42), NumberSequenceKeypoint.new(1, 0.16) })
		g.Parent = veil
		local view = math.min(cw * 0.96, ch * 0.76)
		local vf = Kit.viewport(t, "Pet", { 0.5, 0.36, view / cw, view / ch }, z + 20)
		if Kit.petPicture(vf, o.Species, "Normal", o.Mut or "None", false, o.Zoom) and not o.Mut then
			Kit.popOut(vf, { Shadow = 0.4 })
		end
		local function words(name, text, y, hh, color)
			local l = UITheme.label(t, { Name = name, Text = text, Color = color or C.White, ZIndex = z + 24, Stroke = 0.13 })
			Kit.place(l, 0.5, y, 0.92, hh)
			return l
		end
		words("PetName", o.Name, if o.Under then 0.62 else 0.65, if o.Under then 0.14 else 0.16)
		if o.Under then
			words("Rarity", o.Under, 0.735, 0.105, o.Color)
		end
		tiles[o.Id] = words("Chance", "", 0.88, 0.17)
		if not calm() then -- it comes up into its place, one after the other
			t.Position = home + UDim2.fromScale(0, 0.1)
			TweenService:Create(t, TweenInfo.new(0.26, Enum.EasingStyle.Back), { Position = home }):Play()
		end
	end

	local function clear()
		for _, s in scenes do
			s.Destroy()
		end
		table.clear(scenes)
		table.clear(tiles)
		grid:ClearAllChildren()
	end

	-- the chances of the luck he looks at, against the ones he has: green = likelier, red = less likely
	numbers = function(now, with)
		for id, l in tiles do
			local a, b = now[tab][id] or 0, with[tab][id] or 0
			l.Text = LuckMath.FormatChance(b)
			l.TextColor3 = if math.abs(a - b) < 1e-12 then GOLD elseif b > a then MORE else LESS
		end
	end

	draw = function()
		if not res then
			return
		end
		local look
		for _, x in modes(res) do
			look = if x.Key == mode or not look then x else look
		end
		local now, with = chances(zone, res, { Add = 0 }), chances(zone, res, look)
		-- the cards, the commonest first; the same ones stay and only their numbers change
		local list = {}
		if tab == "Info" then
			list = info(res, zone)
		else
			local hero -- the section's rarest pet shows the sizes and the looks
			for id, c in now.Pets do
				hero = if not hero or c < now.Pets[hero] or c == now.Pets[hero] and id < hero then id else hero
			end
			for id in with[tab] do
				table.insert(list, { Id = id, At = now[tab][id] or 0 })
			end
			for i, id in PetsConfig.SizeOrder do
				for _, o in if tab == "Sizes" then list else {} do
					if o.Id == id then
						o.Rank, o.Name, o.Species, o.Pair = i, id, hero, PetsConfig.Sizes[id].Pair
						o.Pair = { UITheme.shade(o.Pair[2], 0.1), UITheme.shade(o.Pair[2], -0.4) }
						o.Zoom = 2 - 1.2 * (i - 1) / (#PetsConfig.SizeOrder - 1)
					end
				end
			end
			for _, o in list do
				if tab == "Pets" then
					local def = PetsConfig.Get(o.Id)
					o.Species, o.Name, o.Rarity, o.Under, o.Color = o.Id, def.Name, def.Rarity, string.upper(def.Rarity), Kit.rarityColor(def.Rarity):Lerp(C.White, 0.35)
				elseif tab == "Looks" then
					local mut = PetsConfig.Mutations[o.Id]
					local color = if o.Id ~= "None" and mut and mut.Color then mut.Color else Color3.fromRGB(120, 150, 200)
					o.Species, o.Mut, o.Name = hero, o.Id, if o.Id == "None" then "No effect" else PetsConfig.MutLabel(o.Id)
					o.Pair = { UITheme.shade(color, 0.15), UITheme.shade(color, -0.45) }
				end
			end
			table.sort(list, function(a, b)
				if a.Rank then
					return a.Rank < b.Rank
				elseif a.At ~= b.At then
					return a.At > b.At
				end
				return a.Id < b.Id
			end)
		end
		local key = { tab, zone }
		for _, o in list do
			table.insert(key, o.Id or o[2])
		end
		key = table.concat(key, "|")
		if key == picked then
			numbers(now, with)
			return
		end
		picked = key
		build += 1
		local mine = build
		clear()
		if tab == "Info" then
			local rh = math.min(gh / #list, 0.17 * h)
			for i, r in list do
				local row = UITheme.frame(grid, { Name = "Row" .. i, Color = INK, Transparency = 0.45, ZIndex = grid.ZIndex + 1 })
				Kit.place(row, 0.5, ((gh - rh * #list) / 2 + (i - 0.5) * rh) / gh, 0.98, 0.86 * rh / gh)
				UITheme.corner(row, 0.24)
				local side = 0.8 * 0.86 * rh / (0.98 * (wide - 2 * m))
				UITheme.icon(row, r[1], { Name = "Icon", Size = UDim2.fromScale(side, 0.8), Position = UDim2.fromScale(0.012 + side / 2, 0.5), ZIndex = row.ZIndex + 1 })
				local x0 = 0.03 + side
				Kit.text(row, { Name = "Line", Text = r[2], XAlign = Enum.TextXAlignment.Left, Rect = { x0 + (0.985 - x0) / 2, 0.5, 0.985 - x0, if small then 0.86 else 0.6 }, Stroke = 0.12 })
			end
			return
		end
		task.spawn(function() -- one card a frame: a phone builds nine pets without a stop
			for i, o in list do
				if mine ~= build or not dim.Parent then
					return
				end
				tile(i, #list, o)
				numbers(now, with)
				task.wait()
			end
		end)
	end

	load = function()
		token += 1
		local mine = token
		where.Text = string.format("%d. %s", zone, ZonesConfig.Get(zone).ShortName)
		task.delay(if mine == 1 then 0 else 0.3, function() -- quick taps on the arrows ask once (GetDropRates: 4 a second)
			if token ~= mine or not dim.Parent then
				return
			end
			local remote = Kit.Remote("GetDropRates")
			local ok, got = pcall(function()
				return remote:InvokeServer("Zone" .. zone)
			end)
			if token ~= mine or not dim.Parent then
				return
			end
			res = if ok and type(got) == "table" and type(got.luck) == "number" then got else nil
			status.Visible = res == nil
			if res then
				luckRow()
				draw()
			else
				build += 1
				picked = nil
				clear()
				status.Text = "The odds could not be loaded. Close this and try again."
			end
		end)
	end
	load()
	-- a change of his luck, or a pass bought meanwhile, changes the list at once
	local links = {}
	for _, name in { "EffectiveLuck", "PassesOwned" } do
		table.insert(links, Players.LocalPlayer:GetAttributeChangedSignal(name):Connect(load))
	end
	table.insert(links, owner.Destroying:Connect(close))
	dim.Destroying:Connect(function()
		token += 1
		build += 1
		for _, l in links do
			l:Disconnect()
		end
		for _, s in scenes do
			s.Destroy()
		end
		table.clear(scenes)
		task.defer(gui.Destroy, gui)
	end)
	if not calm() then
		local home = box.Position
		box.Position = home + UDim2.fromScale(0, 0.26)
		TweenService:Create(box, TweenInfo.new(0.3, Enum.EasingStyle.Back), { Position = home }):Play()
	end
	return close
end

return OddsCard
