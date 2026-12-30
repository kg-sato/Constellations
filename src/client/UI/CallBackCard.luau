--!nocheck
-- CallBackCard (owner, 2026-12-27: "make sure theres a popup ui showing the user the pets they would get, make the Ui like a 3 split
-- showing each pets stats and rarity and odds/ 1 in x. Have animations for both background, pet, aswell as the rampup for odds"):
-- what the button CALL THEM BACK! opens. One column for each pet of the landing: its rarity's moving world, the pet itself, alive,
-- its name, rarity, what it earns and gives, and its odds counting up. Below: the price and the time that is left.
--   CallBackCard.Open({ Pets = the server's three, Zone, Until = os.clock() of the last moment, Buy = fn, OnClose = fn }) -> card
--   card.Close()
-- Its own ScreenGui, and UIModalOpen while it stands there, like a window: the HUD, the notices and the hub's films know that.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local UI = script.Parent
local Kit = require(UI:WaitForChild("ScreenKit"))
local TierScene = require(UI:WaitForChild("TierScene"))
local OddsCount = require(UI:WaitForChild("OddsCount"))
local PetCard = require(UI:WaitForChild("PetCard"))
local ScreenManager = require(UI:WaitForChild("ScreenManager"))

local CallBackCard = {}

local C = UITheme.Colors
local PAIR = { Color3.fromHex("#FFB648"), Color3.fromHex("#FF4F8B") } -- the Shop's Save All 3 card and the button
local INK = Color3.fromRGB(40, 12, 40)
local ODDS = Color3.fromRGB(252, 228, 84)
local MONEY = Color3.fromRGB(142, 255, 122)
local CORNER = 0.1
-- the one thing an equipped pet of each kind is best at, as the Pets window names it
local GIVES = {
	Stardust = { "icon_cash_bag", "StardustPct", "Money" },
	WingPower = { "icon_wingpower", "WingPowerPct", "Training" },
	Speed = { "icon_bolt", "SpeedPct", "Speed" },
	Luck = { "icon_luck", "Luck", "Luck" },
}

local function calm()
	return UITheme.Motion ~= nil and UITheme.Motion.reduced == true
end

-- how long a pet's odds climb: the rarer, the longer
local function climb(n)
	return math.clamp(0.7 + 0.36 * math.log10(math.max(n, 1)), 0.9, 2.8)
end

-- one pet's column on `tile`, cw x ch px. Returns { Start(), Stop() }
local function column(tile, pet, cw, ch, mine, flat) -- flat = the pet as its picture (Kit.petAlive), else the live model
	local w = PetCard.Words(pet)
	local def = PetsConfig.Get(tostring(pet.SpeciesId or ""))
	local z = tile.ZIndex
	UITheme.shadow(tile, { Alpha = 0.45 })
	local face = Kit.tsrTile(tile, w.Rarity, { Corner = CORNER, Bezel = 0.03, Rays = 0, Glow = 0, EdgeShare = 0.0034 })
	local view = math.min(cw * 1.2, ch * 0.7) -- the pet's square: its feet stand at 85 % of it, just over its name
	local mid = 0.345
	local scene = TierScene.Mount(face.Face, w.Rarity, { Species = w.Id, Group = true, First = false, Corner = CORNER, Level = 2, Focus = Vector2.new(0.5, mid), ZIndex = z + 2 })
	local veil = UITheme.frame(face.Face, { Name = "Veil", Color = face.Tone.Edge, ZIndex = z + 16 })
	UITheme.corner(veil, CORNER)
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.44, 1), NumberSequenceKeypoint.new(0.62, 0.42), NumberSequenceKeypoint.new(1, 0.16) })
	g.Parent = veil

	-- the pet, alive: it drops in and says hello (Pets/PetMenuLife, Kit.petAlive)
	local k = if flat then 0.86 else 1 -- a picture has no room round the pet
	local vf = Kit.viewport(tile, "Pet", { 0.5, mid, k * view / cw, k * view / ch }, z + 20)
	Kit.popOut(vf, { Shadow = 0.5 })
	local stopPet = nil

	-- the words, one under the other in the lower part
	local rows = if w.OneIn then { { "Name", 1.35 }, { "Tier", 0.95 }, { "Odds", 1.45 }, { "Stats", 1.05 } } else { { "Name", 1.5 }, { "Tier", 1.05 }, { "Stats", 1.25 } } -- one that is only sold has no odds
	local sum, y = 0, if w.OneIn then 0.62 else 0.68
	for _, r in rows do
		sum += r[2]
	end
	local unit = (0.965 - y) / sum
	local at = {}
	for _, r in rows do
		at[r[1]] = { 0.5, y + r[2] * unit / 2, 0.92, r[2] * unit * 0.94 }
		y += r[2] * unit
	end
	local function words(name, text, key, stroke)
		local l = UITheme.label(tile, { Name = name, ZIndex = z + 24, Stroke = stroke, Glow = key == "Name" })
		l.RichText = true
		l.Text = text
		Kit.place(l, table.unpack(at[key]))
		return l
	end
	words("PetName", w.Name, "Name", 0.13)
	words("Rarity", w.Tier .. (if w.Bonus ~= "" then "  " .. w.Bonus else ""), "Tier", 0.12)
	local line = nil
	if w.OneIn then
		local r = at.Odds
		line = OddsCount.New(tile, { Name = "Odds", ZIndex = z + 24, Stroke = 0.12, Swell = 1.18, Position = UDim2.fromScale(r[1], r[2]), Size = UDim2.fromScale(r[3], r[4]) })
		line.Color(ODDS)
		if calm() then
			line.Show(w.OneIn)
		else
			line.Alpha(1)
		end
	end
	-- its stats: what it earns in the pen, and what it gives when it flies with him
	local stats = {}
	local function chip(x, w, icon, text, color)
		local r = at.Stats
		local wide, high = w * cw, r[4] * ch
		local c = UITheme.frame(tile, { Name = "Stat", Color = INK, Transparency = 0.45, ZIndex = z + 22, Position = UDim2.fromScale(x, r[2]), Size = UDim2.fromScale(w, r[4]) })
		UITheme.corner(c, 0.5)
		local side = 1.12 * high / wide -- the icon's share of the chip
		UITheme.icon(c, icon, { Name = "Icon", Size = UDim2.fromScale(side, 1.12), Position = UDim2.fromScale(0.02 + side / 2, 0.5), ZIndex = z + 24 })
		local l = UITheme.label(c, { Name = "Value", Text = text, Color = color, Stroke = 0.12, ZIndex = z + 24 })
		Kit.place(l, 0.03 + side + (0.93 - side) / 2, 0.5, 0.93 - side, 0.86)
		table.insert(stats, l)
		return l
	end
	local found = 0 -- the index's own bonus on what a pet earns, as the Pets window counts it
	for _ in Kit.Profile().UnlockedIndexIds or {} do
		found += 1
	end
	local own = { SpeciesId = pet.SpeciesId, SizeTier = pet.SizeTier, MutMod = pet.MutMod }
	local earns = Kit.PetIncome(own, found)
	local sold = def and def.Exclusive
	local money = chip(if sold then 0.5 else 0.245, if sold then 0.62 else 0.41, "icon_cash", "$" .. UITheme.fmtShort(earns) .. "/s", MONEY)
	local gives = def and not sold and GIVES[def.Role]
	if gives then
		local v = PetsConfig.EquipStatsFor(def.Id, pet.SizeTier, pet.MutMod)[gives[2]]
		chip(0.72, 0.48, gives[1], if gives[2] == "Luck" then string.format("+%s Luck", tostring(math.round(v * 100) / 100)) else string.format("+%d%% %s", math.round(v), gives[3]), C.White)
	end

	local tag = nil
	if mine or w.New then
		tag = Kit.tsrPill(tile, { Name = if mine then "Mine" else "New", Kind = if mine then "Lime" else "Pink", Text = if mine then "SAVED" else "NEW!", ZIndex = z + 26, Corner = 0.3, TextStroke = 0.12, Caps = true })
		Kit.place(tag, if mine then 0.24 else 0.84, 0.075, if mine then 0.4 else 0.28, 0.115)
		tag.Rotation = if mine then -5 else 7
	end

	local col = {}
	function col.Start(loudest) -- loudest: the one whose climb is heard
		if w.Id then
			if flat then
				Kit.petAlive(vf, w.Id, pet.SizeTier, pet.MutMod, 0.5 + 0.35 / k)
			else
				stopPet = Kit.petPreview(vf, w.Id, pet.SizeTier, pet.MutMod)
			end
		end
		if calm() then
			return
		end
		UITheme.countTo(money, 0, earns, 0.8, { Prefix = "$", Suffix = "/s" })
		if not line then
			return
		end
		line.Alpha(0)
		local heard = 0
		line.Count(w.OneIn, climb(w.OneIn), function(i, all)
			if i >= all then
				Kit.Sfx(if loudest then "RevealPop" else "UIClick")
				local pv = Kit.PV()
				if pv and pv.PreviewReact then
					pv.PreviewReact(vf, "hello") -- it is pleased with its number
				end
				if tag then
					UITheme.wiggle(tag, { deg = 10, base = tag.Rotation })
				end
				if w.Rar.Tier >= 4 then
					Kit.feathers(tile, UDim2.fromScale(0.5, 0.78), w.Rar.Color, 8, z + 28)
				end
			elseif loudest and os.clock() - heard > 0.06 then
				heard = os.clock()
				Kit.Sfx("TimingTick")
			end
		end)
	end
	function col.Stop()
		if stopPet then
			pcall(stopPet)
		end
		if line then
			line.Stop()
		end
		scene.Destroy()
	end
	col.OneIn = w.OneIn or 0
	return col
