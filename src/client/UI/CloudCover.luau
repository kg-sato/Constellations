--!strict
-- CloudCover (2026-12-22, owner: "The cloud cover / transition isnt animated enough for my liking for when its loading something
-- new."): you fly through cloud while the game goes from one place to another. Large heaps of soft blocks rush in, and behind them a plain sky in the
-- light of the place comes up, which hides everything when it is closed. For as long as the place behind it loads, you fly on: the heaps come out of a
-- light, grow and pass, three layers deep, each at its own speed, the far ones and those right before the lens out of focus, with the sky in the gaps; a
-- flyer's shadow crosses. Then the sky clears and they race past the edges. (Until 2027-01-01 a wall of small blocks filled the screen: owner, "too solid
-- / opaque".) ScreenGui "CloudCover"
-- (DisplayOrder 54: over a reveal film's bars and card), over a phone's notch too. Pictures: tools/art/ui_block_clouds.py cover.
--   Set(cover, spin?)   0 clear .. 1 covered, driven every frame by a film's own clock: it closes while cover grows and opens while
--                       it shrinks; spin (radians) rolls the heaps on
--   Close(seconds?)     yields until the screen is covered
--   Open(seconds?)      yields until it is clear again
--   Covered()           is anything of it on the screen
--   Look(color?, under?) the light on the clouds of the place it opens onto (nil = a bright day); under = below a film's black bars
--   Wind(on)            on = the next time it closes it is no cloud but a gust of wind (2027-01-01, owner: "Too many cloud cutscenes that become
--                       repetitive later on"): one soft breath in the same light, with a whirl, a few streaks and feathers in it. The clouds are
--                       for the moments they belong to, the first falls of a session, a new section, a film seen for the first time; what comes
--                       at every flight takes the wind, and is shorter. Say it each time before it closes: it holds for one cover only
-- Four ways to close and open, by turns (2026-12-24, owner: "all unique, non repetitive so that its never boring"). Closed they are all the
-- same, so a film may change the place behind any of them:
--   1 the gap     the heaps come from all sides and part in the middle
--   2 the deck    you fall through it: all of it comes up from below and goes off over you
--   3 the whirl   they turn in like a whirlpool, and fly apart the same way
--   4 the dive    they grow out of the distance until you are in them; a gust blows them off to the side
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any
local State = require((script.Parent :: any).Parent:WaitForChild("ClientState") :: ModuleScript) :: any

local CloudCover = {}

type Piece = {
	Im: ImageLabel,
	Kind: string,
	X: number, -- the way it flies out of the light
	Y: number,
	W: number, -- how wide, in units (a unit = the screen's height, or half its width where that is more)
	Tall: number, -- height / width
	Late: number, -- when it sets off, in parts of the way
	Roll: number,
	I: number,
	From: number, -- a cloud, a block: how far it is on its way from the light (0) past the edge (1) as the cover closes
	Flow: number, -- and how much of that way it flies in a second
	Clear: number, -- how see-through it is
}

local RGB = Color3.fromRGB
local WHITE = Color3.new(1, 1, 1)
local DAY = RGB(196, 218, 255)
local BLOCKS, STREAKS = 4, 7

-- { picture, x, y, wide, high }: 1 to 3 = cover_a, b, c; 4 and 5 = the two of cover_soft, which are out of focus
local PIC = {
	{ "cover_a", 0, 0, 1024, 768 }, { "cover_b", 0, 0, 768, 1024 }, { "cover_c", 0, 0, 1024, 512 },
	{ "cover_soft", 0, 0, 512, 512 }, { "cover_soft", 512, 0, 512, 512 },
}
-- the layers, few and large: { ZIndex, width, speed, see-through, pictures (below 0 = mirrored) }
local LAYERS = {
	{ 6, 1.5, 0.05, 0.35, { 4, -5, 5 } },
	{ 10, 1.3, 0.14, 0.04, { 1, 3, -2, -1, -3, 2 } },
	{ 30, 2.7, 0.3, 0.22, { 5, -4, 4 } },
}

local gui: ScreenGui? = nil
local pieces: { Piece } = {}
local veil: Frame, tone: UIGradient, glow: ImageLabel, swirl: ImageLabel, shade: ImageLabel
local loop: RBXScriptConnection? = nil
local now, opening = 0, false -- how covered the screen is, and on its way open
local tail = 9 -- seconds since the last scraps were torn off
local flown = 0 -- seconds of flight behind the closed cover
local clock, turned = 0, 0 -- the clouds' own time, and the spin it last had
local run = 0 -- the Close or Open that is running
local way, turns = 1, math.random(0, 3) -- which of the four ways, and whose turn it is
local windy, gust = false, false -- the next one is a gust of wind, and this one is
local drawn = false -- already drawn this frame, by a film's own Set
local light: Color3, lit: Color3 = DAY, DAY -- the look it goes to and the one it has

local function smooth(u: number): number
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end

local function picture(parent: Instance, name: string, z: number, rect: { any }?): ImageLabel
	local im = Instance.new("ImageLabel")
	im.Name = name
	im.BackgroundTransparency = 1
	im.Image = UITheme.asset(if rect then rect[1] else name) or ""
	im.AnchorPoint = Vector2.new(0.5, 0.5)
	im.ZIndex = z
	if rect then
		im.ImageRectOffset, im.ImageRectSize = Vector2.new(rect[2], rect[3]), Vector2.new(rect[4], rect[5])
	end
	im.Parent = parent
	return im
end

local function add(g: ScreenGui, kind: string, z: number, rect: { any }, x: number, y: number, wide: number, late: number, roll: number, from: number?, flow: number?, clear: number?)
	if wide < 0 then -- mirrored
		rect = { rect[1], rect[2] + rect[4], rect[3], -rect[4], rect[5] }
	end
	table.insert(pieces, { Im = picture(g, kind, z, rect), Kind = kind, X = x, Y = y, W = math.abs(wide), Tall = math.abs(rect[5] / rect[4]), Late = late, Roll = roll, I = #pieces, From = from or 0, Flow = flow or 0, Clear = clear or 0 })
end

local function build(): ScreenGui
	local have = gui
	if have and have.Parent then
		return have
	end
	local g = UITheme.screenGui(Players.LocalPlayer:WaitForChild("PlayerGui"), "CloudCover", 54)
	g.ScreenInsets, g.Enabled = Enum.ScreenInsets.None, false
	gui = g
	table.clear(pieces)
	veil = UITheme.frame(g, { Name = "Veil", ZIndex = 1 })
	tone = UITheme.gradient(veil, { DAY, WHITE }, 90)
	glow, swirl = picture(g, "vfx_glow", 4), picture(g, "vfx_vortex", 5)
	shade = picture(g, "Shade", 8, { "cover_shade", 0, 0, 128, 128 })
	local n = 0 -- each a golden angle further round than the one before
	for _, l in LAYERS do
		local list = l[5] :: { number }
		for k, pic in list do
			n += 1
			local a = n * 2.4 + 0.5
			add(g, "cloud", l[1] :: number, PIC[math.abs(pic)], math.cos(a), math.sin(a), (l[2] :: number) * math.sign(pic) * (0.9 + 0.1 * (k % 3)), 0.03 * k, 8 * (k % 3 - 1), k * 0.618 % 1, l[3] :: number, l[4] :: number)
		end
	end
	for k = 1, BLOCKS do
		local a = k * 2.4 + 1.6
		add(g, "block", 20, { "cover_bits", 0, 0, 128, 128 }, math.cos(a), math.sin(a), 0.15 + 0.05 * (k % 3), 0.02 * k, 0, (k - 0.5) / BLOCKS, 0.36, 0.2)
	end
	for k = 0, 3 do
		local a = 0.7 + k * 1.7
		add(g, "scrap", 31, PIC[1 + k % 3], math.cos(a) * 0.5, math.sin(a) * 0.5, 0.42, 0.1 * k, 9 * k, nil, nil, 0.15)
	end
	for k = 1, STREAKS do
		local a = k * 2.4 + 0.5
		add(g, "streak", 32, { "vfx_speedline", 0, 0, 256, 256 }, math.cos(a), math.sin(a), 0.5 + 0.2 * (k % 3), 0.05 * (k % 4), 0)
		if k % 2 == 0 then
			add(g, "feather", 32, { "vfx_feather", 0, 0, 256, 256 }, math.cos(a + 1) * 0.6, math.sin(a + 1) * 0.6, 0.075 + 0.01 * (k % 4), 0.04 * k, 70 * k)
		end
	end
	return g
end

local function draw()
	local g = gui
	if not g then
		return
	end
	local screen = if g.AbsoluteSize.Y > 0 then g.AbsoluteSize else workspace.CurrentCamera.ViewportSize -- a new gui has none in its first frame
	local w, h = screen.X, screen.Y
	local unit = math.max(h, w / 2)
	local q = if opening then 1 - now else 0 -- 0 .. 1 of the way open
	local t = clock
	local how = way
	local blown = how == 2 or how == 4 and opening -- all of it goes by to one side
	local ex, ey = 0, if opening then -1 else 1 -- that side of the screen: from below, off over the top
	if how == 4 then
		ex, ey = 1, -0.12
	end
	-- how far a picture at x, y goes along ux, uy until it is outside
	local function leave(x: number, y: number, ux: number, uy: number, wide: number, tall: number): number
		return math.max(0, math.min((w / 2 + wide * 0.75 - x * math.sign(ux)) / math.max(math.abs(ux), 0.01), (h / 2 + tall * 0.75 - y * math.sign(uy)) / math.max(math.abs(uy), 0.01)))
	end

	local hue, s, v = lit:ToHSV()
	local warm = hue < 0.2 or hue > 0.9 -- a warm light has red shadows, not brown ones
	local far, near = Color3.fromHSV(if warm then (hue - 0.045) % 1 else hue, math.min(1, s * 0.94 + 0.02), v):Lerp(WHITE, 0.1 * v), lit:Lerp(WHITE, 0.72 * math.clamp((v - 0.5) / 0.4, 0.3, 1)) -- white by day, as dark as the place in a storm (31 December 2026)
	local middle, sun = far:Lerp(near, 0.55), lit:Lerp(RGB(255, 254, 248), 0.94)

	-- the sky behind them: it comes up after the first heaps, is whole well before the cover is closed, and clears as they part. In a gust there is no more than this
	tone.Color = ColorSequence.new(Color3.fromHSV(hue, math.min(1, s * 1.5 + 0.05), v), near)
	veil.BackgroundTransparency = if gust then 1 - smooth(now) elseif opening then smooth((q - 0.04) / 0.5) else 1 - smooth((now - 0.25) / 0.6)

	-- the light they come out of wanders
	local closed = smooth((now - 0.7) / 0.3)
	local gx, gy = 0.5 + 0.16 * math.sin(t * 0.7) * (1 - q), 0.44 + 0.09 * math.sin(t * 0.93 + 1) * (1 - q)
	local shine = 1.5 * unit * (1 + 0.06 * math.sin(t * 1.9) + 0.8 * q)
	glow.Position, glow.Size = UDim2.fromScale(gx, gy), UDim2.fromScale(shine / w, shine / h)
	glow.ImageColor3, glow.ImageTransparency = sun, 1 - closed * (if gust then 0.5 else 0.85)

	-- the wind turns in a gust
	swirl.Visible = gust
	if gust then
		local whirl = (1.35 + 0.35 * now + 1.2 * q) * unit
		swirl.Position, swirl.Size, swirl.Rotation = UDim2.fromScale(gx, gy), UDim2.fromScale(whirl / w, whirl / h), 130 * t + 160 * q
		swirl.ImageColor3, swirl.ImageTransparency = lit:Lerp(WHITE, 0.6), 1 - (1.2 - 0.9 * v) * math.min(1, now * 1.6) -- the picture is a little grey: faint on a bright day
	end

	-- who flies past behind it: every 1.9 s, a falcon and a flyer in turn, each on another line across the screen
	local n = t // 1.9
	local p = (t - n * 1.9) / 1.25
	shade.Visible = not gust and closed > 0.9 and p < 1
	if shade.Visible then
		local a = n * 2.1 + 0.5
		local along, size = (p - 0.5) * 1.5, (0.5 + 0.12 * (n % 3)) * unit
		shade.Position = UDim2.fromScale(0.5 + math.cos(a) * along * (w + size) / w, 0.5 + (math.sin(a) * 0.5 * along - 0.08 * math.sin(p * math.pi)))
		shade.Size, shade.Rotation = UDim2.fromScale(size / w, size / h), math.cos(a) * 24
		shade.ImageRectOffset = Vector2.new(128 * (t * 9 // 1 % 4), 128 * (n % 2))
		shade.ImageColor3, shade.ImageTransparency = Color3.fromHSV(hue, 0.75, v * 0.5), 1 - 0.36 * math.sin(p * math.pi)
	end

	for _, o in pieces do
		local kind, im, i = o.Kind, o.Im, o.I
		if gust and kind ~= "streak" and kind ~= "feather" then
			im.Visible = false
			continue
		end
		local hx, hy = o.X * w / 2, o.Y * h / 2 -- its place, from the middle of the screen
		local r = math.max(1, math.sqrt(hx * hx + hy * hy))
		local dx, dy = hx / r, hy / r
		local ux, uy = if blown then ex else dx, if blown then ey else dy -- the way it goes out of the picture
		local round = 0 -- and round the middle, in radians
		local wide, tall, roll, alpha = o.W * unit, o.W * o.Tall * unit, o.Roll, o.Clear
		local heap = kind == "cloud"
		-- the way out of the picture along its own line from the middle
		local off = leave(hx, hy, ux, uy, wide, tall)
		local away, grow, squash = 0, 1, 0
		-- those that fly on: tiny in the light, big at the edge; the opening sends them all past it
		if heap or kind == "block" then
			local p0 = (o.From + flown * o.Flow) % 1
			local p1, u1 = p0, math.max(0, (q - 0.04) / 0.6)
			if how == 3 then
				round = 2.2 * math.min(1, u1) ^ 1.4
			end
			if not blown then
				p1 += (1.25 - p1) * math.min(1, u1) ^ 1.4
			end
			local edge = math.min((w / 2 + 0.75 * wide) / math.max(math.abs(dx), 0.01), (h / 2 + 0.75 * tall) / math.max(math.abs(dy), 0.01))
			r = edge * p1 ^ 1.5
			hx, hy = dx * r + (gx - 0.5) * w * math.max(0, 1 - p1), dy * r + (gy - 0.5) * h * math.max(0, 1 - p1)
			grow = math.min(1, p1 * 5) * (0.3 + 1.1 * p1)
			off = if blown then leave(hx, hy, ux, uy, wide, tall) else math.max(0, edge * 1.1 - r)
			alpha = 1 - (1 - alpha) * smooth(p0 / 0.28) * smooth((1 - p0) / 0.12) -- out of the light, and gone before it begins again
		end
		if kind == "streak" or kind == "feather" then
			-- they race in with the first blocks, and out as it tears; while it is closed a feather goes on falling and the wind
			-- comes in gusts, out of the light and past
			local u = if opening then q / 0.8 - o.Late else now / 0.75 - o.Late
			local held = u >= 1 and not opening
			local falls = held and kind == "feather"
			if held and kind == "streak" then
				u = (t * 0.7 + o.Late * 2) % 1 / 0.4
			end
			im.Visible = u > 0 and (u < 1 or falls)
			away = (if opening or held then u * 1.3 - 0.35 else 0.9 - u * 1.1) * 0.6 * unit
			if held then
				ux, uy = dx, dy
			end
			if kind == "streak" then
				wide, roll, alpha = 0.34 * unit, math.deg(math.atan2(uy, ux)) - 90, 1 - 0.95 * math.sin(math.pi * math.clamp(u, 0, 1))
				tall = o.W * unit
			else
				roll += 60 * math.sin(t * 2.1 + i) + 220 * u
				if falls then
					away = -0.12 * unit
					hx += 0.1 * unit * math.sin(t * 1.5 + i)
					hy += ((t * 0.14 + i * 0.37) % 1.4 - 0.7) * unit
				end
			end
		elseif kind == "scrap" then -- torn off by the opening, they go last and drift up
			local u = (tail - o.Late) / 0.95
			im.Visible = u > 0 and u < 1
			away = (0.1 + 1.1 * u) * unit * 0.6
			hy -= 0.16 * unit * u * u
			grow, roll, alpha = 1.15 - 0.5 * u * u, roll + 30 * u, 1 - (1 - alpha) * (1 - u * u)
		else
			im.Visible = true
			if opening then
				if blown then
					-- the gust takes those on the side it blows to first, and rolls them along
					local u = math.max(0, (q - 0.05 - 0.2 * math.clamp(0.5 - hx * ex / w - hy * ey / h, 0, 1)) / 0.62)
					away = 1.1 * off * u ^ 1.7 - 0.05 * unit * math.sin(math.pi * math.clamp(q / 0.2, 0, 1))
					roll += 70 * u * u * (if ex > 0.5 then 1 elseif i % 2 == 0 then 0.4 else -0.4)
					im.Visible = u < 1.15
				end
			else
				-- in from outside: past its place, against the one that comes from the other side, and back
				local u = math.clamp((now - o.Late) / (if heap then 0.54 else 0.6), 0, 1)
				local back = u - 1
				if how == 4 then -- out of the distance: it grows from where the light will be
					local s = u ^ 1.9 * (1 + 0.12 * math.sin(math.pi * u))
					hx, hy, grow = hx * s, hy * s, grow * s
					im.Visible = u > 0
				else
					if how == 3 then -- round a whirlpool, from outside its rim
						off = math.max(off, math.sqrt(w * w + h * h) / 2 + 0.6 * wide - r)
						round = -2.1 * (1 - u) ^ 1.5
					end
					away = -off * (2.5 * back ^ 3 + 1.5 * back ^ 2)
				end
				if heap then
					local b = math.clamp((u - 0.45) / 0.55, 0, 1)
					squash = 0.2 * math.sin(4.7 * b) * (1 - b)
				end
				roll += 22 * (1 - u) * (if i % 2 == 0 then 1 else -1)
			end
			if kind == "block" then
				local f = (t * 9 + i * 5 + 40 * (now + q)) // 1 % 16
				im.ImageRectOffset = Vector2.new(128 * (f % 4), 128 * (f // 4))
			end
		end
		if heap then -- they roll like waves, each in its own time
			hx += 0.05 * unit * math.sin(t * 1.1 + i * 1.9)
			hy += 0.065 * unit * math.sin(t * 1.5 + i * 2.7)
			roll += 7 * math.sin(t * 1.2 + i * 1.3)
			grow *= 1 + 0.045 * math.sin(t * 1.7 + i)
		end
		if im.Visible then
			local px, py = hx + ux * away, hy + uy * away
			if round ~= 0 then
				local c, n = math.cos(round), math.sin(round)
				px, py, roll = px * c - py * n, px * n + py * c, roll + math.deg(round)
			end
			im.Position = UDim2.fromScale(0.5 + px / w, 0.5 + py / h)
			im.Size = UDim2.fromScale(wide * grow * (1 + squash * (0.8 * dy * dy - dx * dx)) / w, tall * grow * (1 + squash * (0.8 * dx * dx - dy * dy)) / h)
			im.Rotation, im.ImageTransparency = roll, alpha
			im.ImageColor3 = if im.ZIndex < 10 then middle elseif kind == "streak" or kind == "feather" then WHITE else near
		end
	end
end

local function step(dt: number)
	clock += dt
	tail += dt
	if now >= 1 then
		flown += dt
	end
	lit = lit:Lerp(light, math.min(1, dt * 5)) -- the light changes behind the closed cover, not at once
	if now <= 0.001 and tail > 1.3 then
		if loop then
			loop:Disconnect()
			loop = nil
		end
		if gui then
			gui.Enabled = false
		end
		return
	end
	if drawn then
		drawn = false
	else
		draw()
	end
end

local function put(cover: number)
	cover = math.clamp(cover, 0, 1)
	if cover ~= now then
		if cover < now and not opening then
			tail = 0
		end
		if now <= 0.001 and cover > 0.001 then -- (Close's first step is a millionth: it took the wind, and the second one took it back)
			lit, flown = light, 0
			gust, windy = windy, false
			turns += if gust then 0 else 1
			way = if RunService:IsStudio() then tonumber(Players.LocalPlayer:GetAttribute("QACover")) or turns % 4 + 1 else turns % 4 + 1
		end
		opening = cover < now
		now = cover
	end
	if now > 0.001 or gui and gui.Enabled then
		build().Enabled = true
		loop = loop or RunService.RenderStepped:Connect(step)
		draw() -- at once: a film may cover the screen and change the place behind it in one frame
		drawn = true
	end
end

function CloudCover.Set(cover: number, spin: number?)
	run += 1
	if spin then
		clock += math.clamp(spin - turned, 0, 0.2) * 0.5
		turned = spin
	end
	put(cover)
end

function CloudCover.Wind(on: boolean)
	windy = on
end

function CloudCover.Look(color: Color3?, under: boolean?)
	light = color or DAY
	build().DisplayOrder = if under then 51 else 54
end

local function go(goal: number, seconds: number)
	run += 1
	local mine, from, t0 = run, now, os.clock()
	while mine == run and now ~= goal do
		put(from + (goal - from) * math.min(1, (os.clock() - t0) / seconds))
		if now ~= goal then
			RunService.RenderStepped:Wait()
		end
	end
end

function CloudCover.Close(seconds: number?)
	if (if now <= 0.001 then windy else gust) then
		State.PlaySfx("WhooshFast", { Volume = 0.3 })
		return go(1, seconds or 0.25)
	end
	local s = seconds or 0.55
	State.PlaySfx("WhooshBig", { Land = 0.75 * s, Volume = 0.34 })
	task.delay(0.72 * s, State.PlaySfx, "CloudHit", { Volume = 0.4 }) -- the heaps meet
	go(1, s)
end

function CloudCover.Open(seconds: number?)
	if gust then
		return go(0, math.min(seconds or 0.35, 0.35))
	end
	State.PlaySfx("WhooshBy", { Land = 0.3, Volume = 0.5 })
	State.PlaySfx("FeatherFlutter", { Volume = 0.35 })
	go(0, seconds or 0.8)
end

function CloudCover.Covered(): boolean
	return now > 0.001
end

-- the pictures are there before they are needed: a tiny copy of each keeps it in memory (as PopScene does)
task.delay(6, function()
	local keep = UITheme.screenGui(Players.LocalPlayer:WaitForChild("PlayerGui"), "CloudKeep", 0)
	for _, name in { "cover_a", "cover_b", "cover_c", "cover_soft", "cover_mid", "cover_bits", "cover_shade", "vfx_vortex", "vfx_speedline" } do
		local im = picture(keep, name, 1)
		im.Position, im.Size, im.ImageTransparency = UDim2.fromScale(0.001, 0.001), UDim2.fromScale(0.002, 0.002), 0.98
		pcall(function()
			game:GetService("ContentProvider"):PreloadAsync({ im })
		end)
	end
end)

return CloudCover
