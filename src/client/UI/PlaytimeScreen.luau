--!nocheck
-- PlaytimeScreen: the playtime gifts of this visit (EventsConfig.Playtime, HubAction "ClaimPlaytime").
-- Day 22 rebuild (owner's north star, docs/NORTH_STAR.md: Tap Simulator REBORN's UI, layout and look): twelve gifts, six a
-- row, each with its minute mark on a tilted tag over its corner, a picture and the amount. A gift is ready (a gold rim,
-- the picture bobs before turning rays, a lime OPEN! key), next (its countdown on a dark pill), later (a padlock) or opened
-- (dark, a tilted tick). The clock counts from the server's GiftStart attribute and restarts when the player leaves, which
-- the hero says. The tiles land one after another (not under Reduced Motion).
-- Day 25 (owner: the gifts "look too generic, offer actually real pets instead of just the icon aswell as other better
-- rewards"; and pets that "pop out and become 3D" as TSR-02's shop pets do): a pet gift shows the pet it gives
-- (EventsConfig.GiftPet, its rarity from the player's best section) as its own model, its head out over the tile's top
-- edge, ringed in a dark outline, a soft shadow under its feet. The last gift, the rarest pet, wears a crown. The 2x boosts
-- wear an x2 badge; the cash pictures grow. Each row leaves a gap over its tiles for the pets to rise into, so a pet never
-- covers the tile above it.
-- 2026-12-21 (owner: "The background colors are too weak for each icon aswell as the whole thing in general. The gifts ready
-- section is too generic too"; art from tools/art/ui_rewards_art.py): a painted sunset fills the window. The hero stands in
-- its sky: a big winged gift on a cloud that hops with its lid up, light pouring out, while something is ready and floats
-- shut while nothing is; beside it the visit as a flight, twelve stops on small clouds, with a small winged gift that flies
-- to the next one in the time that is left. Every tile has the colours of a painted face of its own and a pet's shows its
-- tier's moving world (TierScene). Everything lit is cut at the window's edge (RewardFx).
-- 2026-12-22 (owner: "I liked the feather made into wings creative look for our gamepasses, can you remake or add some of
-- the other backgrounds in different parts of the Ui to have that type of creativity?"): behind a gift's picture stands a
-- figure made of many of what it gives (Figures); one kind's gifts take its figures in turn.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local Fx = require(script.Parent:WaitForChild("RewardFx"))
local TierScene = require(script.Parent:WaitForChild("TierScene"))
local Figures = require(script.Parent:WaitForChild("Figures"))

local PlaytimeScreen = {}
PlaytimeScreen.Window = { Look = "TSR", Size = { 0.78, 0.7 } }

local C = UITheme.Colors
local hex = Color3.fromHex
-- each kind: its painted face (one of the pictures of Figures' "ground"), the two colours under it, its deepest colour (the
-- shade behind the words), picture, word, what flies out of it, and its figures: name, middle and size in heights of the
-- tile. A pet's tile takes its rarity's colours and its tier's world
local LOOK = {
	Stardust = { Ground = 0, Figures = { { "Peacock", 0.4, 0.52 }, { "Fountain", 0.4, 0.52 }, { "CoinSun", 0.38, 0.56 }, { "Towers", 0.38, 0.5 } }, Pair = { hex("#B6FF4A"), hex("#0FA34B") }, Deep = hex("#04391F"), Icon = "icon_cash_fan", Word = "MONEY", Bits = { "rew_bill", "rew_coin", "rew_bill", "vfx_star4" } },
	Potion = { Ground = 1, Figures = { { "Pinwheel", 0.36, 0.52 }, { "Horseshoe", 0.43, 0.37 } }, Pair = { hex("#FF7AC8"), hex("#B51FD0") }, Deep = hex("#3A0A63"), Icon = "icon_potion", Word = "2x LUCK", Bits = { "icon_luck", "vfx_bubble", "icon_luck", "vfx_star4" } },
	Money = { Ground = 2, Figures = { { "Eight", 0.36, 0.54 } }, Pair = { hex("#FFC83A"), hex("#F2560B") }, Deep = hex("#661703"), Icon = "icon_cash_sack", Word = "2x MONEY", Bits = { "rew_coin", "rew_bill", "rew_coin", "vfx_star4" } },
	Train = { Ground = 3, Figures = { { "Phoenix", 0.38, 0.54 } }, Pair = { hex("#5FE3FF"), hex("#2450F0") }, Deep = hex("#0A2070"), Icon = "icon_wingpower", Word = "2x TRAINING", Bits = { "vfx_feather", "vfx_star4", "vfx_feather" } },
}
local PET_BITS = { "vfx_feather", "vfx_star4", "vfx_feather" }
-- a pet's tile: the colours that multiply its tier's moving world from top to foot (the worlds of Legendary and Sacred are
-- pale, and so they turn as strong as the painted faces beside them while the art stays crisp), and its deepest colour
local TINT = {
	Legendary = { hex("#FFC84A"), hex("#FFF0C0"), hex("#FF9A1E"), hex("#7A2E00") },
	Mythic = { hex("#FF8AB8"), hex("#FFFFFF"), hex("#FF5A9A"), hex("#52062E") },
	Sacred = { hex("#FFD87A"), hex("#FFFFFF"), hex("#5F9BFF"), hex("#1238B0") },
	Divine = { hex("#FFC070"), hex("#FFFFFF"), hex("#FF7A2A"), hex("#7A1A00") },
}
local LIT = hex("#FFE45B") -- what is ready, and the flown part of the path
local AHEAD = hex("#A98BEA") -- a stop still to come: its gift in the evening's shade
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
	return if money(def) then "MONEY" else (LOOK[def.Kind] or LOOK.Stardust).Word
end

local reduced, picture = Fx.reduced, Fx.picture

-- Day 25 (TSR-02: shop pets stand on the card art and break out of it): a pet's model with Kit.popOut's thick dark
-- outline and soft shadow, in a holder free to run past its card's edges. rect = { x, y, w, h } on parent. It is a still
-- picture, as four live previews took half the frame. wakes: it moves for a few seconds in turn, as in the Pets and Index
-- grids; not on a phone, where one moving pet costs more than the rest of the window (4 ms).
local function popPet(parent, speciesId, rect, z, wakes)
	local holder = Kit.box(parent, "Pet", rect, z)
	local vf = Kit.viewport(holder, "View", { 0.5, 0.5, 1, 1 }, z + 2)
	Kit.popOut(vf, { Shadow = 0.55, Grow = 0.04 }) -- TSR's thick dark rim
	if Kit.petPicture(vf, speciesId, "Normal", "None", false) then
		-- far enough for the whole pet from any side, so nothing is cut while it moves (the live preview's distance)
		local cam, px = vf.CurrentCamera, vf.AbsoluteSize
		local box, size = vf:FindFirstChildWhichIsA("Model"):GetBoundingBox()
		local r, t = math.max(size.X, size.Z) * 0.575, math.tan(math.rad(cam.FieldOfView / 2))
		local aspect = math.clamp(px.X / math.max(px.Y, 1), 0.4, 2.5)
		local far = (math.max(r / (t * aspect), size.Y / 2 / t) + r) * 1.05
		cam.CFrame = CFrame.new(box.Position) * cam.CFrame.Rotation * CFrame.new(0, 0, far)
		if wakes then
			Kit.PV().RegisterTile(vf)
		end
	end
	return holder
end

-- one of the winged gifts' wings, on a frame whose middle is the wing's root, so it flaps about it. side = 1 right, -1 left;
-- (x, y) the root and w, h the wing in shares of parent
local function wing(parent, side, x, y, w, h, z, seconds, swing)
	local root = Kit.box(parent, if side > 0 then "WingR" else "WingL", { x, y, 2 * w, h }, z)
	local im = picture(root, "Wing", "rew_gift_wing", { 0.5 + side * 0.25, 0.5, 0.5, 1 }, z)
	if im and side < 0 then -- the same picture mirrored (227 x 420 px)
		im.ImageRectOffset, im.ImageRectSize = Vector2.new(227, 0), Vector2.new(-227, 420)
	end
	root.Rotation = -side * (14 + swing)
	Kit.loop(root, seconds, { Rotation = -side * (14 - swing) })
	return root
end

function PlaytimeScreen.Build(body, _args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local list = EventsConfig.Playtime
	local phone = d.Phone == true
	local W, H = d.W, d.H -- the body in px; everything below is laid out in them
	local function R(x, y, w, h)
		return { x / W, y / H, w / W, h / H }
	end
	-- a pet's whole name is too small to read on a phone's card: its rarity there (the model shows which pet)
	local function line(def)
		return if phone and def.Kind == "Pet" then string.upper(def.Rarity) else PlaytimeScreen.Text(def)
	end
	local ready = 0 -- how many can open now (tick sets it)
	local function openAll()
		Kit.HubAction("ClaimPlaytime", {})
	end

	------------------------------------------------------------------------------------------------ the backdrop
	-- the painted sunset fills the whole panel, behind the body: 1584 x 862, wide enough or tall enough to cover it and a
	-- little over, because it drifts slowly from side to side. It and everything that shines or drifts lies in one group
	-- with the panel's rounded corner. (px of the panel; ox, oy = where the body starts in it)
	local panel = body.Parent
	local PW, PH = W / body.Size.X.Scale, H / body.Size.Y.Scale
	local ox, oy = PW * body.Position.X.Scale - W / 2, PH * body.Position.Y.Scale - H / 2
	local function P(x, y, w, h) -- body px -> shares of the panel
		return { (ox + x) / PW, (oy + y) / PH, w / PW, h / PH }
	end
	local CORNER = 0.04 -- ScreenManager's
	local back = Fx.group(panel, "Backdrop", CORNER, panel.ZIndex)
	local k = 1.04 * math.max(PW / 1584, PH / 862)
	local dusk = Kit.box(back, "Dusk", { 0.49, (862 * k / 2 - (862 * k - PH) * 0.3) / PH, 1584 * k / PW, 862 * k / PH }, 1)
	Fx.halves(dusk, "Dusk", "rew_dusk", { 0.5, 0.5, 1, 1 }, 1)
	Kit.loop(dusk, 11, { Position = dusk.Position + UDim2.fromScale(0.02, 0) })
	Fx.feathers(back, PH / PW, { { 0.5, 0.04, 0.055, 6.2, 1 }, { 0.69, 0.07, 0.045, 7.6, 1 }, { 0.79, 0.2, 0.05, 5.4, 1 } })
	Fx.edge(panel, CORNER, panel.ZIndex + 1, { Dark = UITheme.Look.Edge, Light = hex("#FFDDF6"), LightAlpha = 0.9, Bevel = false })
	local burst = Fx.layer(panel, CORNER, body.ZIndex + 1)

	------------------------------------------------------------------------------------------------ the hero
	local hh = (if phone then 0.34 else 0.285) * H
	-- the big gift: g = its height with the bow, (gx, gy) its middle; it stands on a cloud that laps over its foot
	local g = hh * (if phone then 0.8 else 0.875)
	local gx, gy = hh * (if phone then 0.88 else 0.84), hh * (if phone then 0.55 else 0.53)
	local gw = g * 454 / 512
	local glow = UITheme.glow(back, UDim2.fromScale((ox + gx) / PW, (oy + gy) / PH), UDim2.fromScale(2.7 * g / PH, 2.7 * g / PH), hex("#FFE9A0"), 0.9, 2)
	local sun = picture(back, "GiftSun", "rew_burst", P(gx, gy - 0.04 * g, 2.3 * g, 2.3 * g), 2)
	Fx.spin(sun, 18)
	local far = picture(back, "CloudBack", "ui_cloud_a", P(gx, gy + 0.55 * g, 2.25 * g, 0.78 * g), 3)
	local rest = P(gx, gy, gw, g)
	local gift = Kit.box(back, "Gift", rest, 4)
	for _, side in { -1, 1 } do
		wing(gift, side, 0.5 + side * 0.43, 0.38, 0.45, 0.74, 1, if phone then 0.5 else 0.55, 7)
	end
	picture(gift, "Box", "rew_gift", { 0.5, 0.5, 1, 1 }, 2)
	local beam = picture(gift, "Beam", "rew_beam", { 0.5, -0.12, 0.95, 0.95 }, 3)
	local lid = picture(gift, "Lid", "rew_gift_lid", { 0.5, 0.5, 1, 1 }, 4)
	local shining = {}
	for _, x in { sun or false, beam or false } do
		if x then
			table.insert(shining, x)
		end
	end
	for j, p in { { -0.2, 0.2, 0.24 }, { 1.22, 0.02, 0.2 }, { 1.08, 0.78, 0.17 }, { 0.02, 0.86, 0.13 } } do
		local star = picture(gift, "Sparkle" .. j, "vfx_star4", { p[1], p[2], p[3], p[3] }, 5)
		if star then
			star.SizeConstraint = Enum.SizeConstraint.RelativeYY
			Kit.loop(star, 0.6 + j * 0.17, { ImageTransparency = 0.9, Size = UDim2.fromScale(p[3] * 0.35, p[3] * 0.35) }, j * 0.23)
			table.insert(shining, star)
		end
	end
	local near = picture(back, "CloudFront", "ui_cloud_b", P(gx + 0.06 * g, gy + 0.6 * g, 1.75 * g, 0.47 * g), 5, nil, 0.97)
	for i, cloud in { far or false, near or false } do
		if cloud then
			Kit.loop(cloud, 3 + i, { Position = cloud.Position + UDim2.fromScale(0.006 * (3 - 2 * i), 0) })
		end
	end
	local float = Kit.loop(gift, 1.5, { Position = UDim2.fromScale(rest[1], rest[2] - 0.05 * g / PH) }) -- while nothing is ready
	local lidLoop, heroOn, nextHop = nil, nil, 0
	-- on: the lid up in its light and the gift hopping; off: shut, adrift
	local function setHero(on)
		if heroOn == on then
			return
		end
		heroOn = on
		for _, x in shining do
			x.Visible = on
		end
		if glow then
			glow.ImageTransparency = if on then 0.1 else 0.45
		end
		if float then
			if on then
				float:Pause()
				gift.Position = UDim2.fromScale(rest[1], rest[2])
			else
				task.delay(0.85, function() -- once the last claim's hop has landed (a hop's tweens cancel this one)
					if gift.Parent and not heroOn then
						float:Play()
					end
				end)
			end
		end
		if not lid then
			return
		end
		if lidLoop then
			lidLoop:Cancel()
			lidLoop = nil
		end
		local to = { Position = UDim2.fromScale(if on then 0.48 else 0.5, if on then 0.33 else 0.5), Rotation = if on then -7 else 0 }
		if reduced() then
			lid.Position, lid.Rotation = to.Position, to.Rotation
			return
		end
		TweenService:Create(lid, TweenInfo.new(0.4, if on then Enum.EasingStyle.Back else Enum.EasingStyle.Bounce, Enum.EasingDirection.Out), to):Play()
		if on then
			task.delay(0.45, function()
				if heroOn and lid.Parent and not lidLoop then
					lidLoop = Kit.loop(lid, 0.75, { Position = UDim2.fromScale(0.47, 0.295), Rotation = -10 })
				end
			end)
		end
	end

	-- the words, the key and the flight, in the body over it (a weak phone draws a group at half its size). Bar: the name
	-- the capture tools know it by
	local hero = Kit.box(body, "Bar", R(W / 2, hh / 2, W, hh))
	local hz = hero.ZIndex + 1
	local function B(x, y, w, h) -- body px -> shares of the hero
		return { x / W, y / hh, w / W, h / hh }
	end
	local x0 = gx + 1.12 * g -- where the words and the flight start
	local allW, allH = (if phone then 0.245 else 0.2) * W, math.max((if phone then 0.6 else 0.37) * hh, d.T * H)
	local keyY = (if phone then 0.52 else 0.2) * hh
	local right = W - allW - 0.025 * W
	local headW = right - x0
	local head = Kit.text(hero, { Name = "Next", Rect = B(x0 + headW / 2, (if phone then 0.17 else 0.2) * hh, headW, 0.36 * hh), XAlign = Enum.TextXAlignment.Left, ZIndex = hz + 6, Stroke = 0.13 })
	local all = Kit.button(hero, { Name = "OpenAll", Text = "OPEN ALL", Kind = "Lime", TSR = true, Corner = 0.3, Rect = B(W - allW / 2, keyY, allW, allH), ZIndex = hz + 6, OnActivated = openAll })
	UITheme.shine(all, { Alpha = 0.4, Every = 3 })
	local tap = Instance.new("TextButton") -- the big gift is the same key as OPEN ALL
	tap.Name, tap.Text, tap.AutoButtonColor, tap.BackgroundTransparency = "GiftHit", "", false, 1
	tap.AnchorPoint, tap.ZIndex = Kit.CENTER, hz + 6
	local tr = B(gx, gy, 1.7 * gw, g)
	Kit.place(tap, tr[1], tr[2], tr[3], tr[4])
	tap.Parent = hero
	tap.Activated:Connect(function()
		if ready > 0 then
			openAll()
		end
	end)

	-- the flight: from beside the big gift over twelve stops on small clouds. u = where on it (0 the start, i stop i)
	local n = #list
	local fx0, fx1 = x0, if phone then right - 0.1 * hh else W - 0.22 * hh
	local step = (fx1 - fx0) / n -- px between stops
	local st = math.min(hh * (if phone then 0.27 else 0.25), 0.66 * step) -- a stop's size; smaller where they stand close (tablet, 16:9 phone)
	local function path(u)
		return fx0 + step * u, hh * (if phone then 0.59 else 0.615) + hh * (if phone then 0.055 else 0.085) * math.sin(u * 1.05 - 0.45)
	end
	local dots, stops = {}, {}
	local per = if phone then 3 else 4 -- dots between two stops
	for i = 1, n do
		for j = 1, per do
			local u = i - 1 + j / (per + 1)
			local x, y = path(u)
			local dot = UITheme.frame(hero, { Name = "Dot", Color = C.White, ZIndex = hz })
			local r = hh * 0.05
			local q = B(x, y, r, r)
			Kit.place(dot, q[1], q[2], q[3], q[4])
			UITheme.corner(dot, 0.5)
			table.insert(dots, { U = u, Gui = dot, Lit = nil })
		end
		local x, y = path(i)
		local stop = Kit.box(hero, "Stop" .. i, B(x, y, st, st), hz + 1)
		picture(stop, "Cloud", if i % 2 == 0 then "ui_cloud_b" else "ui_cloud_a", { 0.5, 0.95, 1.6, 0.7 }, 1, nil, 0.95)
		local shine = picture(stop, "Shine", "vfx_glow", { 0.5, 0.45, 2.1, 2.1 }, 2, LIT)
		local box = picture(stop, "Gift", "icon_gift", { 0.5, 0.42, 1, 1 }, 3)
		local tick = picture(stop, "Tick", "icon_check", { 0.5, 0.45, 0.95, 0.95 }, 4)
		local bob = box and Kit.loop(box, 0.45 + (i % 3) * 0.05, { Position = UDim2.fromScale(0.5, 0.28) })
		if bob then
			bob:Pause()
		end
		local stopSet = { State = nil }
		function stopSet.Set(state)
			if stopSet.State == state or not (box and tick and shine) then
				return
			end
			stopSet.State = state
			tick.Visible, box.Visible, shine.Visible = state == "done", state == "ready" or state == "later", state == "ready" -- the next stop's gift is the one in flight
			box.ImageColor3 = if state == "later" then AHEAD else C.White
			if bob then
				if state == "ready" then
					bob:Play()
				else
					bob:Pause()
					box.Position = UDim2.fromScale(0.5, 0.42)
				end
			end
		end
		stops[i] = stopSet
	end
	-- the small winged gift: it is where the clock is
	local fs = st * 1.2
	local flier = Kit.box(hero, "Flier", B(fx0, hh * 0.6, fs, fs), hz + 4)
	local bobber = Kit.box(flier, "Bob", { 0.5, 0.42, 1, 1 }, 1)
	Kit.loop(bobber, 0.7, { Position = UDim2.fromScale(0.5, 0.3) })
	local trail = picture(bobber, "Trail", "vfx_trail_soft", { -0.5, 0.55, 1.7, 0.7 }, 1, hex("#FFF6C8")) -- bright at the gift, fading behind it
	if trail then
		trail.ImageRectOffset, trail.ImageRectSize = Vector2.new(512, 0), Vector2.new(-512, 128)
	end
	for _, side in { -1, 1 } do
		wing(bobber, side, 0.5 + side * 0.3, 0.38, 0.5, 0.86, 2, 0.16, 16)
	end
	local parcel = picture(bobber, "Parcel", "icon_gift", { 0.5, 0.5, 1, 1 }, 3)
	if parcel then
		parcel.Rotation = 6
	end
	local flown = nil
	local function fly(played, going) -- going: false once every gift is out
		local u, before = n, 0
		for i, def in list do
			local at = def.At * 60
			if played < at then
				u = i - 1 + math.max(0, played - before) / (at - before)
				break
			end
			before = at
		end
		flier.Visible = going
		local x, y = path(u)
		local to = UDim2.fromScale(x / W, y / hh)
		if flown and not reduced() and math.abs(u - flown) < 0.5 then -- the clock ticks once a second: glide from tick to tick
			TweenService:Create(flier, TweenInfo.new(1, Enum.EasingStyle.Linear), { Position = to }):Play()
		else
			flier.Position = to
		end
		flown = u
		for _, dot in dots do
			local lit = dot.U <= u
			if dot.Lit ~= lit then
				dot.Lit = lit
				dot.Gui.BackgroundColor3 = if lit then LIT else C.White
				dot.Gui.BackgroundTransparency = if lit then 0 else 0.35
			end
		end
	end
	local textY = (if phone then 0.91 else 0.915) * hh
	local textH = (if phone then 0.215 else 0.155) * hh
	local countW = (right - x0) * (if phone then 0.42 else 0.35)
	local count = Kit.text(hero, { Name = "Count", Rect = B(x0 + countW / 2, textY, countW, textH), XAlign = Enum.TextXAlignment.Left, ZIndex = hz + 6, Stroke = 0.13 })
	local infoR = if phone then right else W - 0.012 * W
	local infoW = (infoR - x0) * (if phone then 0.56 else 0.42)
	Kit.text(hero, { Name = "Info", Text = if phone then "Restarts when you leave!" else "The clock starts again when you leave!", Rect = B(infoR - infoW / 2, textY, infoW, textH * 0.88), XAlign = Enum.TextXAlignment.Right, ZIndex = hz + 6, Stroke = 0.12 })

	------------------------------------------------------------------------------------------------ the gifts
	-- a tile is tw x th px, six a row, with `rise` over each row for the pets' heads and the tags. Its pieces as shares of it
	-- (Pic: y and height; Feet: where a pet stands; State: y, w, h, the key or countdown that hangs over the tile's foot;
	-- Times: the x2 badge on its picture). A phone's tile is wide and short, so it drops the word line and names a pet by
	-- its rarity.
	local cols = 6
	local rows = math.ceil(n / cols)
	local gap = 0.012 * W
	local tw = (W - (cols - 1) * gap) / cols
	local row, rise = (H - hh) / rows, (if phone then 0.045 else 0.05) * H
	local th = row - rise - 0.016 * H
	local up = rise / th
	local TC = 0.1 -- a tile's corner
	local L = if phone then { Tag = { 0.22, 0.03, 0.44, 0.22 }, Pic = { 0.33, 0.62 }, Amount = { 0.5, 0.645, 0.92, 0.24 }, State = { 0.965, 0.72, 0.31 }, Feet = 0.565, Times = { 0.95, 0.64, 0.72, 0.46 } }
		else { Tag = { 0.22, 0.03, 0.42, 0.145 }, Pic = { 0.34, 0.6 }, Word = { 0.5, 0.65, 0.9, 0.115 }, Amount = { 0.5, 0.768, 0.88, 0.15 }, State = { 0.98, 0.72, 0.185 }, Feet = 0.625, Times = { 0.9, 0.7, 0.46, 0.27 } }
	local cards = {}
	local seen = {} -- how many gifts of a kind there were so far
	for i, def in list do
		local nth = (seen[def.Kind] or 0) + 1
		seen[def.Kind] = nth
		local col, at = (i - 1) % cols, (i - 1) // cols
		local x, y = tw / 2 + col * (tw + gap), hh + rise + at * row + th / 2
		local isPet, last = def.Kind == "Pet", i == n and def.Kind == "Pet"
		local look = LOOK[def.Kind] or LOOK.Stardust
		local rarity = PetsConfig.Rarities[def.Rarity or ""]
		local pair = if rarity then { UITheme.shade(rarity.Color, 0.25), UITheme.shade(rarity.Color, -0.3) } else look.Pair
		local tint = TINT[def.Rarity or ""]
		local deep = if tint then tint[4] elseif rarity then UITheme.shade(rarity.Color, -0.72) else look.Deep
		local slab = Kit.box(body, "Gift" .. i, R(x, y, tw, th))
		local z = slab.ZIndex
		-- from the back: the gold rim of a ready gift, the tile's face
		local rim = UITheme.frame(slab, { Name = "Rim", Color = LIT, Size = UDim2.fromScale(1 + 0.06 * th / tw, 1.06), ZIndex = z, Visible = false })
		UITheme.corner(rim, TC * 1.1)
		Kit.loop(rim, 0.55, { BackgroundTransparency = 0.55 })
		local face = UITheme.frame(slab, { Name = "Face", Color = C.White, ZIndex = z + 2 })
		UITheme.gradient(face, pair, 90)
		UITheme.corner(face, TC)
		local world, swirl = nil, nil
		local picY = L.Pic[1]
		if not isPet then
			local paint = picture(face, "Paint", "fig_bits", { 0.5, 0.5, 1, 1 }, z + 2)
			if paint then
				Figures.Cut(paint, "ground", look.Ground)
				UITheme.corner(paint, TC)
			end
			-- rays that turn behind the picture, a disc inside the tile (nothing cuts a turned picture but a group)
			local r = 1.9 * picY
			swirl = picture(face, "Swirl", "rew_swirl", { 0.5, picY, r * th / tw, r }, z + 3, nil, 0.3)
			Fx.spin(swirl, 16 + i)
			local f = look.Figures[(nth - 1) % #look.Figures + 1]
			bag.add(Figures.Mount(Fx.group(face, "Figure", TC, z + 3), f[1], { W = tw, H = th, Y = f[2], Size = f[3] * (if phone then 1.2 else 1), Words = { "Down", 0.6 } }).Destroy)
			picture(face, "Floor", "vfx_glow", { 0.5, picY + 0.27, 0.66, 0.2 }, z + 3, deep, 0.8)
		end
		local edge = Fx.edge(slab, TC, z + 4, { LightAlpha = 0.75, Bevel = false })
		-- the shade the words stand on, and the dark of an opened gift
		local shade = UITheme.frame(slab, { Name = "Shade", Color = deep, ZIndex = z + 9 })
		UITheme.corner(shade, TC)
		local fade = Instance.new("UIGradient")
		fade.Rotation = 90
		fade.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.45, 1), NumberSequenceKeypoint.new(0.8, 0.45), NumberSequenceKeypoint.new(1, 0.2) })
		fade.Parent = shade
		local dim = UITheme.frame(slab, { Name = "Veil", Color = hex("#150B38"), Transparency = 0.42, ZIndex = z + 10, Visible = false })
		UITheme.corner(dim, TC)

		local pic, petHolder, species = nil, nil, nil
		local behind, before = nil, nil
		if isPet then -- the scene clears its own frame when it changes, so the corner and the tint sit on groups round it
			behind = Fx.group(face, "World", TC, z + 2)
			if not phone then -- what lies at the pet's feet is a few px on a phone, and a group costs it a drawing pass
				before = Fx.group(slab, "WorldFront", TC, z + 8)
			end
			if tint then
				for _, w in { behind, before } do
					local wash = Instance.new("UIGradient")
					wash.Rotation = 90
					wash.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, tint[1]), ColorSequenceKeypoint.new(0.42, tint[2]), ColorSequenceKeypoint.new(1, tint[3]) })
					wash.Parent = w
				end
			end
		end
		-- a pet's frame runs from the gap over the tile to its feet; the model is fitted with room round it, so the
		-- frame is a fifth larger than the place it fills
		local top = -up * 0.8
		local petRect = { 0.5, (top + L.Feet) / 2, 1.2 * (if phone then 0.9 else 1.05), (L.Feet - top) * 1.2 }
		if not isPet then
			local icon = look.Icon
			if def.Kind == "Stardust" then
				icon = CASH[math.min(#CASH, nth)]
			end
			local s = L.Pic[2]
			pic = UITheme.icon(slab, if UITheme.image(icon) then icon else look.Icon, { Name = "Icon", Size = UDim2.fromScale(s * th / tw, s), Position = UDim2.fromScale(0.5, picY), ZIndex = z + 6, Fallback = { Glyph = "🎁", Kind = "Gold" } })
			if def.Kind == "Money" or def.Kind == "Train" then -- the boosts: an x2 badge on the picture's corner
				Kit.tsrPill(pic, { Name = "Times", Text = "x2", Kind = "Red", Size = UDim2.fromScale(L.Times[3], L.Times[4]), Position = UDim2.fromScale(L.Times[1], L.Times[2]), ZIndex = pic.ZIndex + 5, LabelSize = UDim2.fromScale(0.84, 0.86) }).Rotation = -8
			end
		end
		local tag = UITheme.pill(slab, { Name = "Mark", Color = Kit.TSR.Well[2], Text = def.At .. " MIN", Size = UDim2.fromScale(L.Tag[3], L.Tag[4]), Position = UDim2.fromScale(L.Tag[1], L.Tag[2]), ZIndex = z + 14, Gloss = false, TextStroke = 0.12 })
		tag.Rotation = -4
		UITheme.gradText(tag.Label, "Gold")
		if last then
			local ck = L.Tag[4] * th / (L.Tag[3] * tw) -- the tag's height as a share of its width
			UITheme.icon(tag, "icon_crown", { Name = "Crown", Size = UDim2.fromScale(ck * 1.25, 1.25), Position = UDim2.fromScale(0.03, -0.05), ZIndex = z + 16 }).Rotation = -18
		end
		if L.Word then
			Kit.text(slab, { Name = "Word", Text = word(def), Rect = L.Word, ZIndex = z + 12, Stroke = 0.13 })
		end
		local amount = Kit.text(slab, { Name = "Amount", Rect = L.Amount, ZIndex = z + 12, Stroke = 0.14 })
		UITheme.gradText(amount, if def.Kind == "Stardust" then "Gold" else "White")
		-- what hangs over the foot: OPEN!, the countdown, the padlock or OPENED
		local sy, sw, sh = L.State[1], L.State[2], L.State[3]
		local btn, holder = Kit.button(slab, { Name = "Open", Text = "OPEN!", Kind = "Lime", TSR = true, Corner = 0.3, Rect = { 0.5, sy, sw, sh }, ZIndex = z + 14, OnActivated = function()
			Kit.HubAction("ClaimPlaytime", { Index = i })
		end })
		btn.Active = false -- the tile is the tap target; this shows the state (and answers the Studio QAPress seam)
		UITheme.shine(btn, { Alpha = 0.4, Every = 2.6 + (i % 3) * 0.6 })
		local ph = sh * 0.9
		local wait = Kit.slab(slab, { Name = "Wait", Rect = { 0.5, sy, sw, ph }, Pair = Kit.TSR.Well, Foot = false, Light = 0.3, Corner = 0.5, ZIndex = z + 14 })
		local wk = ph * th / (sw * tw)
		UITheme.icon(wait, "icon_timer", { Name = "Icon", Size = UDim2.fromScale(wk * 1.2, 1.2), Position = UDim2.fromScale(wk * 0.55, 0.46), ZIndex = z + 15 })
		local time = Kit.text(wait, { Name = "Time", Rect = { (1 + wk) / 2, 0.5, 0.9 - wk, 0.76 }, ZIndex = z + 15, Stroke = 0.12 })
		local lock = UITheme.icon(slab, "icon_lock", { Name = "Lock", Size = UDim2.fromScale(sh * 1.35 * th / tw, sh * 1.35), Position = UDim2.fromScale(0.5, sy), ZIndex = z + 14 })
		local done = Kit.box(slab, "Opened", { 0.5, 0.5, 1, 1 }, z + 13)
		local tickS = if phone then 0.5 else 0.44
		local tick = UITheme.icon(done, "icon_check", { Name = "Tick", Size = UDim2.fromScale(tickS * th / tw, tickS), Position = UDim2.fromScale(0.5, picY), ZIndex = z + 13 })
		tick.Rotation = -10
		local doneWord = Kit.text(done, { Name = "Word", Text = "OPENED", Rect = { 0.5, sy, sw, sh * 0.72 }, ZIndex = z + 14, Stroke = 0.12 })
		UITheme.gradText(doneWord, "Cash")

		local bob = nil
		local c = { Def = def, Slab = slab, Amount = amount, Time = time, Tick = tick, State = nil, Hold = 0, Pet = isPet,
			X = (ox + x) / PW, Y = (oy + y) / PH, Sun = 2.1 * th, Bits = if isPet then PET_BITS else look.Bits, Color = if rarity then UITheme.shade(rarity.Color, 0.35) else LIT }
		-- a pet gift's world and model: (re)made when the pet it gives changes (a new best section)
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
			if petHolder then
				petHolder:Destroy()
				petHolder = nil
			end
			if world then
				world.Set(def.Rarity, id)
			else
				world = TierScene.Mount(behind, def.Rarity, { Species = id, Focus = Vector2.new(0.5, 0.42), Corner = TC, Level = if phone then 1 else 2, ZIndex = 1, Front = before, FrontZIndex = 1 })
				bag.add(world.Destroy)
			end
			if id then
				petHolder = popPet(slab, id, petRect, z + 5, not phone)
				bob = Kit.loop(petHolder, 0.7, { Position = UDim2.fromScale(petRect[1], petRect[2] - math.min(0.03, up * 0.15)) })
				if bob and c.State ~= "ready" then
					bob:Pause()
				end
			end
		end
		if pic then
			bob = Kit.loop(pic, 0.6, { Position = UDim2.fromScale(0.5, picY - 0.045) })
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
			rim.Visible = state == "ready"
			dim.Visible = state == "done"
			edge.OutlineLight.Color = if state == "ready" then hex("#FFFBD6") else C.White
			edge.OutlineLight.Transparency = if state == "ready" then 0 elseif state == "done" then 0.75 else 0.25
			holder.Visible, wait.Visible, lock.Visible, done.Visible = state == "ready", state == "next", state == "later", state == "done"
			if swirl then
				swirl.ImageTransparency = if state == "ready" then 0.35 elseif state == "done" then 0.9 else 0.7
			end
			local moving = if pic then pic else petHolder
			if moving then -- back to its place, then bob while ready
				moving.Position = if pic then UDim2.fromScale(0.5, picY) else UDim2.fromScale(petRect[1], petRect[2])
			end
			if bob then
				if state == "ready" then
					bob:Play()
				else
					bob:Pause()
				end
			end
		end
		-- the whole tile is the tap target: it lifts under the mouse and squashes on a press
		local lift = Instance.new("UIScale")
		lift.Name = "PopScale" -- shared with UITheme.pop: one UIScale on a piece
		lift.Parent = slab
		local hit = Instance.new("TextButton")
		hit.Name, hit.Text, hit.AutoButtonColor, hit.BackgroundTransparency = "Hit", "", false, 1
		hit.AnchorPoint, hit.Position, hit.Size, hit.ZIndex = Kit.CENTER, UDim2.fromScale(0.5, 0.54), UDim2.fromScale(1, 1.08), z + 30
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
		local can, out, paid, nextAt, wait = 0, 0, 0, nil, nil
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
			stops[i].Set(state)
			if state == "next" then
				c.Time.Text = UITheme.fmtClock(left)
			elseif state == "ready" then
				can += 1
			elseif state == "done" then
				out += 1
			end
			if was == "ready" and state == "done" then -- opened with the window open: the payoff
				paid += 1
				UITheme.pop(c.Slab, 1.18, 0.4)
				UITheme.pop(c.Tick, 0.2, 0.45)
				Fx.flash(c.Slab, TC, c.Slab.ZIndex + 20)
				burst({ X = c.X, Y = c.Y, Size = c.Sun, Bits = c.Bits, Color = c.Color, N = 16 })
				local v = money(c.Def)
				if v then -- the money counts up into place
					c.Hold = os.clock() + 1.2
					UITheme.countTo(c.Amount, 0, v, 0.7, { Prefix = "+$" })
					UITheme.pop(c.Amount, 1.4, 0.4)
				end
			end
		end
		ready = if loaded then can else 0
		setHero(ready > 0)
		if paid > 0 or (ready > 0 and os.clock() >= nextHop) then -- it hops now and then, and at every claim
			nextHop = os.clock() + 1.9
			if not reduced() then
				Fx.hop(gift, rest, if paid > 0 then 0.26 else 0.16)
			end
		end
		fly(if loaded then played else 0, wait ~= nil)
		count.Text = string.format("%d/%d OPENED", out, #list)
		head.Text = if not loaded then "..." elseif can > 0 then (if can > 1 then can .. " GIFTS READY!" else "GIFT READY!") elseif wait then "NEXT GIFT " .. UITheme.fmtClock(wait) else "ALL OPENED!"
		local want = if can > 0 and loaded then "Cash" elseif wait then "Gold" else "White"
		if headPaint ~= want then
			headPaint = want
			UITheme.gradText(head, want)
		end
		Kit.setButton(all, if can > 1 then "OPEN ALL (" .. can .. ")" else "OPEN ALL", if can > 0 then "Lime" else "Slate", can == 0)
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
