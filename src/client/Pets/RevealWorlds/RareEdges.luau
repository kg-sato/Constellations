--!nocheck
-- RareEdges (2026-12-26, owner: "The top bottom and top feather thing for a sacred doesnt look the best, make sure that if anything covers the
-- screen, its animatred and high quality"): what grows out of the film's two black bars in the nine rare worlds. Every feather, flame, gear and
-- crystal is a piece of its own that comes up from behind the bar, one after another from the middle outwards, and then moves by itself.
-- The pieces are rendered by tools/art/edge_pieces.py (RareEdgeArt says where each lies on its world's picture); RareWorldKit calls this.
--   local rim = Edges.New(gui with the bars Top and Bottom, "Sacred", its picture, calm)
--   rim.Grow(u, along, color)   every frame: u = 0 not there, 1 all of it, more = a surge; along = how far it has run sideways, in strips
--   rim.Low = true              the lower one ducks, for the cards of several pets
--   rim.Holders                 the frames that hold it, to destroy
-- Everything is laid out for the lower bar; the upper one shows the same turned by half a circle, so the two run against each other.
local Art = require(script.Parent:WaitForChild("RareEdgeArt")) :: any

local Edges = {}
local HOLD = 0.5 -- how far into the picture a holder reaches, of the screen's height
local BAR = 0.06 -- RevealUI's letterbox bars, of the screen's height
-- 2026-12-26 (owner: "The overlay takes a little too much length of the video so please make it less tall"): every row this much lower than
-- its h below, with this many more pieces across, so no gaps open between them
local LOW, MORE = 0.6, 1.35
local STRIP = 0.416 -- how far `along` = 1 goes, of the screen's height
local sin, cos, abs, max, min, floor = math.sin, math.cos, math.abs, math.max, math.min, math.floor

local function rnd(i: number): number -- the same number for the same i, 0 .. 1
	local x = sin(i * 12.9898 + 4.1) * 43758.5453
	return x - floor(x)
end

local function step(t: number, p: number): number -- jumps to a new value every p seconds, -1 .. 1
	return rnd(floor(t / p)) * 2 - 1
end

-- A row: a = its pieces in turn, n = how many across a 16:9 screen, h = height of the tallest piece, of the screen's height, z = its layer,
-- sit = how much of it stays behind the bar, foot = it turns about its foot (else about its middle), mid = how tall it is in the middle of the
-- screen against the corners (the pet and the words stand there), fan = degrees it leans outwards at the corners, lean = and on its whole half, slim = narrower than its picture, run = how much of
-- `along` it goes along with, drift = strips a second it goes by itself, loose = left out on weak phones,
-- move(t, i, x) -> turn, across (of its height), up (of its height), wide, tall, see-through, light (0 .. 1); x = -1 .. 1 across the screen
local ROWS: { [string]: { any } } = {}

-- wings: a breath of wind runs through the feathers from the middle to the corners
local function plume(deg: number, late: number)
	return function(t, i, x)
		local wind = sin(t * 1.5 - abs(x) * 3.4 - late)
		return (deg * wind + deg * 0.35 * sin(t * 3.1 + i * 1.7)) * (if x < 0 then -1 else 1), 0, 0.03 * wind, 1 - 0.03 * wind, 1 + 0.04 * wind
	end
end
-- two spread wings lie along each bar, their shoulders in the middle: long flight feathers, a second row over them, short golden ones on top
ROWS.Sacred = {
	{ a = { "long3", "long1" }, n = 26, h = 0.36, z = 1, sit = 0.06, foot = true, mid = 0.6, lean = 58, fan = -16, slim = 0.5, run = 0, move = plume(2.6, 0) },
	{ a = { "long1", "long3" }, n = 30, h = 0.22, z = 2, sit = 0.06, foot = true, mid = 0.7, lean = 54, fan = -14, slim = 0.62, run = 0, half = true, move = plume(3, 0.4) },
	{ a = { "short1", "short2" }, n = 34, h = 0.115, z = 3, sit = 0.1, foot = true, mid = 0.8, lean = 46, fan = -12, slim = 0.8, run = 0, move = plume(3.4, 0.8) },
	{ a = { "down1", "down2" }, n = 6, h = 0.035, z = 4, sit = 0, mid = 1, fan = 0, run = 1, drift = 0.03, loose = true, move = function(t, i)
		local q = (t / (6 + 2 * rnd(i)) + rnd(i + 5)) % 1
		return 50 * sin(t * 0.9 + i * 2), 0.8 * sin(t * 1.1 + i), 1.6 + 3.4 * q, 1, 1, 1 - min(1, 5 * q, 3 * (1 - q))
	end },
}

local function fire(fast: number)
	return function(t, i, x)
		local a, b = sin(t * fast + i * 2.4), sin(t * fast * 1.7 + i * 4.1)
		return 5 * sin(t * fast * 0.6 + i + x * 4), 0, 0, 1 - 0.08 * a, 1 + 0.16 * a + 0.09 * b, 0, 0.92 + 0.08 * b
	end
end
local function spark(high: number)
	return function(t, i)
		local q = (t / (1.6 + 1.2 * rnd(i)) + rnd(i + 5)) % 1
		return 90 * q, 0.7 * sin(t * 2.2 + i * 2), 0.5 + high * q, 1 - 0.5 * q, 1 - 0.5 * q, 1 - min(1, 6 * q, 2.4 * (1 - q))
	end
end
ROWS.Divine = {
	{ a = { "flame1", "flame2", "flame3", "flame4" }, n = 17, h = 0.2, z = 1, sit = 0.12, foot = true, mid = 0.6, fan = 10, run = 0.5, move = fire(6.5) },
	{ a = { "low1", "low2" }, n = 17, h = 0.1, z = 2, sit = 0.2, foot = true, mid = 0.8, fan = 0, run = 1, move = fire(8) },
	{ a = { "ember1", "ember2" }, n = 9, h = 0.022, z = 3, sit = 0, mid = 1, fan = 0, run = 1, loose = true, move = spark(8) },
}

-- the moon goes through its phases along the edge, over a sea of night clouds; the stars between them twinkle
ROWS.Celestial = {
	{ a = { "star1" }, n = 8, h = 0.04, z = 1, sit = 0, mid = 1, fan = 0, run = 0.3, loose = true, move = function(t, i)
		local w = 0.5 + 0.5 * sin(t * 2.3 + i * 2.1)
		return 12 * sin(t * 0.7 + i), 0, 2.4 + 1.6 * rnd(i), 0.6 + 0.4 * w, 0.6 + 0.4 * w, 0.75 - 0.75 * w
	end },
	{ a = { "moon1", "moon2", "moon3", "moon4", "moon5", "moon3" }, n = 10, h = 0.115, z = 2, sit = -0.02, mid = 0.7, fan = 14, run = 1, move = function(t, i, x)
		return 7 * sin(t * 0.8 + i), 0, 0.08 * sin(t * 1.1 + i * 1.3 + x * 3), 1, 1
	end },
	{ a = { "bank1", "bank2", "bank3" }, n = 12, h = 0.1, z = 3, sit = 0.18, foot = true, mid = 0.8, fan = 0, run = -0.35, drift = 0.02, move = function(t, i)
		return 0, 0, 0.05 * sin(t * 0.9 + i * 2), 1 + 0.02 * sin(t * 1.3 + i), 1 + 0.03 * sin(t * 1.1 + i * 2)
	end },
}

-- clockwork: neighbours turn against each other, in ticks with a small recoil
local function tick(t: number, p: number): number
	local q = t / p
	local n, k = floor(q), min(1, (q % 1) * p / 0.34)
	return n + 1 - (1 - k) * (1 - k) * cos(k * 9)
end
local function cog(deg: number, p: number)
	return function(t, i)
		return (if i % 2 == 0 then 1 else -1) * deg * tick(t, p) + 11 * (i % 2), 0, 0, 1, 1
	end
end
ROWS.Eternal = {
	{ a = { "gear1" }, n = 6, h = 0.24, z = 1, sit = 0.42, mid = 0.72, fan = 0, run = 1, roll = 1, move = cog(15, 1) },
	{ a = { "hand1" }, n = 6, h = 0.15, z = 2, sit = 0.05, foot = true, mid = 0.8, fan = 0, run = 1, half = true, loose = true, move = function(t, i)
		return (if i % 2 == 0 then 1 else -1) * (-39 + 6 * (tick(t, 1) % 14)), 0, 0, 1, 1
	end },
	{ a = { "gear2", "gear3" }, n = 8, h = 0.135, z = 3, sit = 0.44, mid = 0.8, fan = 0, run = 1, roll = 1, move = cog(-24, 1) },
}

local function tumble(speed: number, bob: number)
	return function(t, i)
		return t * speed * (0.5 + rnd(i)) * (if rnd(i + 3) < 0.5 then -1 else 1) + 360 * rnd(i + 9), 0, bob * sin(t * (0.7 + 0.5 * rnd(i + 2)) + i * 2), 1, 1
	end
end
ROWS.Cosmic = {
	{ a = { "star1" }, n = 7, h = 0.045, z = 1, sit = 0, mid = 1, fan = 0, run = 0.2, loose = true, move = function(t, i)
		local w = 0.5 + 0.5 * sin(t * 2.6 + i * 2.1)
		return 20 * sin(t * 0.6 + i), 0, 2 + 2 * rnd(i), 0.6 + 0.4 * w, 0.6 + 0.4 * w, 0.75 - 0.75 * w
	end },
	{ a = { "rock1", "rock2", "rock3", "rock4" }, n = 11, h = 0.13, z = 2, sit = 0.2, mid = 0.7, fan = 0, run = 0.7, vary = 0.35, move = tumble(16, 0.07) },
	{ a = { "bit1", "bit2", "bit3" }, n = 10, h = 0.045, z = 3, sit = -0.8, mid = 0.8, fan = 0, run = 1.5, vary = 0.4, move = tumble(60, 0.5) },
}

-- a wave of light runs through the crystals and lifts them as it passes
ROWS.Supreme = {
	{ a = { "gem1", "gem3", "gem5", "gem7", "gem2", "gem4", "gem6", "gem8" }, n = 20, h = 0.2, z = 1, sit = 0.12, foot = true, mid = 0.6, fan = 24, run = 1, move = function(t, i, x)
		local w = max(0, sin(t * 1.6 - x * 4)) ^ 3
		return 1.5 * sin(t * 0.9 + i), 0, 0.06 * w, 1, 1 + 0.05 * w, 0, 0.74 + 0.26 * w
	end },
	{ a = { "gem6", "gem1", "gem4", "gem8", "gem3", "gem7", "gem2", "gem5" }, n = 25, h = 0.12, z = 2, sit = 0.14, foot = true, mid = 0.8, fan = 32, run = 1, vary = 0.25, move = function(t, i, x)
		local w = max(0, sin(t * 1.6 - x * 4 - 0.6)) ^ 3
		return 2 * sin(t * 1.1 + i), 0, 0.08 * w, 1, 1 + 0.06 * w, 0, 0.8 + 0.2 * w
	end },
}

-- broken glass that never holds still: it shivers, and now and then one blade shoots out
ROWS.Secret = {
	{ a = { "shard1", "shard2", "shard3", "shard4", "shard5" }, n = 19, h = 0.2, z = 1, sit = 0.12, foot = true, mid = 0.58, fan = 20, run = 1, vary = 0.2, move = function(t, i)
		local q = (t / (2.6 + 2 * rnd(i)) + rnd(i + 4)) % 1
		local stab = max(0, 1 - q * 5) ^ 2
		return 0.8 * step(t + i, 0.07), 0, 0.16 * stab, 1, 1 + 0.16 * stab, 0, 0.8 + 0.2 * max(stab, 0.5 + 0.5 * sin(t * 2 + i))
	end },
	{ a = { "shard4", "shard2", "shard5", "shard1", "shard3" }, n = 25, h = 0.12, z = 2, sit = 0.14, foot = true, mid = 0.7, fan = 30, run = 1, vary = 0.3, move = function(t, i)
		return 1.2 * step(t + i * 3, 0.09), 0, 0, 1, 1
	end },
	{ a = { "chip1", "chip2" }, n = 9, h = 0.03, z = 3, sit = -1.6, mid = 1, fan = 0, run = 1, vary = 0.4, loose = true, move = tumble(110, 1.4) },
}

local function bank(way: number)
	return function(t, i)
		return 0, 0.05 * way * sin(t * 0.7 + i), 0.05 * sin(t * 0.9 + i * 2), 1 + 0.02 * sin(t * 1.2 + i), 1 + 0.03 * sin(t + i * 2)
	end
end
ROWS.Ascended = {
	{ a = { "cloud2", "cloud3", "cloud1" }, n = 9, h = 0.15, z = 1, sit = 0.2, foot = true, mid = 0.66, fan = 0, run = 1, drift = 0.02, move = bank(1) },
	{ a = { "step1", "step2" }, n = 6, h = 0.05, z = 2, sit = -1.1, mid = 0.8, fan = 0, run = 0.5, move = function(t, i)
		return 3 * sin(t * 0.8 + i * 2), 0, 0.3 * sin(t * 1.1 + i * 1.7), 1, 1
	end },
	{ a = { "cloud1", "cloud2", "cloud3" }, n = 13, h = 0.1, z = 3, sit = 0.18, foot = true, mid = 0.78, fan = 0, run = -1, drift = -0.03, move = bank(-1) },
}

-- the columns work like slow pistons over the glow of the fire below
local function piston(p: number, far: number)
	return function(t, i)
		local q = sin(t * p + i * 2.4)
		return 0, 0, far * q * abs(q) ^ 0.4, 1, 1, 0, 0.88 + 0.12 * sin(t * 2.3 + i)
	end
end
ROWS.Primordial = {
	{ a = { "glow1" }, n = 7, h = 0.24, z = 1, sit = 0.5, mid = 0.8, fan = 0, run = 0, move = function(t, i)
		local w = 0.5 + 0.5 * sin(t * 1.8 + i * 2)
		return 0, 0, 0, 1.4, 1 + 0.12 * w, 0.45 - 0.25 * w
	end },
	{ a = { "pillar1", "pillar2", "pillar3", "pillar4", "pillar5" }, n = 19, h = 0.2, z = 2, sit = 0.2, foot = true, mid = 0.6, fan = 0, run = 1, move = piston(1.1, 0.12) },
	{ a = { "pillar4", "pillar2", "pillar5", "pillar1", "pillar3" }, n = 24, h = 0.12, z = 3, sit = 0.24, foot = true, mid = 0.7, fan = 0, run = 1, move = piston(1.5, 0.15) },
	{ a = { "ember1" }, n = 9, h = 0.02, z = 4, sit = 0, mid = 1, fan = 0, run = 1, loose = true, move = spark(9) },
}

function Edges.New(gui: any, world: string, picture: string, calm: boolean?, weak: boolean?): any
	local rows, art = ROWS[world], Art[world]
	local rim: any = { Holders = {} }
	local pieces: { any } = {}
	local view = gui.AbsoluteSize
	for side, name in { "Top", "Bottom" } do
		local bar = gui:FindFirstChild(name)
		if not (bar and rows and art) then
			continue
		end
		local hold = Instance.new("Frame")
		hold.Name = "WorldRim"
		hold.BackgroundTransparency = 1
		hold.AnchorPoint = Vector2.new(0.5, if side == 1 then 0 else 1)
		hold:SetAttribute("AnchorReason", "grows out of the letterbox bar's inner edge")
		hold.Position = UDim2.fromScale(0.5, if side == 1 then 1 else 0)
		hold.Size = UDim2.fromScale(1, HOLD / BAR)
		hold.Visible = false
		hold.Parent = bar
		table.insert(rim.Holders, hold)
		-- the bar once more, over the feet of the pieces (a frame that clips let them through on a phone); the skip sign lies over it
		local lid = Instance.new("Frame")
		lid.Name = "WorldRimLid"
		lid.BackgroundColor3 = Color3.new(0, 0, 0)
		lid.BorderSizePixel = 0
		lid.Size = UDim2.fromScale(1, 1)
		lid.ZIndex = 2
		lid.Parent = bar
		table.insert(rim.Holders, lid)
		for r, row in rows do
			if row.loose and weak then
				continue
			end
			local tall = 0
			for _, a in row.a do
				tall = max(tall, art[a][4])
			end
			local across = if row.loose then row.n else math.ceil(row.n * MORE)
			local gap = 16 / 9 / across -- from one piece to the next, of the screen's height
			local n = max(across, math.ceil(view.X / max(view.Y, 1) / gap)) + 2
			for i = 1, n do
				local box = art[row.a[(i - 1) % #row.a + 1]]
				local im = Instance.new("ImageLabel")
				im.Name = row.a[(i - 1) % #row.a + 1]
				im.BackgroundTransparency = 1
				im.Image = picture
				local left = row.lean and i <= n / 2 -- a left wing's feathers are a right one's, mirrored
				im.ImageRectOffset, im.ImageRectSize = Vector2.new(if left then box[1] + box[3] else box[1], box[2]), Vector2.new(if left then -box[3] else box[3], box[4])
				im.AnchorPoint = Vector2.new(0.5, 0.5)
				im.ZIndex = if row.lean then row.z * 100 - floor(abs(i - (n + 1) / 2)) else row.z * 100 + i % 2 -- on a wing every feather lies over the next one outwards
				im.Parent = hold
				local size = row.h * (if row.loose then 0.8 else LOW) * box[4] / tall * (1 + (row.vary or 0) * (rnd(i + r * 31) * 2 - 1))
				table.insert(pieces, { im = im, row = row, i = i + r * 31, side = side, h = size, w = size * box[3] / box[4] * (row.slim or 1), at = (i - 0.5 + (if row.half then 0.5 else 0)) * gap, all = n * gap })
			end
		end
	end

	local ducked, last = 0, os.clock()
	function rim.Grow(u: number, along: number, color: Color3?)
		local t = os.clock()
		ducked = if rim.Low then min(1, ducked + (t - last) * 3) else 0
		last = t
		if calm then
			u, along, t = min(u, 0.9), 0, 3
		end
		local on = u > 0.02
		for _, hold in rim.Holders do
			hold.Visible = on
		end
		if not on then
			return
		end
		local screen = gui.AbsoluteSize
		local wide = screen.X / max(screen.Y, 1) -- all lengths here are of the screen's height
		local tint = color or Color3.new(1, 1, 1)
		for _, p in pieces do
			local row, im = p.row, p.im
			-- the row is longer than the screen is wide and comes round again out of sight
			local slide = (along * row.run + t * (row.drift or 0)) * STRIP
			local x = (p.at + slide) % p.all - (p.all - wide) / 2
			local out = (x / wide - 0.5) * 2
			local far = min(1, abs(out))
			local wait = 0.7 * far + 0.3 * rnd(p.i + 11) -- the middle is up first, a surge reaches the corners most
			local g = u - wait * (1 - min(u, 1))
			im.Visible = g > 0.01
			if g <= 0.01 then
				continue
			end
			local turn, dx, up, sx, sy, clear, light = row.move(t, p.i, out)
			local k = (row.mid + (1 - row.mid) * far ^ 1.6) * (1 + 0.5 * max(0, g - 1)) * (if row.lean then 0.6 + 0.4 * min(1, far * 4) else 1)
			if p.side == 2 then
				k *= 1 - 0.8 * ducked * (2 - ducked)
			end
			local h, w = p.h * k * sy, p.w * (if row.foot then k ^ 0.5 else k) * sx -- in the middle they get shorter, not thin: no gaps between them
			turn += (row.lean or 0) * max(-1, min(1, out * 4)) + row.fan * out + (if row.roll then math.deg(slide / max(p.h * k / 2, 0.01)) else 0)
			local rise = min(1, g)
			local foot = (rise * (up - row.sit) - 1.15 * (1 - rise)) * p.h * k -- its lower end over the bar's edge; below 0 the bar hides it
			local a = math.rad(turn)
			local cx, cy = x + dx * p.h * k, foot + h / 2
			if row.foot then
				cx += sin(a) * h / 2
				cy = foot + cos(a) * h / 2
			end
			if p.side == 1 then
				cx, cy, turn = wide - cx, HOLD - cy, turn + 180
			end
			im.Position = UDim2.fromScale(cx / wide, 1 - cy / HOLD)
			im.Size = UDim2.fromScale(w / wide, h / HOLD)
			im.Rotation = turn
			im.ImageTransparency = clear or 0
			local l = light or 1
			im.ImageColor3 = Color3.new(tint.R * l, tint.G * l, tint.B * l)
		end
	end
	return rim
end

return Edges
