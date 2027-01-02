--!nocheck
-- LuckBanner (Day 11, the owner's request: rare rolls announced like Throw Food For Animals and Snipe For Baddies, see
-- References/J_Announcements): one wide bright panel under the top edge with the big lucky clover breaking out of its
-- left end and a tilted luck tag slammed on its right corner:
--     YOU FOUND / HUGE WORDS IN THE MODIFIER'S COLOUR / 1 in 10.3K
-- The odds alone pick the tier (EventsConfig.RareDrop + TIERS): rarer = bigger, longer on screen, and from the second
-- tier on the panel runs through the colours of a day's sky. The same panel announces the Major Sky Events, over a strip
-- of the sky the event brings (2026-12-22, owner: "make sure no backgrounds are stale solids"); over the other faces
-- clouds race and clovers fly by.
-- One at a time, in the hub only (never over a reveal or an open window); at most QUEUE wait, the rarest are kept.
-- 2026-12-23 (owner: "Move the You found really rare pet popup to the top next to the others"): it takes turns with the
-- offer cards at the top edge. It used to land under one, in the middle of the screen, and stay there.
-- Read-only: nothing on it takes taps. HUDController gives it its top edge (SetTop) and moves the toasts under it.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local SectionCard = require(script.Parent:WaitForChild("SectionCard"))
local AirshipCard = require(script.Parent:WaitForChild("AirshipCard"))
local TierArt = require(script.Parent:WaitForChild("TierArt"))
local WindowScene = require(script.Parent:WaitForChild("WindowScene"))

local LuckBanner = {}

local C = UITheme.Colors
local hex = Color3.fromHex
local CENTER = Vector2.new(0.5, 0.5)
-- panel size in layout units (shares of the screen height): Day 13 the clover and tag stick out, so the slab is a
-- little wider than UITheme.POPUP and its whole outline matches the offer card (it was 0.83 wide, twice the card)
local W = UITheme.POPUP.W * 1.15
local H = W * 0.205 / 0.83
local QUEUE = 4
local GAP_SECONDS = 0.35

-- rarest first. K = size, Life = seconds on screen, Rays = the sunburst behind the clover
local TIERS = {
	{ Min = 6e5, Tag = "IMPOSSIBLE!!!", K = 1.1, Life = 7.2, Rays = hex("#120A22"), TagPair = { hex("#FF8AF3"), hex("#B23CFF") }, Cycle = true },
	{ Min = 6e4, Tag = "GODLY LUCK!!!", K = 1.065, Life = 6.5, Rays = hex("#A646FF"), TagPair = { hex("#C9F6FF"), hex("#4FA8FF") }, Cycle = true },
	{ Min = 6e3, Tag = "LEGENDARY LUCK!!", K = 1.035, Life = 6, Rays = hex("#FF9A1F"), TagPair = { hex("#FFF2A6"), hex("#FFB31F") }, Cycle = true },
	{ Min = 0, Tag = "INSANE LUCK!", K = 1, Life = 5.5, Rays = hex("#D8FBFF"), TagPair = { hex("#B8FFF0"), hex("#2BE8B4") } },
}
local FACE = { hex("#6BEBFF"), hex("#2E93FF") } -- the first tier's still face, a clear sky: Emerald's green words were lost on green
local CREAM = { hex("#FFFEF4"), hex("#FFEFB8") }
local WORDS = { -- the name line's colours per modifier (top, bottom)
	Golden = { hex("#FFF08A"), hex("#FFA412") },
	Emerald = { hex("#C2FFDA"), hex("#17C46A") }, -- Day 13: the new gem modifiers
	Ruby = { hex("#FFC4CE"), hex("#D9163F") },
	Diamond = { hex("#FFFFFF"), hex("#8FDFFF") },
	Cosmic = { hex("#D6DCFF"), hex("#7A63FF") },
	Solar = { hex("#FFE08A"), hex("#FF7A14") },
	Storm = { hex("#D4FBFF"), hex("#35B6FF") },
	Eclipse = { hex("#EBC4FF"), hex("#A03CF5") },
	Flurry = { hex("#FFFFFF"), hex("#A9DCFF") }, -- Frostfall's three, as Boreas gives them
	Blizzard = { hex("#C9F1FF"), hex("#2F9BF0") },
	Borealis = { hex("#8CFFCB"), hex("#9A6BFF") },
}
-- a sky event: its picture at the left end (Art out of TierArt, or Icon), its name's colours, the shade under the writing
local EVENTS = {
	Solar = { Art = "sun", Pair = { hex("#FFFDE8"), hex("#FFCF45") }, Shade = hex("#5E1204") },
	Storm = { Icon = "icon_bolt", Pair = { hex("#FFFFFF"), hex("#8AE6FF") }, Shade = hex("#150A44") },
	Eclipse = { Art = "corona", Pair = { hex("#FFFFFF"), hex("#FFA6F2") }, Shade = hex("#21063F") },
	Frost = { Icon = "icon_frost", Pair = { hex("#FFFFFF"), hex("#A6E4FF") }, Shade = hex("#0B2C66") },
}

