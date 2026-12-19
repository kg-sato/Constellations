--!nocheck
-- PlaytimeScreen: the playtime gifts of this visit (EventsConfig.Playtime, HubAction "ClaimPlaytime").
-- Day 22 rebuild (owner's north star, docs/NORTH_STAR.md: Tap Simulator REBORN's UI, layout and look; TSR-03's pass
-- cards). A navy bar on top: the countdown to the next gift, how many are open on a lime bar, and OPEN ALL. Under it
-- the twelve gifts as slabs in the colour of what is inside, six a row, each with its minute mark on a tilted tag over
-- its corner, a picture and the amount. A gift is ready (lit by turning rays, the picture bobs, a lime OPEN! key),
-- next (its countdown on a dark pill), later (dimmed, a padlock) or opened (navy, a green tick). Opening one pops it,
-- flashes, puffs feathers and stamps the tick. The clock counts from the server's GiftStart attribute and restarts
-- when the player leaves, which the bar says. The slabs land one after another (not under Reduced Motion).
-- Day 25 (owner: the gifts "look too generic, offer actually real pets instead of just the icon aswell as other better
-- rewards"; and pets that "pop out and become 3D" as TSR-02's shop pets do): a pet gift shows the pet it gives
-- (EventsConfig.GiftPet, its rarity from the player's best section) as its turning model standing on a card in the
-- rarity's colour, its head out over the card's top edge, ringed in a dark outline, a soft shadow under its feet. The
-- last gift, the rarest pet, is the hero: a gold card, a bigger pet, a crown. Every picture rises out of its card and stays
-- bright on a locked card (the padlock says it is locked); the 2x boosts wear an x2 badge; the cash pictures grow.
-- Each row leaves a gap over its cards for the pets to rise into, so a pet never covers the card above it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local PlaytimeScreen = {}
PlaytimeScreen.Window = { Look = "TSR", Size = { 0.78, 0.7 } }

local C = UITheme.Colors
local hex = Color3.fromHex
local LOOK = { -- card face (top, bottom), picture and word of each kind (a pet card takes its rarity's colour)
	Stardust = { hex("#8CF56B"), hex("#17A44F"), "icon_cash_fan", "MONEY" },
	Potion = { hex("#FF8FCB"), hex("#E0307F"), "icon_potion", "2x LUCK" },
	Money = { hex("#FFB24D"), hex("#E2530F"), "icon_cash_sack", "2x MONEY" }, -- orange, so only the hero's card is gold
	Train = { hex("#7FD8FF"), hex("#2A6CF0"), "icon_wingpower", "2x TRAINING" },
}
local GRAND = { hex("#FFE66B"), hex("#F59A0A") } -- the last gift's card (Daily's day 7 gold)
local HERO = 1.2 -- the hero pet's frame against the others': the most its top can grow and stay inside the gap over its card
local CASH = { "icon_cash_fan", "icon_cash_stacks", "icon_cash_heap", "icon_cash_hoard" } -- the cash gifts, one bigger pile each

-- seconds played this visit (server clock), and the set of opened gifts
function PlaytimeScreen.State()
	local start = Kit.Num("GiftStart", 0)
	local played = if start > 0 then workspace:GetServerTimeNow() - start else 0
	local opened = {}
	for n in string.gmatch(tostring(Kit.Attr("GiftsClaimed") or ""), "%d+") do
		opened[tonumber(n)] = true
	end
	return played, opened
end

-- how many gifts can open now, and seconds to the next one (nil when every gift is out)
function PlaytimeScreen.Ready()
	local played, opened = PlaytimeScreen.State()
	local ready, wait = 0, nil
	for i, def in EventsConfig.Playtime do
		if not opened[i] then
			local left = def.At * 60 - played
			if left <= 0 then
				ready += 1
			elseif not wait or left < wait then
				wait = left
			end
		end
	end
	return ready, wait
end

-- a 2x Money gift pays money to an owner of the 2x Money pass (HubServer: the pass doubles, no boost is running)
local function passOwner()
	return Kit.Num("GiftMult", 1) > 1 and (tonumber(Kit.Profile().MoneyBoostExpiresUnix) or 0) <= workspace:GetServerTimeNow()
end

-- what a money gift pays now (the count-up when it opens); nil for the other gifts
local function money(def)
	if not (def.Kind == "Stardust" or (def.Kind == "Money" and passOwner())) then
		return nil
	end
	local m = math.max(1, Kit.Num("GiftMult", 1))
	return math.floor(EventsConfig.Gift(def, Kit.Num("BestZone", 1), Kit.Num("PenPerSec", 0) / m) * m)
end

-- the pet a Pet gift gives this player now (its best section's)
function PlaytimeScreen.Pet(def)
	return PetsConfig.Get(EventsConfig.GiftPet(def, Kit.Num("BestZone", 1)) or "")
end

-- what a gift holds, as the card's line ("+$1.2K", "5 MIN", "SKY UNICORN")
function PlaytimeScreen.Text(def)
	local v = money(def)
	if v then
		return "+$" .. UITheme.fmtShort(v)
	elseif def.Kind == "Pet" then
		local pet = PlaytimeScreen.Pet(def)
		return string.upper(if pet then pet.Name else def.Rarity)
	end
	return def.Minutes .. " MIN"
end

local function word(def)
	if def.Kind == "Pet" then
		return string.upper(def.Rarity) .. " PET"
	end
	return if money(def) then "MONEY" else (LOOK[def.Kind] or LOOK.Stardust)[4]
end

local function reduced()
	return UITheme.Motion and UITheme.Motion.reduced
end

-- Day 25 (TSR-02: shop pets stand on the card art and break out of it): a pet's turning model with Kit.popOut's thick
-- dark outline and soft shadow, in a holder free to run past its card's edges. rect = { x, y, w, h } on parent.
-- Returns (holder, stop).
local function popPet(parent, speciesId, rect, z)
	local holder = Kit.box(parent, "Pet", rect, z)
	local vf = Kit.viewport(holder, "View", { 0.5, 0.5, 1, 1 }, z + 2)
	local stop = Kit.petPreview(vf, speciesId, "Normal", "None")
	if Kit.popOut then -- the 3D-look helper's Day 25 outline and shadow (ScreenKit); without it the pet turns bare
		Kit.popOut(vf, { Shadow = 0.55, Grow = 0.04 }) -- TSR's thick dark rim
	end
	return holder, stop
end

function PlaytimeScreen.Build(body, _args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local list = EventsConfig.Playtime
	local phone = d.Phone == true
	local cols = 6
	local rows = math.ceil(#list / cols)
	local heroH = math.max(if phone then 0.2 else 0.16, d.T + 0.045)
	local rise = if phone then 0.05 else 0.075 -- the gap over each row that its pets rise into
	local gapX = 0.02 * d.H / d.W
	local cw, rh = (1 + gapX) / cols, (1 - heroH) / rows
	local cards = {}
	-- a pet's whole name is too small to read on a phone's card: its rarity there (the model shows which pet)
	local function line(def)
		return if phone and def.Kind == "Pet" then string.upper(def.Rarity) else PlaytimeScreen.Text(def)
	end

	------------------------------------------------------------------------------------------------ the bar
	local hero = Kit.slab(body, { Name = "Bar", Rect = { 0.5, heroH / 2, 1, heroH }, Corner = 0.24 })
	local hz = hero.ZIndex + 2
	local hk = heroH * d.H / d.W -- the bar's height as a share of its width
	local gift = UITheme.icon(hero, "icon_gift", { Name = "Icon", Size = UDim2.fromScale(hk * 0.86, 0.86), Position = UDim2.fromScale(hk * 0.62, 0.5), ZIndex = hz })
	if gift then
		Kit.loop(gift, 1.2, { Rotation = 7 })
	end
	local x0 = hk * 1.2
	local allW = if phone then 0.26 else 0.22
	local textW = (1 - allW - 0.03 - x0) * 0.46
	local head = Kit.text(hero, { Name = "Next", Rect = { x0 + textW / 2, 0.5, textW, 0.5 }, ZIndex = hz, Stroke = 0.13 })
	local barX0 = x0 + textW + 0.015
	local barW = 1 - allW - 0.03 - barX0
	local bar = UITheme.progressBar(hero, { Name = "Opened", Kind = "Lime", TrackColor = Kit.TSR.Track, ZIndex = hz, Corner = 0.5, Stroke = 0.07 })
	Kit.place(bar.Frame, barX0 + barW / 2, 0.36, barW, 0.36)
	local barText = Kit.text(bar.Frame, { Name = "Count", Rect = { 0.5, 0.5, 0.9, 0.86 }, ZIndex = hz + 4, Stroke = 0.13 })
	Kit.text(hero, { Name = "Info", Text = if phone then "Restarts when you leave!" else "The clock starts again when you leave!", Rect = { barX0 + barW / 2, 0.78, barW, 0.3 }, ZIndex = hz, Stroke = 0.12 })
	local all = Kit.button(hero, { Name = "OpenAll", Text = "OPEN ALL", Kind = "Lime", TSR = true, Corner = 0.3, Rect = { 1 - 0.012 - allW / 2, 0.5, allW, math.max(0.74, d.T / heroH) }, ZIndex = hz, OnActivated = function()
		Kit.HubAction("ClaimPlaytime", {})
	end })
	UITheme.shine(all, { Alpha = 0.4, Every = 3 })

	------------------------------------------------------------------------------------------------ the gifts
	-- a card's pieces as { x, y, w, h } shares of it (Icon: x, y, side as a share of the card's height); a phone's card
	-- is wide and short, so it drops the word line and names a pet by its rarity. A picture's top sits up in the gap
	-- over the card (Up = how far, as a share of that gap). A pet's frame runs from there to Feet and is wider than its
	-- card (PetW): the turning model is fitted with room round it, so it fills the card without crossing its sides.
	local ch = rh - rise -- a card's height
	local up = rise / ch -- the gap over a card, in its heights
	local L = if phone then { Tag = { 0.3, 0.07, 0.56, 0.22 }, Icon = { 0.5, 0.29, 0.52 }, Amount = { 0.5, 0.655, 0.94, 0.2 }, State = { 0.5, 0.875, 0.9, 0.25 }, PetW = 1.3, Feet = 0.55, Up = 0.8 }
		else { Tag = { 0.25, 0.05, 0.5, 0.135 }, Icon = { 0.5, 0.29, 0.62 }, Word = { 0.5, 0.685, 0.9, 0.09 }, Amount = { 0.5, 0.79, 0.92, 0.12 }, State = { 0.5, 0.915, 0.88, 0.13 }, PetW = 1.3, Feet = 0.63, Up = 0.8 }
	local bobBy = math.min(0.035, up * 0.15) -- a ready pet's bob stays inside the gap over its card
	local cashN = 0
	for i, def in list do
		local col, line = (i - 1) % cols, (i - 1) // cols
		local w, h = cw - gapX, ch
		local wpx, hpx = w * d.W, h * d.H
		local isPet, grand = def.Kind == "Pet", i == #list and def.Kind == "Pet"
		local look = LOOK[def.Kind] or LOOK.Stardust
		local rarity = PetsConfig.Rarities[def.Rarity or ""]
		local pair = if grand then GRAND elseif rarity then { UITheme.shade(rarity.Color, 0.25), UITheme.shade(rarity.Color, -0.3) } else { look[1], look[2] }
		local x, y = col * cw + w / 2, heroH + rise + line * rh + h / 2
		local picY = if isPet then (L.Feet - up * L.Up) / 2 + 0.02 else L.Icon[2]
		local slab, rays = Kit.slab(body, { Name = "Gift" .. i, Rect = { x, y, w, h }, Pair = pair, Corner = 0.12, Rays = if grand then 0.6 else 0.4, RaysAt = { 0.5, picY }, RaysSize = if phone then 0.8 else 0.9, RaysSpin = 12 })
		local z = slab.ZIndex + 2
		if grand then -- the hero: a gold card with a bright edge and a crown on its tag
			UITheme.outline(slab, { Light = C.White, LightAlpha = 0.95 })
		end
		-- a locked card's face goes dim under a veil; its picture, minute tag, words and padlock stay bright over it
		local veil = UITheme.frame(slab, { Name = "Veil", Color = Kit.TSR.Well[2], Transparency = Kit.TSR.Veil, ZIndex = z, Visible = false })
		UITheme.corner(veil, 0.12)
		local pic, petHolder, stopPet, species = nil, nil, nil, nil
		local petRect = nil
		if isPet then
			local top = -up * L.Up
			-- the model is fitted to its frame's height with room round it, so the hero's taller frame (a touch lower)
			-- grows its pet into that room, still clear of the card above and of its own words
			local s = if grand then HERO else 1
			petRect = { 0.5, (top + L.Feet) / 2 + (s - 1) * 0.06, if grand and not phone then 1.5 else L.PetW, (L.Feet - top) * s }
		else
			local icon = look[3]
			if def.Kind == "Stardust" then
				cashN += 1
				icon = CASH[math.min(#CASH, cashN)]
			end
			local s = L.Icon[3]
			pic = UITheme.icon(slab, if UITheme.image(icon) then icon else look[3], { Name = "Icon", Size = UDim2.fromScale(s * hpx / wpx, s), Position = UDim2.fromScale(L.Icon[1], L.Icon[2]), ZIndex = z + 1, Fallback = { Glyph = "🎁", Kind = "Gold" } })
			if def.Kind == "Money" or def.Kind == "Train" then -- the boosts: an x2 badge on the picture's corner
				Kit.tsrPill(pic, { Name = "Times", Text = "x2", Kind = "Red", Size = UDim2.fromScale(0.52, 0.3), Position = UDim2.fromScale(0.86, 0.84), ZIndex = z + 5, LabelSize = UDim2.fromScale(0.8, 0.82) }).Rotation = -8
			end
		end
		local tag = UITheme.pill(slab, { Name = "Mark", Color = Kit.TSR.Well[2], Text = def.At .. " MIN", Size = UDim2.fromScale(L.Tag[3], L.Tag[4]), Position = UDim2.fromScale(L.Tag[1], L.Tag[2]), ZIndex = z + 6, Gloss = false, TextStroke = 0.12 })
		tag.Rotation = -4
		UITheme.gradText(tag.Label, "Gold")
		if grand then
			local k = L.Tag[4] * hpx / (L.Tag[3] * wpx) -- the tag's height as a share of its width
			UITheme.icon(tag, "icon_crown", { Name = "Crown", Size = UDim2.fromScale(k * 1.1, 1.1), Position = UDim2.fromScale(0.02, 0.02), ZIndex = z + 8 }).Rotation = -18
		end
		local wordLabel = nil
		if L.Word then
			wordLabel = Kit.text(slab, { Name = "Word", Text = word(def), Rect = L.Word, ZIndex = z + 6, Stroke = 0.13 })
		end
		local amount = Kit.text(slab, { Name = "Amount", Rect = L.Amount, ZIndex = z + 6, Stroke = 0.14 })
		UITheme.gradText(amount, if def.Kind == "Stardust" then "Gold" else "White")
		local btn, holder = Kit.button(slab, { Name = "Open", Text = "OPEN!", Kind = "Lime", TSR = true, Corner = 0.3, Rect = L.State, ZIndex = z + 6, OnActivated = function()
			Kit.HubAction("ClaimPlaytime", { Index = i })
		end })
		btn.Active = false -- the slab is the tap target; this shows the state (and answers the Studio QAPress seam)
		UITheme.shine(btn, { Alpha = 0.4, Every = 2.6 + (i % 3) * 0.6 })
		local wait = Kit.slab(slab, { Name = "Wait", Rect = L.State, Pair = Kit.TSR.Well, Foot = false, Light = 0.14, Corner = 0.5, ZIndex = z + 6 })
		local wk = L.State[4] * hpx / (L.State[3] * wpx)
		UITheme.icon(wait, "icon_timer", { Name = "Icon", Size = UDim2.fromScale(wk * 0.9, 0.9), Position = UDim2.fromScale(wk * 0.7, 0.5), ZIndex = wait.ZIndex + 1 })
		local time = Kit.text(wait, { Name = "Time", Rect = { (1 + wk) / 2, 0.5, 0.9 - wk, 0.72 }, ZIndex = wait.ZIndex + 1, Stroke = 0.12 })
		local lock = UITheme.icon(slab, "icon_lock", { Name = "Lock", Size = UDim2.fromScale(L.State[4] * 1.15 * hpx / wpx, L.State[4] * 1.15), Position = UDim2.fromScale(L.State[1], L.State[2]), ZIndex = z + 6 })
		local done = Kit.box(slab, "Opened", L.State, z + 6)
		local dk = L.State[4] * hpx / (L.State[3] * wpx)
		local tick = UITheme.icon(done, "icon_check", { Name = "Tick", Size = UDim2.fromScale(dk * 1.2, 1.2), Position = UDim2.fromScale(dk * 0.8, 0.5), ZIndex = z + 7 })
		local doneWord = Kit.text(done, { Name = "Word", Text = "OPENED", Rect = { (1 + dk * 1.3) / 2, 0.5, 0.94 - dk * 1.3, 0.72 }, ZIndex = z + 7, Stroke = 0.12 })
		UITheme.gradText(doneWord, "Cash")
		local bob = nil
		local c = { Def = def, Slab = slab, Amount = amount, Time = time, Tick = tick, State = nil, Hold = 0, At = UDim2.fromScale(x, y), Pet = isPet }
		-- a pet gift's model: (re)made when the pet it gives changes (a new best section)
		function c.Fit()
			if not isPet then
				return
			end
			local pet = PlaytimeScreen.Pet(def)
			local id = if pet then pet.Id else nil
			if id == species then
				return
			end
			species = id
			if stopPet then
				stopPet()
			end
			if petHolder then
				petHolder:Destroy()
			end
			petHolder, stopPet = nil, nil
			if id then
				petHolder, stopPet = popPet(slab, id, petRect, z + 1)
				bob = Kit.loop(petHolder, 0.7, { Position = UDim2.fromScale(petRect[1], petRect[2] - bobBy) })
				if bob and c.State ~= "ready" then
					bob:Pause()
				end
			end
		end
		if pic then
			bob = Kit.loop(pic, 0.6, { Position = UDim2.fromScale(L.Icon[1], L.Icon[2] - 0.05) })
			if bob then
				bob:Pause()
			end
		end
		c.Fit()
		function c.Set(state)
			if c.State == state then
				return
			end
			c.State = state
			slab:FindFirstChildOfClass("UIGradient").Color = Kit.slabSeq(if state == "done" then Kit.TSR.Box else pair, state ~= "done")
			slab.OutlineLight.Transparency = if grand then 0.05 elseif state == "ready" then 0.1 elseif state == "done" then 0.86 else 0.45
			veil.Visible = state == "later" and not grand -- the hero stays bright while it waits (its padlock says it)
			holder.Visible, wait.Visible, lock.Visible, done.Visible = state == "ready", state == "next", state == "later", state == "done"
			if rays then
				rays.Visible = state == "ready" or (grand and state ~= "done")
			end
			local moving = if pic then pic else petHolder
			if moving then -- back to its place, then bob while ready
				moving.Position = if pic then UDim2.fromScale(L.Icon[1], L.Icon[2]) else UDim2.fromScale(petRect[1], petRect[2])
			end
			if bob then
				if state == "ready" then
					bob:Play()
				else
					bob:Pause()
				end
			end
			-- an opened gift's picture fades back with its card
			local fade = if state == "done" then 0.45 else 0
			if pic and pic:FindFirstChild("Image") then
				pic.Image.ImageTransparency = fade
			end
			if petHolder then
				for _, v in petHolder:GetChildren() do
					if v:IsA("ViewportFrame") then
						v.ImageTransparency = fade
					end
				end
			end
		end
		-- the whole slab is the tap target: it lifts under the mouse and squashes on a press
		local lift = Instance.new("UIScale")
		lift.Name = "PopScale" -- shared with UITheme.pop: one UIScale on a piece
		lift.Parent = slab
		local hit = Instance.new("TextButton")
		hit.Name, hit.Text, hit.AutoButtonColor, hit.BackgroundTransparency = "Hit", "", false, 1
		hit.AnchorPoint, hit.Position, hit.Size, hit.ZIndex = Kit.CENTER, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1), z + 30
		hit.Parent = slab
		hit.MouseEnter:Connect(function()
			UITheme.spring.set(lift, 1.05, 2)
		end)
		hit.MouseLeave:Connect(function()
			UITheme.spring.set(lift, 1)
		end)
		hit.MouseButton1Down:Connect(function()
			UITheme.spring.set(lift, 0.95, -0.5)
		end)
		hit.MouseButton1Up:Connect(function()
			UITheme.spring.set(lift, 1)
		end)
		hit.Activated:Connect(function()
			if c.State == "ready" then
				Kit.HubAction("ClaimPlaytime", { Index = i })
			elseif c.State ~= "done" and UITheme.shake then
				UITheme.shake(slab) -- not yet
			end
		end)
		bag.add(function()
			if stopPet then
				stopPet()
			end
		end)
		cards[i] = c
	end

	------------------------------------------------------------------------------------------------ state
	local headPaint = nil
	local alive = true
	bag.add(function()
		alive = false
	end)
	local function tick()
		if not alive then -- a refresh queued as the window closed
			return
		end
		local played, opened = PlaytimeScreen.State()
		local loaded = Kit.Attr("DataLoaded") == true and Kit.Num("GiftStart", 0) > 0
		local ready, out, nextAt, wait = 0, 0, nil, nil
		for i, c in cards do -- the next gift = the first one still closed and not ready
			local left = c.Def.At * 60 - played
			if not opened[i] and left > 0 and (not wait or left < wait) then
				nextAt, wait = i, left
			end
		end
		for i, c in cards do
			c.Fit()
			if os.clock() >= c.Hold then
				c.Amount.Text = line(c.Def)
			end
			local left = c.Def.At * 60 - played
			local was = c.State
			local state = if opened[i] then "done" elseif not loaded then "later" elseif left <= 0 then "ready" elseif i == nextAt then "next" else "later"
			c.Set(state)
			if state == "next" then
				c.Time.Text = UITheme.fmtClock(left)
			elseif state == "ready" then
				ready += 1
			elseif state == "done" then
				out += 1
			end
			if was == "ready" and state == "done" then -- opened with the window open: the payoff
				UITheme.pop(c.Slab, 1.18, 0.4)
				UITheme.pop(c.Tick, 0.2, 0.45)
				if not reduced() then
					local f = UITheme.frame(c.Slab, { Name = "Flash", Color = C.White, Transparency = 0.2, ZIndex = c.Slab.ZIndex + 40 })
					UITheme.corner(f, 0.12)
					TweenService:Create(f, TweenInfo.new(0.4), { BackgroundTransparency = 1 }):Play()
					task.delay(0.45, function()
						f:Destroy()
					end)
				end
				Kit.feathers(body, c.At, if c.Pet then hex("#E9A6FF") else hex("#FFE45B"), 9)
				local v = money(c.Def)
				if v then -- the money counts up into place
					c.Hold = os.clock() + 1.2
					UITheme.countTo(c.Amount, 0, v, 0.7, { Prefix = "+$" })
					UITheme.pop(c.Amount, 1.4, 0.4)
				end
			end
		end
		bar.Set(out / #list, 0.4)
		barText.Text = string.format("%d/%d OPENED", out, #list)
		head.Text = if not loaded then "..." elseif ready > 0 then (if ready > 1 then ready .. " GIFTS READY!" else "GIFT READY!") elseif wait then "NEXT GIFT " .. UITheme.fmtClock(wait) else "ALL OPENED!"
		local want = if ready > 0 and loaded then "Cash" elseif wait then "Gold" else "White"
		if headPaint ~= want then
			headPaint = want
			UITheme.gradText(head, want)
		end
		Kit.setButton(all, if ready > 1 then "OPEN ALL (" .. ready .. ")" else "OPEN ALL", if ready > 0 then "Lime" else "Slate", ready == 0)
	end
	Kit.watch(bag, { "MoneyBoostExpiresUnix" }, { "GiftStart", "GiftsClaimed", "BestZone", "DataLoaded", "PenPerSec", "GiftMult" }, tick)
	tick()
	if not reduced() then
		for i, c in cards do
			c.Slab.Visible = false
			task.delay(0.035 * i, function()
				if c.Slab.Parent then
					c.Slab.Visible = true
					UITheme.pop(c.Slab, 0.6, 0.28)
				end
			end)
		end
	end
	task.spawn(function()
		while alive do
			task.wait(1)
			if alive then
				local ok, err = pcall(tick)
				if not ok then
					warn("[PlaytimeScreen] tick failed: " .. tostring(err))
				end
			end
		end
	end)
	return bag.clear
end

return PlaytimeScreen
