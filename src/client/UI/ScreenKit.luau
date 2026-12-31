--!nocheck
-- UI LOCK (2026-12-17, References/H_Lobby_UI_Lock/LOCK_GUIDE.md section 1). Do not change this look without the owner.
--   Every window: charcoal rows and wells with a thin light rim (Kit.card), bright top-lit rarity and offer cards with a
--   crisp thin outline, tabs as pills INSIDE the header band (Kit.headTabs), lime / gold / red candy buttons.
--   Gone for good: header-hued interiors, dot / star / stud tiles, inner shades, tabs beside the window, bare icon buttons.
-- ScreenKit (S5, Wave 2): shared builders for the ScreenManager modals (Wing Shop, Index, Pets, Auto-Delete, Odds,
-- Daily, Shop, Settings). Everything is Scale-only with centred anchors (UIValidate-clean by construction).
-- Layout rule: screens place children in fractions of the modal body; every tap target is at least d.T of the body
-- height (46 px on touch, from ScreenManager api.Dims). Candy buttons live in holder frames and are never resized
-- (UIMotion press feedback remembers the size a button was created with).
-- Pet pictures (since 2026-12-29): drawn pictures of the pets (Kit.petPicture, Pets/PetPicture), and only without one a still model;
-- the big inspection / wing previews use the rotating CreateViewportPreview / CreateWingPreview. Without
-- PetVisualController every picture falls back to a rarity-coloured tile with a glyph.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local RunService = game:GetService("RunService")
local MarketplaceService = game:GetService("MarketplaceService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local Sculpt = require(Shared.UI:WaitForChild("Sculpt"))
local WindowScene = require(script.Parent:WaitForChild("WindowScene"))
local TierArt = require(script.Parent:WaitForChild("TierArt"))
local CloudCover = require(script.Parent:WaitForChild("CloudCover"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local WingMotion = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("WingMotion"))
local WingRig = require(script.Parent.Parent.Flight:WaitForChild("WingRig"))
local PetPicture = require(script.Parent.Parent:WaitForChild("Pets"):WaitForChild("PetPicture"))

local Kit = {}

local CENTER = Vector2.new(0.5, 0.5)
local C = UITheme.Colors
Kit.CENTER = CENTER

-- Robux prices as Roblox has them for this player (they differ by country), kept for the session
Kit.Prices = {} -- "Pass:<id>" / "Product:<id>"
function Kit.FetchPrice(kind, id, onPrice)
	local key = kind .. ":" .. id
	if Kit.Prices[key] then
		onPrice(Kit.Prices[key])
		return
	end
	task.spawn(function()
		local infoType = if kind == "Pass" then Enum.InfoType.GamePass else Enum.InfoType.Product
		local ok, info = pcall(function()
			return MarketplaceService:GetProductInfoAsync(id, infoType)
		end)
		if not ok then
			ok, info = pcall(function()
				return MarketplaceService:GetProductInfo(id, infoType)
			end)
		end
		local price = if ok and type(info) == "table" then tonumber(info.PriceInRobux) else nil
		if price then
			Kit.Prices[key] = price
			onPrice(price)
		end
	end)
end

-- a product's price on a button outside the Shop: onPrice gets ShopConfig's at once and Roblox's when it has come
function Kit.ProductPrice(key, onPrice)
	for _, def in ShopConfig.Products do
		if def.Key == key then
			onPrice(def.PriceRobux)
			if def.Id ~= 0 then
				Kit.FetchPrice("Product", def.Id, onPrice)
			end
		end
	end
end

local ctxRef = nil
local hooks = {}

-- ctx = ClientBootstrap ctx; h = { HubAction = fn(action, payload), Open = fn(name, args), Toast = fn(kind, data) }
function Kit.Setup(ctx, h)
	ctxRef = ctx
	hooks = h or {}
end

function Kit.HubAction(action, payload)
	if hooks.HubAction then
		hooks.HubAction(action, payload)
	end
end

function Kit.Open(name, args)
	if hooks.Open then
		hooks.Open(name, args)
	end
end

function Kit.Toast(kind, data)
	if hooks.Toast then
		hooks.Toast(kind, data)
	end
end

function Kit.Profile()
	return (ctxRef and ctxRef.State and ctxRef.State.Profile) or {}
end

function Kit.Attr(name)
	local lp = Players.LocalPlayer
	return lp and lp:GetAttribute(name)
end

function Kit.Num(name, default)
	local v = tonumber(Kit.Attr(name))
	if v == nil or v ~= v then
		return default or 0
	end
	return v
end

-- client mirror of the server station checks (XZ distance to a WorldConfig.Hub point, 5 % stricter so a "yes" here
-- is a yes on the server). Used to explain "walk there" locally instead of sending a request that must fail.
function Kit.near(pos)
	local hub = WorldConfig.Hub
	if typeof(pos) ~= "Vector3" or type(hub) ~= "table" or not hub.StationRadius then
		return true -- no world data: let the server decide
	end
	local char = Players.LocalPlayer.Character
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	if not hrp then
		return false
	end
	local dx, dz = hrp.Position.X - pos.X, hrp.Position.Z - pos.Z
	return dx * dx + dz * dz <= (hub.StationRadius * 0.95) ^ 2
end

function Kit.Hub()
	return WorldConfig.Hub or {}
end

function Kit.State()
	return ctxRef and ctxRef.State
end

function Kit.Remote(name)
	local ok, r = pcall(function()
		return ctxRef.Remotes.Get(name)
	end)
	return if ok then r else nil
end

-- Wing Power a second while Flap Training, as HubServer's tick pays it (without the 2x pass)
function Kit.trainRate()
	local wing = WingsConfig.List[math.clamp(Kit.Num("EquippedWingTier", 1), 1, #WingsConfig.List)]
	return (ShopConfig.LadderValue("Training", Kit.Profile().Levels)) * wing.WingPowerMult
end

-- 2026-12-31: how far (studs) a pair of wings flies him with every stat of the training at `level`, his own speed bonuses counted (the Index, the pet that
-- flies along), exactly as the launch card counts it (FlightClient updateDestination): "Lands in" there and "Next" in the training never disagree
function Kit.Flies(tier, level)
	local pct, species, lp = Kit.Num("SpeedPctBonus", 0), Players.LocalPlayer:GetAttribute("EquippedPetSpecies"), Players.LocalPlayer
	if type(species) == "string" and species ~= "" then
		local ok, st = pcall(PetsConfig.EquipStatsFor, species, lp:GetAttribute("EquippedPetScale"), lp:GetAttribute("EquippedPetMut"))
		if ok and type(st) == "table" then
			pct += tonumber(st.SpeedPct) or 0
		end
	end
	return (select(2, LuckMath.FlightBudget(tier, 1, "Good", { WingSize = level, TopSpeed = level, Glide = level }, pct)))
end

-- An upgrade as every place shows it: the Sky Tree, the pen's sign and the offer card (2026-12-31; owner: "improve the skill tree and training
-- upgrades to make more sense, be more streamline, and easy to understand"). One name, one picture, one short line, and what it changes in the
-- number the player knows from the game: the money his pen earns, the Wing Power of one coin, the luck beside the clover, the pets that fit into
-- his bag and his pen. Only the words: every value stays ShopConfig's.
-- now, after = values of the upgrade's ladder (after nil: only what he has). Returns { Name, Icon, Line, Now, After, Full = his bag is full,
-- Count(k) = the words k (0 .. 1) of the way from Now to After }
local LINES = {
	Income = "Your pets make more money",
	Training = "Every coin gives more Wing Power",
	Luck = "You find rarer pets",
	Bag = "You can carry more pets",
	Space = "One more pet in your pen",
}
function Kit.Upgrade(key, now, after)
	local l, own = ShopConfig.LadderByKey[key], ShopConfig.LadderValue(key, Kit.Profile().Levels)
	local money, luck = Kit.Num("PenPerSec"), Kit.Num("LuckShown")
	local function say(v)
		if key == "Income" and money > 0 then
			return "$" .. UITheme.fmtShort(money * v / own) .. "/s"
		elseif key == "Training" then
			local wing = WingsConfig.List[math.clamp(Kit.Num("EquippedWingTier", 1), 1, #WingsConfig.List)]
			local n = v * wing.WingPowerMult * ShopConfig.Training.FlapPay
			return "+" .. (if n < 9.95 then (string.gsub(string.format("%.1f", n), "%.0$", "")) else UITheme.fmtShort(n))
		elseif key == "Luck" and luck > 0 then
			local x = luck * ShopConfig.CharmX(v) / ShopConfig.CharmX(own)
			return "x" .. (if x < 10 then (string.gsub(string.format("%.2f", x), "%.?0+$", "")) else UITheme.fmtShort(math.floor(x + 1e-6)))
		elseif key == "Space" then
			return tostring(math.min(math.floor(Kit.Num("MaxPedestals", 4) + v - own + 0.5), WorldConfig.PEDESTALS_PER_PLOT))
		end
		return ShopConfig.LadderText(key, if key == "Bag" then math.floor(v + 0.5) else v)
	end
	if after and say(now) == say(after) then -- (a pen of so little money that a level changes no whole dollar)
		say = function(v)
			return ShopConfig.LadderText(key, v)
		end
	end
	local full = key == "Bag" and Kit.Num("PetCount") >= Kit.Num("BagCapacity", math.huge)
	return {
		Name = l.Name, Icon = l.Icon, Line = if full then "Your bag is full!" else LINES[key] or "", Full = full,
		Now = say(now), After = after and say(after),
		Count = function(k)
			return say(now + ((after or now) - now) * k)
		end,
	}
end

-- Day 15: where the local player trains, the ring by the pinwheel in their own pen (nil before a plot is assigned)
function Kit.trainSpot()
	local plot = Kit.Num("AssignedPlotIndex", 0)
	return if WorldConfig.Plots[plot] then WorldConfig.TrainSpot(plot).Position else nil
end

-- Day 9: teleport to a hub station ("WingShop", or Day 15 "Train" = the own training ring) behind the block clouds, then run after() once the
-- character stands there. The server checks and moves; a refusal shows its usual toast.
local going = false
function Kit.goTo(station, after)
	local st, lp = Kit.State(), Players.LocalPlayer
	local pos = if station == "Train" then Kit.trainSpot() else Kit.Hub()[station]
	if going or not st or typeof(pos) ~= "Vector3" then
		return
	end
	if Kit.near(pos) then
		if after then
			after()
		end
		return
	end
	going = true
	local reply = nil
	local conn = st.Signals.HubActionResult:Connect(function(action, ok)
		if action == "TeleportTo" then
			reply = ok == true
		end
	end)
	task.spawn(function()
		CloudCover.Close(0.35)
		Kit.HubAction("TeleportTo", { Station = station })
		local t0 = os.clock()
		while os.clock() - t0 < 1.5 and reply ~= false and not (reply and Kit.near(pos)) do
			task.wait()
		end
		conn:Disconnect()
		local root = lp.Character and lp.Character:FindFirstChild("HumanoidRootPart")
		local there = reply == true and Kit.near(pos)
		if there and root then -- look at the station too: the default camera keeps the turn it is given
			local dir = (pos - root.Position) * Vector3.new(1, 0, 1)
			if dir.Magnitude > 0.1 then
				workspace.CurrentCamera.CFrame = CFrame.lookAt(root.Position - dir.Unit * 13 + Vector3.new(0, 6, 0), root.Position + Vector3.new(0, 2, 0))
			end
		end
		task.spawn(CloudCover.Open, 0.6)
		going = false
		if there and after then
			after()
		end
	end)
end

local function pv()
	local m = ctxRef and ctxRef.Get and ctxRef.Get("PetVisualController")
	return if type(m) == "table" then m else nil
end
Kit.PV = pv

function Kit.Sfx(key)
	local st = Kit.State()
	if st then
		st.PlaySfx(key)
	end
end

---------------------------------------------------------------------------------------------------------- lifetime
-- connection bag for one open screen: add(conn) / add(fn) (called on clear) ; clear()
function Kit.bag()
	local list = {}
	local b = {}
	function b.add(x)
		table.insert(list, x)
		return x
	end
	function b.clear()
		for i = #list, 1, -1 do
			local x = list[i]
			if type(x) == "function" then
				pcall(x)
			elseif x then
				pcall(function()
					x:Disconnect()
				end)
			end
		end
		table.clear(list)
	end
	return b
end

-- run fn whenever any of the profile keys or LocalPlayer attributes change (coalesced to once per frame)
function Kit.watch(bag, keys, attrs, fn)
	local queued = false
	local function kick()
		if queued then
			return
		end
		queued = true
		task.defer(function()
			queued = false
			local ok, err = pcall(fn)
			if not ok then
				warn("[ScreenKit] refresh failed: " .. tostring(err))
			end
		end)
	end
	local st = Kit.State()
	if st and keys then
		local want = {}
		for _, k in keys do
			want[k] = true
		end
		bag.add(st.Signals.ProfileChanged:Connect(function(changed)
			if type(changed) ~= "table" then
				kick()
				return
			end
			for _, k in changed do
				if want[k] then
					kick()
					return
				end
			end
		end))
	end
	local lp = Players.LocalPlayer
	if lp and attrs then
		for _, a in attrs do
			bag.add(lp:GetAttributeChangedSignal(a):Connect(kick))
		end
	end
	return kick
end

---------------------------------------------------------------------------------------------------------- layout
function Kit.place(gui, x, y, w, h)
	gui.Position = UDim2.fromScale(x, y)
	gui.Size = UDim2.fromScale(w, h)
end

-- smallest tap height as a fraction of a container that is fracOfBody of the body height
function Kit.tap(d, frac, fracOfBody)
	return math.max(frac, d.T / (fracOfBody or 1))
end

-- transparent container. rect = { x, y, w, h } centre + size in parent fractions
function Kit.box(parent, name, rect, z)
	local f = UITheme.frame(parent, { Name = name, Transparency = 1, ZIndex = z or (parent.ZIndex + 1) })
	if rect then
		Kit.place(f, rect[1], rect[2], rect[3], rect[4])
	end
	return f
end

-- Day 25 (the slab look): a well sinks into its slab: a soft shade inside its edge, under everything put on it
local function sink(gui)
	local s = UITheme.innerShade(gui, 0.4, 0.16)
	if s then
		s.ZIndex = 0
	end
end

-- rounded sub-card. o: Name, Rect, Tone, Color, Corner, ZIndex, LayoutOrder. Tones: a bright face ("Silver", "Lime",
-- "Sky", "Purple", "Gold", "Pink", "Green"), "Row" (list rows, side cards) or "Well" (the tray behind a grid). An
-- explicit Color wins over Silver. It always has one UIGradient and one UIStroke (screens repaint both).
-- UI LOCK (TFA-02 / TFA-10): Row and Well are charcoal with a thin light rim on every screen (UITheme.Surface); a bright
-- face has a crisp thin black outline; both edges keep their pixel weight (UITheme.edge). The header-hued tints, the
-- star and stud tiles and the inner shade are gone: o.Accent, o.Stroke, o.Stud and o.Shade are accepted and do nothing.
function Kit.card(parent, o)
	o = o or {}
	local f = UITheme.frame(parent, { Name = o.Name or "Card", ZIndex = o.ZIndex or (parent.ZIndex + 1), LayoutOrder = o.LayoutOrder })
	if o.Rect then
		Kit.place(f, o.Rect[1], o.Rect[2], o.Rect[3], o.Rect[4])
	end
	local tone = o.Tone or (if o.Color then nil else "Silver")
	local dark = if tone == "Row" or tone == "Well" then UITheme.Surface[tone] else nil
	local g = UITheme.gradient(f, dark or (if tone then UITheme.Gradients["Card" .. tone] else { UITheme.shade(o.Color, 0.12), o.Color }), 90)
	UITheme.corner(f, o.Corner or 0.08)
	if dark and UITheme.Look.Depth then
		-- Day 25 (the slab look): a row stands up from the window with the top bevel, a well sinks in
		if tone == "Row" then
			g.Color = Kit.slabSeq(dark)
		else
			sink(f)
		end
		UITheme.outline(f, { Dark = UITheme.Look.Edge, LightAlpha = if tone == "Row" then 0.55 else 0 })
	elseif dark then
		UITheme.edge(f, 0.0011, 1, dark[3])
	else
		UITheme.edge(f, 0.002, 1.5, C.Black)
	end
	return f
end

-- The art behind a picture in a rarity cell. UI LOCK (TFA-12 / TFA-13): a soft light behind the model and a top sheen
-- on the clean rarity fill; the dot pattern and the dark inner shade are gone. Colour-free, so it suits every rarity
-- fill and survives a refill. Once per frame. o: Glow
function Kit.cellArt(gui, o)
	if gui:GetAttribute("CellArt") then
		return
	end
	gui:SetAttribute("CellArt", true)
	UITheme.glow(gui, UDim2.fromScale(0.5, 0.56), UDim2.fromScale(1.15, 1.15), nil, (o and o.Glow) or 0.32, gui.ZIndex)
	UITheme.gloss(gui, 0.14)
end

function Kit.text(parent, o)
	o = o or {}
	local l = UITheme.label(parent, { Name = o.Name or "Text", Text = o.Text or "", Color = o.Color, XAlign = o.XAlign, ZIndex = o.ZIndex or (parent.ZIndex + 2), Stroke = o.Stroke or 0.1, MaxText = o.MaxText, Body = o.Body, Caps = o.Caps })
	if o.Rect then
		Kit.place(l, o.Rect[1], o.Rect[2], o.Rect[3], o.Rect[4])
	end
	return l
end

---------------------------------------------------------------------------------------------------------- buttons
-- candy button inside a holder. o: Name, Text, Kind, Rect, OnActivated, Icon (UIAssetIds name), Fallback, ZIndex,
-- Corner, LayoutOrder, Tile (an icon button: the one dark glass square, see UITheme.candyButton), TSR (Day 24: Tap
-- Simulator REBORN's clean button, UITheme.TSRButton; Kit.setButton keeps it one). Returns (button, holder).
function Kit.button(parent, o)
	o = o or {}
	local holder = UITheme.frame(parent, { Name = (o.Name or "Button") .. "Holder", Transparency = 1, ZIndex = o.ZIndex or (parent.ZIndex + 1), LayoutOrder = o.LayoutOrder })
	if o.Rect then
		Kit.place(holder, o.Rect[1], o.Rect[2], o.Rect[3], o.Rect[4])
	end
	local b = UITheme.candyButton(holder, { Name = o.Name or "Button", Text = o.Text or "", Kind = o.Kind or "Lime", Size = UDim2.fromScale(1, 1), ZIndex = holder.ZIndex + 1, Corner = if o.Tile then nil else o.Corner or 0.26, Stroke = o.Stroke, TextStroke = o.TextStroke or 0.11, Tile = o.Tile, TSR = o.TSR, OnActivated = o.OnActivated })
	if o.Icon then
		Kit.buttonIcon(b, o.Icon, o.Fallback)
	end
	return b, holder
end

-- the whole card is the tap target: it lifts on hover and squashes on press (a spring on a UIScale)
function Kit.tapCard(card, onTap)
	local sc = Instance.new("UIScale")
	sc.Name = "HoverScale"
	sc.Parent = card
	local hit = Instance.new("TextButton")
	hit.Name, hit.Text, hit.AutoButtonColor, hit.BackgroundTransparency = "Hit", "", false, 1
	hit.AnchorPoint, hit.Position, hit.Size = CENTER, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1)
	hit.ZIndex = card.ZIndex + 40
	hit.Parent = card
	local function to(x, kick)
		if UITheme.spring then
			UITheme.spring.set(sc, x, kick)
		else
			sc.Scale = x
		end
	end
	hit.MouseEnter:Connect(function()
		if UserInputService.MouseEnabled then
			to(1.035)
		end
	end)
	hit.MouseLeave:Connect(function()
		to(1)
	end)
	hit.MouseButton1Down:Connect(function()
		to(0.96, -0.4)
	end)
	hit.MouseButton1Up:Connect(function()
		to(if UserInputService.MouseEnabled then 1.035 else 1)
	end)
	hit.Activated:Connect(onTap)
	return hit
end

-- put an icon on the left of a candy button (label moves right); IconAspect = button width / height
function Kit.buttonIcon(b, iconName, fallback, aspect)
	local old = b:FindFirstChild("BtnIcon")
	if old then
		old:Destroy()
	end
	local a = aspect or 3
	local iw = math.min(0.4, 0.95 / a)
	UITheme.icon(b, iconName, { Name = "BtnIcon", Size = UDim2.fromScale(iw, 0.86), Position = UDim2.fromScale(0.04 + iw / 2, UITheme.LABEL_Y), ZIndex = b.ZIndex + 4, Fallback = fallback })
	local l = b:FindFirstChild("Label")
	if l then
		l.Size = UDim2.fromScale(0.9 - iw - 0.04, 0.64)
		l.Position = UDim2.fromScale(0.04 + iw + (0.9 - iw - 0.04) / 2 + 0.02, UITheme.LABEL_Y)
	end
end

function Kit.clearButtonIcon(b)
	local old = b:FindFirstChild("BtnIcon")
	if old then
		old:Destroy()
		local l = b:FindFirstChild("Label")
		if l then
			l.Size = UDim2.fromScale(0.86, 0.66)
			l.Position = UDim2.fromScale(0.5, UITheme.LABEL_Y)
		end
	end
end

-- update a candy button: text, gradient kind and disabled state (nil leaves a field as it is)
function Kit.setButton(b, text, kind, disabled)
	if not b then
		return
	end
	local l = b:FindFirstChild("Label")
	if l and text ~= nil and l.Text ~= text then
		l.Text = text
	end
	if kind and b:GetAttribute("TSR") then
		if b:GetAttribute("Kind") ~= kind then
			UITheme.tsrPaint(b, kind)
		end
	elseif kind then
		local g = b:FindFirstChildOfClass("UIGradient")
		local pair = UITheme.Gradients[kind]
		if g and pair and b:GetAttribute("Kind") ~= kind then
			g.Color = UITheme.candySeq(pair)
			b:SetAttribute("Kind", kind)
		end
	end
	if disabled ~= nil then
		if UITheme.setDisabled then
			UITheme.setDisabled(b, disabled)
		else
			b.Interactable = not disabled
		end
	end
end

-- REF-185 tab switcher: a dark pill track with ghost tabs and one glowing lime active pill. names = { { Key, Text } },
-- rect on parent. Returns { Set(key), Buttons }. UI LOCK: the track is near-black and the idle tabs slate on every
-- screen (Day 13's header-hued track is gone). A window's own tabs go through Kit.headTabs.
function Kit.tabs(parent, names, rect, onSelect, z)
	local row = Kit.box(parent, "Tabs", rect, z)
	row.BackgroundTransparency = 0
	row.BackgroundColor3 = UITheme.Look.TabTrack
	UITheme.corner(row, 0.5)
	local ghost = "Ghost"
	UITheme.stroke(row, 0.04, if UITheme.Look.Depth then UITheme.Look.Edge else C.Black, Enum.ApplyStrokeMode.Border) -- Day 25: the slab look's edge
	if UITheme.Look.Depth then
		local s = UITheme.innerShade(row, 0.4, 0.16) -- a track sunk into the slab, as Kit.card's wells
		if s then
			s.ZIndex = 0
		end
	end
	local n = #names
	local t = { Buttons = {}, Current = nil }
	for i, it in names do
		local b = Kit.button(row, {
			Name = "Tab_" .. tostring(it.Key),
			Text = it.Text,
			Kind = ghost,
			Rect = { (i - 0.5) / n, 0.5, 1 / n - 0.02, 1 },
			Corner = 0.5,
			Stroke = 0.04,
			OnActivated = function()
				if t.Current ~= it.Key then
					t.Set(it.Key)
					onSelect(it.Key)
				end
			end,
		})
		t.Buttons[it.Key] = b
	end
	function t.Set(key)
		t.Current = key
		for k, b in t.Buttons do
			Kit.setButton(b, nil, if k == key then "Lime" else ghost)
		end
	end
	-- one text size for the row: each label scaled on its own, so on phones a short "PETS" came out twice the size of
	-- "BONUSES" beside it. Cap every label at the largest size the tightest label still fits.
	local queued = false
	local function evenText()
		queued = false
		local labels, size = {}, 100
		for _, b in t.Buttons do
			local l = b:FindFirstChild("Label")
			local c = l and l:FindFirstChildOfClass("UITextSizeConstraint")
			if c and l.AbsoluteSize.X > 1 and l.AbsoluteSize.Y > 1 then
				local base = c:GetAttribute("BaseMax") or c.MaxTextSize -- the label's own cap, kept across re-runs
				c:SetAttribute("BaseMax", base)
				size = math.min(size, base, math.floor(Sculpt.size(l.Text, l.AbsoluteSize.X, l.AbsoluteSize.Y)))
				table.insert(labels, c)
			end
		end
		for _, c in labels do
			c.MaxTextSize = math.max(c.MinTextSize, math.min(c:GetAttribute("BaseMax"), size))
		end
		Sculpt.now(row) -- the drawn letters do not follow the cap by themselves
	end
	row:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		if not queued then
			queued = true
			task.defer(evenText)
		end
	end)
	task.defer(evenText)
	return t
end

-- UI LOCK (TSR-02 / TSR-05): a window's tabs are pills INSIDE its header band, after the title and before the X; never
-- beside the window, never a row of the body. d = api.Dims. The row is still a child of the body, placed up over the
-- band (ScreenManager: the body starts 3 % of the window under the header and 3 % in from its left), so tools keep
-- finding Body.Tabs.Tab_<Key> (tools/screens_mid.py). A pill is 0.7 of the band, a full tap on touch, at most 3.2
-- times as wide as tall. share = the part of the free band the row may take (default all). Returns the tabs (Kit.tabs)
-- and the rect on the body that is left at their right, for a caption.
function Kit.headTabs(body, d, names, onSelect, share)
	-- Day 20: the tabs sit in the window's top bar after the title (ScreenManager's Dims.Tabs, in body px). Returns the
	-- tabs and the free rect after them (body shares) for a screen's own line of text.
	local t = d.Tabs
	local th = t.H
	local w = math.min(#names * 3.4 * th, t.W * (share or 1))
	local cx, cy = t.X0 + w / 2, t.CY
	local tabs = Kit.tabs(body, names, { cx / d.W, cy / d.H, w / d.W, th / d.H }, onSelect, body.ZIndex + 6)
	-- ScreenKit rects are centre positions as shares of the body from its top-left corner (cy < 0: above the body)
	local c0, c1 = t.X0 + w + 0.012 * d.PW, t.X0 + t.W
	return tabs, { (c0 + c1) / 2 / d.W, cy / d.H, math.max(c1 - c0, 1) / d.W, th * 0.86 / d.H }
end

---------------------------------------------------------------------------------------------------------- scrolling
-- vertical (default) or horizontal ScrollingFrame with an automatic canvas. o: Name, Rect, Horizontal, ZIndex
function Kit.scroll(parent, o)
	o = o or {}
	local s = Instance.new("ScrollingFrame")
	s.Name = o.Name or "Scroll"
	s.AnchorPoint = CENTER
	s.BackgroundTransparency = 1
	s.BorderSizePixel = 0
	s.ZIndex = o.ZIndex or (parent.ZIndex + 1)
	s.ScrollBarThickness = 6
	s.ScrollBarImageColor3 = C.White
	s.ScrollBarImageTransparency = 0.35
	s.Selectable = false
	if o.Horizontal then
		s.ScrollingDirection = Enum.ScrollingDirection.X
		s.AutomaticCanvasSize = Enum.AutomaticSize.X
		s.CanvasSize = UDim2.new() -- 0 = the window size; Scale would be measured against the parent (see Kit.cellGrid)
		s.HorizontalScrollBarInset = Enum.ScrollBarInset.ScrollBar
	else
		s.ScrollingDirection = Enum.ScrollingDirection.Y
		s.AutomaticCanvasSize = Enum.AutomaticSize.Y
		s.CanvasSize = UDim2.new() -- 0 = the window width; Scale 1 meant the parent's width and cut the right edge
		s.VerticalScrollBarInset = Enum.ScrollBarInset.ScrollBar
	end
	if o.Rect then
		Kit.place(s, o.Rect[1], o.Rect[2], o.Rect[3], o.Rect[4])
	end
	s.Parent = parent
	return s
end

-- fixed grid inside a vertical scroll, no layout objects: cells get Scale positions against an explicit CanvasSize,
-- so their size never depends on the automatic canvas (a UIGridLayout with Scale cells in an auto-sized canvas
-- shrinks them to fit). vw, vh = scroll size in px; aspect = cell w / h. Returns { Count(n), Place(gui, i) }:
-- call Count with the number of shown cells first, then Place each (1-based order).
function Kit.cellGrid(scroll, cols, aspect, vw, vh)
	scroll.AutomaticCanvasSize = Enum.AutomaticSize.None
	local cellH = math.max(1, vw - 6) / cols / aspect -- px (6 = scroll bar inset)
	local g = { CanvasH = vh }
	function g.Count(n)
		g.CanvasH = math.max(vh, math.max(1, math.ceil(n / cols)) * cellH)
		-- CanvasSize Scale is measured against the scroll's PARENT, not its window, so a Scale canvas came out wider
		-- than the window and cut the last column; X = 0 makes the canvas exactly the window width, Y is plain px
		scroll.CanvasSize = UDim2.new(0, 0, 0, g.CanvasH)
	end
	function g.Place(gui, i)
		local c, r = (i - 1) % cols, (i - 1) // cols
		gui.Position = UDim2.fromScale((c + 0.5) / cols, (r + 0.5) * cellH / g.CanvasH)
		gui.Size = UDim2.fromScale(1 / cols, cellH / g.CanvasH)
	end
	g.Count(0)
	return g
end

-- vertical or horizontal list (no padding: rows inset their own content)
-- Returns the layout and fit(), which sets the canvas to the list's measured length. The automatic canvas does not count rows whose
-- height comes from an aspect constraint (Kit.row): it stayed as long as the window, and the wheel, a drag and a swipe had nowhere to go
-- (owner, 2026-12-19: "You cant scroll in setitngs"; the Index, the Wing Shop and Frostfall had it too). A scroll that set its
-- AutomaticCanvasSize to None before has a canvas of its own and keeps it.
function Kit.list(scroll, horizontal)
	local l = Instance.new("UIListLayout")
	l.SortOrder = Enum.SortOrder.LayoutOrder
	l.FillDirection = if horizontal then Enum.FillDirection.Horizontal else Enum.FillDirection.Vertical
	l.HorizontalAlignment = if horizontal then Enum.HorizontalAlignment.Left else Enum.HorizontalAlignment.Center
	l.VerticalAlignment = if horizontal then Enum.VerticalAlignment.Center else Enum.VerticalAlignment.Top
	l.Padding = UDim.new(0, 0)
	l.Parent = scroll
	local function fit()
		local size = l.AbsoluteContentSize
		scroll.CanvasSize = if horizontal then UDim2.fromOffset(math.ceil(size.X), 0) else UDim2.fromOffset(0, math.ceil(size.Y))
	end
	if scroll.AutomaticCanvasSize ~= Enum.AutomaticSize.None then
		scroll.AutomaticCanvasSize = Enum.AutomaticSize.None
		l:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(fit)
		fit()
	end
	return l, fit
end

-- list row with a fixed aspect (w / h) and full canvas width; horizontal lists use height-dominant cells
function Kit.row(scroll, name, aspect, order, horizontal)
	local r = UITheme.frame(scroll, { Name = name, Transparency = 1, ZIndex = scroll.ZIndex + 1, LayoutOrder = order or 0 })
	r.Size = if horizontal then UDim2.fromScale(0.3, 1) else UDim2.fromScale(1, 1) -- the aspect sets the height (0.3 squeezed the rows of a short phone list)
	local a = UITheme.aspect(r, aspect)
	a.DominantAxis = if horizontal then Enum.DominantAxis.Height else Enum.DominantAxis.Width
	return r
end

---------------------------------------------------------------------------------------------------------- pets
function Kit.rarityColor(r)
	local def = PetsConfig.Rarities[r or ""]
	return if def then def.Color else C.CharcoalLight
end

function Kit.rarityTier(r)
	local def = PetsConfig.Rarities[r or ""]
	return if def then def.Rank or def.Tier else 0
end
-- an owned pet's place where pets are sorted by rarity: among the Starborn the one that earns more is the higher
function Kit.petRank(pet)
	local def = PetsConfig.Get(tostring(pet.SpeciesId or ""))
	return Kit.rarityTier(pet.Rarity) + 0.01 * (def and def.Earn or 0)
end

function Kit.sizeScale(sizeTier)
	local s = PetsConfig.Sizes[sizeTier or "Normal"]
	return if s then s.Scale else 1
end

-- Day 17: the rarity's card background (PetsConfig.Rarities[r].Bg, top to bottom, evenly spaced).
-- UI LOCK (TFA-12 / TFA-13, measured on the Uncommon, Rare and Epic tiles): the one rarity fill of tiles, cells and
-- cards is a bright tint lit from the top. Every Bg colour keeps its hue; a tile runs from saturation x0.42 at full
-- brightness to x0.6 at 0.93. deep (0 to 1, default 0) keeps more colour and less light for a big card that carries
-- white text; 1 is the Day 17 card.
-- vivid (Day 20, the Pets screen's TSR look): saturated and top-lit instead of the soft TFA pastel
function Kit.raritySeq(rarity, deep, vivid)
	local def = PetsConfig.Rarities[rarity or ""]
	local cols = if def and def.Bg then def.Bg else { Kit.rarityColor(rarity), Kit.rarityColor(rarity) }
	deep = math.clamp(deep or 0, 0, 1)
	local keys = {}
	for i, c in cols do
		local t = (i - 1) / (#cols - 1)
		local h, s = c:ToHSV()
		local sat = if vivid then math.min(1, s * (0.82 + 0.25 * t)) else s * (0.42 + 0.18 * t + deep * (0.27 - 0.13 * t))
		local val = if vivid then 1 - 0.3 * t - deep * 0.18 else 1 - 0.07 * t - deep * (0.36 + 0.29 * t)
		table.insert(keys, ColorSequenceKeypoint.new(t, Color3.fromHSV(h, sat, val)))
	end
	return ColorSequence.new(keys)
end

-- the rarity fill on a frame (Kit.raritySeq as a tile; the old third argument does nothing)
function Kit.rarityFill(gui, rarity)
	local g = UITheme.gradient(gui, { C.White, C.White }, 90)
	g.Color = Kit.raritySeq(rarity)
	return g
end

function Kit.viewport(parent, name, rect, z)
	local vf = Instance.new("ViewportFrame")
	vf.Name = name or "View"
	vf.AnchorPoint = CENTER
	vf.BackgroundTransparency = 1
	vf.BorderSizePixel = 0
	vf.ZIndex = z or (parent.ZIndex + 1)
	vf.Ambient = Color3.fromRGB(220, 220, 230)
	vf.LightColor = Color3.fromRGB(255, 255, 255)
	vf.LightDirection = Vector3.new(-0.5, -1, -0.7)
	if rect then
		Kit.place(vf, rect[1], rect[2], rect[3], rect[4])
	else
		vf.Position = UDim2.fromScale(0.5, 0.5)
		vf.Size = UDim2.fromScale(1, 1)
	end
	vf.Parent = parent
	return vf
end

local PITCH = math.rad(-12)

-- Day 6: camera distance that fits a model's BOX into a frame of the given aspect for this yaw and pitch (the eight
-- corners are projected). The old fit used the bounding sphere, which left a pet at about half the size of its cell.
local function fitDistance(size, yaw, pitch, aspect, fov)
	local t = math.tan(math.rad(fov / 2))
	local inv = (CFrame.Angles(0, yaw, 0) * CFrame.Angles(pitch, 0, 0)):Inverse()
	local need = 0
	for sx = -1, 1, 2 do
		for sy = -1, 1, 2 do
			for sz = -1, 1, 2 do
				local c = inv * Vector3.new(sx * size.X / 2, sy * size.Y / 2, sz * size.Z / 2)
				need = math.max(need, c.Z + math.abs(c.Y) / t, c.Z + math.abs(c.X) / (t * aspect))
			end
		end
	end
	return math.max(need, 0.5)
end
Kit.fitDistance = fitDistance

-- static camera fitted to a model (render-once preview for grids). aspect = viewport w / h (default 1). zoom = share
-- of the fitting distance (default 1.08 = the whole model with a margin; under 1 = a closer portrait that lets wing
-- tips and tails run off the frame, as pet cells do in the reference UIs); a portrait also aims a little above centre,
-- toward the head.
local function frameModel(vf, model, yaw, aspect, zoom)
	model:PivotTo(CFrame.new())
	local cf, size = model:GetBoundingBox()
	model.Parent = vf
	local cam = Instance.new("Camera")
	cam.FieldOfView = 30
	cam.Parent = vf
	vf.CurrentCamera = cam
	local z = zoom or 1.08
	local dist = fitDistance(size, yaw, PITCH, math.max(aspect or 1, 0.2), 30) * z
	local aim = cf.Position + Vector3.new(0, if z < 1 then size.Y * 0.05 else 0, 0)
	cam.CFrame = CFrame.new(aim) * CFrame.Angles(0, yaw, 0) * CFrame.Angles(PITCH, 0, 0) * CFrame.new(0, 0, dist)
end

local function glyphFallback(vf, text)
	local old = vf.Parent:FindFirstChild("Glyph_" .. vf.Name)
	if old then -- a repaint of the same viewport replaces its glyph
		old:Destroy()
	end
	local l = UITheme.label(vf.Parent, { Name = "Glyph_" .. vf.Name, Text = text or "?", Size = vf.Size, Position = vf.Position, ZIndex = vf.ZIndex + 1, Stroke = 0.1 })
	l.Size = UDim2.fromScale(vf.Size.X.Scale * 0.6, vf.Size.Y.Scale * 0.6)
	return l
end

-- static pet picture. silhouette = dark #181A22 shape (locked index entries). Returns true when there is something to see.
-- 2026-12-29: a picture of the pet (Pets/PetPicture), whole, in the viewport's place; foot = where its feet stand, as a share of the viewport's
-- height (else it is in the middle). One without a picture is a still model as before; zoom: see frameModel (default 0.74, a portrait).
function Kit.petPicture(vf, speciesId, sizeTier, mutMod, silhouette, zoom, foot)
	local m = pv()
	local def = PetsConfig.Get(tostring(speciesId or ""))
	if m and m.PetPicture and def and m.PetPicture(vf, def.Id, mutMod, silhouette, foot) then
		return true
	end
	if m and type(m.BuildPetModel) == "function" and def then
		local ok, model = pcall(m.BuildPetModel, def.Id, 1, if silhouette then "None" else (mutMod or "None"), true)
		if ok and typeof(model) == "Instance" and model:IsA("Model") then
			if silhouette then
				vf.Ambient = C.Locked
				vf.LightColor = Color3.new(0, 0, 0)
				vf.ImageColor3 = Color3.fromRGB(70, 74, 90)
			end
			local ok2 = pcall(frameModel, vf, model, math.pi - 0.45, 1, zoom or 0.74)
			if ok2 then
				local old = vf.Parent and vf.Parent:FindFirstChild("Glyph_" .. vf.Name)
				if old then
					old:Destroy()
				end
				return true
			end
			model:Destroy()
		end
	end
	glyphFallback(vf, if silhouette or not def then "?" else string.sub(def.Name, 1, 1))
	return false
end

-- a card's own pet as a picture that is alive: it drops in, greets, breathes and leans (still under Reduced Motion)
function Kit.petAlive(vf, speciesId, sizeTier, mutMod, foot)
	if Kit.petPicture(vf, speciesId, sizeTier, mutMod, false, 1.08, foot) then
		pv().RegisterTile(vf, "hello")
	end
end

-- rotating preview through PetVisualController (inspection card, egg reveal). Returns a cleanup function.
function Kit.petPreview(vf, speciesId, sizeTier, mutMod)
	local m = pv()
	if m and type(m.CreateViewportPreview) == "function" and PetsConfig.Get(tostring(speciesId or "")) then
		local ok, stop = pcall(m.CreateViewportPreview, vf, speciesId, 1, mutMod or "None")
		if ok and type(stop) == "function" then
			return stop
		end
	end
	local def = PetsConfig.Get(tostring(speciesId or ""))
	local l = glyphFallback(vf, if def then string.sub(def.Name, 1, 1) else "?")
	return function()
		l:Destroy()
	end
end

-- Day 25 (owner, 2026-12-19: "see how theyre shop pets pop out and become 3D to add emphasis"): TSR-02 / TSR-05 draw
-- every pet with a thick dark outline and stand it on the card art with a soft shadow under it; a featured one breaks
-- out over the card's edge (the caller makes the viewport larger than its slot, on a layer that does not clip). The
-- outline is a copy of the model in flat black, every part grown a little, that stands INK times as far from the camera and
-- as large in the same viewport: the same pixels, from behind the pet. (Until 2026-12-29 it had a viewport of its own. At low
-- graphics levels Roblox draws one viewport a frame, so every menu took twice as long.) It follows the model and the camera
-- until PetMenuLife takes it over. The shadow is the glow sprite in black, squashed flat under the
-- model's feet (found through the camera). o: Grow (outline width as a share of the model's size, 0.025), Shadow
-- (opacity, 0.45; false = none).
-- A picture (Kit.petPicture) has its outline in it and takes only the shadow, under its own feet.
local INK = 3
function Kit.popOut(vf, o)
	o = o or {}
	if o.Shadow ~= false then
		PetPicture.Shadow(vf, o.Shadow or 0.45)
	end
	if PetPicture.Of(vf) then
		return
	end
	local shadow = if o.Shadow ~= false then UITheme.glow(vf.Parent, UDim2.new(), UDim2.new(), Color3.new(0, 0, 0), o.Shadow or 0.45, math.max(vf.ZIndex - 2, 0)) else nil
	if shadow then
		shadow.Name = vf.Name .. "Shadow"
		shadow:FindFirstChildOfClass("UIAspectRatioConstraint").AspectRatio = 3.2
	end
	local feet = { 0.5, 0.86, 0.6 } -- x, y and width as shares of the viewport, until the model is measured
	local function fit()
		if shadow then
			local P, S, A = vf.Position, vf.Size, vf.AnchorPoint
			shadow.Position = UDim2.fromScale(P.X.Scale + (feet[1] - A.X) * S.X.Scale, P.Y.Scale + (feet[2] - A.Y) * S.Y.Scale)
			shadow.Size = UDim2.fromScale(S.X.Scale * feet[3], S.X.Scale * feet[3])
			shadow.Visible = vf.Visible and feet[3] > 0
		end
	end
	fit()
	local grow, queued = o.Grow or 0.025, false
	local ink, pairs_, seen = nil, {}, nil -- the copies, their parts beside the pet's, the camera's signal
	local function place() -- seen from the camera the copy lies right behind the pet
		local cam = vf.CurrentCamera
		if cam and ink and ink.Parent == vf and not ink:GetAttribute("Led") then
			local eye = cam.CFrame.Position
			for _, e in pairs_ do
				local cf = e[1].CFrame
				e[2].CFrame = cf + (cf.Position - eye) * (INK - 1)
			end
		end
	end
	local function sync()
		queued = false
		if not vf.Parent then
			return
		end
		local cam = vf.CurrentCamera
		if seen then
			seen:Disconnect()
			seen = nil
		end
		if ink and ink.Parent == vf then
			ink:Destroy()
		end
		ink = nil
		for _, m in vf:GetChildren() do
			if not (m:IsA("Model") or m:IsA("BasePart")) or m:IsA("WorldModel") or string.match(m.Name, "^Pet[IR]") then -- PetInk, PetRim: PetMenuLife's
				continue
			end
			local cf, size
			if m:IsA("Model") then
				cf, size = m:GetBoundingBox()
			else
				cf, size = m.CFrame, m.Size
			end
			local c, src = m:Clone(), {}
			for _, d in m:GetDescendants() do
				if d:IsA("BasePart") then
					table.insert(src, d)
				end
			end
			if not c:IsA("Model") then
				local one = Instance.new("Model")
				c.Parent, c, src = one, one, { m }
			end
			local pad = math.max(size.X, size.Y, size.Z) * grow
			table.clear(pairs_)
			for _, d in c:GetDescendants() do
				if d:IsA("BasePart") then
					table.insert(pairs_, { src[#pairs_ + 1], d })
					d.Size = (if d.Transparency < 0.99 then d.Size + Vector3.one * (2 * pad) else d.Size) * INK
					d.Material, d.Color = Enum.Material.Neon, Color3.new(0, 0, 0)
					if d:IsA("MeshPart") then
						d.TextureID = ""
					end
				elseif d:IsA("Decal") or d:IsA("SurfaceAppearance") or d:IsA("ParticleEmitter") or d:IsA("Beam") or d:IsA("Trail") or d:IsA("Attachment") then
					d:Destroy()
				end
			end
			c.Name = "PetInk"
			c:SetAttribute("SpeciesId", nil)
			c:SetAttribute("Far", INK)
			ink = c
			c.Parent = vf
			if cam then -- where the feet fall in the picture: the box's bottom centre through the camera
				place()
				seen = cam:GetPropertyChangedSignal("CFrame"):Connect(place)
				local abs = vf.AbsoluteSize
				local t = math.tan(math.rad(cam.FieldOfView / 2))
				local aspect = if abs.X > 0 and abs.Y > 0 then abs.X / abs.Y else 1
				local q = cam.CFrame:PointToObjectSpace(cf.Position - Vector3.new(0, size.Y / 2, 0))
				if q.Z < -0.05 then
					local depth = -q.Z * t
					-- a close portrait crops the feet: the shadow then lies on the picture's foot, never under it
					feet = { math.clamp(0.5 + q.X / (depth * aspect) / 2, 0.1, 0.9), math.clamp(0.5 - q.Y / depth / 2, 0.1, 0.94), math.min(math.max(size.X, size.Z) / (depth * aspect) * 0.5, 1.2) }
				end
			end
			break -- one pet a picture
		end
		fit()
	end
	local function later()
		if not queued then
			queued = true
			task.defer(sync)
		end
	end
	local function changed(c)
		if (c:IsA("Model") or c:IsA("BasePart")) and not c:IsA("WorldModel") and not string.match(c.Name, "^Pet[IR]") then
			later()
		end
	end
	vf:GetPropertyChangedSignal("CurrentCamera"):Connect(later)
	vf.ChildAdded:Connect(changed)
	vf.ChildRemoved:Connect(changed)
	for _, prop in { "Position", "Size", "Visible", "AnchorPoint" } do
		vf:GetPropertyChangedSignal(prop):Connect(fit)
	end
	vf.Destroying:Connect(function()
		if seen then
			seen:Disconnect()
		end
		if shadow then
			shadow:Destroy()
		end
	end)
	later()
end

function Kit.wingPreview(vf, tier)
	local m = pv()
	if m and type(m.CreateWingPreview) == "function" then
		local ok, stop = pcall(m.CreateWingPreview, vf, tier)
		if ok and type(stop) == "function" then
			return stop
		end
	end
	local l = glyphFallback(vf, "🕊")
	return function()
		l:Destroy()
	end
end

-- box fit (not a bounding sphere) so wide, flat models such as wings fill the frame. aspect = viewport w / h in px.
local function frameTight(vf, model, yaw, aspect)
	model:PivotTo(CFrame.new())
	local cf, size = model:GetBoundingBox()
	local open = if WingRig.Is(model) then WingRig.Picture(model) else nil
	if open then -- a folding pair is shown with raised, open wings: other than the half open ones its parts are made of
		cf, size = CFrame.new(0, (open.High + open.Low) / 2, 0.8), Vector3.new(open.Wide, open.High - open.Low, 1.5)
	end
	model.Parent = vf
	local cam = Instance.new("Camera")
	cam.FieldOfView = 30
	cam.Parent = vf
	vf.CurrentCamera = cam
	local t = math.tan(math.rad(15))
	local w = math.abs(size.X * math.cos(yaw)) + math.abs(size.Z * math.sin(yaw))
	local dist = math.max(size.Y / 2 / t, w / 2 / (t * math.max(aspect or 1, 0.2))) * 1.08 + size.Z / 2
	cam.CFrame = CFrame.new(cf.Position) * CFrame.Angles(0, yaw, 0) * CFrame.Angles(if open then 0.1 else PITCH * 0.5, 0, 0) * CFrame.new(0, 0, dist)
end

-- static wing picture from ReplicatedStorage.Assets.Wings.<WingsConfig Id> (Model or MeshPart), framed tight; falls
-- back to the rotating PetVisualController preview. Returns a cleanup function.
function Kit.wingPicture(vf, tier, aspect)
	local def = WingsConfig.List[tier]
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local folder = assets and assets:FindFirstChild("Wings")
	local src = def and folder and folder:FindFirstChild(def.Id)
	if src and (src:IsA("Model") or src:IsA("BasePart")) then
		local model = src:Clone()
		if model:IsA("BasePart") then -- a bare mesh: wrap it so PivotTo / GetBoundingBox work
			local wrap = Instance.new("Model")
			model.Parent = wrap
			model = wrap
		end
		if pcall(frameTight, vf, model, 0.3, aspect) then
			return Kit.flapWings(vf, model, tier)
		end
		model:Destroy()
	end
	return Kit.wingPreview(vf, tier)
end

-- Day 21 (owner: "The wing shop ... its not animated and the wings dont move"): the picture's wings flap. Parts are
-- named <Top|Mid|Bottom><Inner|Outer><L|R>[Glow] round a Root; every wing part turns about its shoulder (a forward axis
-- through its Inner's Pivot) and the Outer parts bend a little more about their wrist (their own Pivot), at 30 fps,
-- only while the viewport is on screen. What sits on a wing part (attribute JointParent: a fan, a ring) moves with it, and
-- turns when it has a Spin (rad/s about SpinAxis through Pivot, Root space). Its feathers trail behind (WingMotion.Pose). Reduced
-- Motion: still. Returns the cleanup.
function Kit.flapWings(vf, model, tier)
	if WingRig.Is(model) then -- a folding pair: its own driver, 30 times a second; Reduced Motion: spread and still
		WingRig.Pose(model, os.clock(), "picture")
		if UITheme.Motion and UITheme.Motion.reduced then
			return function() end
		end
		local at, link = 0, nil
		link = game:GetService("RunService").RenderStepped:Connect(function()
			local now = os.clock()
			if not vf.Parent then
				link:Disconnect()
			elseif now - at > 1 / 31 and vf.Visible then
				at = now
				WingRig.Pose(model, now, "picture")
			end
		end)
		return function()
			link:Disconnect()
		end
	end
	if UITheme.Motion and UITheme.Motion.reduced then
		return function() end
	end
	local root = model:FindFirstChild("Root", true)
	local rootPos = if root and root:IsA("BasePart") then root.Position else model:GetPivot().Position
	local parts = {}
	local function joint(name) -- where a wing part hangs (attribute Pivot, Root space): an Inner at the shoulder, an Outer at the wrist
		local p = model:FindFirstChild(name, true)
		local at = p and p:GetAttribute("Pivot")
		return if typeof(at) == "Vector3" then ((if root then root.CFrame else model:GetPivot()) * CFrame.new(at * model:GetScale())).Position else nil
	end
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			local on, spin = d, nil
			while on do
				if not spin and typeof(on:GetAttribute("SpinAxis")) == "Vector3" then
					local at = CFrame.lookAlong(on:GetAttribute("Pivot") * model:GetScale(), -on:GetAttribute("SpinAxis"))
					spin = { At = (if root then root.CFrame else model:GetPivot()) * at, Speed = on:GetAttribute("Spin") or 1 }
				end
				if string.match(on.Name, "^%a+Inner[LR]") or string.match(on.Name, "^%a+Outer[LR]") then
					break
				end
				local up = on:GetAttribute("JointParent")
				on = if type(up) == "string" then model:FindFirstChild(up, true) else nil
			end
			local seg, side = string.match(if on then on.Name else "", "^(%a+)Outer([LR])")
			if on or spin then
				local sx = if d.Position.X >= rootPos.X then 1 else -1
				table.insert(parts, { Part = d, Base = d.CFrame, Side = if on then sx else 0, Shoulder = if on then joint(if seg then seg .. "Inner" .. side else on.Name) else nil, Wrist = if seg then joint(on.Name) else nil, Spin = spin })
			end
		end
	end
	if #parts == 0 then
		return function() end
	end
	local t0, last = os.clock() + math.random() * 2, 0
	local conn
	conn = game:GetService("RunService").RenderStepped:Connect(function()
		if not vf.Parent then
			conn:Disconnect()
			return
		end
		local now = os.clock()
		if now - last < 1 / 30 or not vf.Visible then
			return
		end
		last = now
		local w = (now - t0) * math.pi * 2 * 0.8
		local shoulder = math.rad(13) * math.sin(w) + math.rad(4)
		local wrist = math.rad(10) * math.sin(w - 0.9)
		for _, e in parts do
			local hinge = CFrame.new(e.Shoulder or rootPos)
			local cf = e.Base
			if e.Spin then
				cf = e.Spin.At * CFrame.Angles(0, 0, now * e.Spin.Speed) * e.Spin.At:Inverse() * cf
			end
			if e.Wrist then
				local wc = CFrame.new(e.Wrist)
				cf = wc * CFrame.Angles(0, 0, e.Side * wrist) * wc:Inverse() * cf
			end
			e.Part.CFrame = hinge * CFrame.Angles(0, 0, e.Side * shoulder) * hinge:Inverse() * cf
		end
		WingMotion.Pose(model, tier, now, "run")
	end)
	return function()
		conn:Disconnect()
	end
end

-- static model clone from ReplicatedStorage.Assets.<folder>.<name> (eggs); false when missing
function Kit.assetPicture(vf, folder, name, yaw)
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local f = assets and assets:FindFirstChild(folder)
	local src = f and f:FindFirstChild(name)
	if not (src and src:IsA("Model")) then
		return false
	end
	local ok = pcall(function()
		frameModel(vf, src:Clone(), yaw or (math.pi - 0.45))
	end)
	return ok
end

-- "★★★" rank for a rarity tier (1..7)
function Kit.stars(rarity)
	return string.rep("★", math.clamp(Kit.rarityTier(rarity), 1, 7)) -- Day 17: 13 rarities; the row still fits 7 stars
end

-- What the pets in his pen earn right now: the server's own numbers, those of the signs over them ({ [pet record]: $ a second }), and
-- how many times its own money a pet earns there with all he has (Pet Money, a friend in the pen, a boost)
local penRates, penTimes, penAt = {}, 1, 0
local function pen(found)
	if os.clock() - penAt < 0.2 then -- a list of 300 asks in one go
		return penRates, penTimes
	end
	penRates, penAt = {}, os.clock()
	local p, times = Kit.Profile(), nil
	local plots, me = workspace:FindFirstChild("Plots"), Players.LocalPlayer.UserId
	for _, plot in if plots then plots:GetChildren() else {} do
		if plot:GetAttribute("OwnerUserId") == me then
			for k, slot in if type(p.PlotSlots) == "table" then p.PlotSlots else {} do
				local pet = type(slot) == "table" and (p.OwnedPets or {})[slot.PetUid]
				local ped = pet and plot:FindFirstChild("Pedestal_" .. k)
				local rate = ped and ped:GetAttribute("PetSpecies") == pet.SpeciesId and tonumber(ped:GetAttribute("IncomePerSec")) or 0
				if rate > 0 then
					penRates[pet] = rate
					local def = PetsConfig.ById[pet.SpeciesId]
					local own = LuckMath.PedestalIncome(pet, 0, found, 1)
					if not def.Exclusive and own > 0.5 then -- a smaller one's number is rounded too much to tell
						times = rate / own
					end
				end
			end
		end
	end
	penTimes = times or ShopConfig.LadderValue("Income", p.Levels)
	return penRates, penTimes
end

-- What a pet of his earns a second in the pen, found = how many pets his index holds (its bonus). One that is only sold earns by his
-- best other pet; every other pet leaves the bag alone, so a list of 300 stays cheap
function Kit.PetIncome(pet, found)
	local rates, times = pen(found)
	if rates[pet] then
		return rates[pet]
	end
	local def = PetsConfig.ById[pet.SpeciesId]
	local best = if def and def.Exclusive then LuckMath.BestIncome(Kit.Profile().OwnedPets or {}, Kit.Num("BestZone", 1)) else nil
	return LuckMath.PedestalIncome(pet, 0, found, times, best)
end

-- owned pet records sorted best-first: { Uid, Pet, Def, Equipped, Slot }
function Kit.ownedPets()
	local p = Kit.Profile()
	local owned = if type(p.OwnedPets) == "table" then p.OwnedPets else {}
	local eq = if type(p.EquippedPets) == "table" then p.EquippedPets else {}
	local slots = if type(p.PlotSlots) == "table" then p.PlotSlots else {}
	local crew = if type(p.Airship) == "table" and type(p.Airship.Crew) == "table" then p.Airship.Crew else {}
	local slotOf = {}
	for i, s in slots do
		if type(s) == "table" and type(s.PetUid) == "string" and s.PetUid ~= "" then
			slotOf[s.PetUid] = i
		end
	end
	local eqSet = {}
	for _, u in eq do
		eqSet[u] = true
	end
	local list = {}
	for uid, pet in owned do
		if type(pet) == "table" then
			table.insert(list, { Uid = uid, Pet = pet, Def = PetsConfig.Get(tostring(pet.SpeciesId)), Equipped = eqSet[uid] == true, Slot = slotOf[uid], Aboard = table.find(crew, uid) ~= nil })
		end
	end
	local function sizeRank(k)
		local s = PetsConfig.Sizes[k]
		return if s then s.Rank else 1
	end
	table.sort(list, function(a, b)
		local ua = if a.Equipped then 2 elseif a.Slot then 1 else 0
		local ub = if b.Equipped then 2 elseif b.Slot then 1 else 0
		if ua ~= ub then
			return ua > ub
		end
		local ra, rb = Kit.petRank(a.Pet), Kit.petRank(b.Pet)
		if ra ~= rb then
			return ra > rb
		end
		local sa, sb = sizeRank(a.Pet.SizeTier), sizeRank(b.Pet.SizeTier)
		if sa ~= sb then
			return sa > sb
		end
		local na, nb = (a.Def and a.Def.Name) or "", (b.Def and b.Def.Name) or ""
		if na ~= nb then
			return na < nb
		end
		return tostring(a.Uid) < tostring(b.Uid)
	end)
	return list, slotOf, eqSet
end

---------------------------------------------------------------------------------------------------------- overlays
-- dim overlay inside a modal body with a centred dark card. o: Name, W, H (card size in body fractions), Title,
-- TapOutside (tap on the dim closes).
-- Returns (card, close). The overlay eats taps behind it.
function Kit.overlay(body, o)
	o = o or {}
	local dim = Instance.new("TextButton")
	dim.Name = o.Name or "Overlay"
	dim.AnchorPoint = CENTER
	dim.Position = UDim2.fromScale(0.5, 0.5)
	dim.Size = UDim2.fromScale(4, 4) -- past the screen's edges: ending inside the window it cut the rim and the tool bar in two
	dim.Text = ""
	dim.AutoButtonColor = false
	dim.BackgroundColor3 = C.Black
	dim.BackgroundTransparency = 0.35
	dim.BorderSizePixel = 0
	dim.ZIndex = body.ZIndex + 40
	dim.Selectable = false
	dim:SetAttribute("ModalBackdrop", true) -- tools/gates/ui_probe.luau: buttons under it are covered, not tap conflicts
	dim:SetAttribute("Bleed", true)
	dim.Parent = body
	local card = Kit.card(dim, { Name = "Card", Rect = { 0.5, 0.5, 0.26 * (o.W or 0.6), 0.26 * (o.H or 0.6) }, Tone = "Row", Corner = 0.04, ZIndex = dim.ZIndex + 1 })
	card.Active = true
	if o.Scene and WindowScene.Mount(card, o.Scene, 0.04) then -- one of the windows' worlds behind the question
		WindowScene.Veil(card, C.Black, 0.04, 90, { 0, 0.5, 0.6, 0.55, 1, 0.75 })
	end
	if o.Title then
		UITheme.header(card, o.Title, o.Header or "HeaderBlue", 0.2, 0.04)
	end
	local closed = false
	local function close()
		if closed then
			return
		end
		closed = true
		dim:Destroy()
	end
	if o.TapOutside then -- the card is Active, so only taps on the dim around it close
		dim.Activated:Connect(close)
	end
	return card, close, dim
end

-- yes / no confirm. d = body dims. Calls onYes once when YES is pressed. yesKind: button colour (default Red, for
-- deletes; a merge is not a loss)
function Kit.confirm(body, d, text, yesText, onYes, yesKind)
	local h = math.max(0.62, math.min(0.9, d.T * 2 + 0.36))
	-- what is deleted goes into the whirlwind; a merge rushes together in the light
	local card, close = Kit.overlay(body, { Name = "Confirm", W = 0.62, H = h, TapOutside = true, Scene = if (yesKind or "Red") == "Red" then "AutoDelete" else "Wings" })
	local bh = Kit.tap(d, 0.13, h) * 1.0
	Kit.text(card, { Name = "Question", Text = text, Rect = { 0.5, (1 - bh - 0.1) / 2 + 0.03, 0.88, 1 - bh - 0.22 } })
	local by = 1 - 0.06 - bh / 2
	Kit.button(card, { Name = "No", Text = "CANCEL", Kind = "Slate", Rect = { 0.27, by, 0.4, bh }, OnActivated = close })
	Kit.button(card, {
		Name = "Yes",
		Text = yesText or "YES",
		Kind = yesKind or "Red",
		Rect = { 0.73, by, 0.4, bh },
		OnActivated = function()
			close()
			onYes()
		end,
	})
	return close
end

---------------------------------------------------------------------------------------------------------- TSR look
-- Day 22 (owner's north star, docs/NORTH_STAR.md: the UI is Tap Simulator REBORN's, layout and look). Measured on
-- References/H_Lobby_UI_Lock TSR-03 / 04 / 05: a box is navy #1C212F on a near-black edge, pills and wells #131827, a
-- bar's track deep blue #09345C. A card (a "slab") is a saturated top-lit fill with a light line inside a dark edge;
-- rays sit behind what it shows.
-- Day 23: these are UITheme.Look's Box / Well / Track (one switch, UITheme.PANEL_LOOK; Day 22's values are its "tsr").
Kit.TSR = UITheme.Look

-- a slab's face, top to bottom: one even run to a slightly deeper foot, with no keypoint between (a card's two colours lie
-- far apart, and a bend in the run shows as a line across it). foot = false: the pair alone, for the wells and the 3D cards
function Kit.slabSeq(pair, foot)
	return ColorSequence.new(pair[1], if foot == false then pair[2] else UITheme.shade(pair[2], -0.12))
end

-- o: Name, Rect, Pair ({ top, bottom }; default the navy box), Corner (0.1), ZIndex, Foot (see Kit.slabSeq), Light (the
-- inside line's opacity, 0.55), Rays (opacity of a sunburst at RaysAt { x, y }; RaysSize as a share of the side RaysBy
-- "X" | "Y" names, kept under 1 so it never crosses the rounded edge; RaysSpin seconds a turn).
-- Returns (frame, rays): the frame's UIGradient is the face (repaint it with Kit.slabSeq).
function Kit.slab(parent, o)
	o = o or {}
	local f = UITheme.frame(parent, { Name = o.Name or "Slab", ZIndex = o.ZIndex or (parent.ZIndex + 1) })
	if o.Rect then
		Kit.place(f, o.Rect[1], o.Rect[2], o.Rect[3], o.Rect[4])
	end
	UITheme.gradient(f, { C.White, C.White }, 90).Color = Kit.slabSeq(o.Pair or Kit.TSR.Box, if o.Pair or Kit.TSR.Depth then o.Foot else false)
	UITheme.corner(f, o.Corner or 0.1)
	-- Day 23: the chrome's own boxes and wells take the look's edge and see-through; a coloured slab keeps its black edge
	local well = o.Pair == Kit.TSR.Well
	f.BackgroundTransparency = if not o.Pair then Kit.TSR.BoxAlpha elseif well then Kit.TSR.WellAlpha else 0
	UITheme.outline(f, { Dark = if well or not o.Pair then Kit.TSR.Edge else nil, LightAlpha = o.Light or (if o.Pair then 0.55 else Kit.TSR.Light), Bevel = not well })
	if well and Kit.TSR.Depth then
		sink(f)
	end
	local rays = nil
	if o.Rays then
		local at = o.RaysAt or { 0.5, 0.46 }
		rays = UITheme.rays(f, { Alpha = o.Rays, Size = o.RaysSize or 0.96, By = if o.RaysBy == "X" then "X" else nil, Position = UDim2.fromScale(at[1], at[2]), Spin = o.RaysSpin, ZIndex = f.ZIndex })
	end
	return f, rays
end

------------------------------------------------------------------------------------------------------ Day 24 TSR kit
-- Day 24 (owner, 2026-12-18: "I just dont really like the colors coloring of the pet baackgrounds and some of the text
-- ... Look at how TSR does it"). Measured on TSR-05 / TSR-02 / TSR-04 / UI-08 / TSR-01; the numbers and the ours-vs-
-- TSR list are in qa/canvas/3-pets-screen/STATUS.md. Buttons: UITheme.TSRButton (Kit.button o.TSR).

-- Text. TSR fills its words FLAT, white or one saturated colour, and outlines them in one dark teal ink (#003546 on
-- names and values; button words in the button's edge colour); a small label on a box is near-white with no outline;
-- on UI-08's light boxes the words are dark navy. Ours were pastel gradients (UITheme.gradText) over pure black.
Kit.INK = UITheme.Colors.TextInk -- the title's navy (was TSR's teal #003546)
Kit.TEXT = { -- style -> { fill, outline (nil = none) }
	Name = { C.White, Kit.INK }, -- names, counts, values: white
	Cash = { Color3.fromRGB(97, 255, 0), Kit.INK }, -- money: TSR-05's small-tile lime #61FF00
	Gold = { Color3.fromRGB(252, 228, 84), Kit.INK }, -- odds, stars, best: the stat card's #FCE454
	Odds = { Color3.fromRGB(255, 57, 45), Color3.fromRGB(0, 12, 12) }, -- "1 in ..." on a tile: #FF392D on black
	Cyan = { Color3.fromRGB(0, 220, 254), Kit.INK }, -- TSR-05's "Other Pets" #00DCFE
	Tag = { Color3.fromRGB(228, 252, 252), nil }, -- a label on a box: "Power", "Lv. 14" #E4FCFC
	Dark = { Color3.fromRGB(12, 36, 60), nil }, -- UI-08: a name on a white box #0C243C
	Sub = { Color3.fromRGB(108, 132, 156), nil }, -- UI-08: the grey-blue line under it #6C849C
}
-- restyle a label (a Kit.text / UITheme.label); drops a gradText paint it had
function Kit.textStyle(label, style)
	local s = Kit.TEXT[style] or Kit.TEXT.Name
	label:SetAttribute("SculptPaint", nil)
	label:SetAttribute("Paint", nil) -- IndexScreen's tint() repaints on a change of this
	label.TextColor3 = s[1]
	local st = label:FindFirstChildOfClass("UIStroke")
	if st then
		st.Enabled = s[2] ~= nil
		st.Color = s[2] or st.Color
	elseif s[2] then
		UITheme.stroke(label, 0.1, s[2])
	end
	label:SetAttribute("TextStyle", style)
	if style == "Tag" or style == "Sub" then -- "Power", "Gems", "Lv. 14"
		label.Font = UITheme.Body
	end
	return label
end

-- Rarity colours. Measured on TSR-05's hero tile (the red Secret): a 2 px edge in the hue's deepest shade, a saturated
-- bezel (#DA1C1C, about 6 % of the tile), a white line at about 45 % inside it, and a face dark at its top and foot
-- (#881010 / #801010) and bright in the middle (#D82F2F) with a light behind the pet (#EB8484). UI-08's tiles are the
-- same hues at full saturation (#01A8FD, #0ED306, #B801E1). Every Bg colour keeps its hue at TSR's saturation (a grey
-- stays grey); a dark rarity (Secret) keeps a dark face round a bright bezel in its own colour.
local function boost(s)
	return s + (1 - s) * math.clamp((s - 0.25) / 0.5, 0, 1) * 0.7
end
local function along(cols, t)
	local n = #cols
	if n == 1 then
		return cols[1]
	end
	local x = t * (n - 1)
	local i = math.clamp(math.floor(x) + 1, 1, n - 1)
	return cols[i]:Lerp(cols[i + 1], x - (i - 1))
end
local FACE_V = { { 0, 0.5 }, { 0.3, 0.8 }, { 0.5, 0.9 }, { 0.7, 0.8 }, { 1, 0.45 } }
-- the stat card (TSR-05's red card: #4B0B0C at the top, #DD2626 behind the pet, #3B0608 at the foot)
local CARD_V = { { 0, 0.34 }, { 0.3, 0.84 }, { 0.5, 0.88 }, { 0.75, 0.6 }, { 1, 0.27 } }
local tones = {}
-- { Face, Card, Rim (ColorSequences, top to bottom), Edge, Deep (a dark shade: rows and wells on a card), Hue (one flat
-- bright colour: a pill) }
function Kit.tsrTone(rarity)
	local key = rarity or ""
	if tones[key] then
		return tones[key]
	end
	local def = PetsConfig.Rarities[key]
	local cols = if def and def.Bg then def.Bg else { Kit.rarityColor(rarity) }
	local _, _, v1 = cols[1]:ToHSV()
	local dark = v1 < 0.25
	if dark then
		cols = { cols[#cols] }
	end
	local vk = if dark then 0.42 else 1
	local function at(t, v, sk)
		local h, s = along(cols, t):ToHSV()
		return Color3.fromHSV(h, math.min(1, boost(s) * (sk or 1)), math.clamp(v, 0, 1))
	end
	local face, rim, card = {}, {}, {}
	for _, kv in FACE_V do
		table.insert(face, ColorSequenceKeypoint.new(kv[1], at(kv[1], kv[2] * vk, if kv[2] > 0.85 then 0.9 else 1)))
	end
	for _, kv in CARD_V do
		table.insert(card, ColorSequenceKeypoint.new(kv[1], at(kv[1], kv[2] * vk, if kv[2] > 0.85 then 0.9 else 1)))
	end
	local n = math.max(#cols, 2)
	local own = if dark and def then def.Color else nil
	for i = 1, n do
		local t = (i - 1) / (n - 1)
		local c = if own then own:Lerp(Color3.new(0, 0, 0), 0.12 + 0.12 * t) else at(t, 0.97 - 0.12 * t)
		table.insert(rim, ColorSequenceKeypoint.new(t, c))
	end
	local tone = {
		Face = ColorSequence.new(face),
		Card = ColorSequence.new(card),
		Rim = ColorSequence.new(rim),
		Edge = at(0.5, if dark then 0.055 else 0.22),
		Deep = at(0.5, if dark then 0.2 else 0.34),
		Hue = if own then own:Lerp(Color3.new(0, 0, 0), 0.2) else at(0, 0.9),
	}
	tones[key] = tone
	return tone
end

-- TSR-05's tile on gui (a TextButton or a Frame): gui's own gradient is the bezel, a thin dark edge round it, and the
-- face (o.FaceName, "Inner") sits inside a bezel of o.Bezel (0.055) of the short side with the white line round it,
-- faint rays and a light behind the pet. o: Corner (0.16), Bezel, Rays (0.14), RaysBy ("X"), Spin, Glow (0.42),
-- EdgeShare (0.0024), Halo (true or { Position, Size (1.45), Light (0.5) }: Kit.halo behind the pet for Legendary and
-- up, in place of the rays; the face then clips). Returns { Rim, Face, FaceGrad, Edge, Light (the outline's inner line, off), Line, Rays, Glow, Halo }.
function Kit.tsrTile(gui, rarity, o)
	o = o or {}
	local tone = Kit.tsrTone(rarity)
	local corner = o.Corner or 0.16
	local rim = UITheme.gradient(gui, { C.White, C.White }, 90)
	rim.Color = tone.Rim
	UITheme.corner(gui, corner)
	local edge, light = UITheme.outline(gui, { Dark = tone.Edge, LightAlpha = 0, Share = o.EdgeShare or 0.0024, Min = 1.5 })
	local face = UITheme.frame(gui, { Name = o.FaceName or "Inner", Color = C.White, ZIndex = gui.ZIndex + 1 })
	local fg = Instance.new("UIGradient")
	fg.Rotation = 90
	fg.Color = tone.Face
	fg.Parent = face
	local fc = UITheme.corner(face, corner)
	local line = UITheme.stroke(face, 0.01, C.White, Enum.ApplyStrokeMode.Border)
	line.Name = "Line"
	line.Transparency = 0.55
	local bezel = o.Bezel or 0.055
	local function fit()
		local a = gui.AbsoluteSize
		local m = math.min(a.X, a.Y)
		if m < 8 then
			return
		end
		local px = math.max(2, m * bezel)
		face.Size = UDim2.fromScale(1 - 2 * px / a.X, 1 - 2 * px / a.Y)
		local fm = m - 2 * px
		fc.CornerRadius = UDim.new(math.max(0, (corner * m - px) / fm), 0)
		line.Thickness = math.min(math.max(1, px * 0.42) / fm, 1)
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	fit()
	-- o.Bare: neither rays nor glow, a TierScene fills the face
	local rays = if o.Bare then nil else UITheme.rays(face, { Alpha = o.Rays or 0.14, Size = 0.98, By = o.RaysBy, Position = UDim2.fromScale(0.5, 0.5), Spin = o.Spin, ZIndex = face.ZIndex })
	local glow = if o.Bare then nil else UITheme.glow(face, UDim2.fromScale(0.5, 0.52), UDim2.fromScale(1.1, 1.1), nil, o.Glow or 0.42, face.ZIndex)
	local halo = nil
	if o.Halo then -- Day 25 v4: the rarity halo (Kit.halo) over the face's light, under the pet
		-- a pet covers the middle of its tile, so the halo reaches past it to the tile's edge (its ring just inside the
		-- edge, the rays, ripples and feathers out to it) and the face clips it (a tile is never turned, so it can)
		local ho = if type(o.Halo) == "table" then o.Halo else {}
		face.ClipsDescendants = true
		halo = Kit.halo(face, rarity, { Position = ho.Position, Size = ho.Size or 1.45, By = o.RaysBy, ZIndex = face.ZIndex + 1, Light = ho.Light or 0.5 })
		if rays then
			rays.Visible = not halo.On
		end
	end
	return { Rim = rim, Face = face, FaceGrad = fg, Edge = edge, Light = light, Line = line, Rays = rays, Glow = glow, Halo = halo, Tone = tone }
end
function Kit.tsrTilePaint(t, rarity)
	local tone = Kit.tsrTone(rarity)
	t.Rim.Color, t.FaceGrad.Color, t.Edge.Color, t.Tone = tone.Rim, tone.Face, tone.Edge, tone
	if t.Halo then
		local on = t.Halo.Set(rarity)
		if t.Rays then
			t.Rays.Visible = not on
		end
	end
	return tone
end

-- TSR's tag (TSR-01's NEW, TSR-05's rarity and +241 % pills): one bright colour a little lighter at the top, a dark
-- edge in its own deep hue, no gloss, white words outlined in that edge colour. o: Name, Kind (a UITheme.TSRButton
-- key) or Color, Text, Size, Position, ZIndex, Visible, Anchor, AnchorReason, LayoutOrder, Corner, LabelSize.
local function pillPal(kind, color)
	if color then
		return { UITheme.shade(color, 0.14), color, UITheme.shade(color, -0.7) }
	end
	return UITheme.tsrButtonPal(kind or "Sky")
end
function Kit.tsrPillPaint(p, kind, color)
	local pal = pillPal(kind, color)
	local g = p:FindFirstChildOfClass("UIGradient")
	if g then
		g.Color = ColorSequence.new(pal[1], pal[2])
	end
	local edge = p:FindFirstChild("OutlineDark")
	if edge then
		edge.Color = pal[3]
	end
	local l = p:FindFirstChild("Label")
	local s = l and l:FindFirstChildOfClass("UIStroke")
	if s then
		s.Color = pal[3]
	end
end
function Kit.tsrPill(parent, o)
	o = o or {}
	local p = UITheme.frame(parent, { Name = o.Name or "Pill", Size = o.Size, Position = o.Position, ZIndex = o.ZIndex or (parent.ZIndex + 1), Anchor = o.Anchor, AnchorReason = o.AnchorReason, Visible = o.Visible, LayoutOrder = o.LayoutOrder })
	UITheme.gradient(p, { C.White, C.White }, 90)
	UITheme.corner(p, o.Corner or 0.5)
	UITheme.outline(p, { LightAlpha = 0, Share = 0.0026, Min = 1.5 })
	if o.Text then
		UITheme.label(p, { Name = "Label", Text = o.Text, Size = o.LabelSize or UDim2.fromScale(0.84, 0.72), ZIndex = p.ZIndex + 3, Stroke = o.TextStroke or 0.1, Caps = o.Caps })
	end
	Kit.tsrPillPaint(p, o.Kind, o.Color)
	return p
end

-- a looping there-and-back tween (a bob, a pulse); stops with the instance; none under Reduced Motion
function Kit.loop(inst, seconds, props, delay)
	return UITheme.endless(inst, TweenInfo.new(seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true, delay or 0), props)
end

----------------------------------------------------------------------------------------------------- the moving face
-- The Shop's card (Day 22), shared since Settings has it too (owner, 2026-12-21: "do what we did with the shop menus
-- and add a moving background").
-- an edge colour: the card's own colour, darker and a little richer (TSR-02: the fill at 55 %). Never black.
function Kit.deep(c)
	local h, s, v = c:ToHSV()
	return Color3.fromHSV(h, math.min(1, s * 1.08 + 0.04), v * 0.52)
end

-- repaint the dark band of a UITheme.outline (a slab, a candy button) in a deep tone of what it frames
function Kit.ownEdge(gui, pair)
	local edge = gui:FindFirstChild("OutlineDark")
	if not edge then
		return
	end
	edge.Color = C.White
	local g = edge:FindFirstChildOfClass("UIGradient") or Instance.new("UIGradient")
	g.Rotation = 90
	g.Color = ColorSequence.new(Kit.deep(pair[1]), Kit.deep(pair[2]))
	g.Parent = edge
end

function Kit.artImage(parent, name, id, z)
	local im = Instance.new("ImageLabel")
	im.Name = name
	im.AnchorPoint = CENTER
	im.BackgroundTransparency = 1
	im.Image = id
	im.Position = UDim2.fromScale(0.5, 0.5)
	im.Size = UDim2.fromScale(1, 1)
	im.ZIndex = z
	im.Parent = parent
	return im
end

-- the moving art sits in a CanvasGroup with the card's corner: ClipsDescendants cuts square and ignores UICorner
function Kit.artLayer(f, corner)
	local art = Instance.new("CanvasGroup")
	art.Name = "Art"
	art.AnchorPoint = CENTER
	art.Position = UDim2.fromScale(0.5, 0.5)
	art.Size = UDim2.fromScale(1, 1)
	art.BackgroundTransparency = 1
	art.ZIndex = f.ZIndex
	UITheme.corner(art, corner)
	art.Parent = f
	return art
end

-- an endless one-way tween, for a picture that repeats: `props` is one repeat on; none under Reduced Motion
function Kit.slide(inst, seconds, props)
	UITheme.endless(inst, TweenInfo.new(seconds, Enum.EasingStyle.Linear, Enum.EasingDirection.In, -1), props)
end

-- TSR's faint tile over every card, in our theme: white feathers that drift across it. One tile is t px; the label is a
-- tile bigger than the card on every side and one looping tween moves it by exactly one tile, so the loop has no seam.
function Kit.featherTile(art, wpx, hpx, t, pic, fade) -- pic: another picture in place of the feather; fade: how see-through
	local id = UITheme.asset(pic or "vfx_feather")
	if not id then
		return
	end
	t = t or math.max(24, math.min(wpx, hpx) * 0.26)
	local im = Kit.artImage(art, "Pattern", id, art.ZIndex)
	im.ImageTransparency = fade or 0.86
	im.ScaleType = Enum.ScaleType.Tile
	im.Size = UDim2.fromScale(1 + 2 * t / wpx, 1 + 2 * t / hpx)
	im.TileSize = UDim2.fromScale(t / (wpx + 2 * t), t / (hpx + 2 * t))
	Kit.slide(im, 10, { Position = UDim2.fromScale(0.5 + t / wpx, 0.5 - t / hpx) })
end

-- Rows of a boost's own sign (pat_*) over the face of something that sells or shows it, as on its card in the Shop. w, h = the
-- face and t = a tile, all in one unit of any kind.
function Kit.signs(face, w, h, t, sign, corner)
	Kit.featherTile(Kit.artLayer(face, corner), w, h, t, sign, 0.76)
end

-- a loose feather on a card's art: it hangs in the air, sinking and turning a little, there and back
function Kit.looseFeather(art, x, y, size, rot, i)
	local id = UITheme.asset("vfx_feather")
	if not id then
		return
	end
	local im = Kit.artImage(art, "Feather", id, art.ZIndex + 1)
	im.ImageTransparency = 0.4
	im.SizeConstraint = Enum.SizeConstraint.RelativeYY
	im.Size = UDim2.fromScale(size, size)
	im.Position = UDim2.fromScale(x, y)
	im.Rotation = rot
	Kit.loop(im, 2.3 + i * 0.6, { Position = UDim2.fromScale(x + 0.012, y + 0.06), Rotation = rot + 24 }, i * 0.5)
end

-- A TSR card in our theme. wpx, hpx = the card in px; rays = { x, y, size }: where its picture is (the sunburst turns
-- there) and the sunburst's size in card heights, nil for none; loose = { { x, y, size, turn } } feathers; corner (0.085);
-- tile = the feather pattern's px; sign = the card's own sign (pat_*) in the feather's place. Returns the card and its art layer.
function Kit.face(parent, rect, pair, wpx, hpx, rays, loose, corner, tile, sign)
	corner = corner or 0.085
	local f = Kit.slab(parent, { Name = "Face", Rect = rect, Pair = pair, Corner = corner, ZIndex = parent.ZIndex + 1 })
	Kit.ownEdge(f, pair)
	local art = Kit.artLayer(f, corner)
	Kit.featherTile(art, wpx, hpx, tile, sign, sign and 0.76)
	if rays then
		UITheme.rays(art, { Alpha = 0.3, Size = rays[3], Position = UDim2.fromScale(rays[1], rays[2]), Spin = 38, ZIndex = art.ZIndex })
	end
	for i, l in loose or {} do
		Kit.looseFeather(art, l[1], l[2], l[3], l[4], i)
	end
	return f, art
end

-- a claim's burst, on theme: n feathers puff out of `at` (a UDim2 on layer), turn and drift down as they fade. layer
-- must not clip. None under Reduced Motion.
function Kit.feathers(layer, at, color, n, z)
	if UITheme.Motion and UITheme.Motion.reduced then
		return
	end
	local image = UITheme.image("vfx_feather")
	local rng = Random.new()
	for i = 1, n or 10 do
		local s = rng:NextNumber(0.07, 0.12)
		local p = Instance.new(if image then "ImageLabel" else "Frame")
		p.Name = "Feather"
		p.AnchorPoint = CENTER
		p.BackgroundTransparency = if image then 1 else 0
		p.BorderSizePixel = 0
		p.SizeConstraint = Enum.SizeConstraint.RelativeYY
		p.Size = UDim2.fromScale(s, if image then s else s * 0.3)
		p.Position = at
		p.Rotation = rng:NextInteger(0, 359)
		p.ZIndex = z or (layer.ZIndex + 60)
		local tone = if i % 3 == 0 then C.White else color or C.Gold
		if image then
			p.Image, p.ImageColor3 = image, tone
		else
			p.BackgroundColor3 = tone
		end
		p.Parent = layer
		local a = (i + rng:NextNumber(-0.4, 0.4)) / (n or 10) * math.pi * 2
		local r = rng:NextNumber(0.1, 0.2)
		local mid = at + UDim2.fromScale(math.cos(a) * r / math.max(layer.AbsoluteSize.X / math.max(layer.AbsoluteSize.Y, 1), 0.1), math.sin(a) * r - 0.05)
		local fall = rng:NextNumber(0.7, 1.1)
		TweenService:Create(p, TweenInfo.new(0.28, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = mid }):Play()
		task.delay(0.28, function() -- not as a delayed tween: played together, it cancels the puff
			TweenService:Create(p, TweenInfo.new(fall, Enum.EasingStyle.Sine, Enum.EasingDirection.In), {
				Position = mid + UDim2.fromScale(rng:NextNumber(-0.03, 0.03), rng:NextNumber(0.12, 0.24)),
				Rotation = p.Rotation + rng:NextInteger(-160, 160),
				[if image then "ImageTransparency" else "BackgroundTransparency"] = 1,
			}):Play()
		end)
		task.delay(fall + 0.35, function()
			p:Destroy()
		end)
	end
end

---------------------------------------------------------------------------------------------------------- rarity halo
-- Day 25 (owner, 2026-12-19: "I really liked the background halo / feather glow effect in the shop and the wing ones
-- look excellent too. Make sure to put more effort into those and implement them elsewhere too. Make those background
-- effects for high rarity pets in the pets menu aswell as index"): the Shop's breathing halo ring and drifting feathers
-- and the Wings' slow rays and soft light, as one effect behind a picture. Back to front: a bloom in the colour with a
-- lighter core, slow rays (two wheels turning against each other on Divine, Cosmic and Supreme), a breathing ring,
-- thin rings rippling outward and feathers that drift out from the middle, turn and fade. Legendary and up only
-- (Kit.HALO); the rarer, the stronger (Power: brighter, more ripples and feathers, faster rays), each in its own
-- colours, Cosmic over a nebula, Supreme in a turning rainbow, Secret a dark core in teal ripples and a rune ring with
-- no rays or feathers; Ascended on two wings of light that open and close while feathers rise, Primordial a black core whose
-- cracks of fire creep outward and flare with every ripple (both of as few images as Secret). It is the base layer under the tier effects of qa/canvas/15-pet-animations (T3 Legends, T4
-- Ascended, T5 Secret): Legendary's rays turn 8 degrees a second, as there, and nothing here moves the pet. UI images
-- only (ParticleEmitters draw neither in a ViewportFrame nor in a ScreenGui).
-- Cost: a halo makes its images the first time it is on screen; one RenderStepped driver moves the halos on screen 30
-- times a second, at most Kit.HALO_CAP of them (the strongest first), and stops when no halo is left; the rest hold
-- still. Reduced Motion: every halo holds still.
Kit.HALO = {
	Legendary = { Power = 1, Color = Color3.fromRGB(255, 196, 40), Accent = Color3.fromRGB(255, 238, 160) },
	Mythic = { Power = 2, Color = Color3.fromRGB(255, 64, 140), Accent = Color3.fromRGB(255, 196, 226) },
	Sacred = { Power = 3, Color = Color3.fromRGB(255, 222, 140), Accent = Color3.fromRGB(255, 250, 232), Feather = Color3.fromRGB(255, 208, 84) },
	Divine = { Power = 4, Color = Color3.fromRGB(255, 196, 100), Accent = Color3.fromRGB(255, 244, 205), Twin = true },
	Celestial = { Power = 5, Color = Color3.fromRGB(160, 168, 255), Accent = Color3.fromRGB(228, 232, 255) },
	Eternal = { Power = 6, Color = Color3.fromRGB(255, 120, 130), Accent = Color3.fromRGB(255, 214, 206) },
	Cosmic = { Power = 7, Color = Color3.fromRGB(240, 90, 255), Accent = Color3.fromRGB(150, 136, 255), Twin = true, Nebula = true },
	Supreme = { Power = 8, Color = Color3.fromRGB(255, 255, 255), Accent = Color3.fromRGB(255, 255, 255), Twin = true, Rainbow = true },
	Secret = { Power = 9, Color = Color3.fromRGB(40, 255, 230), Accent = Color3.fromRGB(170, 255, 244), Dark = true },
	Ascended = { Power = 10, Color = Color3.fromRGB(120, 180, 255), Accent = Color3.fromRGB(244, 250, 255), NoRays = true, Wings = true },
	Primordial = { Power = 11, Color = Color3.fromRGB(255, 92, 20), Accent = Color3.fromRGB(255, 190, 90), Dark = true, Fire = true },
	Starborn = { Power = 12, Color = Color3.fromRGB(255, 214, 96), Accent = Color3.fromRGB(196, 214, 255), Feather = Color3.fromRGB(255, 255, 255), Twin = true }, -- event and limited pets (PetsConfig.EventRarities)
}
Kit.HALO_CAP = 16
local HALO_RUN = {
	List = {}, Active = {}, Conn = nil, Scan = 0, Tick = 0, Note = "",
	Rainbow = ColorSequence.new({
		ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 90, 90)), ColorSequenceKeypoint.new(0.17, Color3.fromRGB(255, 170, 60)),
		ColorSequenceKeypoint.new(0.33, Color3.fromRGB(255, 240, 90)), ColorSequenceKeypoint.new(0.5, Color3.fromRGB(110, 255, 120)),
		ColorSequenceKeypoint.new(0.67, Color3.fromRGB(80, 220, 255)), ColorSequenceKeypoint.new(0.83, Color3.fromRGB(120, 120, 255)),
		ColorSequenceKeypoint.new(1, Color3.fromRGB(255, 100, 230)),
	}),
}

-- on screen: shown (every GUI parent visible, its ScreenGui on), inside the viewport and inside every clipping parent
-- (a list scrolled past it, a tile's edge)
local function haloShown(h)
	local f = h.Frame
	if not (h.On and f.Visible) then
		return false
	end
	if not h.Gui then
		local gui = f:FindFirstAncestorWhichIsA("LayerCollector")
		if not gui then
			return false
		end
		h.Gui, h.Chain, h.Clips = gui, {}, {}
		local a = f.Parent
		while a and a ~= gui do
			if a:IsA("GuiObject") then
				table.insert(h.Chain, a)
				if a.ClipsDescendants then
					table.insert(h.Clips, a)
				end
			end
			a = a.Parent
		end
	end
	if not h.Gui.Enabled then
		return false
	end
	for _, a in h.Chain do
		if not a.Visible then
			return false
		end
	end
	local p, s = f.AbsolutePosition, f.AbsoluteSize
	local cam = workspace.CurrentCamera
	local v = if cam then cam.ViewportSize else Vector2.new(10000, 10000)
	if s.X < 6 or p.X > v.X or p.Y > v.Y or p.X + s.X < 0 or p.Y + s.Y < -80 then
		return false
	end
	for _, c in h.Clips do
		local cp, cs = c.AbsolutePosition, c.AbsoluteSize
		if p.X > cp.X + cs.X or p.Y > cp.Y + cs.Y or p.X + s.X < cp.X or p.Y + s.Y < cp.Y then
			return false
		end
	end
	return true
end

local function haloDrive(dt)
	local R = HALO_RUN
	R.Scan -= dt
	if R.Scan <= 0 then
		R.Scan = 0.1
		local s0 = os.clock()
		table.clear(R.Active)
		local built = 0
		for i = #R.List, 1, -1 do
			local h = R.List[i]
			if h.Dead or not h.Frame.Parent then
				table.remove(R.List, i)
			else
				if haloShown(h) then
					if not h.Built then
						h.Build()
						h.Step(os.clock() + h.Phase)
					end
					table.insert(R.Active, h)
				end
				built += if h.Built then 1 else 0
			end
		end
		local shown, cap = #R.Active, Kit.HALO_CAP
		local lp = if RunService:IsStudio() then Players.LocalPlayer else nil
		if lp and type(lp:GetAttribute("QAHaloCap")) == "number" then -- Studio QA: tools/panel_look_shots.py --v4 times the grid with 0
			cap = lp:GetAttribute("QAHaloCap")
		end
		if shown > cap then
			table.sort(R.Active, function(a, b)
				return a.Power > b.Power
			end)
			for i = shown, cap + 1, -1 do
				R.Active[i] = nil
			end
		end
		if lp then -- tools/panel_look_shots.py --v4 reads them: halos alive / built / on screen / moving, and the moving ones' cost
			local note = string.format("%d/%d/%d/%d", #R.List, built, shown, #R.Active)
			if note ~= R.Note then
				R.Note = note
				lp:SetAttribute("QAHalos", note)
			end
			lp:SetAttribute("QAHaloCostUs", math.floor((R.Cost or 0) * 1e6 + 0.5)) -- one update of every moving halo, averaged
			lp:SetAttribute("QAHaloScanUs", math.floor((os.clock() - s0) * 1e6 + 0.5)) -- this scan of every halo (10 a second)
		end
		if #R.List == 0 then
			R.Conn:Disconnect()
			R.Conn = nil
			return
		end
	end
	R.Tick += dt
	if R.Tick < 1 / 20 or (UITheme.Motion and UITheme.Motion.reduced) then -- 20 a second: slow light, a full grid's cost
		return
	end
	R.Tick = 0
	local t = os.clock()
	for _, h in R.Active do
		h.Step(t + h.Phase)
	end
	R.Cost = (R.Cost or 0) * 0.9 + (os.clock() - t) * 0.1
end

-- Kit.halo(parent, style, o): style = a rarity (below Legendary: no halo) or a table like Kit.HALO's (Power, Color,
-- Accent, Feather, Twin, Nebula, Rainbow, Dark, Wings, Fire, NoRays, NoRings, Turn, Bloom). o: Name, Position (UDim2, the middle), Size (1, in the
-- parent's height, or width with By = "X"), By, ZIndex, Light (0 .. 1: paler colours and a stronger light, for a fill of
-- the halo's own hue, where a gold halo on a gold tile vanished), Ring (0.74: the ring's size in the halo, larger round a
-- big pet). Returns h: h.Set(style) swaps it (returns whether it
-- shows), h.On, h.Frame.
function Kit.halo(parent, style, o)
	o = o or {}
	local box = UITheme.frame(parent, { Name = o.Name or "Halo", Transparency = 1, Position = o.Position, ZIndex = o.ZIndex or parent.ZIndex, Visible = false })
	local k = o.Size or 1
	box.Size = UDim2.fromScale(k, k)
	box.SizeConstraint = if o.By == "X" then Enum.SizeConstraint.RelativeXX else Enum.SizeConstraint.RelativeYY
	box:SetAttribute("Decor", true) -- light behind a pet, not a row (tools/panel_look_shots.py CARDCHECK)
	local h = { Frame = box, On = false, Built = false, Power = 0, Phase = math.random() * 20 }
	local L = {}
	local light, ringK = o.Light or 0, o.Ring or 0.74
	local function img(name, asset, z, size, color, alpha)
		local id = if asset == "glow" then UITheme.Images.Glow else UITheme.image(asset)
		if not id or id == "" then
			return nil
		end
		local im = Instance.new("ImageLabel")
		im.Name = name
		im.AnchorPoint = CENTER
		im.BackgroundTransparency = 1
		im.Image = id
		im.ImageColor3 = color
		im.ImageTransparency = 1 - alpha
		im.Position = UDim2.fromScale(0.5, 0.5)
		im.Size = UDim2.fromScale(size, size)
		im.ZIndex = z
		im.Parent = box
		return im
	end
	local function piece(name, z, size, color, alpha) -- one of the tier scenes' pictures (TierArt)
		local a = TierArt[name]
		local im = img(name, a[1], z, size, color, alpha)
		if im then
			im.ImageRectOffset, im.ImageRectSize = Vector2.new(a[2] + 1, a[3] + 1), Vector2.new(a[4] - 2, a[5] - 2)
		end
		return im
	end
	function h.Build()
		box:ClearAllChildren()
		table.clear(L)
		h.Built = true
		local s = h.Style
		if not s then
			return
		end
		local p = s.Power or 1
		local col, acc = s.Color or C.White, s.Accent or s.Color or C.White
		local fea = s.Feather or acc
		if light > 0 then
			col, acc, fea = col:Lerp(C.White, light), acc:Lerp(C.White, light * 0.6), fea:Lerp(C.White, light * 0.6)
		end
		L.turn = s.Turn or (46 - 2.5 * (p - 1)) -- seconds a turn of the rays: Legendary 46, 8 degrees a second (T3's)
		L.bloomA = math.min(0.9, (s.Bloom or (if s.Dark then 0.6 else math.min(0.85, 0.46 + 0.035 * p))) + 0.15 * light)
		L.bloom = img("Bloom", "glow", 1, 1, col, L.bloomA)
		if s.Nebula then
			L.nebula = img("Nebula", "vfx_nebula", 1, 0.92, acc, 0.5)
		end
		if s.Dark then -- T5: a dark core in a teal rim
			img("Core", "glow", 2, 0.6, C.Black, 0.8)
			if s.Fire then
				L.creep = { piece("creep", 3, 1.2, C.White, 0), piece("creep", 3, 1.2, C.White, 0) }
				L.veins = piece("veins", 3, 1.2, C.White, 0)
			else
				L.rune = img("Rune", "vfx_rune_ring", 3, 0.84, col, 0.42)
			end
		else
			img("Core", "glow", 2, 0.46, acc, math.min(0.6, 0.3 + 0.03 * p))
			if not s.NoRays then
				L.rays = img("Rays", "ui_rays", 3, 1, col:Lerp(C.White, 0.45), math.min(0.75, 0.26 + 0.03 * p + 0.35 * light))
				if s.Twin then
					L.twin = img("Twin", "ui_rays", 3, 0.78, acc, math.min(0.6, 0.2 + 0.025 * p + 0.25 * light))
				end
			end
			if s.Wings then
				L.wings = { piece("lightwing", 3, 0.5, C.White, 0.9), piece("lightwing", 3, 0.5, C.White, 0.9) }
				if L.wings[2] then -- the left one is its mirror image
					local w = L.wings[2]
					w.ImageRectOffset, w.ImageRectSize = w.ImageRectOffset + Vector2.new(w.ImageRectSize.X, 0), w.ImageRectSize * Vector2.new(-1, 1)
				end
			end
		end
		L.ringA = math.min(0.92, 0.5 + 0.04 * p + 0.25 * light)
		if not s.NoRings then
			L.ring = img("Ring", "vfx_ring", 4, ringK, col:Lerp(C.White, 0.35), L.ringA)
		end
		L.ripA, L.ripP, L.ripples, L.feathers = math.min(0.85, 0.5 + 0.04 * p), if s.Fire then 2.5 else 2.8 - 0.1 * p, {}, {}
		for i = 1, (if s.NoRings or s.Wings then 0 elseif s.Fire then 1 elseif s.Dark then 3 else 1 + (p + 1) // 4) do
			table.insert(L.ripples, img("Ripple" .. i, "vfx_ring_hd", 4, 0.5, acc, 0))
		end
		if not s.Dark then
			L.fA, L.fP = math.min(0.9, 0.6 + 0.04 * p), if s.Wings then 5 else 4.4 - 0.18 * p -- a feather's peak opacity; seconds to drift out
			for i = 1, if s.Wings then 2 else 2 + math.ceil(p / 2) do
				local f = img("Feather" .. i, "vfx_feather", 5, 0.15, fea, 0)
				if f and i % 2 == 0 then -- every other feather is the mirror image (it points up and to the left)
					f.ImageRectOffset, f.ImageRectSize = Vector2.new(256, 0), Vector2.new(-256, 256)
				end
				table.insert(L.feathers, f)
			end
		end
		L.grads = {}
		if s.Rainbow then
			local tint = { L.rays, L.twin, L.ring, L.ripples[1], L.ripples[2], L.ripples[3] }
			for i = 1, 6 do
				if tint[i] then
					local g = Instance.new("UIGradient")
					g.Color = HALO_RUN.Rainbow
					g.Parent = tint[i]
					table.insert(L.grads, g)
				end
			end
		end
	end
	function h.Step(t)
		if not h.Built then
			return
		end
		local b = (1 + math.sin(t * 2.4)) / 2 -- the breath, 0 .. 1 every 2.6 s
		if L.rays then
			L.rays.Rotation = (t * 360 / L.turn) % 360
		end
		if L.twin then
			L.twin.Rotation = -(t * 360 / (L.turn * 1.5)) % 360
		end
		if L.rune then
			L.rune.Rotation = (t * 6) % 360
		end
		if L.nebula then
			L.nebula.Rotation = (t * 4) % 360
		end
		if L.veins then -- every crack flares as the ripple sets out
			L.veins.ImageTransparency = 1 - 0.85 * math.exp(-(t % L.ripP) * 2.2)
		end
		for i, c in L.creep or {} do -- 8 pictures of the fire's way outward: the two take turns, so it glides from one to the next
			local k = t / 9 % 1 * 8
			local n = if i == 1 then 2 * ((k + 1) // 2) else 2 * (k // 2) + 1
			c.ImageTransparency = 0.1 + 0.9 * math.abs(k - n)
			c.ImageRectOffset = Vector2.new(n % 4 * 256 + 1, n % 8 // 4 * 256 + 1)
		end
		for i, w in L.wings or {} do -- they turn about their roots, beside the middle
			local side, k = if i == 1 then 1 else -1, (1 + math.sin(t * 0.8)) / 2
			local a = math.rad(24 - 30 * k) * side
			local x, y = 0.2 * side, -0.15
			w.Rotation = math.deg(a)
			w.Position = UDim2.fromScale(0.5 + 0.05 * side + x * math.cos(a) - y * math.sin(a), 0.52 + x * math.sin(a) + y * math.cos(a))
		end
		if L.bloom then
			L.bloom.ImageTransparency = 1 - L.bloomA * (0.85 + 0.15 * b)
		end
		if L.ring then
			local r = ringK * (0.973 + 0.068 * b)
			L.ring.Size = UDim2.fromScale(r, r)
			L.ring.ImageTransparency = 1 - L.ringA * (0.7 + 0.3 * b)
		end
		local n = #(L.ripples or {})
		for i, r in L.ripples or {} do
			local u = (t / L.ripP + (i - 1) / n) % 1
			local q = 0.4 + 0.58 * u
			r.Size = UDim2.fromScale(q, q)
			r.ImageTransparency = 1 - L.ripA * math.min(1, u * 5) * (1 - u) ^ 1.5
		end
		n = #(L.feathers or {})
		for i, f in L.feathers or {} do
			local c = t / L.fP + (i - 1) / n
			local u = c % 1
			local a = (i - 1) * 2 * math.pi / n + math.floor(c) * 2.39996 + u * 0.55 -- each new feather a golden angle on
			local r = 0.14 + 0.32 * u
			f.Position = UDim2.fromScale(0.5 + r * math.cos(a), 0.5 + r * math.sin(a))
			f.Rotation = math.deg(a) + (if i % 2 == 0 then 136 else 44) + u * 50 -- tip outward, turning as it goes
			if L.wings then -- Ascended's go up
				f.Position = UDim2.fromScale(0.5 + 0.3 * math.cos(a - u * 0.55) + 0.03 * math.sin(u * 9), 0.86 - 0.72 * u)
				f.Rotation = 20 * math.sin(u * 7 + i)
			end
			f.ImageTransparency = 1 - L.fA * math.sin(math.pi * u) ^ 1.3
			local q = 0.13 + 0.06 * u
			f.Size = UDim2.fromScale(q, q)
		end
		for _, g in L.grads or {} do
			g.Rotation = (t * 45) % 360
		end
	end
	function h.Set(st)
		local s = if type(st) == "table" then st else Kit.HALO[st or ""]
		if s == h.Style then
			return h.On
		end
		local was = h.Built and h.On
		h.Style, h.On, h.Power = s, s ~= nil, if s then s.Power or 1 else 0
		box.Visible = h.On
		box:ClearAllChildren()
		table.clear(L)
		h.Built = false
		if h.On and was then -- on screen already: no blink while the driver comes round
			h.Build()
			h.Step(os.clock() + h.Phase)
		end
		return h.On
	end
	box.Destroying:Connect(function()
		h.Dead = true
	end)
	table.insert(HALO_RUN.List, h)
	if not HALO_RUN.Conn then
		HALO_RUN.Conn = RunService.RenderStepped:Connect(haloDrive)
	end
	h.Set(style)
	return h
end

---------------------------------------------------------------------------------------------------------- 3D side card
-- Day 22 (owner: "Where is the tilted / 3d Pets look?", "the stats is like a 3d Menu to its side"; measured on TSR-05,
-- docs/PETS_SCREEN_PLAN.md section 3): TSR's stat card is a thick card turned toward you.
-- Day 25 (owner, 2026-12-19: "The shadows and buttons for the layout of the 3D menu arent aligned. This was a issue
-- witht the pets menu too"): Day 22 drew the card as a perspective picture (a trapezoid) and turned every row by the
-- picture's edge angle at its height, so the rows, the stat box and the buttons crossed the face's bevel and the slab's
-- side slid against the face. Now the card is one straight slab turned as a whole (Tilt degrees): the face, its side
-- and its shadow are siblings in one turned frame, and the rows are straight children of the face, so all of it turns
-- together and the side and the shadow sit exactly under the face. tools/panel_look_shots.py measures that (CARDCHECK).
-- Day 25 v4 (owner, 2026-12-19: "our pets menu no longer really looks 3D it just looks tilted?"): the side is a stack of
-- Steps copies of the face's shape, each a step lower and to the right (Side of the step down, in px), in the face's own
-- colour darkened more toward the back (a dark side vanished on the dimmed world), so the slab shows a thickness on its
-- foot and its right side; a soft contact shadow lies under the back copy; the face is lit from the top left (a bright bevel line along its top and left edges, a light-to-dark wash
-- across it, "Shade") and a slow sheen crosses it now and then. Every copy keeps the face's size and corner and declares
-- its step (attribute SlabStep, in the turned frame's Scale), so CARDCHECK can still prove the alignment to the pixel.
-- X, Y, W, H: the face's box on the card; Depth, Drop, Blur: shares of the card's height.
Kit.CARD3D = { Aspect = 0.6, X = 0.5, Y = 0.47, W = 0.9, H = 0.9, Tilt = -3, Depth = 0.04, Side = 0.6, Steps = 9, Drop = 0.012, Blur = 0.03 }

-- o: Name, Rect (a box on parent; the card keeps its Aspect inside it), Aspect (width / height, Kit.CARD3D.Aspect),
-- ZIndex. Returns c:
--   c.Holder   the box on parent; c.Frame the whole card in it: move, turn or squash it
--   c.Face     the face's box: rows go in it
--   c.Row(name, v, h, w, x, into)  a see-through row centred at height v (0 top .. 1 foot) of the face, h tall, w wide
--              (1), centred on x (0.5); `into` = another parent with the face's box
--   c.Paint(seq, wall)  the face's ColorSequence and the edges' colour (wall, darker); the side is the face's brightest
--              colour, darker toward the back
--   c.Sheen()  one sweep of light across the face
function Kit.card3D(parent, o)
	o = o or {}
	local S = Kit.CARD3D
	local aspect = o.Aspect or S.Aspect
	local z = o.ZIndex or (parent.ZIndex + 1)
	local holder = UITheme.frame(parent, { Name = o.Name or "Card3D", Transparency = 1, ZIndex = z })
	if o.Rect then
		Kit.place(holder, o.Rect[1], o.Rect[2], o.Rect[3], o.Rect[4])
	end
	UITheme.aspect(holder, aspect)
	local f = UITheme.frame(holder, { Name = "Card", Transparency = 1, ZIndex = z })
	local tilt = UITheme.frame(f, { Name = "Tilt", Transparency = 1, ZIndex = z })
	tilt.Rotation = S.Tilt
	local c = { Holder = holder, Frame = f }
	local N, sx = S.Steps, S.Side * S.Depth / aspect -- sx: the back copy's step to the right, in the card's widths
	local function layer(name, k, zi, color) -- k: 0 the face .. 1 the back of the slab
		local l = UITheme.frame(tilt, { Name = name, Color = color, Size = UDim2.fromScale(S.W, S.H), Position = UDim2.fromScale(S.X + k * sx, S.Y + k * S.Depth), ZIndex = zi })
		UITheme.corner(l, 0.05)
		if k > 0 then
			l:SetAttribute("SlabStep", Vector2.new(k * sx, k * S.Depth))
		end
		return l
	end
	-- the contact shadow: the slab's shape in faint copies, each a little bigger, under its back copy and a little lower
	-- (not the soft shadow picture: turned with the card, a nine-slice shows its seams as hairlines)
	for k = 1, 5 do
		local soft = layer("FillShadow", 1, 1, C.Black)
		soft.BackgroundTransparency = 0.96
		soft.Size += UDim2.fromScale(0.4 * k * S.Blur / aspect, 0.4 * k * S.Blur)
		soft.Position += UDim2.fromScale(0, S.Drop)
		soft:SetAttribute("SlabStep", Vector2.new(sx, S.Depth + S.Drop))
	end
	local sides = {}
	for k = N, 1, -1 do
		sides[k] = layer("Side" .. k, k / N, 2 + N - k, UITheme.Look.Wall)
		sides[k]:SetAttribute("SlabLayer", "Side" .. k)
	end
	local backEdge = UITheme.outline(sides[N], { LightAlpha = 0 })
	c.Fill = layer("Fill", 0, N + 2, C.White)
	local faceEdge, faceLight = UITheme.outline(c.Fill, { LightAlpha = 0.9 })
	c.Fill:SetAttribute("SlabFace", true)
	c.Grad = Instance.new("UIGradient")
	c.Grad.Rotation = 90
	c.Grad.Parent = c.Fill
	-- the bevel: the light line bright along the whole top and left edges, fading down the right and along the foot
	local bevel = faceLight:FindFirstChildOfClass("UIGradient") or Instance.new("UIGradient")
	bevel.Rotation = 45
	bevel.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.45, 0.1), NumberSequenceKeypoint.new(0.7, 1), NumberSequenceKeypoint.new(1, 1) })
	bevel.Parent = faceLight
	-- the light across the face: a little lighter at the top left, darker toward the foot on the right
	local shade = layer("Shade", 0, N + 3, C.White)
	local wash = Instance.new("UIGradient")
	wash.Rotation = bevel.Rotation
	wash.Color = ColorSequence.new(C.White, C.Black)
	wash.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.72), NumberSequenceKeypoint.new(0.35, 1), NumberSequenceKeypoint.new(0.6, 1), NumberSequenceKeypoint.new(1, 0.5) })
	wash.Parent = shade
	local sheen = layer("Sheen", 0, N + 4, C.White)
	local sg = Instance.new("UIGradient")
	sg.Rotation = 20
	sg.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.4, 1), NumberSequenceKeypoint.new(0.5, 0.6), NumberSequenceKeypoint.new(0.6, 1), NumberSequenceKeypoint.new(1, 1) })
	sg.Offset = Vector2.new(-1, 0)
	sg.Parent = sheen
	c.Face = UITheme.frame(tilt, { Name = "Face", Transparency = 1, Size = UDim2.fromScale(S.W, S.H), Position = UDim2.fromScale(S.X, S.Y), ZIndex = N + 5 })
	function c.Row(name, v, h, w, x, into)
		return UITheme.frame(into or c.Face, { Name = name, Transparency = 1, Size = UDim2.fromScale(w or 1, h), Position = UDim2.fromScale(x or 0.5, v), ZIndex = 2 })
	end
	function c.Paint(seq, wall)
		c.Grad.Color = seq
		local lit = wall
		for _, kp in seq.Keypoints do
			local v = kp.Value
			if v.R + v.G + v.B > lit.R + lit.G + lit.B then
				lit = v
			end
		end
		for k, l in sides do
			l.BackgroundColor3 = lit:Lerp(C.Black, 0.42 + 0.38 * (k - 1) / math.max(N - 1, 1))
		end
		faceEdge.Color, backEdge.Color = wall:Lerp(C.Black, 0.55), wall:Lerp(C.Black, 0.7)
	end
	local reduced = UITheme.Motion and UITheme.Motion.reduced
	local function sweep(secs, style)
		sg.Offset = Vector2.new(-1, 0)
		TweenService:Create(sg, TweenInfo.new(secs, style, Enum.EasingDirection.Out), { Offset = Vector2.new(1, 0) }):Play()
	end
	function c.Sheen()
		if not reduced then
			sweep(0.8, Enum.EasingStyle.Quad)
		end
	end
	if not reduced then -- now and then a slow light crosses the face while the card is shown
		task.spawn(function()
			while holder.Parent do
				task.wait(6.5)
				if holder.Parent and holder.Visible and holder.AbsoluteSize.X > 0 then
					sweep(1.6, Enum.EasingStyle.Sine)
				end
			end
		end)
	end
	return c
end

return Kit
