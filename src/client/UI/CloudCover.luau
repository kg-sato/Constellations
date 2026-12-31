--!strict
-- CloudCover (2026-12-22, owner: "The cloud cover / transition isnt animated enough for my liking for when its loading something
-- new."): our block clouds, which close over the whole screen when the game goes from one place to another. Single blocks tumble
-- ahead, a wall with a torn edge comes from either side, heaps rush in before it, bump together and settle. While it is closed, for
-- as long as the place behind it loads, you fly on: heaps come out of a light in the wall, grow and pass, the near ones roll, a
-- flyer's shadow crosses. Then the wall tears open there and the near heaps race past the edges. ScreenGui "CloudCover"
-- (DisplayOrder 54: over a reveal film's bars and card), over a phone's notch too. Pictures: tools/art/ui_block_clouds.py cover.
--   Set(cover, spin?)   0 clear .. 1 covered, driven every frame by a film's own clock: it closes while cover grows and opens while
--                       it shrinks; spin (radians) rolls the heaps on
--   Close(seconds?)     yields until the screen is covered
--   Open(seconds?)      yields until it is clear again
--   Covered()           is anything of it on the screen
--   Look(color?, under?) the light on the clouds of the place it opens onto (nil = a bright day); under = below a film's black bars
-- Four ways to close and open, by turns (2026-12-24, owner: "all unique, non repetitive so that its never boring"). Closed they are all the
-- same, so a film may change the place behind any of them:
--   1 the tear    the wall's halves come from either side and meet; it tears open in the middle, as told above
--   2 the deck    you fall through it: the whole wall comes up from below with its heaps and goes off over you
--   3 the whirl   halves and heaps turn in like a whirlpool, and fly apart the same way
--   4 the dive    a cloud far ahead grows until you are in it; a gust blows it off to the side
-- Reduced Motion: the clouds stand in their places, drift a little and fade.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any
local State = require((script.Parent :: any).Parent:WaitForChild("ClientState") :: ModuleScript) :: any

local CloudCover = {}

type Piece = {
	Im: ImageLabel,
	Kind: string,
	X: number, -- its place while the cover is closed, in half screens from the middle; of a "mid" or "block" only the direction counts
	Y: number,
	W: number, -- how wide, in units
	Tall: number, -- height / width
	Late: number, -- when it sets off, in parts of the way
	Roll: number,
	I: number,
	From: number, -- "mid", "block": how far it is on its way from the light (0) past the edge (1) as the cover closes
}

local RGB = Color3.fromRGB
local WHITE = Color3.new(1, 1, 1)
local DAY = RGB(196, 218, 255)
local TILE = 0.8 -- how big one repeat of the far wall is, in units (a unit = the screen's height, or half its width where that is more)
local MEET = 0.34 -- how far each torn half reaches past the middle, in repeats
local MIDS, BLOCKS, STREAKS = 9, 9, 9
local MID_FLOW, BLOCK_FLOW = 0.19, 0.4 -- how much of that way they fly in a second

-- { picture, x, y, width, late, roll }; a width below 0 = mirrored. Picture 1 to 3 = cover_a, b, c; 4 and 5 = the two of cover_mid
local PIC = {
	{ "cover_a", 0, 0, 1024, 768 }, { "cover_b", 0, 0, 768, 1024 }, { "cover_c", 0, 0, 1024, 512 },
	{ "cover_mid", 0, 0, 512, 512 }, { "cover_mid", 512, 0, 512, 512 },
}
local NEAR = { -- a bank below and heaps from above leave a clearing over the middle, where the light and the shadows are seen
	{ 3, -0.62, -1.42, 1.5, 0.2, -4 }, { 3, 0.68, -1.46, -1.5, 0.26, 5 }, { 2, -1.16, -0.1, 0.9, 0.24, 4 }, { 2, 1.18, -0.16, -0.9, 0.28, -5 },
	{ 1, -0.58, 0.96, 1.5, 0.34, 3 }, { 1, 0.6, 1.02, -1.5, 0.36, -3 }, { 3, 0.04, 1.36, 1.6, 0.4, 2 },
}

local gui: ScreenGui? = nil
local halves: { Frame } = {}
local pieces: { Piece } = {}
local veil: Frame, glow: ImageLabel, rays: ImageLabel, swirl: ImageLabel, shade: ImageLabel
local loop: RBXScriptConnection? = nil
local now, opening = 0, false -- how covered the screen is, and on its way open
local tail = 9 -- seconds since the last scraps were torn off
local flown = 0 -- seconds of flight behind the closed wall
local clock, turned = 0, 0 -- the wall's own time, and the spin it last had
local run = 0 -- the Close or Open that is running
local way, turns = 1, math.random(0, 3) -- which of the four ways, and whose turn it is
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

local function add(g: ScreenGui, kind: string, z: number, rect: { any }, x: number, y: number, wide: number, late: number, roll: number, from: number?)
	if wide < 0 then -- mirrored
		rect = { rect[1], rect[2] + rect[4], rect[3], -rect[4], rect[5] }
	end
	table.insert(pieces, { Im = picture(g, kind, z, rect), Kind = kind, X = x, Y = y, W = math.abs(wide), Tall = math.abs(rect[5] / rect[4]), Late = late, Roll = roll, I = #pieces, From = from or 0 })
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
	table.clear(halves)
	veil = UITheme.frame(g, { Name = "Veil", ZIndex = 1 }) -- only until the pictures have loaded
	UITheme.gradient(veil, { RGB(240, 246, 255), RGB(176, 200, 248) }, 90)
	local tears = { "cover_tear_l", "cover_tear_r" }
	for i, tear in tears do -- a torn repeat, a whole one behind it and one torn at the far end (a gust blows all of it by), three high
		local half = UITheme.frame(g, { Name = tear, Transparency = 1, ZIndex = 1 + i })
		local wall = picture(half, "cover_wall", 1)
		wall.ScaleType = Enum.ScaleType.Tile
		wall.Size, wall.TileSize = UDim2.fromScale(1, 3), UDim2.fromScale(1, 1 / 3)
		wall.Position = UDim2.fromScale(if i == 1 then -0.49 else 1.49, 0.5) -- a little under the torn ones
		for e = 1, 2 do -- torn on the right, torn on the left: one of them is this half's tear, the other its far end
			local shift = if e == i then 0 elseif i == 1 then -1.98 else 1.98
			for k = -1, 1 do -- three pictures and no tiles: a tile's own edge shines through as a hairline where it is torn
				local im = picture(half, tears[e], 2)
				im.Size, im.Position = UDim2.fromScale(1, 1.01), UDim2.fromScale(0.5 + shift, 0.5 + k)
			end
			for k = 1, 4 do -- heaps that hang from the tear, or it is as straight as a door
				local size = 0.44 + 0.13 * (k * 3 % 4) / 2
				local x = 0.9 + 0.08 * (k * 2 % 3) - 0.04
				local im = picture(half, "lobe", 3, PIC[4 + (k + e) % 2])
				im.Size, im.Rotation = UDim2.fromScale(size, size), 23 * k * (if e == 1 then 1 else -1)
				im.Position = UDim2.fromScale((if e == 1 then x else 1 - x) + shift, 0.5 + 0.42 * (k - 2.5) + 0.1 * (e - 1.5))
			end
		end
		halves[i] = half
	end
	glow, rays, swirl = picture(g, "vfx_glow", 4), picture(g, "ui_rays", 4), picture(g, "vfx_vortex", 5)
	shade = picture(g, "Shade", 14, { "cover_shade", 0, 0, 128, 128 })
	-- those that fly on, a golden angle apart
	for k = 1, MIDS do
		local a = k * 2.4 + 0.4
		add(g, "mid", 6, PIC[4 + k % 2], math.cos(a), math.sin(a), if k % 3 == 0 then -0.74 else 0.74, 0.02 * k, 7 * (k % 3 - 1), (k * 5 % MIDS + 0.5) / MIDS)
	end
	for k = 1, BLOCKS do
		local a = k * 2.4 + 1.6
		add(g, "block", 6, { "cover_bits", 0, 0, 128, 128 }, math.cos(a), math.sin(a), 0.16 + 0.05 * (k * 5 % 4), 0.02 * k, 0, (k * 4 % BLOCKS + 0.5) / BLOCKS)
	end
	for _, o in NEAR do
		add(g, "near", 30, PIC[o[1]], o[2], o[3], o[4], o[5], o[6])
	end
	for k = 0, 3 do
		local a = 0.7 + k * 1.7
		add(g, "scrap", 31, { "cover_bits", 512 + 256 * (k % 2), 256 * (k // 2), 256, 256 }, math.cos(a) * 0.5, math.sin(a) * 0.5, 0.34, 0.1 * k, 9 * k)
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
	local calm = UITheme.Motion ~= nil and UITheme.Motion.reduced == true
	local screen = if g.AbsoluteSize.Y > 0 then g.AbsoluteSize else workspace.CurrentCamera.ViewportSize -- a new gui has none in its first frame
	local w, h = screen.X, screen.Y
	local unit = math.max(h, w / 2)
	local q = if opening then 1 - now else 0 -- 0 .. 1 of the way open
	local t = clock
	local fade = if calm then 1 - smooth(now) else 0
	local how = if calm then 1 else way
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
	local far, near = Color3.fromHSV(if warm then (hue - 0.045) % 1 else hue, math.min(1, s * (if warm then 1.1 else 1.35) + 0.06), v * (if warm then 1 else 0.95)), lit:Lerp(WHITE, 0.72 * math.clamp((v - 0.5) / 0.4, 0.3, 1)) -- white by day, as dark as the place in a storm (31 December 2026)
	local middle, sun = Color3.fromHSV(if warm then (hue - 0.03) % 1 else hue, s * 0.72, math.min(1, v * 1.02)), lit:Lerp(RGB(255, 250, 230), 0.92)

	-- the far wall: two torn halves, solid well past the middle once they have met. The tear runs aslant, the one way as they come
	-- and the other way as it opens, and they grow with their way out: that is what flying through between them looks like
	local out = if calm then 0 elseif opening then math.clamp((q - 0.04) / 0.62, 0, 1.2) ^ 1.6 else 1 - smooth(if how == 4 then (now - 0.25) / 0.6 else now / 0.7) ^ 0.8
	local blow = 0
	if blown then -- the two stay together, and the wall goes by as one
		out, blow = 0, out
	end
	local tile = TILE * unit * (1.03 + 0.03 * math.sin(t * 0.9) + (if opening then 0.9 else 0.45) * out)
	blow *= 2.7 * tile + math.abs(ex) * w / 2 + math.abs(ey) * h / 2
	for i, half in halves do
		local side = if i == 1 then -1 else 1
		local turn = (if opening then 1 else -1) * (if how == 3 then 105 * math.sqrt(out) else (if opening then 24 else 20) * out) + side * (if opening then 9 else 6) * out + 2.2 * math.sin(t * 0.55)
		if how == 2 then
			turn += 90
		end
		local c, n = math.cos(math.rad(turn)), math.sin(math.rad(turn))
		-- along the way it goes: its torn side, from past the middle to past the corner of the screen
		local x = side * ((0.5 - MEET * (1 - out)) * tile + out * (w / 2 * math.abs(c) + h / 2 * math.abs(n) + 0.42 * tile) + 0.02 * unit * math.sin(t * 0.8 + i))
		local y = side * (if how == 1 then 0.3 else 0.1) * math.sin(t * 0.42) * tile -- three repeats reach just past a wide screen's corners when it is turned
		half.Size = UDim2.fromScale(tile / w, tile / h)
		half.Position = UDim2.fromScale(0.5 + (x * c - y * n + ex * blow) / w, 0.5 + (x * n + y * c + ey * blow) / h)
		half.Rotation = turn
		for _, im in half:GetChildren() :: { any } do
			im.ImageColor3, im.ImageTransparency = if im.Name == "lobe" then far:Lerp(middle, 0.4) else far, fade
		end
	end
	local first = halves[1]:FindFirstChild("cover_tear_l") :: ImageLabel
	veil.BackgroundTransparency = if first.IsLoaded then 1 else 1 - smooth((now - 0.4) / 0.4)

	-- the light behind the heaps wanders; as the wall tears it shines out of the gap
	local closed = if calm then 1 - fade else smooth((now - 0.7) / 0.3)
	local gx, gy = 0.5 + 0.16 * math.sin(t * 0.7) * (1 - q), 0.44 + 0.09 * math.sin(t * 0.93 + 1) * (1 - q)
	for i, im in { glow, rays } do
		local size = (if i == 1 then 1.5 else 2) * unit * (1 + 0.06 * math.sin(t * 1.9 + i) + 0.8 * q)
		im.Position, im.Size, im.Rotation = UDim2.fromScale(gx, gy), UDim2.fromScale(size / w, size / h), 9 * t
		im.ImageColor3, im.ImageTransparency = sun, 1 - closed * (if i == 1 then 0.9 else 0.66)
	end

	-- the wind turns in it, from the first clouds on, and flies apart with them
	local whirl = (1.35 + 0.35 * now + 1.2 * q) * unit
	swirl.Visible = not calm
	swirl.Position, swirl.Size, swirl.Rotation = UDim2.fromScale(gx, gy), UDim2.fromScale(whirl / w, whirl / h), 130 * t + (if how == 3 then 300 * (now + 2 * q) else 160 * q)
	swirl.ImageColor3, swirl.ImageTransparency = lit:Lerp(WHITE, 0.6), 1 - (if blown then 0.75 * closed else 0.75 * math.min(1, now * 1.6))

	-- who flies past behind it: every 1.9 s, a falcon and a flyer in turn, each on another line across the screen
	local n = t // 1.9
	local p = (t - n * 1.9) / 1.25
	shade.Visible = not calm and closed > 0.9 and p < 1
	if shade.Visible then
		local a = n * 2.1 + 0.5
		local along, size = (p - 0.5) * 1.5, (0.5 + 0.12 * (n % 3)) * unit
		shade.Position = UDim2.fromScale(0.5 + math.cos(a) * along * (w + size) / w, 0.5 + (math.sin(a) * 0.5 * along - 0.08 * math.sin(p * math.pi)))
		shade.Size, shade.Rotation = UDim2.fromScale(size / w, size / h), math.cos(a) * 24
		shade.ImageRectOffset = Vector2.new(128 * (t * 9 // 1 % 4), 128 * (n % 2))
		shade.ImageColor3, shade.ImageTransparency = Color3.fromHSV(hue, 0.75, v * 0.45), 1 - 0.5 * math.sin(p * math.pi)
	end

	for _, o in pieces do
		local kind, im, i = o.Kind, o.Im, o.I
		local hx, hy = o.X * w / 2, o.Y * h / 2 -- its place, from the middle of the screen
		local r = math.max(1, math.sqrt(hx * hx + hy * hy))
		local dx, dy = hx / r, hy / r
		local ux, uy = if blown then ex else dx, if blown then ey else dy -- the way it goes out of the picture
		local round = 0 -- and round the middle, in radians
		local wide, tall, roll, alpha = o.W * unit, o.W * o.Tall * unit, o.Roll, 0
		local flies = kind == "mid" or kind == "block"
		local heap = kind == "mid" or kind == "near"
		-- the way out of the picture along its own line from the middle
		local off = leave(hx, hy, ux, uy, wide, tall)
		local away, grow, squash = 0, 1, 0
		-- those that fly on: tiny in the light, big at the edge; the opening sends them all past it
		local p1, u1 = 0, if calm then 0 else math.max(0, (q - 0.04) / 0.6)
		if flies then
			p1 = if calm then o.From else (o.From + flown * (if heap then MID_FLOW else BLOCK_FLOW)) % 1
			if how == 3 then
				round = 2.2 * math.min(1, u1) ^ 1.4
			end
			if not blown then
				p1 += (1.25 - p1) * math.min(1, u1) ^ 1.4
			end
			local edge = math.min((w / 2 + 0.6 * wide) / math.max(math.abs(dx), 0.01), (h / 2 + 0.6 * tall) / math.max(math.abs(dy), 0.01))
			r = edge * p1 ^ 1.5
			hx, hy = dx * r + (gx - 0.5) * w * math.max(0, 1 - p1), dy * r + (gy - 0.5) * h * math.max(0, 1 - p1)
			grow = math.min(1, p1 * 5) * (0.3 + 1.1 * p1)
			off = if blown then leave(hx, hy, ux, uy, wide, tall) else math.max(0, edge * 1.1 - r)
			im.ZIndex = 10 + math.floor(math.min(p1, 1) * 9)
		end
		if calm then
			im.Visible = heap
			alpha = fade
		elseif kind == "streak" or kind == "feather" then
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
			grow, roll = 1.15 - 0.85 * u * u, roll + 40 * u
		else
			im.Visible = true
			if opening then
				if blown then
					-- the gust takes those on the side it blows to first, and rolls them along
					local u = math.max(0, (q - 0.05 - 0.2 * math.clamp(0.5 - hx * ex / w - hy * ey / h, 0, 1)) / 0.62)
					away = 1.1 * off * u ^ 1.7 - 0.05 * unit * math.sin(math.pi * math.clamp(q / 0.2, 0, 1))
					roll += 70 * u * u * (if ex > 0.5 then 1 elseif i % 2 == 0 then 0.4 else -0.4)
					im.Visible = u < 1.15
				elseif not flies then
					-- they draw together for a moment; then, from the middle outward, each is pushed aside and grows past the lens
					local u = math.max(0, (q - 0.06 - 0.2 * math.min(1, r / unit)) / 0.66)
					away = (off + r) * u ^ 1.8 - 0.05 * unit * math.sin(math.pi * math.clamp(q / 0.2, 0, 1))
					grow = 1 + 0.9 * u * u
					squash = -0.12 * math.min(1, u * 3)
					roll += 20 * u * (if i % 2 == 0 then 1 else -1)
					round = if how == 3 then 1.5 * u else 0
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
			local sway = if calm then 0.4 else 1
			hx += 0.05 * sway * unit * math.sin(t * 1.1 + i * 1.9)
			hy += 0.065 * sway * unit * math.sin(t * 1.5 + i * 2.7)
			roll += 7 * sway * math.sin(t * 1.2 + i * 1.3)
			grow *= 1 + 0.045 * sway * math.sin(t * 1.7 + i)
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
			im.ImageColor3 = if kind == "mid" then middle elseif kind == "streak" or kind == "feather" then WHITE else near
		end
	end
end

local function step(dt: number)
	clock += dt
	tail += dt
	if now >= 1 then
		flown += dt
	end
	lit = lit:Lerp(light, math.min(1, dt * 5)) -- the light changes behind the closed wall, not at once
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
		if now <= 0.001 then
			lit, flown = light, 0
			turns += 1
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
	local s = seconds or 0.55
	State.PlaySfx("WhooshBig", { Land = 0.75 * s, Volume = 0.34 })
	task.delay(0.72 * s, State.PlaySfx, "CloudHit", { Volume = 0.4 }) -- the heaps meet
	go(1, s)
end

function CloudCover.Open(seconds: number?)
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
	for _, name in { "cover_wall", "cover_tear_l", "cover_tear_r", "cover_a", "cover_b", "cover_c", "cover_mid", "cover_bits", "cover_shade", "vfx_vortex", "vfx_speedline", "ui_rays" } do
		local im = picture(keep, name, 1)
		im.Position, im.Size, im.ImageTransparency = UDim2.fromScale(0.001, 0.001), UDim2.fromScale(0.002, 0.002), 0.98
		pcall(function()
			game:GetService("ContentProvider"):PreloadAsync({ im })
		end)
	end
end)

return CloudCover