local gui, root = nil, nil
local top, maxW, lane = 0.125, 0.92, nil -- under the hint pill: the luck tag stuck up into it at 0.1
local lastMt = nil
local queue = {}
local showing = nil -- { K, H, Rest, Token }
local canShow = nil
LuckBanner.OnChange = nil -- fn(): the banner appeared or left (HUDController re-places the toasts)
LuckBanner.Sfx = nil -- fn(key)

local pump
local heldAt, asked = 0, false -- when something last stood in its way; whether pump looks again by itself

local function calm()
	return UITheme.Motion and UITheme.Motion.reduced
end

-- an offer card (the HUD's, or the training's own: TunnelUI) has the top edge, or a new section's card or the airship's the whole screen
local function offerUp()
	local hud = gui.Parent and gui.Parent:FindFirstChild("HUD")
	local card = hud and hud:FindFirstChild("OfferCard")
	return (card ~= nil and card.Visible) or SectionCard.Shown() or AirshipCard.Shown()
end

local function tween(inst, time, style, dir, goal)
	TweenService:Create(inst, TweenInfo.new(time, style, dir), goal):Play()
end

local function scaleOf(inst, from)
	local s = Instance.new("UIScale")
	s.Scale = from
	s.Parent = inst
	return s
end

local function words(parent, name, text, rect, pair, z, stroke)
	local l = UITheme.label(parent, { Name = name, Text = text, Position = UDim2.fromScale(rect[1], rect[2]), Size = UDim2.fromScale(rect[3], rect[4]), ZIndex = z, Stroke = stroke or 0.13 })
	if pair == "Rainbow" then -- each letter its own colour: a sculpted letter shows only one
		local letters = string.split(UITheme.case(text), "")
		for i, ch in letters do
			letters[i] = string.format('<font color="#%s">%s</font>', Color3.fromHSV(0.92 * (i - 1) / #letters, 0.6, 1):ToHex(), ch)
		end
		l.RichText, l.Text = true, table.concat(letters)
		return l
	end
	local g = Instance.new("UIGradient")
	g.Rotation, g.Color = 90, ColorSequence.new(pair[1], pair[2])
	g.Parent = l
	return l
end

local function place(mt)
	lastMt = mt
	if not root then
		return
	end
	local k = (if mt.Touch then mt.Soft else 1) * (if showing then showing.K else 1)
	local w = math.min(W * k, maxW * mt.W / mt.H)
	local h = w * H / W
	root.Size = UDim2.fromScale(w, h)
	if showing then
		local moved = showing.Rest
		showing.H = h
		showing.Rest = UDim2.fromScale(UITheme.laneX(lane, w * mt.H / mt.W), top + h / 2)
		if moved and not calm() then
			tween(root, 0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, { Position = showing.Rest }) -- also turns a banner that is still dropping in
		else
			root.Position = showing.Rest
		end
	end
end

-- y = the banner's top edge (gui height scale), width = the widest it may get (gui width scale), at = the lane it stands in (UITheme.laneX)
function LuckBanner.SetTop(y, width, at)
	local same = lane == at or (lane ~= nil and at ~= nil and math.abs(lane[1] - at[1]) + math.abs(lane[2] - at[2]) < 0.001)
	if same and math.abs(y - top) < 0.001 and math.abs((width or maxW) - maxW) < 0.001 then
		return
	end
	top, maxW, lane = y, width or maxW, at
	if lastMt then
		place(lastMt)
	end
end

-- the banner's lower edge in gui height scale, 0 while none is up
function LuckBanner.Bottom()
	return if showing then top + showing.H + 0.02 else 0
end

-- up, or next in line: no new offer card then
function LuckBanner.IsUp()
	return showing ~= nil or (#queue > 0 and not offerUp())
end

-- a tint, a ring and falling paper, for the player's own luck only
local function celebrate(color, many)
	if calm() then
		return
	end
	-- the whole screen: the banner's own gui ends under the top bar and beside a phone's notch, where a tint stopped in a line
	local wide = Instance.new("ScreenGui")
	wide.Name, wide.ScreenInsets, wide.ResetOnSpawn, wide.DisplayOrder, wide.Parent = "LuckLight", Enum.ScreenInsets.None, false, 31, gui.Parent
	task.delay(0.65, function()
		wide:Destroy()
	end)
	local tint = UITheme.frame(wide, { Name = "Tint", Color = color, Transparency = 0.62 })
	tween(tint, 0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, { BackgroundTransparency = 1 })
	local ringId = UITheme.image("vfx_ring")
	if ringId then
		local r = Instance.new("ImageLabel")
		r.Name = "Ring"
		r.AnchorPoint = CENTER
		r.BackgroundTransparency = 1
		r.Image = ringId
		r.ImageColor3 = color
		r.SizeConstraint = Enum.SizeConstraint.RelativeYY
		r.Size = UDim2.fromScale(0.2, 0.2)
		local at = (root.AbsolutePosition + root.AbsoluteSize / 2 - wide.AbsolutePosition) / wide.AbsoluteSize -- round the banner
		r.Position = UDim2.fromScale(at.X, at.Y)
		r.ZIndex = 2
		r.Parent = wide
		tween(r, 0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, { Size = UDim2.fromScale(1.7, 1.7), ImageTransparency = 1 })
	end
	local rng = Random.new()
	local tones = { hex("#57FF5C"), hex("#FFE033"), hex("#4FE0FF"), hex("#FF6BD6"), C.White }
	for i = 1, many do
		local s = rng:NextNumber(0.012, 0.022)
		local p = UITheme.frame(gui, { Name = "Paper", Color = tones[i % #tones + 1], Size = UDim2.fromScale(s, s * rng:NextNumber(0.5, 1)), Position = UDim2.fromScale(rng:NextNumber(0.22, 0.78), -0.04), ZIndex = 2 })
		p.SizeConstraint = Enum.SizeConstraint.RelativeYY
		p.Rotation = rng:NextInteger(0, 180)
		local dur, wait_ = rng:NextNumber(1.1, 1.9), rng:NextNumber(0, 0.5)
		TweenService:Create(p, TweenInfo.new(dur, Enum.EasingStyle.Sine, Enum.EasingDirection.In, 0, false, wait_), {
			Position = UDim2.fromScale(p.Position.X.Scale + rng:NextNumber(-0.06, 0.06), rng:NextNumber(0.6, 0.95)),
			Rotation = p.Rotation + rng:NextInteger(-360, 360),
			BackgroundTransparency = 1,
		}):Play()
		task.delay(dur + wait_ + 0.05, function()
			p:Destroy()
		end)
	end
end

-- b: Line1, Line2, Line2Pair, Line3, Tag, TagPair, Cycle, Rays, K, Life, Own, Event (EVENTS' key)
local function build(b)
	root:ClearAllChildren()
	local ev = EVENTS[b.Event or ""]
	local card = UITheme.frame(root, { Name = "Card", ZIndex = 10 })
	local face = UITheme.gradient(card, if ev then { ev.Shade, ev.Shade } else FACE, 90)
	UITheme.corner(card, 0.1)
	UITheme.outline(card, { Dark = UITheme.Look.Edge, LightAlpha = 0.32 }) -- 2026-12-23: the edge of every HUD piece, was a black line
	local veil = nil
	if ev then
		WindowScene.Mount(card, b.Event, 0.1)
		WindowScene.Veil(card, ev.Shade, 0.1, 0, { 0, 1, 0.14, 1, 0.34, 0.42, 0.84, 0.42, 1, 0.9 })
	else
		WindowScene.Mount(card, "Luck", 0.1)
		veil = WindowScene.Veil(card, hex("#0B3C8C"), 0.1, 0, { 0, 1, 0.14, 1, 0.34, 0.6, 0.84, 0.6, 1, 0.94 })
	end
	-- the clover: a sunburst and a glow behind it, taller than the panel
	local spot = UITheme.frame(root, { Name = "Clover", Transparency = 1, ZIndex = 14, Size = UDim2.fromScale(1.24, 1.24), Position = UDim2.fromScale(0.082, 0.5) })
	spot.SizeConstraint = Enum.SizeConstraint.RelativeYY
	if not ev then
		UITheme.glow(spot, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1.15, 1.15), b.Rays or C.White, 0.55, 12)
	end
	if ev and ev.Art then
		local a = TierArt[ev.Art]
		local pic = Kit.artImage(spot, "Icon", UITheme.image(a[1]) or "", 14)
		pic.ImageRectOffset, pic.ImageRectSize = Vector2.new(a[2] + 1, a[3] + 1), Vector2.new(a[4] - 2, a[5] - 2)
		pic.Size = UDim2.fromScale(1.3, 1.3)
	else
		UITheme.icon(spot, if ev then ev.Icon else b.Icon or "icon_luck", { Name = "Icon", ZIndex = 14 }).Rotation = if ev then 0 else -6
	end

	if b.Line1 then
		words(card, "Line1", b.Line1, { 0.585, 0.2, 0.6, 0.2 }, CREAM, 16)
	end
	words(card, "Line2", b.Line2, if b.Line1 then { 0.585, 0.5, 0.74, 0.34 } else { 0.585, 0.38, 0.74, 0.46 }, b.Line2Pair or CREAM, 16, 0.12)
	local odds = words(card, "Line3", b.Line3 or "", if b.Line1 then { 0.585, 0.81, 0.6, 0.25 } else { 0.585, 0.77, 0.6, 0.27 }, CREAM, 16)

	local tag = nil
	if b.Tag then
		tag = UITheme.frame(root, { Name = "Tag", Transparency = 1, ZIndex = 18, Size = UDim2.fromScale(0.36, 0.25), Position = UDim2.fromScale(0.86, 0.03) })
		tag.Rotation = 7
		words(tag, "Label", b.Tag, { 0.5, 0.5, 1, 1 }, b.TagPair or CREAM, 18, 0.15)
	end
	if calm() then
		return
	end

	root.Position = UDim2.fromScale(showing.Rest.X.Scale, -showing.H)
	tween(root, 0.42, Enum.EasingStyle.Back, Enum.EasingDirection.Out, { Position = showing.Rest })
	local cloverScale, oddsScale = scaleOf(spot, 0.2), scaleOf(odds, 0.01)
	task.delay(0.28, function()
		tween(cloverScale, 0.34, Enum.EasingStyle.Back, Enum.EasingDirection.Out, { Scale = 1 })
	end)
	task.delay(0.5, function()
		tween(oddsScale, 0.2, Enum.EasingStyle.Back, Enum.EasingDirection.Out, { Scale = 1 })
	end)
	if tag then
		local tagScale = scaleOf(tag, 1.7)
		tag.Visible = false
		task.delay(0.6, function()
			tag.Visible = true
			tween(tagScale, 0.13, Enum.EasingStyle.Quad, Enum.EasingDirection.In, { Scale = 1 })
			task.wait(0.13)
			if showing and showing.Token == b and root.Position == showing.Rest then -- the slam nudges the whole panel
				root.Position += UDim2.fromScale(0, 0.008)
				tween(root, 0.25, Enum.EasingStyle.Elastic, Enum.EasingDirection.Out, { Position = showing.Rest })
			end
		end)
	end
	task.delay(0.7, function() -- one sheen crosses the panel
		if card.Parent then
			local s = UITheme.shine(card, { Every = 60, Time = 0.8, Alpha = 0.55 })
			if s then
				s.ZIndex = 12
			end
		end
	end)
	if b.Cycle then -- day, dusk and sunset and back in 2.4 s, the lower edge 55 degrees ahead on the colour wheel
		UITheme.animate(card, b.Life, function(t)
			-- the wheel without yellow and green, which turned to mud under the shade
			local h0 = 0.96 - 0.46 * math.abs(2 * ((t * b.Life / 2.4) % 1) - 1)
			-- Day 13: saturated like the wing cards (was 0.38 / 0.66: a washed-out pastel)
			face.Color = ColorSequence.new(Color3.fromHSV(h0, 0.52, 1), Color3.fromHSV((h0 + 55 / 360) % 1, 0.84, 0.93))
			if veil then
				veil.BackgroundColor3 = Color3.fromHSV((h0 + 20 / 360) % 1, 0.95, 0.42)
			end
		end)
	end
end

local function leave()
	local cur = showing
	if not calm() then
		tween(root, 0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, { Position = cur.Rest + UDim2.fromScale(0, 0.02) })
		task.wait(0.18)
		tween(root, 0.22, Enum.EasingStyle.Quad, Enum.EasingDirection.In, { Position = UDim2.fromScale(cur.Rest.X.Scale, -cur.H) })
		task.wait(0.23)
	end
	showing = nil
	root.Visible = false
	root:ClearAllChildren()
	if LuckBanner.OnChange then
		LuckBanner.OnChange()
	end
	task.wait(GAP_SECONDS)
	pump()
end

pump = function()
	if showing or #queue == 0 or not root then
		return
	end
	if offerUp() or (canShow and not canShow()) then
		heldAt = os.clock()
	end
	if os.clock() - heldAt < GAP_SECONDS then -- it comes when the way has been free for a moment
		if not asked then
			asked = true
			task.delay(0.2, function()
				asked = false
				pump()
			end)
		end
		return
	end
	local b = table.remove(queue, 1)
	while b and b.Left do -- a sky event that waited behind a flight or the training: is it still on, and for how long
		local s = b.Left()
		if s > 0 then
			b.Tag = UITheme.fmtClock(s) .. " LEFT!"
			break
		end
		b = table.remove(queue, 1)
	end
	if not b then
		return
	end
	showing = { K = b.K or 1, H = 0, Token = b }
	root.Visible = true
	place(lastMt or UITheme.metrics(gui))
	build(b)
	if LuckBanner.OnChange then
		LuckBanner.OnChange()
	end
	local sfx = LuckBanner.Sfx
	if sfx then
		sfx("BannerDrop")
	end
	task.delay(0.62, function()
		if showing and showing.Token == b then
			if sfx and b.Own then
				sfx("BannerSlam")
			end
			if b.Own then
				celebrate((b.TagPair or CREAM)[2], if (b.K or 1) > 1.04 then 34 else 20)
			end
		end
	end)
	task.delay(b.Life or 5, function()
		if showing and showing.Token == b then
			leave()
		end
	end)
end

function LuckBanner.Push(b)
	if not root then
		return
	end
	table.insert(queue, b)
	table.sort(queue, function(x, y) -- the player's own luck first, then the rarest
		if (x.Own == true) ~= (y.Own == true) then
			return x.Own == true
		end
		return (x.Rank or 0) > (y.Rank or 0)
	end)
	while #queue > QUEUE do
		table.remove(queue)
	end
	pump()
end

-- HUDController calls this when the hub is free again (reveal over, window closed)
LuckBanner.Wake = function()
	pump()
end

-- is this roll rare enough for the banner? data = the server's RareDrop payload. Returns wants, own, oneIn
function LuckBanner.Wants(data)
	local one = tonumber(data.OneIn) or 0
	local own = data.UserId == Players.LocalPlayer.UserId
	return one >= (if own then EventsConfig.RareDrop.Own else EventsConfig.RareDrop.Server), own, one
end

function LuckBanner.Drop(data)
	local def = PetsConfig.Get(tostring(data.SpeciesId or ""))
	if not def then
		return
	end
	local _, own, one = LuckBanner.Wants(data)
	local tier = TIERS[#TIERS]
	for _, t in TIERS do
		if one >= t.Min then
			tier = t
			break
		end
	end
	local size, mut = data.SizeTier or "Normal", data.MutMod or "None"
	local parts = {}
	if size ~= "Normal" then
		table.insert(parts, size)
	end
	if mut ~= "None" then
		table.insert(parts, PetsConfig.MutLabel(mut))
	end
	table.insert(parts, def.Name)
	LuckBanner.Push({
		Rank = one, Own = own,
		Line1 = if own then "YOU FOUND" else string.upper(tostring(data.Name or "Someone")) .. " FOUND",
		Line2 = string.upper(table.concat(parts, " ")),
		Line2Pair = if mut == "Rainbow" then mut else WORDS[mut] or (if PetsConfig.Sizes[size] and size ~= "Normal" then PetsConfig.Sizes[size].Pair else nil) or CREAM,
		Line3 = "1 in " .. LuckMath.FormatOneIn(LuckMath.ShownOneIn(one, data)),
		Tag = tier.Tag, TagPair = tier.TagPair, Rays = tier.Rays, K = tier.K, Life = tier.Life, Cycle = tier.Cycle,
	})
end

-- somebody took the first place on a board of the week (LeaderboardServer): { Name, UserId, Board = "Richest" }
function LuckBanner.Top(data)
	local own = data.UserId == Players.LocalPlayer.UserId
	LuckBanner.Push({
		Rank = 1e6, Own = own, Icon = "icon_crown", Rays = hex("#FF9A1F"), K = 1.035, Life = 6,
		Line1 = if own then "YOU ARE" else string.upper(tostring(data.Name or "Someone")) .. " IS",
		Line2 = "NUMBER 1", Line2Pair = WORDS.Golden, Line3 = tostring(data.Board) .. " this week",
	})
end

-- a Major Sky Event begins: the same panel over the sky it brings. ev = EventsConfig.Major entry, left = fn() -> its seconds left
function LuckBanner.Event(ev, left)
	LuckBanner.Push({
		Rank = 1e12, Event = ev.Id, Line2 = ev.Name, Line2Pair = EVENTS[ev.Id].Pair,
		-- Boreas brings no luck, he brings his own three modifiers
		Line3 = if ev.Id == "Frost" then "FLY NOW FOR FROSTY PETS!" else "x" .. 1 + ev.LuckAdd .. " LUCK  |  EVENT PETS EARN x" .. ev.Mult,
		Left = left, Tag = UITheme.fmtClock(EventsConfig.MajorDurationSeconds) .. " LEFT!", TagPair = { hex("#FFF2A6"), hex("#FFB31F") },
		Life = 5.5,
	})
end

-- o: CanShow = fn() -> boolean (in the hub, no window open), Sfx = fn(key), OnChange = fn()
function LuckBanner.Mount(playerGui, o)
	if gui and gui.Parent then
		return gui
	end
	canShow, LuckBanner.Sfx, LuckBanner.OnChange = o.CanShow, o.Sfx, o.OnChange
	gui = UITheme.screenGui(playerGui, "LuckBanner", 32)
	root = UITheme.frame(gui, { Name = "Banner", Transparency = 1, ZIndex = 9, Visible = false })
	root.SizeConstraint = Enum.SizeConstraint.RelativeYY
	UITheme.watchLayout(gui, place)
	return gui
end

return LuckBanner
