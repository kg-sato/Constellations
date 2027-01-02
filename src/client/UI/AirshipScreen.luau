--!nocheck
-- AirshipScreen: the window of the pet airship (owner, 2026-12-26: "Remake the ship to have a better UI and features"; AirshipConfig,
-- AirshipServer). Left, always there: the ship itself with its crew on deck, flapping through the sky of the trip it sails, the way to
-- the next crate and the button that opens what lies in the hold. Right, one tab at a time:
--   TRIPS      where it sails: one for every section from UnlockZone on
--   CREW       its places (a tap takes a pet off) and the pets that may go (not in the pen, not equipped; a tap puts one aboard), best
--              carry first; Best Crew fills the places. The number on a pet = how much of its place's load it carries; the star = it
--              comes from the section of this trip and carries more (AirshipConfig.CarryOf)
--   UPGRADE    three things to make better, each with its own price
--   TREASURES  what the crates brought, and which trip the missing ones are on
-- A crate holds a boost for one of the next flights (own.Boost = { M, a perk? }): xM luck since 2027-01-01 (owner: "Instead of the airship giving 10x
-- money on the next run ... have it give the equivalent luck instead"), money until then; what waits stands in the top bar (HUDController).
-- OPEN opens every crate there is: they burst one after another, a golden or rainbow one after a moment; a tap hurries, DONE ends it.
-- Before section AirshipConfig.UnlockZone the ship stands dark. The server decides, this only shows it (snapshot key Airship).
-- Studio: the LocalPlayer's QAAirship = '{"Zone":13,"Trip":"Luck","Speed":3,"Cargo":2,"Cabin":2,"Crew":2,"Crates":4,"NextIn":95,
-- "Treasures":5,"Cash":4e13,"Tab":"Crew"}' (each may be left out) shows the window with made-up data in which every button works;
-- QAOpenScreen = "Airship" opens it.
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local AirshipConfig = require(Config:WaitForChild("AirshipConfig"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))
local AirshipDock = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("AirshipDock"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local Fx = require(script.Parent:WaitForChild("RewardFx"))
local PopScene = require(script.Parent:WaitForChild("PopScene"))
local PenOffer = require(script.Parent:WaitForChild("PenOffer"))
local TierScene = require(script.Parent:WaitForChild("TierScene"))
local WindowScene = require(script.Parent:WaitForChild("WindowScene"))
local UIText = require(script.Parent:WaitForChild("UIText"))

local AirshipScreen = {}
AirshipScreen.Window = { Look = "TSR", Size = { 0.84, 0.76 } }

local hex = Color3.fromHex
local At, TRIPS, TREASURES = AirshipConfig.At, AirshipConfig.Trips, AirshipConfig.Treasures
local MOST = AirshipConfig.Upgrades.Cabin.Slots[#AirshipConfig.Upgrades.Cabin.Slots] -- places the ship has in the end
local BUY, QUIET = "LimeTSR", "Slate" -- a button that can be used, one that cannot
local CORNER = 0.085 -- the Shop's cards
local WAIT = 4 -- seconds until a button works again when no answer comes
local WELL = Color3.fromRGB(8, 10, 18) -- an empty place, as in the pen row
local WHITE = Color3.new(1, 1, 1)
local FACE = { -- the Shop's faces: a trip's, an upgrade's, a crate's, one that is not open yet
	Money = { hex("#7CF7D2"), hex("#0C9C86") }, Luck = { hex("#E6FF66"), hex("#5BB512") }, Power = { hex("#8AE8FF"), hex("#2C68F5") },
	Pet = { hex("#FFA6D8"), hex("#E0439B") }, Treasure = { hex("#C3A8FF"), hex("#5B36E6") }, Gold = { hex("#FFE55C"), hex("#FF8F1F") },
	Rainbow = { hex("#FF9AD5"), hex("#6A5BFF") }, Speed = { hex("#8AE8FF"), hex("#2C68F5") }, Cargo = { hex("#FFE55C"), hex("#FF8F1F") },
	Cabin = { hex("#C3A8FF"), hex("#5B36E6") }, Wood = { hex("#8AE8FF"), hex("#2C68F5") }, Dark = { hex("#4A5A92"), hex("#1A2247") },
}
local LIGHT = { Wood = hex("#FFD24A"), Gold = hex("#FFC21F"), Rainbow = hex("#FF8BE6") } -- what shines out of a crate

local function sfx(key, opts)
	Kit.State().PlaySfx(key, opts)
end
local function at(w, h, x, y, cw, ch) -- px from the top left corner of a card of w x h -> its shares
	return { (x + cw / 2) / w, (y + ch / 2) / h, cw / w, ch / h }
end
local function perf()
	local s = Kit.State()
	return s ~= nil and s.Settings.LowEffects == true
end
local function crateOf(key)
	for _, c in AirshipConfig.Crates do
		if c.Key == key then
			return c
		end
	end
	return AirshipConfig.Crates[1]
end
local function treasureOf(id)
	for _, t in TREASURES do
		if t.Id == id then
			return t
		end
	end
	return nil
end

-- Studio only: see QAAirship above
local function madeUp()
	local raw = if RunService:IsStudio() then Kit.Attr("QAAirship") else nil
	if type(raw) ~= "string" or raw == "" then
		return nil
	end
	local ok, f = pcall(HttpService.JSONDecode, HttpService, raw)
	f = if ok and type(f) == "table" then f else {}
	f.Speed, f.Cargo, f.Cabin = f.Speed or 1, f.Cargo or 1, f.Cabin or 1
	f.Crates, f.Zone, f.Cash = f.Crates or 0, f.Zone or AirshipConfig.UnlockZone, f.Cash or 4e13
	f.Pets = {}
	for i = 1, 26 do
		local def = PetsConfig.List[(i * 11 + 60) % #PetsConfig.List + 1]
		f.Pets[i] = { Uid = "qa" .. i, Def = def, Pet = { SpeciesId = def.Id, Rarity = def.Rarity, SizeTier = "Normal", MutMod = "None", OneIn = 3.7 ^ i } }
	end
	local crew, found = {}, {}
	for i = 1, tonumber(f.Crew) or 0 do
		crew[i] = "qa" .. i
	end
	for i = 1, tonumber(f.Treasures) or 0 do
		found[TREASURES[i].Id] = true
	end
	f.Crew, f.Treasures = crew, found
	local function sail(seconds)
		f.NextAt = if #f.Crew > 0 and f.Crates < At(f, "Cabin", "Hold") then workspace:GetServerTimeNow() + seconds else nil
	end
	sail(f.NextIn or At(f, "Speed", "Seconds"))
	function f.Step()
		if f.NextAt and f.NextAt <= workspace:GetServerTimeNow() then
			f.Crates += 1
			sail(At(f, "Speed", "Seconds"))
		end
	end
	function f.Act(action, payload)
		if action == "AirshipOpen" then
			local got = {}
			for i = 1, f.Crates do
				local extra = ({ false, { Kind = "Pet", Pet = f.Pets[i + 7].Pet }, { Kind = "WingPower", Amount = 48200 }, false })[(i - 1) % 4 + 1]
				got[i] = { Tier = AirshipConfig.Crates[({ 1, 1, 2, 3, 1 })[(i - 1) % 5 + 1]].Key, Boost = { M = 9 + 4 * i, Perfect = i % 8 == 5 or nil, Size = if i % 8 == 0 then "Large" else nil, Shiny = i % 8 == 6 or nil }, Extra = extra or nil, Treasure = if i % 5 == 4 or i % 8 == 5 then "crown" else nil }
			end
			f.Crates = 0
			f.Treasures.crown = f.Treasures.crown or #got >= 4 or nil
			if not f.NextAt then
				sail(At(f, "Speed", "Seconds"))
			end
			return true, { Got = got, Crates = 0 }
		elseif action == "AirshipUpgrade" then
			f[payload.Key] += 1
			f.Cash -= AirshipConfig.Upgrades[payload.Key].Cost[f[payload.Key]]
		elseif action == "AirshipTrip" then
			f.Trip = payload.Trip
		else
			f.Crew = payload.Crew
		end
		if not f.NextAt or #f.Crew == 0 then
			sail(At(f, "Speed", "Seconds"))
		end
		return true, {}
	end
	return f
end

---------------------------------------------------------------------------------------------------------- pieces
local function hit(parent, name, onTap, share) -- a see-through button; the caller puts the picture on it
	local b = Instance.new("TextButton")
	b.Name, b.Text, b.AutoButtonColor, b.BorderSizePixel, b.BackgroundTransparency = name, "", false, 0, 1
	b.AnchorPoint, b.ZIndex = Kit.CENTER, parent.ZIndex + 1
	Kit.place(b, 0.5, 0.5, share or 0.92, share or 0.92)
	b.Parent = parent
	b.Activated:Connect(onTap)
	if UITheme.QAActions then
		UITheme.QAActions[b] = onTap
	end
	return b
end

local function words(parent, name, rect, glow, left)
	local l = Kit.text(parent, { Name = name, Rect = rect, ZIndex = parent.ZIndex + 6, Stroke = 0.14 })
	l:SetAttribute("SculptGlow", glow)
	if left then
		l.TextXAlignment = Enum.TextXAlignment.Left
	end
	return l
end

local function icon(parent, name, rect, z)
	return UITheme.icon(parent, name, { Name = "Icon", Size = UDim2.fromScale(rect[3], rect[4]), Position = UDim2.fromScale(rect[1], rect[2]), ZIndex = z or parent.ZIndex + 3 })
end
local function dim(holder, on) -- an icon that is not his yet: only its shape
	local image = holder:FindFirstChild("Image")
	if image then
		image.ImageColor3 = if on then hex("#101A3C") else WHITE
	end
end

-- a pet on the bag's own tile, `foot` at its foot; star = it knows the way
local function petTile(holder, def, pet, foot, star, onTap)
	local b = hit(holder, "Tile", function()
		if onTap then
			Kit.Sfx("UIClick")
			onTap()
		end
	end)
	b.BackgroundTransparency, b.Active = 0, onTap ~= nil
	local t = Kit.tsrTile(b, def.Rarity, { Corner = 0.16, Bare = true })
	local front = UITheme.frame(holder, { Name = "Front", Transparency = 1, Size = b.Size, Position = b.Position, ZIndex = b.ZIndex + 1 })
	TierScene.Mount(t.Face, def.Rarity, { Species = def.Id, Front = front, FrontZIndex = front.ZIndex + 3, Corner = 0.118, Edge = t.Rim })
	local pop = TierScene.Pop(def.Rarity)
	local view = Kit.viewport(front, "View", { 0.5, 0.45, pop, 1.1 * pop }, front.ZIndex + 2)
	Kit.petPicture(view, def.Id, pet.SizeTier, pet.MutMod, false)
	Kit.popOut(view, { Grow = 0.03, Shadow = 0.35 })
	Kit.textStyle(Kit.text(front, { Name = "Foot", Text = foot, Rect = { 0.5, 0.84, 0.94, 0.24 }, ZIndex = front.ZIndex + 4, Stroke = 0.18 }), "Cash")
	if star then
		icon(front, "icon_star", { 0.83, 0.17, 0.32, 0.32 }, front.ZIndex + 4)
	end
end

local function well(holder)
	local w = UITheme.frame(holder, { Name = "Well", Color = WELL, Transparency = 0.55, Size = UDim2.fromScale(0.92, 0.92), ZIndex = holder.ZIndex })
	UITheme.corner(w, 0.16)
	UITheme.outline(w, { LightAlpha = 0, Share = 0.0024, Min = 1.5 })
	return w
end

local YAW, PITCH = math.rad(122), math.rad(-13) -- from its right bow: it sails to the right, as its mark on the bar does
-- the ship itself in a picture: Set(look, crew, crate) builds it (crew as the attribute ShipCrew), Sailing = strong strokes, Pass() = it
-- comes in from the left. 30 pictures a second, 15 in Performance Mode, one under Reduced Motion
local function shipView(parent, rect, aspect, bag)
	local vf = Kit.viewport(parent, "Ship", rect, parent.ZIndex + 3)
	local cam = Instance.new("Camera")
	cam.FieldOfView, cam.Parent, vf.CurrentCamera = 30, vf, cam
	local v = { Frame = vf, Sailing = false }
	local world, wings, pets, base, dist, now = nil, {}, {}, CFrame.identity, 60, ""
	local props = ReplicatedStorage:WaitForChild("Assets"):WaitForChild("Props")
	local function shoot(clock)
		cam.CFrame = base * CFrame.new(0, 0.5 * math.sin(clock * 1.3), dist) * CFrame.Angles(0, 0, 0.02 * math.sin(clock * 0.9))
	end
	function v.Set(look, crew, crate)
		local key = look .. "|" .. crew .. "|" .. tostring(crate)
		local from = props:FindFirstChild("Airship" .. look)
		if key == now or not from then
			return
		end
		now = key
		if world then
			world:Destroy()
		end
		world, wings, pets = from:Clone(), {}, {}
		world:PivotTo(CFrame.identity)
		local box, size = world:GetBoundingBox()
		for _, name in { "WingR", "WingL" } do
			local p = world:FindFirstChild(name)
			local h = p and p:FindFirstChild("Hinge")
			if h then
				local hinge = CFrame.new(h.WorldPosition)
				table.insert(wings, { Part = p, Hinge = hinge, Own = hinge:Inverse() * p.CFrame, Side = if name == "WingR" then 1 else -1 })
			end
		end
		local hull = world:FindFirstChild("Hull")
		if hull then
			for i, pet in AirshipDock.Crew(hull, crew, world) do
				pets[i] = { Model = pet, At = pet:GetPivot() }
			end
			local place, one = hull:FindFirstChild("Crates"), props:FindFirstChild("AirshipCrate")
			if crate and place and one then
				local c = one:Clone()
				c:PivotTo(place.WorldCFrame)
				c.Parent = world
			end
		end
		base = CFrame.new(box.Position) * CFrame.Angles(0, YAW, 0) * CFrame.Angles(PITCH, 0, 0)
		dist = Kit.fitDistance(size, YAW, PITCH, aspect, 30) * 0.74 -- the box's corners are empty air
		shoot(0)
		world.Parent = vf
	end
	function v.Pass()
		if not Fx.reduced() then
			vf.Position = UDim2.fromScale(rect[1] - 0.9, rect[2] + 0.12)
			TweenService:Create(vf, TweenInfo.new(0.7, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = UDim2.fromScale(rect[1], rect[2]) }):Play()
		end
	end
	local clock, held, beat = 0, 0, 0
	local conn = RunService.RenderStepped:Connect(function(dt)
		held += dt
		if not world or Fx.reduced() or held < (if perf() then 1 / 15 else 1 / 31) then
			return
		end
		clock += held
		beat += held * (if v.Sailing then 5 else 2)
		held = 0
		shoot(clock)
		local up = math.sin(beat) * (if v.Sailing then 0.34 else 0.12)
		for _, w in wings do
			w.Part.CFrame = w.Hinge * CFrame.Angles(0, 0, w.Side * up) * w.Own
		end
		for i, p in pets do -- they hop in turn
			local h = math.sin(math.clamp((clock / 1.1 + i * 0.37) % #pets * 2.4, 0, 1) * math.pi)
			if h > 0 or p.Up then
				p.Up = h > 0
				p.Model:PivotTo(CFrame.new(0, 0.9 * h, 0) * p.At)
			end
		end
	end)
	bag.add(function()
		conn:Disconnect()
	end)
	return v
end

AirshipScreen.ShipView = shipView -- the card that first shows him his ship (AirshipCard) uses it too

---------------------------------------------------------------------------------------------------------- the window
function AirshipScreen.Build(body, _args, api)
	local d, bag = api.Dims, Kit.bag()
	local W, H, panel, small = d.W, d.H, body.Parent, d.Phone
	local tapPx = if d.Touch then 46 else 36
	local fake = madeUp()
	local alive = true
	bag.add(function()
		alive = false
	end)
	local tick, showPage -- forward

	local function zone()
		return if fake then fake.Zone else Kit.Num("BestZone", 1)
	end
	local function airship() -- the ship as the server last told it
		if fake then
			fake.Step()
		end
		local p = fake or Kit.Profile().Airship
		p = if type(p) == "table" then p else {}
		return { Speed = p.Speed or 1, Cargo = p.Cargo or 1, Cabin = p.Cabin or 1, Trip = AirshipConfig.TripOf(p.Trip, zone()), Crew = if type(p.Crew) == "table" then p.Crew else {},
			Crates = math.max(0, tonumber(p.Crates) or 0), NextAt = tonumber(p.NextAt), Treasures = if type(p.Treasures) == "table" then p.Treasures else {} }
	end

	Kit.featherTile(Fx.group(panel, "Backdrop", 0.04, panel.ZIndex), d.PW, d.PH, 0.16 * d.PH)
	local gap = 0.014 * W
	local open = zone() >= AirshipConfig.UnlockZone
	local sw = if not open then W elseif small then 0.5 * W else 0.57 * W
	local scene = UITheme.frame(body, { Name = "Scene", Color = hex("#1A2247"), ZIndex = body.ZIndex + 1 })
	Kit.place(scene, table.unpack(at(W, H, 0, 0, sw, H)))
	UITheme.corner(scene, 0.05)
	UITheme.outline(scene, { Dark = Kit.TSR.Edge, LightAlpha = 0.5 })
	local sky = WindowScene.Section(scene, if open then airship().Trip.Zone else AirshipConfig.UnlockZone, 0.05)

	if not open then
		local v = shipView(scene, { 0.5, 0.42, 0.9, 0.8 }, 0.9 * W / (0.8 * H), bag)
		v.Set(1, "", false)
		v.Frame.Ambient, v.Frame.LightColor, v.Frame.ImageColor3 = Color3.new(), Color3.new(), hex("#46507E")
		icon(scene, "icon_lock", { 0.5, 0.5, 0.24 * H / W, 0.24 }, scene.ZIndex + 5)
		words(scene, "Reach", { 0.5, 0.86, 0.84, 0.16 }, true).Text = "Reach section " .. AirshipConfig.UnlockZone
		Kit.watch(bag, nil, { "BestZone" }, function()
			if api.IsCurrent() and zone() >= AirshipConfig.UnlockZone then
				api.Open("Airship", {})
			end
		end)
		return bag.clear
	end

	------------------------------------------------------------------------------------------------ what the buttons ask for
	local waits = {} -- action -> the clock time until which its answer is awaited
	local answer = nil -- the last AirshipOpen's: { Ok, Info }
	local want, wantUntil = nil, 0 -- the crew just asked for: shown until the server's own says the same
	local wantTrip, wantTripUntil = nil, 0 -- so with the trip
	local function onResult(action, ok, info)
		if string.sub(tostring(action), 1, 7) ~= "Airship" then
			return
		end
		waits[action] = nil
		if action == "AirshipOpen" then
			answer = { Ok = ok, Info = if type(info) == "table" then info else {} }
		elseif action == "AirshipCrew" and not ok then
			want = nil
		elseif action == "AirshipTrip" and not ok then
			wantTrip = nil
		end
		tick()
		showPage()
	end
	local function send(action, payload)
		waits[action] = os.clock() + WAIT
		if fake then
			task.delay(0.15, function()
				onResult(action, fake.Act(action, payload))
			end)
		else
			Kit.HubAction(action, payload)
		end
	end
	local function trip()
		local now = airship().Trip
		if wantTrip and (os.clock() > wantTripUntil or wantTrip == now) then
			wantTrip = nil
		end
		return wantTrip or now
	end
	-- the pets that may be aboard, best carry first, and every pet by its uid
	local cache = nil -- { list, by, the trip }: worked out again when the bag or the trip changes
	local function pets()
		if cache and cache[3] == trip() then
			return cache[1], cache[2]
		end
		local list, by, home = {}, {}, trip().Zone
		for _, e in if fake then fake.Pets else Kit.ownedPets() do
			if e.Def then
				e.Home = e.Def.Section == home
				e.Carry = AirshipConfig.CarryOf(PetsConfig.StepOf(e.Def), e.Home)
				e.Earns = Kit.PetIncome(e.Pet, 0)
				by[e.Uid] = e
				if not e.Slot and not e.Equipped then
					table.insert(list, e)
				end
			end
		end
		table.sort(list, function(a, b)
			if a.Carry ~= b.Carry then
				return a.Carry > b.Carry
			elseif a.Earns ~= b.Earns then
				return a.Earns > b.Earns
			end
			return a.Uid < b.Uid
		end)
		cache = { list, by, trip() }
		return list, by
	end
	local function aboard(by) -- the uids aboard that are still in the bag
		local now = airship().Crew
		if want and (os.clock() > wantUntil or table.concat(want, "|") == table.concat(now, "|")) then
			want = nil
		end
		local out = {}
		for _, uid in want or now do
			if by[uid] then
				table.insert(out, uid)
			end
		end
		return out
	end
	local function setCrew(uids)
		want, wantUntil = uids, os.clock() + WAIT
		send("AirshipCrew", { Crew = uids })
		tick()
		showPage()
		task.delay(WAIT + 0.1, showPage) -- no answer: back to the crew the server knows
	end

	-- b = { Button, Holder, Shine, Act = what a tap does: nil shakes the button }
	local function button(parent, name, rect)
		local b = {}
		b.Button, b.Holder = Kit.button(parent, { Name = name, Text = "...", Kind = QUIET, TSR = true, Corner = 0.3, Rect = rect, ZIndex = parent.ZIndex + 6, OnActivated = function()
			if b.Act then
				b.Act()
			else
				Kit.Sfx("UIError")
				UITheme.shake(b.Holder)
			end
		end })
		b.Shine = UITheme.shine(b.Button, { Alpha = 0.4, Every = 3.2 })
		return b
	end
	local function paint(b, text, act)
		b.Act = act
		local kind = if act then BUY else QUIET
		if b.Now ~= text .. kind then
			b.Now = text .. kind
			Kit.setButton(b.Button, text, kind)
			Kit.ownEdge(b.Button, UITheme.Gradients[kind])
			if b.Shine then
				b.Shine.Visible = act ~= nil
			end
		end
	end

	------------------------------------------------------------------------------------------------ the scene
	local m = math.max(0.022 * H, 6)
	local bh = math.max(tapPx, 0.12 * H)
	local bw = math.min(3.1 * bh, 0.4 * sw)
	WindowScene.Veil(scene, hex("#0B1030"), 0.05, 90, { 0, 0.45, 0.26, 1, 0.66, 1, 1, 0.3 }) -- the words and the bar stand out on every sky
	local ship = shipView(scene, { 0.53, 0.55, 0.94, 0.8 }, 0.94 * sw / (0.8 * H), bag) -- under the words
	local nameText = words(scene, "Trip", at(sw, H, 2 * m, 1.6 * m, 0.72 * sw, 0.115 * H), true, true)
	local whatText = words(scene, "What", at(sw, H, 2 * m, 1.6 * m + 0.12 * H, 0.66 * sw, math.max(0.062 * H, 15)), nil, true)
	local openB = button(scene, "Open", at(sw, H, sw - 2 * m - bw, H - 2 * m - bh, bw, bh))
	local cs = math.min(0.2 * H, 0.7 * bw)
	local crateRest = at(sw, H, sw - 2 * m - bw / 2 - cs / 2, H - 2.4 * m - bh - cs, cs, cs)
	local crateBox = Kit.box(scene, "Crates", crateRest, scene.ZIndex + 5)
	local crateIcon = icon(crateBox, "icon_crate", { 0.5, 0.5, 1, 1 }, crateBox.ZIndex)
	Kit.loop(crateBox, 1.4, { Position = UDim2.fromScale(crateRest[1], crateRest[2] - 0.012) })
	local holdText = words(crateBox, "Hold", { 0.5, 0.88, 1.5, 0.36 })
	local trackW, trackH = sw - bw - 6 * m, math.clamp(0.052 * H, 16, 34)
	local markW = math.min(0.17 * H, 0.24 * trackW) -- the ship's mark rides over the bar
	local trackY = H - 2 * m - trackH
	local bar = UITheme.progressBar(scene, { Name = "Way", Kind = "Gold", TrackColor = Kit.TSR.Track, Size = UDim2.fromScale(trackW / sw, trackH / H), Position = UDim2.fromScale((2 * m + trackW / 2) / sw, (trackY + trackH / 2) / H), ZIndex = scene.ZIndex + 4 })
	local mark = Kit.box(scene, "Mark", at(sw, H, 2 * m, trackY - 0.72 * markW, markW, markW), scene.ZIndex + 6)
	icon(mark, "icon_airship", { 0.5, 0.5, 1, 1 }, mark.ZIndex)
	local timeText = words(scene, "Time", at(sw, H, 2 * m, trackY - trackH * 0.1, trackW, trackH * 1.2))
	local burst = Fx.layer(body, 0.04, body.ZIndex + 20)

	------------------------------------------------------------------------------------------------ the page beside it
	local px, pw = sw + gap, W - sw - gap
	local page = nil -- { Key, Box, Show }
	local function face(parent, name, pair, x, y, w, h, pwOf, phOf, rays)
		local f, art = Kit.face(parent, at(pwOf, phOf, x, y, w, h), pair, w, h, rays, nil, math.min(0.16, 0.085 * math.max(1, w / h / 2)))
		f.Name = name
		return f, art
	end
	local function lines(box, n) -- a list of n rows as wide as the page, at least 2.4 taps high: its scroll and a row's place
		local rh = math.max(H / n, if small then 74 else 96)
		local scroll = Kit.scroll(box, { Name = "List", Rect = { 0.5, 0.5, 1, 1 } })
		local grid = Kit.cellGrid(scroll, 1, (pw - 6) / rh, pw, H)
		grid.Count(n)
		return scroll, grid, pw - 6, rh
	end

	local pages = {}

	function pages.Trips(box)
		local scroll, grid, w, h = lines(box, #TRIPS)
		local rows = {}
		for i, t in TRIPS do
			local row = Kit.box(scroll, t.Key)
			grid.Place(row, i)
			local known = zone() >= t.Zone
			local f = Kit.face(row, { 0.5, 0.5, 0.975, 0.92 }, if known then FACE[t.Key] else FACE.Dark, 0.975 * w, 0.92 * h, { 0.5 * h / w, 0.5, 1.2 }, nil, 0.14)
			local fw, fh = 0.975 * w, 0.92 * h
			dim(icon(f, t.Icon, at(fw, fh, 0.08 * fh, 0.08 * fh, 0.84 * fh, 0.84 * fh)), not known)
			local tx, tail = 1.02 * fh, if known then 0.12 * fh else 0.72 * fh
			words(f, "Name", at(fw, fh, tx, 0.13 * fh, fw - tx - (if known then 1.8 * fh else tail), 0.38 * fh), known, true).Text = t.Name
			words(f, "Words", at(fw, fh, tx, 0.54 * fh, fw - tx - tail, 0.3 * fh), nil, true).Text = if known then t.Words else "Reach section " .. t.Zone
			local sign
			if known then
				local r = at(fw, fh, fw - 1.72 * fh, 0.1 * fh, 1.6 * fh, 0.38 * fh)
				sign = Kit.tsrPill(f, { Name = "On", Kind = "Gold", Text = "SAILING", Size = UDim2.fromScale(r[3], r[4]), Position = UDim2.fromScale(r[1], r[2]), ZIndex = f.ZIndex + 6 })
			else
				sign = icon(f, "icon_lock", at(fw, fh, fw - 0.66 * fh, 0.22 * fh, 0.56 * fh, 0.56 * fh))
			end
			local edge = f:FindFirstChild("OutlineLight")
			hit(row, "Choose", function()
				if not known then
					Kit.Sfx("UIError")
					UITheme.shake(row)
				elseif trip() ~= t then
					Kit.Sfx("UIClick")
					wantTrip, wantTripUntil = t, os.clock() + WAIT
					send("AirshipTrip", { Trip = t.Key })
					tick()
					showPage()
				end
			end, 0.96)
			rows[i] = { Trip = t, Known = known, Sign = sign, Edge = edge }
		end
		return function()
			local now = trip()
			for _, r in rows do
				local on = r.Trip == now
				r.Sign.Visible = on or not r.Known
				if r.Edge then
					r.Edge.Transparency = if on then 0 else 0.5
				end
			end
		end
	end

	function pages.Crew(box)
		local side = math.min(pw / MOST, 0.27 * H)
		local headH = math.max(tapPx, 0.105 * H)
		local countText = words(box, "Count", at(pw, H, 0.01 * pw, 0.08 * headH, 0.4 * pw, 0.84 * headH), true, true)
		local bestB = button(box, "Best", at(pw, H, 0.44 * pw, 0, 0.55 * pw, headH))
		local cells = {}
		for i = 1, MOST do
			local rect = at(pw, H, (pw - MOST * side) / 2 + (i - 1) * side, headH + 0.4 * m, side, side)
			cells[i] = { Box = Kit.box(box, "Place" .. i, rect, box.ZIndex + 2), Rest = UDim2.fromScale(rect[1], rect[2]) }
		end
		local tipY, tipH = headH + 0.6 * m + side, math.max(0.055 * H, 15)
		icon(box, "icon_star", at(pw, H, 0.01 * pw, tipY, 1.2 * tipH, 1.2 * tipH), box.ZIndex + 6)
		local tip = words(box, "Tip", at(pw, H, 0.02 * pw + 1.3 * tipH, tipY + 0.1 * tipH, 0.96 * pw - 1.3 * tipH, tipH), nil, true)
		local top = tipY + 1.5 * tipH
		local gh = H - top
		local back = Kit.slab(box, { Name = "Bag", Rect = at(pw, H, 0, top, pw, gh), Pair = Kit.TSR.Well, Corner = 0.06, ZIndex = box.ZIndex + 1 })
		local grid = Kit.scroll(back, { Name = "Grid", Rect = { 0.5, 0.5, 0.975, 0.95 }, ZIndex = back.ZIndex + 1 })
		local gw = 0.975 * pw
		local cols = math.max(3, gw // math.clamp(0.24 * H, 74, 128))
		local places, cell = Kit.cellGrid(grid, cols, 1, gw, 0.95 * gh), (gw - 6) / cols
		local none = words(back, "Empty", { 0.5, 0.34, 0.86, math.min(0.3, 0.09 * H / gh) }, true)
		none.Text = "No spare pets"
		local goB = button(back, "Go", { 0.5, 0.64, 0.6, headH / gh }) -- nothing to choose from: the one thing to do is to fly for some
		paint(goB, "Go fly!", api.Close)
		local own, made, ownKey = {}, {}, nil

		local function place(c, i, e) -- what stands on place i: the pet e, an empty place, or the level that opens it
			c.Box:ClearAllChildren()
			if e then
				petTile(c.Box, e.Def, e.Pet, math.floor(e.Carry * 100 + 0.5) .. "%", e.Home, function()
					local _, by = pets()
					local uids = aboard(by)
					local k = table.find(uids, e.Uid)
					if k then
						table.remove(uids, k)
						setCrew(uids)
					end
				end)
				return
			end
			local w = well(c.Box)
			if c.Key == "free" then
				icon(w, "icon_paw", { 0.5, 0.5, 0.56, 0.56 }, w.ZIndex + 1)
				return
			end
			icon(w, "icon_lock", { 0.5, 0.38, 0.5, 0.5 }, w.ZIndex + 1)
			for level, slots in AirshipConfig.Upgrades.Cabin.Slots do
				if slots >= i then
					words(w, "Level", { 0.5, 0.79, 0.9, 0.25 }).Text = "Lv " .. level
					break
				end
			end
		end
		task.spawn(function() -- the bag's tiles in sight and one row more, two a frame
			while alive and box.Parent do
				local n, y = 0, grid.CanvasPosition.Y
				for i = math.max(1, (y // cell) * cols + 1), math.min(#own, (y + gh) // cell * cols + 2 * cols) do
					if n < 2 and not made[i] then
						n += 1
						local e, holder = own[i], Kit.box(grid, own[i].Uid)
						made[i] = holder
						places.Place(holder, i)
						petTile(holder, e.Def, e.Pet, math.floor(e.Carry * 100 + 0.5) .. "%", e.Home, function()
							local _, by = pets()
							local uids = aboard(by)
							if #uids < At(airship(), "Cabin", "Slots") then
								table.insert(uids, e.Uid)
								setCrew(uids)
							else
								Kit.Sfx("UIError")
								UITheme.shake(countText)
							end
						end)
					end
				end
				task.wait()
			end
		end)
		return function()
			local slots = At(airship(), "Cabin", "Slots")
			local list, by = pets()
			local uids = aboard(by)
			countText.Text = string.format("%d / %d", #uids, slots)
			tip.Text = (ZonesConfig.List[trip().Zone].Name) .. " pets carry more"
			for i, c in cells do
				local e = by[uids[i] or ""]
				local key = if e then table.concat({ e.Uid, tostring(e.Pet.SizeTier), tostring(e.Pet.MutMod), e.Carry }, "|") elseif i <= slots then "free" else "locked"
				if c.Key ~= key then
					local arrives = c.Key ~= nil and e ~= nil and not Fx.reduced()
					c.Key = key
					place(c, i, e)
					c.Box.Position = c.Rest
					if arrives then -- it hops aboard
						c.Box.Position = c.Rest + UDim2.fromScale(0, 0.06)
						TweenService:Create(c.Box, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = c.Rest }):Play()
					end
				end
			end
			local rest, keys, best, better = {}, {}, {}, false
			for i, e in list do
				if i <= slots then
					best[i] = e.Uid
					better = better or not table.find(uids, e.Uid)
				end
				if not table.find(uids, e.Uid) then
					table.insert(rest, e)
					table.insert(keys, e.Uid .. e.Carry)
				end
			end
			paint(bestB, "Best crew", if better then function()
				setCrew(best)
			end else nil)
			none.Visible, goB.Holder.Visible = #rest == 0, #rest == 0
			bestB.Holder.Visible = better or #rest > 0
			local key = table.concat(keys, "|")
			if key ~= ownKey then
				ownKey, own = key, rest
				for _, holder in made do
					holder:Destroy()
				end
				made = {}
				places.Count(#own)
			end
		end
	end

	-- the ship's one next upgrade on one big card (owner, 2026-12-29: "give players less options to diverge"; three rows until then)
	function pages.Upgrade(box)
		local rows = {}
		for _, key in AirshipConfig.Order do
			local up = AirshipConfig.Upgrades[key]
			local f = face(box, key, FACE[key], 0, 0, pw, H, pw, H, { 0.5, 0.32, 1.2 })
			local bh2 = math.max(tapPx, 0.15 * H)
			local low = 0.94 * H - bh2 -- where the words end and the button begins
			local is = math.min(0.56 * low, 0.7 * pw)
			local pic = icon(f, up.Icon, at(pw, H, (pw - is) / 2, 0.03 * H, is, is))
			local room = low - 0.03 * H - is
			words(f, "Name", at(pw, H, 0.05 * pw, low - 0.96 * room, 0.9 * pw, 0.5 * room), true).Text = up.Name
			local gain = words(f, "Gain", at(pw, H, 0.05 * pw, low - 0.44 * room, 0.9 * pw, 0.36 * room))
			local buy = button(f, "Buy", at(pw, H, 0.09 * pw, low, 0.82 * pw, bh2))
			rows[key] = { Face = f, Icon = pic, Gain = gain, Buy = buy }
		end
		local function value(ship, key)
			if key == "Speed" then
				return UITheme.fmtClock(At(ship, key, "Seconds"))
			elseif key == "Cargo" then
				return UIText.mult(At(ship, key, "Share"))
			end
			return At(ship, key, "Slots") .. " pets, " .. At(ship, key, "Hold") .. " crates"
		end
		return function()
			local a, cash = airship(), if fake then fake.Cash else Kit.Num("Stardust", 0)
			local next = AirshipConfig.NextUpgrade(a) or AirshipConfig.Order[#AirshipConfig.Order]
			for key, r in rows do
				r.Face.Visible = key == next
				local cost, level = AirshipConfig.Upgrades[key].Cost, a[key]
				local price = cost[level + 1]
				if r.Level and level > r.Level then
					Fx.flash(r.Face, 0.085, r.Face.ZIndex + 12)
				end
				r.Level = level
				r.Buy.Holder.Visible = price ~= nil
				if not price then
					r.Gain.Text = value(a, key) .. "  MAX"
				else
					local to = table.clone(a)
					to[key] += 1
					local now, new = value(a, key), value(to, key)
					if key == "Cabin" then -- only what changes
						local s0, h0, s1, h1 = At(a, key, "Slots"), At(a, key, "Hold"), At(to, key, "Slots"), At(to, key, "Hold")
						now, new = if s1 > s0 then s0 .. " pets" else h0 .. " crates", if s1 > s0 and h1 > h0 then s1 .. " pets, " .. h1 .. " crates" elseif s1 > s0 then tostring(s1) else tostring(h1)
					end
					r.Gain.Text = now .. " to " .. new
					local text = "$" .. UITheme.fmtShort(price)
					if os.clock() < (waits.AirshipUpgrade or 0) then
						paint(r.Buy, "...")
					else
						paint(r.Buy, if cash >= price then text else "$" .. UITheme.fmtShort(cash) .. " / " .. text, if cash >= price then function()
							send("AirshipUpgrade", { Key = key })
							showPage()
						end else nil)
					end
				end
			end
		end
	end

	function pages.Treasures(box)
		local headH = math.max(0.13 * H, 40)
		local bar2 = UITheme.progressBar(box, { Name = "Found", Kind = "Gold", TrackColor = Kit.TSR.Track, Size = UDim2.fromScale(0.97, 0.62 * headH / H), Position = UDim2.fromScale(0.5, headH / 2 / H), ZIndex = box.ZIndex + 2 })
		local headText = words(box, "Head", at(pw, H, 0.04 * pw, 0.12 * headH, 0.92 * pw, 0.76 * headH), true)
		local gh = H - headH
		local scroll = Kit.scroll(box, { Name = "List", Rect = at(pw, H, 0, headH, pw, gh) })
		local cols = if small then 3 else 4
		local cw = (pw - 6) / cols
		local grid = Kit.cellGrid(scroll, cols, 0.9, pw, gh)
		grid.Count(#TREASURES)
		local tiles = {}
		for i, t in TREASURES do
			local cell = Kit.box(scroll, t.Id)
			grid.Place(cell, i)
			tiles[i] = { Box = cell, Treasure = t }
		end
		return function()
			local got, found = airship().Treasures, 0
			for _, c in tiles do
				local t = c.Treasure
				local has = got[t.Id] == true
				found += if has then 1 else 0
				if c.Has ~= has then
					c.Has = has
					c.Box:ClearAllChildren()
					local its = TRIPS[t.Zone - AirshipConfig.UnlockZone + 1]
					local w, h = 0.93 * cw, 0.93 * cw / 0.9
					local f = Kit.face(c.Box, { 0.5, 0.5, 0.93, 0.93 }, if has then FACE.Gold else FACE.Dark, w, h, if has then { 0.5, 0.42, 1 } else nil, nil, 0.12)
					local pic = icon(f, "icon_tre_" .. t.Id, { 0.5, 0.41, 0.74 * h / w, 0.74 })
					dim(pic, not has)
					if has then
						Kit.loop(pic, 1.6 + 0.07 * (t.Zone % 5), { Position = UDim2.fromScale(0.5, 0.39) })
					end
					words(f, "Name", { 0.5, 0.875, 0.94, math.max(0.17, 13 / h) }).Text = if has then t.Name elseif zone() >= t.Zone then its.Name else "Section " .. t.Zone
				end
			end
			bar2.Set(found / #TREASURES)
			headText.Text = string.format("%d / %d   +%d%% luck", found, #TREASURES, math.floor(found * AirshipConfig.TreasureBonus * 100 + 0.5))
		end
	end

	local function turn(key, still) -- to another tab
		if page then
			page.Box:Destroy()
		end
		local box = Kit.box(body, key, at(W, H, px, 0, pw, H), body.ZIndex + 1)
		page = { Key = key, Box = box }
		page.Show = pages[key](box)
		page.Show()
		if not still and not Fx.reduced() then
			local rest = box.Position
			box.Position = rest + UDim2.fromScale(0.03, 0)
			TweenService:Create(box, TweenInfo.new(0.24, Enum.EasingStyle.Quart, Enum.EasingDirection.Out), { Position = rest }):Play()
		end
	end
	function showPage()
		if alive and page and page.Show then
			page.Show()
		end
	end
	local tabs = Kit.headTabs(body, d, { { Key = "Trips", Text = "TRIPS" }, { Key = "Crew", Text = "CREW" }, { Key = "Upgrade", Text = "UPGRADE" }, { Key = "Treasures", Text = "TREASURES" }, ByWord = true }, turn)

	------------------------------------------------------------------------------------------------ opening the crates
	local stage = nil -- while crates are opened: { Tapped }
	local function openCrates()
		if stage then
			return
		end
		local st = { Tapped = false }
		stage = st
		local tabRow = body:FindFirstChild("Tabs")
		tabRow.Visible = false -- it hangs over the window's edge, half of it over the stage
		local w, h = panel.AbsoluteSize.X, panel.AbsoluteSize.Y
		local cover = hit(panel, "CrateStage", function()
			st.Tapped = true
		end, 1)
		cover.ZIndex = body.ZIndex + 30
		cover:SetAttribute("ModalBackdrop", true) -- tools/gates/ui_probe.luau: the buttons under it are covered
		local air = Fx.group(cover, "Air", 0.04, 1) -- cuts what flies in and turns at the window's edge
		local world = PopScene.Sky(air, LIGHT.Wood)
		local front = Kit.box(cover, "Front", { 0.5, 0.5, 1, 1 }, 6)
		local spray = Fx.layer(cover, 0.04, 20)
		if not Fx.reduced() then
			air.GroupTransparency = 1
			TweenService:Create(air, TweenInfo.new(0.18), { GroupTransparency = 0 }):Play()
		end
		local function beat(seconds) -- a tap ends it
			local t0 = os.clock()
			while alive and not st.Tapped and os.clock() - t0 < seconds do
				task.wait()
			end
		end
		local headY, headH, footH = 0.105, 0.15, math.max(0.12, tapPx / h)
		local top, room = headY + headH / 2 + 0.03, 1 - footH - 0.05 -- the crates lie between
		local boxes, side = {}, 0
		local function lay(n) -- n crates in the largest squares that fit
			front:ClearAllChildren()
			local aw, ah = 0.94 * w, (room - top) * h
			local cols = 1
			side = 0
			for c = 1, n do
				local s = math.min(aw / c, ah / math.ceil(n / c))
				if s > side then
					cols, side = c, s
				end
			end
			side = math.min(side, 0.52 * h)
			local rows = math.ceil(n / cols)
			for i = 1, n do
				local r = (i - 1) // cols
				local inRow = if r == rows - 1 then n - r * cols else cols
				local x, y = w / 2 + ((i - 1) % cols - (inRow - 1) / 2) * side, top * h + ah / 2 + (r - (rows - 1) / 2) * side
				local box = Kit.box(front, "Crate" .. i, { x / w, y / h, side / w, side / h }, 7)
				boxes[i] = { Box = box, X = x / w, Y = y / h, Icon = icon(box, "icon_crate", { 0.5, 0.5, 0.86, 0.86 }, 7) }
				if not Fx.reduced() then
					local rest = box.Position
					box.Position = UDim2.fromScale(x / w, -0.3)
					TweenService:Create(box, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out, 0, false, 0.03 * i), { Position = rest }):Play()
				end
			end
		end
		local function rock(b, k)
			if not Fx.reduced() then
				TweenService:Create(b.Box, TweenInfo.new(0.08), { Rotation = if k % 2 == 0 then 8 else -8 }):Play()
			end
		end
		local function reveal(b, own) -- what was in it takes its place
			local tier = crateOf(own.Tier)
			if tier.Key ~= "Wood" and not st.Tapped then -- it turns golden first
				b.Icon:Destroy()
				b.Icon = icon(b.Box, tier.Icon, { 0.5, 0.5, 0.98, 0.98 }, 7)
				Fx.flash(b.Box, 0.16, 12)
				sfx("SparkleRise", { Pitch = if tier.Key == "Gold" then 1 else 1.25, Volume = 0.6 })
				for k = 1, if tier.Key == "Gold" then 4 else 7 do
					rock(b, k)
					beat(0.09)
				end
			end
			b.Icon:Destroy()
			b.Box.Rotation = 0
			PopScene.Light(1)
			sfx("RevealPop", { Volume = 0.6, Pitch = 0.94 + 0.12 * math.random() })
			spray({ X = b.X, Y = b.Y, Size = (if tier.Key == "Wood" then 1.1 else 1.7) * side, Bits = { "icon_luck", "vfx_feather", "vfx_star4" }, Color = LIGHT[tier.Key], N = if tier.Key == "Wood" then 10 else 22 })
			local f = Kit.face(b.Box, { 0.5, 0.5, 0.93, 0.93 }, FACE[tier.Key], 0.93 * side, 0.93 * side, { 0.5, 0.42, 1 }, nil, 0.12)
			local items, extra, boost = {}, own.Extra, if type(own.Boost) == "table" then own.Boost else {}
			for _, perk in AirshipConfig.PerksIn(boost) do
				table.insert(items, perk)
			end
			if type(extra) == "table" then
				table.insert(items, extra)
			end
			if own.Treasure then
				table.insert(items, { Kind = "Treasure", Id = own.Treasure })
			end
			if #items == 0 then
				icon(f, "icon_luck", { 0.5, 0.42, 0.66, 0.66 })
			end
			for i, it in items do
				local s = if #items == 1 then 0.7 elseif #items == 2 then 0.48 else 0.32
				local holder = Kit.box(f, it.Kind, { 0.5 + (i - (#items + 1) / 2) * (s + 0.01), 0.4, s, s }, f.ZIndex + 3)
				local pet = if type(it.Pet) == "table" then it.Pet else nil
				local def = pet and PetsConfig.Get(tostring(pet.SpeciesId))
				if def then
					local oneIn = tonumber(pet.OneIn)
					local gone = pet.BagFull or pet.AutoDeleted -- he does not get it, only money for it
					petTile(holder, def, pet, if pet.BagFull then "BAG FULL" elseif gone then "AUTO-DELETED" elseif oneIn then (if side < 120 then "1/" else "1 in ") .. UITheme.fmtShort(math.floor(oneIn)) else def.Rarity)
					if not gone then
						sfx("PetJoy", { Volume = 0.7 })
					end
				else
					local t = treasureOf(it.Id)
					icon(holder, if it.Icon then it.Icon elseif t then "icon_tre_" .. t.Id else "icon_wingpower", { 0.5, 0.42, 0.86, 0.86 }, holder.ZIndex)
					local name = if it.Name then it.Name elseif t then t.Name else "+" .. UITheme.fmtShort(tonumber(it.Amount) or 0)
					-- beside another thing its name has two lines: "PERFECT START" ran into "Black Pearl"
					words(holder, "Text", if #items == 1 then { 0.5, 0.9, 1.3, 0.24 } else { 0.5, 1.02, 0.98, 0.44 }).Text = if #items == 1 then name else (string.gsub(name, " ", "\n"))
					sfx(if t then "SparkleRise" else "PickupChime", { Volume = 0.6 })
				end
			end
			words(f, "Boost", { 0.5, 0.86, 0.92, 0.22 }, true).Text = "x" .. (tonumber(boost.M) or 1) .. " LUCK"
			if not Fx.reduced() then
				f.Position = UDim2.fromScale(0.5, 0.62)
				TweenService:Create(f, TweenInfo.new(0.28, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = UDim2.fromScale(0.5, 0.5) }):Play()
			end
		end
		local function play()
			local n = airship().Crates
			lay(n)
			answer = nil
			PopScene.Light(0.15)
			send("AirshipOpen", { All = true })
			local t0, k = os.clock(), 0
			beat(0.3 + 0.03 * n)
			sfx("BodyThud", { Volume = 0.6 })
			while alive and os.clock() - t0 < 10 and not (answer and (k >= 3 or st.Tapped)) do -- they rattle until the answer is there
				k += 1
				if k <= 3 then
					sfx("TimingTick", { Pitch = 0.8 + 0.2 * k, Volume = 0.4 + 0.1 * k })
					PopScene.Light(0.15 + 0.16 * k)
				end
				for _, b in boxes do
					rock(b, k)
				end
				task.wait(0.1)
			end
			if not (alive and answer and answer.Ok) then
				if alive and not answer then
					Kit.Toast("Error", { Text = "That didn't work. Try again!" })
				end
				return -- HUDController says why the server refused
			end
			local got = if type(answer.Info.Got) == "table" then answer.Info.Got else {}
			if #got ~= n then -- one came in on the way
				boxes = {}
				lay(#got)
			end
			local total = words(front, "Total", { 0.5, headY, 0.8, headH }, true)
			UITheme.gradText(total, "Gold")
			local new = {}
			for i, own in got do
				reveal(boxes[i], own)
				total.Text = if #got == 1 then "NEXT FLIGHT!" elseif i == 1 then "1 LUCKY FLIGHT" else i .. " LUCKY FLIGHTS"
				UITheme.pop(total, 0.9, 0.25)
				if own.Treasure then
					table.insert(new, own.Treasure)
				end
				beat(if #got <= 4 then 0.55 else 0.32)
			end
			sfx("PickupChime")
			local first = treasureOf(new[1])
			if first then
				beat(0.4)
				local small = 0.74 -- the title makes room for the line under it
				TweenService:Create(total, TweenInfo.new(0.2, Enum.EasingStyle.Quad), { Size = UDim2.fromScale(0.8, headH * small), Position = UDim2.fromScale(0.5, headY - headH * 0.2) }):Play()
				local l = words(front, "New", { 0.5, headY + headH * 0.4, 0.7, 0.062 })
				l.Text = if #new > 1 then #new .. " new treasures!" else "New treasure: " .. first.Name .. "!"
			end
			local pets = {} -- the ones that came out of them: PUT IN PEN beside DONE, as at the end of every film with a pet
			for _, own in got do
				if type(own.Extra) == "table" and type(own.Extra.Pet) == "table" then
					table.insert(pets, own.Extra.Pet)
				end
			end
			local pen = PenOffer.Button(front, pets, { Rect = { 0.33, 0.97 - footH / 2, 0.32, footH }, ZIndex = 8 })
			local _, holder = Kit.button(front, { Name = "Go", Text = "DONE", Kind = if pen then "Sky" else BUY, TSR = true, Corner = 0.3, Rect = { if pen then 0.67 else 0.5, 0.97 - footH / 2, 0.3, footH }, ZIndex = 8, OnActivated = function()
				st.Tapped = true
			end })
			if not Fx.reduced() then
				local rest = holder.Position
				holder.Position = rest + UDim2.fromScale(0, 0.05)
				TweenService:Create(holder, TweenInfo.new(0.2, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = rest }):Play()
			end
			st.Tapped = false -- the tap that hurried it does not end it
			while alive and not st.Tapped do
				task.wait()
			end
		end
		task.spawn(function()
			local ok, err = pcall(play)
			if not ok then
				warn("[AirshipScreen] opening failed: " .. tostring(err))
			end
			pcall(world.Destroy)
			cover:Destroy()
			tabRow.Visible = true
			stage = nil
			tick()
			showPage()
		end)
	end

	------------------------------------------------------------------------------------------------ state
	local shown = {} -- the trip and the levels as last drawn
	function tick()
		if not alive then -- a refresh queued as the window closed
			return
		end
		local a, t = airship(), trip()
		local hold, seconds = At(a, "Cabin", "Hold"), At(a, "Speed", "Seconds")
		local _, by = pets()
		local crew, names = aboard(by), {}
		for _, uid in crew do
			table.insert(names, by[uid].Def.Id .. ":" .. tostring(by[uid].Pet.MutMod or "None"))
		end
		local full = a.Crates >= hold
		ship.Set(AirshipConfig.Look(a), table.concat(names, ","), a.Crates > 0)
		ship.Sailing = #crew > 0 and not full
		if shown.Trip ~= t then
			nameText.Text, whatText.Text = t.Name, t.Words
			if shown.Trip then
				sky.Go(t.Zone)
				Fx.flash(scene, 0.05, scene.ZIndex + 12)
				ship.Pass()
			end
			shown.Trip = t
		end
		local sum = a.Speed + a.Cargo + a.Cabin
		if shown.Sum and sum > shown.Sum then
			Fx.flash(scene, 0.05, scene.ZIndex + 12)
			burst({ X = sw / 2 / W, Y = 0.46, Size = 0.6 * H, Bits = { "vfx_star4", "vfx_feather" }, Color = FACE.Speed[1], N = 16 })
		end
		shown.Sum = sum

		local left = if a.NextAt then math.clamp(a.NextAt - workspace:GetServerTimeNow(), 0, seconds) else seconds
		local way = if full then 1 else 1 - left / seconds
		bar.Set(way, if way > bar.Value then 0.9 else nil)
		local to = UDim2.fromScale((2 * m + way * trackW) / sw, mark.Position.Y.Scale)
		if Fx.reduced() or way < (shown.Way or 1) then
			mark.Position = to
		else
			TweenService:Create(mark, TweenInfo.new(0.9, Enum.EasingStyle.Linear), { Position = to }):Play()
		end
		shown.Way = way
		timeText.Text = if full then "Hold full!" elseif #crew == 0 then "Add a crew!" else UITheme.fmtClock(math.ceil(left))
		holdText.Text = string.format("%d / %d", a.Crates, hold)
		if crateIcon:FindFirstChild("Image") then -- an empty hold: the crate is there as a ghost (its black shape looked broken, an empty frame forgotten)
			crateIcon.Image.ImageTransparency = if a.Crates > 0 then 0 else 0.6
		end
		paint(openB, if a.Crates > 1 then "OPEN ALL" else "OPEN", if a.Crates > 0 then openCrates else nil)
	end

	local state = Kit.State()
	if state and not fake then
		bag.add(state.Signals.HubActionResult:Connect(onResult))
	end
	Kit.watch(bag, { "Airship", "OwnedPets", "PlotSlots", "EquippedPets" }, nil, function()
		cache = nil
		tick()
		showPage()
	end)
	Kit.watch(bag, nil, { "Stardust" }, function()
		if page and page.Key == "Upgrade" then
			showPage()
		end
	end)
	local first = if fake and fake.Tab then fake.Tab elseif #airship().Crew == 0 then "Crew" else "Trips"
	tabs.Set(first)
	task.spawn(function()
		task.wait() -- a frame later: the pets are the heaviest part of the opening
		if not alive then
			return
		end
		tick()
		turn(first, true)
		while alive do
			task.wait(1)
			local ok, err = pcall(tick)
			if not ok then
				warn("[AirshipScreen] tick failed: " .. tostring(err))
			end
		end
	end)
	return bag.clear
end

return AirshipScreen