end

CallBackCard.Column = column -- UI/PetInfo stands a pet in one too

function CallBackCard.Open(o)
	local lp = Players.LocalPlayer
	local gui = UITheme.screenGui(lp:WaitForChild("PlayerGui"), "CallBackUI", 41) -- over the windows' own layer (40)
	local body = UITheme.frame(gui, { Name = "Body", Transparency = 1 })
	local W, H = gui.AbsoluteSize.X, gui.AbsoluteSize.Y
	local small = H < 480
	-- as large as the Pets window (owner, 2026-12-27: "Make it wider make sure the bottom doesnt overlap", "a little taller like the pets menu")
	local h = if small then 0.97 * H else math.min(0.9 * H, 0.66 * W)
	local wide = math.min((if small then 0.97 else 0.93) * W, (if small then 2.9 else 1.95) * h)
	local box = Kit.overlay(body, { Name = "CallBackCard", W = wide / W / 1.04, H = h / H / 1.04 })
	local function rect(x, y, w, hh)
		return { (x + w / 2) / wide, (y + hh / 2) / h, w / wide, hh / h }
	end
	-- the box is the button grown large: its colours, its drifting paws, its rays
	box.UIGradient.Color = Kit.slabSeq(PAIR)
	Kit.ownEdge(box, PAIR)
	local art = Kit.artLayer(box, 0.04)
	Kit.featherTile(art, wide, h, (if small then 0.24 else 0.13) * h, "pat_paw", 0.8)

	local card, cols, link = {}, {}, nil
	local open = true
	function card.Close()
		if not open then
			return
		end
		open = false
		if link then
			link:Disconnect()
		end
		for _, c in cols do
			c.Stop()
		end
		lp:SetAttribute("UIModalOpen", ScreenManager.IsOpen() == true)
		gui:Destroy()
		if o.OnClose then
			o.OnClose()
		end
	end
	card.Gui = gui

	-- the head: what this is, and the X
	local m = (if small then 0.026 else 0.024) * h
	local bar = math.max((if small then 0.13 else 0.1) * h, 38)
	local foot = math.max((if small then 0.16 else 0.12) * h, 46)
	Kit.text(box, { Name = "Title", Text = "CALL THEM BACK!", Rect = rect(2 * m + bar, m + 0.04 * bar, wide - 4 * m - 2 * bar, 0.92 * bar), Stroke = 0.13 }):SetAttribute("SculptGlow", true)
	local x = Kit.button(box, { Name = "Close", Text = "X", Kind = "Red", TSR = true, Rect = rect(wide - m - bar, m, bar, bar), OnActivated = card.Close })
	local least = Instance.new("UISizeConstraint")
	least.MinSize = Vector2.new(44, 40)
	least.Parent = x

	-- the three columns
	local top = 2 * m + bar
	local ch = h - top - foot - 2 * m
	local n = math.max(1, #o.Pets)
	local cw = (wide - (n + 1) * m * 1.3) / n
	local tiles, rarest = {}, 1
	for i, pet in o.Pets do
		local tile = UITheme.frame(box, { Name = "Pet" .. i, Color = C.White, ZIndex = box.ZIndex + 3 })
		Kit.place(tile, table.unpack(rect(m * 1.3 + (i - 1) * (cw + m * 1.3), top, cw, ch)))
		tiles[i] = tile
		cols[i] = column(tile, pet, cw, ch, pet.Saved == true, true)
		if cols[i].OneIn > cols[rarest].OneIn then
			rarest = i
		end
	end

	-- the foot: the price, the time left
	local fy = h - m - foot
	local bw = math.min(0.44 * wide, 5.2 * foot)
	local pw, ph = 2.4 * foot, 0.72 * foot
	local x0 = (wide - bw - 2 * m - pw) / 2
	local buy = Kit.button(box, { Name = "Buy", Text = "SAVE ALL 3  " .. utf8.char(0xE002), Kind = "LimeTSR", TSR = true, Rect = rect(x0, fy, bw, foot), OnActivated = o.Buy })
	UITheme.shine(buy, { Alpha = 0.4 })
	Kit.ProductPrice("SaveAllThree", function(robux)
		local l = buy:FindFirstChild("Label")
		if l then
			l.Text = `SAVE ALL 3  {utf8.char(0xE002)} {robux}`
		end
	end)
	local clock = UITheme.frame(box, { Name = "Time", Color = INK, Transparency = 0.45, ZIndex = box.ZIndex + 4 })
	Kit.place(clock, table.unpack(rect(x0 + bw + 2 * m, fy + (foot - ph) / 2, pw, ph)))
	UITheme.corner(clock, 0.5)
	UITheme.icon(clock, "icon_timer", { Name = "Icon", Size = UDim2.fromScale(1.1 * ph / pw, 1.1), Position = UDim2.fromScale(0.04 + 0.55 * ph / pw, 0.5), ZIndex = clock.ZIndex + 2 })
	local left = UITheme.label(clock, { Name = "Left", Text = "", ZIndex = clock.ZIndex + 2, Stroke = 0.12 })
	Kit.place(left, 0.5 + 0.5 * ph / pw, 0.5, 0.86 - ph / pw, 0.8)

	lp:SetAttribute("UIModalOpen", true)
	link = RunService.Heartbeat:Connect(function()
		local s = o.Until - os.clock()
		if s <= 0 or lp:GetAttribute("ActiveState") ~= "Hub" then
			card.Close()
			return
		end
		local text = math.ceil(s) .. "s"
		if left.Text ~= text then
			left.Text = text
			left.TextColor3 = if s <= 10 then Color3.fromRGB(255, 120, 110) else C.White
		end
	end)

	local function start(i)
		if open then
			cols[i].Start(i == rarest)
		end
	end
	if calm() then
		for i in cols do
			start(i)
		end
		return card
	end
	-- it comes up from below, then the pets one after the other; each one's odds climb once it stands
	local home = box.Position
	box.Position = home + UDim2.fromScale(0, 0.26)
	TweenService:Create(box, TweenInfo.new(0.34, Enum.EasingStyle.Back), { Position = home }):Play()
	for i, tile in tiles do
		local to = tile.Position
		tile.Visible = false
		task.delay(0.14 + 0.13 * i, function()
			if not open then
				return
			end
			tile.Visible = true
			tile.Position = to + UDim2.fromScale(0.18, 0)
			TweenService:Create(tile, TweenInfo.new(0.34, Enum.EasingStyle.Back), { Position = to }):Play()
			Kit.Sfx("UIClick")
			task.delay(0.2, start, i)
		end)
	end
	return card
end

return CallBackCard
