--!nocheck
-- AirshipScreen: the window of the pet airship (owner, 2026-12-25: "Build all three"; AirshipConfig, AirshipServer), one screen:
--   SHIP      its picture (icon_airship, else its name), its level, the time to the next crate and what lies in the hold
--   CREW      a place for each pet: a plus opens the pets that may go (not in the pen, not equipped, not aboard), best carry
--             first; a tap on a pet aboard takes it off; Best Crew fills the places. The number on a pet = how much of its place's
--             load it carries (AirshipConfig.CarryOf)
--   CRATES    Open: the crate pops, then the money, then what else was in it, under 3 s; a tap skips, the next tap opens the next
--   UPGRADE   what the next level adds, and its price
-- Before section AirshipConfig.UnlockZone the ship stands dark. The server decides, this only shows it (snapshot key Airship).
-- Studio: the LocalPlayer's QAAirship = '{"Level":3,"Crew":2,"Crates":4,"NextIn":95,"Zone":10,"Cash":4e13}' (each may be left out)
-- shows the window with made-up data in which every button works; QAOpenScreen = "Airship" opens it.
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))
local AirshipConfig = require(Config:WaitForChild("AirshipConfig"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local Fx = require(script.Parent:WaitForChild("RewardFx"))
local PetCard = require(script.Parent:WaitForChild("PetCard"))
local PopScene = require(script.Parent:WaitForChild("PopScene"))
local TierScene = require(script.Parent:WaitForChild("TierScene"))
local UIText = require(script.Parent:WaitForChild("UIText"))

local AirshipScreen = {}
AirshipScreen.Window = { Look = "TSR", Size = { 0.76, 0.7 } }

local hex = Color3.fromHex
local LEVELS, TRIP = AirshipConfig.Levels, AirshipConfig.TripSeconds
local MOST = LEVELS[#LEVELS].Slots -- places the ship has in the end
local BUY, QUIET = "LimeTSR", "Slate" -- a button that can be used, one that cannot
local CORNER = 0.085 -- the Shop's cards
local WAIT = 4 -- seconds until a button works again when no answer comes
local LIGHT = hex("#FFD24A") -- what shines out of a crate
local WELL = Color3.fromRGB(8, 10, 18) -- an empty place, as in the pen row
local FACE = { -- the Shop's faces
	Ship = { hex("#8AE8FF"), hex("#2C68F5") },
	Crew = { hex("#C3A8FF"), hex("#5B36E6") },
	Crates = { hex("#FFE55C"), hex("#FF8F1F") },
	Upgrade = { hex("#A4FF6E"), hex("#10AE5A") },
	Locked = { hex("#4A5A92"), hex("#1A2247") },
}
local EXTRA = {
	Luck = { Face = { hex("#9CFF62"), hex("#0FA862") }, Icon = "icon_potion", Sound = "SparkleRise", Words = function(e)
		return "2x LUCK", string.format("%d MIN", tonumber(e.Minutes) or 0)
	end },
	WingPower = { Face = { hex("#8AE8FF"), hex("#2C68F5") }, Icon = "icon_wingpower", Sound = "PickupChime", Words = function(e)
		return "+" .. UITheme.fmtShort(e.Amount), "WING POWER"
	end },
}

local function sfx(key, opts)
	Kit.State().PlaySfx(key, opts)
end
local function crateIcon()
	return if UITheme.asset("icon_crate") then "icon_crate" else "icon_chest"
end
local function at(w, h, x, y, cw, ch) -- px from the top left corner of a card of w x h -> its shares
	return { (x + cw / 2) / w, (y + ch / 2) / h, cw / w, ch / h }
end

-- Studio only: see QAAirship above
local function madeUp()
	local raw = if RunService:IsStudio() then Kit.Attr("QAAirship") else nil
	if type(raw) ~= "string" or raw == "" then
		return nil
	end
	local ok, f = pcall(HttpService.JSONDecode, HttpService, raw)
	f = if ok and type(f) == "table" then f else {}
	f.Level, f.Crates, f.Zone, f.Cash = f.Level or 1, f.Crates or 0, f.Zone or AirshipConfig.UnlockZone, f.Cash or 4e13
	f.Pets = {}
	for i = 1, 14 do
		local def = PetsConfig.List[i * 11 % #PetsConfig.List + 1]
		f.Pets[i] = { Uid = "qa" .. i, Def = def, Pet = { SpeciesId = def.Id, Rarity = def.Rarity, SizeTier = "Normal", MutMod = "None" } }
	end
	local crew = {}
	for i = 1, tonumber(f.Crew) or 0 do
		crew[i] = "qa" .. i
	end
	f.Crew = crew
	local function sail(seconds)
		f.NextAt = if #f.Crew > 0 and f.Crates < LEVELS[f.Level].Hold then workspace:GetServerTimeNow() + seconds else nil
	end
	sail(f.NextIn or TRIP)
	function f.Step()
		if f.NextAt and f.NextAt <= workspace:GetServerTimeNow() then
			f.Crates += 1
			sail(TRIP)
		end
	end
	local opened = 0
	function f.Act(action, payload)
		if action == "AirshipOpen" then
			f.Crates -= 1
			opened += 1
			local pet = f.Pets[opened % #f.Pets + 1].Pet
			local extra = ({ { Kind = "Luck", Minutes = 2 }, { Kind = "Pet", Pet = pet }, { Kind = "WingPower", Amount = 48200 }, false })[(opened - 1) % 4 + 1]
			return true, { Money = 1.27e12 * opened, Extra = extra or nil, Crates = f.Crates }
		elseif action == "AirshipUpgrade" then
			f.Level += 1
			f.Cash -= LEVELS[f.Level].Cost
		else
			f.Crew = payload.Crew
		end
		if not f.NextAt or #f.Crew == 0 then
			sail(TRIP)
		end
		return true, {}
	end
	return f
end

---------------------------------------------------------------------------------------------------------- pieces
-- the ship over a bank of the block clouds; rect on its card, art = the card's moving layer
local function shipPicture(card, art, rect, dark)
	local y = rect[2] + 0.4 * rect[4]
	local cloud = Kit.artImage(art, "Cloud", UITheme.asset("ui_cloud_bank") or "", art.ZIndex + 2)
	cloud.SizeConstraint = Enum.SizeConstraint.RelativeXX
	cloud.Position, cloud.Size = UDim2.fromScale(0.5, y), UDim2.fromScale(1.3, 1.3 / 4) -- the picture is 4 : 1
	cloud.ImageColor3 = if dark then hex("#6577B4") else Color3.new(1, 1, 1)
	local mist = Instance.new("UIGradient") -- its foot is cut straight: it dissolves above the words
	mist.Rotation = 90
	mist.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.55, 0), NumberSequenceKeypoint.new(1, 1) })
	mist.Parent = cloud
	Kit.loop(cloud, 3.1, { Position = UDim2.fromScale(0.54, y - 0.01) })
	local box = Kit.box(card, "Picture", rect, card.ZIndex + 2)
	if UITheme.asset("icon_airship") then
		local image = UITheme.icon(box, "icon_airship", { Name = "Icon", ZIndex = box.ZIndex }):FindFirstChild("Image")
		if dark and image then
			image.ImageColor3 = hex("#101A3C")
		end
	else
		Kit.text(box, { Name = "Word", Text = "AIRSHIP", Rect = { 0.5, 0.5, 0.92, 0.4 }, Stroke = 0.14 })
	end
	Kit.loop(box, 1.9, { Position = UDim2.fromScale(rect[1], rect[2] - 0.025) })
end

local function hit(parent, name, onTap) -- a see-through button; the caller puts the picture on it
	local b = Instance.new("TextButton")
	b.Name, b.Text, b.AutoButtonColor, b.BorderSizePixel, b.BackgroundTransparency = name, "", false, 0, 1
	b.AnchorPoint, b.ZIndex = Kit.CENTER, parent.ZIndex + 1
	Kit.place(b, 0.5, 0.5, 0.92, 0.92)
	b.Parent = parent
	b.Activated:Connect(onTap)
	if UITheme.QAActions then
		UITheme.QAActions[b] = onTap
	end
	return b
end

-- a pet on the bag's own tile, what it carries at its foot
local function petTile(holder, e, onTap)
	local b = hit(holder, "Tile", function()
		Kit.Sfx("UIClick")
		onTap()
	end)
	b.BackgroundTransparency = 0
	local t = Kit.tsrTile(b, e.Def.Rarity, { Corner = 0.16, Bare = true })
	local front = UITheme.frame(holder, { Name = "Front", Transparency = 1, Size = b.Size, Position = b.Position, ZIndex = b.ZIndex + 1 })
	TierScene.Mount(t.Face, e.Def.Rarity, { Species = e.Def.Id, Front = front, FrontZIndex = front.ZIndex + 3, Corner = 0.118, Edge = t.Rim })
	local pop = TierScene.Pop(e.Def.Rarity)
	local view = Kit.viewport(front, "View", { 0.5, 0.45, pop, 1.1 * pop }, front.ZIndex + 2)
	Kit.petPicture(view, e.Def.Id, e.Pet.SizeTier, e.Pet.MutMod, false)
	Kit.popOut(view, { Grow = 0.03, Shadow = 0.35 })
	Kit.textStyle(Kit.text(front, { Name = "Carry", Text = string.format("%d%%", math.floor(e.Carry * 100 + 0.5)), Rect = { 0.5, 0.84, 0.94, 0.24 }, ZIndex = front.ZIndex + 4, Stroke = 0.18 }), "Cash")
end

local function well(holder)
	local w = UITheme.frame(holder, { Name = "Well", Color = WELL, Transparency = 0.55, Size = UDim2.fromScale(0.92, 0.92), ZIndex = holder.ZIndex })
	UITheme.corner(w, 0.16)
	UITheme.outline(w, { LightAlpha = 0, Share = 0.0024, Min = 1.5 })
	return w
end

---------------------------------------------------------------------------------------------------------- the window
function AirshipScreen.Build(body, _args, api)
	local d, bag = api.Dims, Kit.bag()
	local W, H, panel = d.W, d.H, body.Parent
	local tapPx = if d.Touch then 46 else 34
	local fake = madeUp()
	local alive = true
	bag.add(function()
		alive = false
	end)
	local tick, showCrew -- forward

	local function zone()
		return if fake then fake.Zone else Kit.Num("BestZone", 1)
	end
	local function airship()
		if fake then
			fake.Step()
		end
		local a = fake or Kit.Profile().Airship
		a = if type(a) == "table" then a else {}
		return { Level = math.clamp(math.floor(tonumber(a.Level) or 1), 1, #LEVELS), Crew = if type(a.Crew) == "table" then a.Crew else {},
			Crates = math.max(0, tonumber(a.Crates) or 0), NextAt = tonumber(a.NextAt) }
	end

	Kit.featherTile(Fx.group(panel, "Backdrop", 0.04, panel.ZIndex), d.PW, d.PH, 0.16 * d.PH)
	local function card(name, x, y, w, h, rays) -- px of the body
		local f, art = Kit.face(body, at(W, H, x, y, w, h), FACE[name], w, h, rays, nil, CORNER)
		f.Name = name
		return f, art
	end
	local function words(parent, name, rect, glow)
		local l = Kit.text(parent, { Name = name, Rect = rect, ZIndex = parent.ZIndex + 6, Stroke = 0.14 })
		l:SetAttribute("SculptGlow", glow)
		return l
	end

	if zone() < AirshipConfig.UnlockZone then
		local f, art = card("Locked", 0, 0, W, H)
		shipPicture(f, art, { 0.5, 0.35, 0.9, 0.56 }, true)
		UITheme.icon(f, "icon_lock", { Name = "Lock", Size = UDim2.fromScale(0.22 * H / W, 0.22), Position = UDim2.fromScale(0.5, 0.62), ZIndex = f.ZIndex + 5 })
		words(f, "Reach", { 0.5, 0.84, 0.84, 0.16 }, true).Text = "Reach section " .. AirshipConfig.UnlockZone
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
	local function onResult(action, ok, info)
		if string.sub(tostring(action), 1, 7) ~= "Airship" then
			return
		end
		waits[action] = nil
		if action == "AirshipOpen" then
			answer = { Ok = ok, Info = if type(info) == "table" then info else {} }
		elseif action == "AirshipCrew" and not ok then
			want = nil
		end
		tick()
		showCrew()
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
	local function crew()
		local now = airship().Crew
		if want and (os.clock() > wantUntil or table.concat(want, "|") == table.concat(now, "|")) then
			want = nil
		end
		return want or now
	end
	local function setCrew(uids)
		want, wantUntil = uids, os.clock() + WAIT
		send("AirshipCrew", { Crew = uids })
		tick()
		showCrew()
		task.delay(WAIT + 0.1, showCrew) -- no answer: back to the crew the server knows
	end
	-- the pets that may be aboard, best carry first, and every pet by its uid
	local function pets()
		local list, by = {}, {}
		for _, e in if fake then fake.Pets else Kit.ownedPets() do
			if e.Def then
				e.Carry = AirshipConfig.CarryOf(PetsConfig.Rarities[e.Def.Rarity].Tier)
				e.Earns = LuckMath.PedestalIncome({ SpeciesId = e.Def.Id, SizeTier = e.Pet.SizeTier, MutMod = e.Pet.MutMod }, 0, 0, 1, zone())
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
		return list, by
	end
	local function aboard(by) -- the uids aboard that are still in the bag
		local out = {}
		for _, uid in crew() do
			if by[uid] then
				table.insert(out, uid)
			end
		end
		return out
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

	------------------------------------------------------------------------------------------------ the ship
	local gap, sw = 0.016 * W, 0.33 * W
	local shipF, shipArt = card("Ship", 0, 0, sw, H, { 0.5, 0.27, 1 })
	shipPicture(shipF, shipArt, { 0.5, 0.27, 0.94, 0.46 })
	local levelText = words(shipF, "Level", { 0.5, 0.58, 0.84, 0.14 }, true)
	local barRect = { 0.5, 0.75, 0.88, math.clamp(0.1 * H, if d.Phone then 26 else 34, 64) / H }
	local bar = UITheme.progressBar(shipF, { Name = "Trip", Kind = "Gold", TrackColor = Kit.TSR.Track, Size = UDim2.fromScale(barRect[3], barRect[4]), Position = UDim2.fromScale(barRect[1], barRect[2]), ZIndex = shipF.ZIndex + 4 })
	local tripText = words(shipF, "Time", { barRect[1], barRect[2], 0.8, 0.8 * barRect[4] })
	local holdText = words(shipF, "Hold", { 0.5, 0.9, 0.84, 0.11 })

	------------------------------------------------------------------------------------------------ the crew
	local rx, rw = sw + gap, W - sw - gap
	local small = d.Phone -- the words and the button stand beside the pets, not over them: they stay big enough to see
	local ch = (if small then 0.42 else 0.47) * H
	local crewF = card("Crew", rx, 0, rw, ch)
	local m, headH = math.max(0.045 * ch, 6), if small then math.min(tapPx, 0.56 * ch) else math.clamp(0.21 * ch, tapPx, 58)
	local bestW = if small then 0.29 * rw else math.min(4.4 * headH, 0.46 * rw)
	local countText = words(crewF, "Count", if small then at(rw, ch, m, m, bestW, ch - headH - 2.5 * m) else at(rw, ch, 2 * m, m + 0.08 * headH, rw - bestW - 5 * m, 0.84 * headH), true)
	countText.TextXAlignment = if small then Enum.TextXAlignment.Center else Enum.TextXAlignment.Left
	local bestB = button(crewF, "Best", if small then at(rw, ch, m, ch - m - headH, bestW, headH) else at(rw, ch, rw - bestW - 1.5 * m, m, bestW, headH))
	local left, top = if small then bestW + 2 * m else m, if small then m else headH + 2 * m -- where the places are
	local wide, room = rw - left - m, ch - top - m
	local side = math.min(room, wide / MOST)
	local cells = {}
	for i = 1, MOST do
		local rect = at(rw, ch, left + (wide - MOST * side) / 2 + (i - 1) * side, top + (room - side) / 2, side, side)
		cells[i] = { Box = Kit.box(crewF, "Place" .. i, rect, crewF.ZIndex + 4), Rest = UDim2.fromScale(rect[1], rect[2]) }
	end

	-- which pet goes: the ones that may, on the bag's tiles
	local function pick()
		local list, by = pets()
		local own = {}
		local gone = aboard(by)
		for _, e in list do
			if not table.find(gone, e.Uid) then
				table.insert(own, e)
			end
		end
		local share = if d.Phone then { 0.97, 1 } else { 0.78, 0.92 }
		local box, close, dim = Kit.overlay(body, { Name = "Pick", W = share[1], H = share[2], TapOutside = true, Scene = "Pets" })
		local bw, bh = 1.04 * share[1] * W, 1.04 * share[2] * H -- the box in px
		local pad, foot = 0.03 * bh, math.max(0.11 * bh, tapPx)
		local top = 2 * pad + math.max(0.12 * bh, 34)
		words(box, "Title", at(bw, bh, pad, pad, bw - 2 * pad, top - 2 * pad), true).Text = "PICK A PET"
		local gw, gh = bw - 2 * pad, bh - top - foot - 2 * pad
		local grid = Kit.scroll(box, { Name = "Grid", Rect = at(bw, bh, pad, top, gw, gh) })
		local cols = math.max(4, gw // math.max(0.27 * bh, 100))
		local places, cell = Kit.cellGrid(grid, cols, 1, gw, gh), (gw - 6) / cols
		places.Count(#own)
		if #own == 0 then
			words(box, "Empty", at(bw, bh, 0.1 * bw, top + 0.4 * gh, 0.8 * bw, 0.18 * gh)).Text = "No spare pets. Fly and save some!"
		end
		local no = button(box, "No", at(bw, bh, (bw - 5 * foot) / 2, bh - pad - foot, 5 * foot, foot))
		paint(no, "CANCEL")
		no.Act = close
		task.spawn(function() -- the tiles in sight and one row more, two a frame
			local made = {}
			while alive and dim.Parent do
				local n, y = 0, grid.CanvasPosition.Y
				for i = math.max(1, (y // cell) * cols + 1), math.min(#own, ((y + gh) // cell + 2) * cols) do
					if n < 2 and not made[i] then
						made[i], n = true, n + 1
						local holder = Kit.box(grid, own[i].Uid)
						places.Place(holder, i)
						petTile(holder, own[i], function()
							close()
							local _, now = pets()
							local uids = aboard(now)
							if #uids < LEVELS[airship().Level].Slots then
								table.insert(uids, own[i].Uid)
								setCrew(uids)
							end
						end)
					end
				end
				task.wait()
			end
		end)
		if not Fx.reduced() then -- it comes up from below, as the window did
			local rest = box.Position
			box.Position, dim.BackgroundTransparency = rest + UDim2.fromScale(0, 0.04), 1
			TweenService:Create(box, TweenInfo.new(0.34, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = rest }):Play()
			TweenService:Create(dim, TweenInfo.new(0.2), { BackgroundTransparency = 0.35 }):Play()
		end
	end

	local function place(c, i, e) -- what stands on place i: the pet e, a plus, or the level that opens it
		c.Box:ClearAllChildren()
		if e then
			petTile(c.Box, e, function()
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
			local add = hit(c.Box, "Add", function()
				Kit.Sfx("UIClick")
				pick()
			end)
			UITheme.pressFx(add)
			UITheme.icon(add, "icon_plus", { Name = "Plus", Size = UDim2.fromScale(0.54, 0.54), ZIndex = 2 })
		else
			UITheme.icon(w, "icon_lock", { Name = "Lock", Size = UDim2.fromScale(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.38), ZIndex = w.ZIndex + 1 })
			for level, l in LEVELS do
				if l.Slots >= i then
					words(w, "Level", { 0.5, 0.79, 0.9, 0.25 }).Text = (if small then "Lv " else "Level ") .. level
					break
				end
			end
		end
	end
	function showCrew()
		if not alive then
			return
		end
		local slots = LEVELS[airship().Level].Slots
		local list, by = pets()
		local uids = aboard(by)
		countText.Text = string.format("Crew %d / %d", #uids, slots)
		for i, c in cells do
			local e = by[uids[i] or ""]
			local key = if e then table.concat({ e.Uid, tostring(e.Pet.SizeTier), tostring(e.Pet.MutMod) }, "|") elseif i <= slots then "free" else "locked"
			if c.Key ~= key then
				local arrives = c.Key ~= nil and e ~= nil and not Fx.reduced()
				c.Key = key
				place(c, i, e)
				c.Box.Position = c.Rest
				if arrives then -- it hops aboard
					c.Box.Position = c.Rest - UDim2.fromScale(0, 0.09)
					TweenService:Create(c.Box, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = c.Rest }):Play()
				end
			end
		end
		local best, better = {}, false
		for i = 1, math.min(slots, #list) do
			best[i] = list[i].Uid
			better = better or not table.find(uids, best[i])
		end
		paint(bestB, "Best crew", if better then function()
			setCrew(best)
		end else nil)
	end

	------------------------------------------------------------------------------------------------ crates and upgrade
	local y2, bw = ch + gap, (rw - gap) * (if small then 0.4 else 0.5)
	local bw2 = rw - gap - bw
	local bh = H - y2
	local kb = math.max(0.2, tapPx / bh) -- a button, as a share of its card
	local free = 1 - 0.045 - kb - 0.03 -- what is over it
	local cratesF = card("Crates", rx, y2, bw, bh, { 0.5, free / 2, 1.1 })
	local crateBox = Kit.box(cratesF, "Picture", { 0.5, free / 2 + 0.01, 0.9, free - 0.06 }, cratesF.ZIndex + 2)
	local crateImage = UITheme.icon(crateBox, crateIcon(), { Name = "Icon", ZIndex = crateBox.ZIndex }):FindFirstChild("Image")
	Kit.loop(crateBox, 1.4, { Position = UDim2.fromScale(0.5, free / 2 - 0.02) })
	local openB = button(cratesF, "Open", { 0.5, 0.955 - kb / 2, 0.86, kb })
	local upF = card("Upgrade", rx + bw + gap, y2, bw2, bh)
	local upB = button(upF, "Buy", if small then { 0.755, 0.5, 0.45, math.max(0.56, kb) } else { 0.5, 0.955 - kb / 2, 0.86, kb })
	local gainsRect = if small then { 0.265, 0.5, 0.5, 0.88 } else { 0.5, free / 2 + 0.02, 0.92, free - 0.02 }
	local gains = Kit.box(upF, "Gains", gainsRect, upF.ZIndex + 2)
	local uw, uh = gainsRect[3] * bw2, gainsRect[4] * bh
	local function showGains(level)
		gains:ClearAllChildren()
		local now, to = LEVELS[level], LEVELS[level + 1]
		if not to then
			gains.Position = UDim2.fromScale(0.5, 0.5)
			Kit.text(gains, { Name = "Max", Text = "MAX", Rect = { 0.5, 0.5, 0.9, 0.6 }, ZIndex = gains.ZIndex + 6, Stroke = 0.14, Caps = true }):SetAttribute("SculptGlow", true)
			return
		end
		local lines = {}
		for _, g in { { "Share", "icon_cash", "Money", UIText.mult }, { "Slots", "icon_pets", "Crew", tostring }, { "Hold", crateIcon(), "Hold", tostring } } do
			if to[g[1]] ~= now[g[1]] then
				table.insert(lines, { g[2], (if small then "" else g[3] .. " ") .. g[4](now[g[1]]) .. " to " .. g[4](to[g[1]]) }) -- (a phone: the picture says what)
			end
		end
		local rowH = uh / 3
		local x = 1.15 * rowH
		local tw, high = uw - x - 0.02 * uw, 0.72 * rowH -- one size for all, and the longest one fits
		for _, l in lines do
			high = math.min(high, 0.72 * rowH * tw / UITheme.wide(l[2], 0.72 * rowH))
		end
		for i, l in lines do
			local y = (3 - #lines) / 2 * rowH + (i - 1) * rowH
			UITheme.icon(gains, l[1], { Name = "Icon" .. i, Size = UDim2.fromScale(0.92 * rowH / uw, 0.92 / 3), Position = UDim2.fromScale(0.52 * rowH / uw, (y + rowH / 2) / uh), ZIndex = gains.ZIndex + 1 })
			words(gains, "Line" .. i, at(uw, uh, x, y + (rowH - high) / 2, tw, high)).TextXAlignment = Enum.TextXAlignment.Left
			gains["Line" .. i].Text = l[2]
		end
	end

	------------------------------------------------------------------------------------------------ opening a crate
	local stage = nil -- while crates are opened: { Tapped }
	local function openCrates()
		if stage then
			return
		end
		local st = { Tapped = false }
		stage = st
		local pw, ph = panel.AbsoluteSize.X, panel.AbsoluteSize.Y
		local cover = hit(panel, "CrateStage", function()
			st.Tapped = true
		end)
		cover.Size, cover.ZIndex = UDim2.fromScale(1, 1), body.ZIndex + 30
		cover:SetAttribute("ModalBackdrop", true) -- tools/gates/ui_probe.luau: the buttons under it are covered
		local air = Fx.group(cover, "Air", 0.04, 1) -- cuts what flies in and turns at the window's edge
		local sky = PopScene.Sky(air, LIGHT)
		local spray = Fx.layer(cover, 0.04, 4)
		local front = Kit.box(cover, "Front", { 0.5, 0.5, 1, 1 }, 6)
		local petCard = nil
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
		local function enter(gui, x, y, seconds) -- from there to its place
			if not st.Tapped and not Fx.reduced() then
				local rest = gui.Position
				gui.Position = UDim2.fromScale(x, y)
				TweenService:Create(gui, TweenInfo.new(seconds, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = rest }):Play()
			end
		end
		local function clear()
			front:ClearAllChildren()
			if petCard then
				PetCard.Clear(petCard)
				petCard.Card:Destroy()
				petCard = nil
			end
		end
		local function one() -- one crate; returns how many are left (0 also when it did not open)
			clear()
			st.Tapped, answer = false, nil
			PopScene.Light(0.15)
			local crate = Kit.box(air, "Crate", { 0.5, 0.5, 0.5 * ph / pw, 0.5 }, 5)
			local image = UITheme.icon(crate, crateIcon(), { Name = "Icon", ZIndex = 5 }):FindFirstChild("Image")
			enter(crate, 0.5, -0.3, 0.3)
			send("AirshipOpen", {})
			local t0, k = os.clock(), 0
			beat(0.24)
			sfx("BodyThud", { Volume = 0.6 })
			while alive and os.clock() - t0 < WAIT and not (answer and (k >= 3 or st.Tapped)) do -- it rattles until the answer is there
				k += 1
				if k <= 3 then
					sfx("TimingTick", { Pitch = 0.8 + 0.2 * k, Volume = 0.4 + 0.1 * k })
					PopScene.Light(0.15 + 0.16 * k)
				end
				if not Fx.reduced() then
					TweenService:Create(crate, TweenInfo.new(0.09), { Rotation = if k % 2 == 0 then 9 else -9 }):Play()
				end
				task.wait(0.1)
			end
			if not (alive and answer and answer.Ok) then
				if alive and not answer then
					Kit.Toast("Error", { Text = "That didn't work. Try again!" })
				end
				return 0 -- HUDController says why the server refused
			end
			local info = answer.Info
			if Fx.reduced() or not image then
				crate:Destroy()
			else
				local gone = TweenInfo.new(0.16, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
				TweenService:Create(crate, gone, { Size = UDim2.fromScale(0.68 * ph / pw, 0.68) }):Play()
				TweenService:Create(image, gone, { ImageTransparency = 1 }):Play()
				task.delay(0.17, crate.Destroy, crate)
			end
			PopScene.Light(1)
			sfx("RevealPop", { Volume = 0.6 })
			sfx("HitMagic", { Volume = 0.5 })
			spray({ X = 0.5, Y = 0.5, Size = 0.62 * ph, Bits = { "rew_bill", "rew_coin", "vfx_star4" }, Color = LIGHT, N = 18 })
			beat(0.08)

			local extra = if type(info.Extra) == "table" then info.Extra else nil
			local money = tonumber(info.Money) or 0
			local high = 0.2 * ph
			local tw, pic = math.min(UITheme.wide("+$" .. UITheme.fmtShort(money), high), 0.6 * pw), 1.2 * high
			local all = pic + tw
			local row = Kit.box(front, "Money", { 0.5, if extra then 0.2 else 0.44, all / pw, 0.2 }, 7)
			UITheme.icon(row, "icon_cash_fan", { Name = "Icon", Size = UDim2.fromScale(pic / all, 1.2), Position = UDim2.fromScale(pic / 2 / all, 0.48), ZIndex = 7 })
			local label = words(row, "Text", { 1 - tw / 2 / all, 0.5, tw / all, 1 }, true)
			label.TextXAlignment = Enum.TextXAlignment.Left
			UITheme.gradText(label, "Gold")
			enter(row, 0.5, 0.62, 0.3)
			sfx("CoinGain")
			UITheme.countTo(label, 0, money, if st.Tapped then 0 else 0.45, { Prefix = "+$" })

			local look = extra and EXTRA[extra.Kind]
			if extra then
				beat(0.4)
			end
			if extra and type(extra.Pet) == "table" then
				petCard = PetCard.Make(air, "PetCard")
				petCard.Card.Size, petCard.Card.Position = UDim2.fromScale(0.44 * PetCard.R, 0.44), UDim2.fromScale(0.5, 0.81)
				PetCard.Fill(petCard, extra.Pet) -- it flies in by itself
				sfx("PetJoy", { Volume = 0.7 })
			elseif look then
				local h = 0.28 * ph
				local w = math.min(0.6 * pw, 3.1 * h)
				local f = Kit.face(front, { 0.5, 0.56, w / pw, 0.28 }, look.Face, w, h, { 0.55 * h / w, 0.5, 1.3 }, nil, 0.16)
				f.Name = "Extra"
				UITheme.icon(f, look.Icon, { Name = "Icon", Size = UDim2.fromScale(0.94 * h / w, 0.94), Position = UDim2.fromScale(0.55 * h / w, 0.48), ZIndex = f.ZIndex + 2 })
				local big, small = look.Words(extra)
				local x = 1.1 * h / w
				words(f, "Big", { (x + 0.96) / 2, 0.36, 0.96 - x, 0.46 }, true).Text = big
				words(f, "Small", { (x + 0.96) / 2, 0.74, 0.96 - x, 0.3 }).Text = small
				enter(f, 0.5, 0.74, 0.34)
				sfx(look.Sound, { Volume = 0.5 })
			end
			beat(0.4)
			local left = tonumber(info.Crates) or 0
			local gh = math.max(0.12, tapPx / ph)
			local _, holder = Kit.button(front, { Name = "Go", Text = if left > 0 then "NEXT (" .. left .. ")" else "DONE", Kind = BUY, TSR = true, Corner = 0.3, Rect = { 0.5, 0.96 - gh / 2, 0.3, gh }, ZIndex = 8, OnActivated = function()
				st.Tapped = true
			end })
			enter(holder, 0.5, 0.99 - gh / 2, 0.2)
			st.Tapped = false -- the tap that hurried it does not end it
			while alive and not st.Tapped do
				task.wait()
			end
			return left
		end
		task.spawn(function()
			local ok, err = pcall(function()
				while alive and one() > 0 do
				end
			end)
			if not ok then
				warn("[AirshipScreen] opening failed: " .. tostring(err))
			end
			pcall(clear)
			pcall(sky.Destroy)
			cover:Destroy()
			stage = nil
			tick()
		end)
	end

	------------------------------------------------------------------------------------------------ state
	local burst = Fx.layer(body, 0.04, body.ZIndex + 20)
	local shown = nil -- the level as last drawn
	function tick()
		if not alive then -- a refresh queued as the window closed
			return
		end
		local a, cash = airship(), if fake then fake.Cash else Kit.Num("Stardust", 0)
		local hold, to = LEVELS[a.Level].Hold, LEVELS[a.Level + 1]
		local full = a.Crates >= hold
		local left = if a.NextAt then math.clamp(a.NextAt - workspace:GetServerTimeNow(), 0, TRIP) else TRIP
		levelText.Text = "Level " .. a.Level
		holdText.Text = string.format("Hold %d / %d", a.Crates, hold)
		local way = if full then 1 else 1 - left / TRIP
		bar.Set(way, if way > bar.Value then 0.9 else nil)
		tripText.Text = if full then "Hold full" elseif #crew() == 0 then "Add a pet to sail" else UITheme.fmtClock(math.ceil(left))

		paint(openB, if a.Crates > 0 then "OPEN (" .. a.Crates .. ")" else "OPEN", if a.Crates > 0 then openCrates else nil)
		if crateImage then
			crateImage.ImageColor3 = if a.Crates > 0 then Color3.new(1, 1, 1) else hex("#8A6A52") -- in the shade while there is none
		end
		upB.Holder.Visible = to ~= nil
		if to and os.clock() < (waits.AirshipUpgrade or 0) then
			paint(upB, "...")
		elseif to then
			local price = "$" .. UITheme.fmtShort(to.Cost)
			paint(upB, if cash >= to.Cost then price else "$" .. UITheme.fmtShort(cash) .. " / " .. price, if cash >= to.Cost then function()
				send("AirshipUpgrade", {})
				tick()
			end else nil)
		end
		if a.Level ~= shown then
			if shown and a.Level > shown then
				Fx.flash(shipF, CORNER, shipF.ZIndex + 12)
				burst({ X = sw / 2 / W, Y = 0.27, Size = 0.6 * H, Bits = { "vfx_star4", "vfx_feather" }, Color = FACE.Ship[1], N = 16 })
			end
			shown = a.Level
			showGains(a.Level)
		end
	end

	local state = Kit.State()
	if state and not fake then
		bag.add(state.Signals.HubActionResult:Connect(onResult))
	end
	Kit.watch(bag, { "Airship", "OwnedPets", "PlotSlots", "EquippedPets" }, nil, function()
		tick()
		showCrew()
	end)
	Kit.watch(bag, nil, { "Stardust" }, tick)
	tick()
	task.spawn(function()
		task.wait() -- a frame later: the pets are the heaviest part of the opening
		showCrew()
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
