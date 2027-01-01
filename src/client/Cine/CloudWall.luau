--!nocheck
-- Cine/CloudWall (2026-12-22): a bank of cloud that the flight's films fly through (TakeoffFilm, OpeningFilm). It gathers ahead of him and is
-- torn open in a ring where he comes through. Since 2027-01-01 it is no wall of lumps any more (owner: clouds "feel too solid / opaque", "cracks in
-- them"; 63 000 triangles of small cubes were a stone wall behind him): a few large soft heaps, the pictures of the screen's clouds (UI/CloudCover,
-- tools/art/ui_block_clouds.py), which always look at the lens, stand in three depths with sky between them: pale ones far behind, whole ones in the
-- middle, and close ones out of focus. They have the light of the place in their colour, warmer where he comes out. Built once and kept.
--   CloudWall.Build()                   ahead of time (37 pictures)
--   CloudWall.Tint(color, light?)       the clouds' colour and that of the light he comes out into
--   CloudWall.Move(frame, t, gather, open?, hx?, hy?, fat?, bits?)   shows it in `frame` (X right, Y up, the look = the way through it):
--       gather 0..1 = the heaps rushing in; open = seconds since it was punched at (hx, hy), nil = shut; fat = the bank's size;
--       bits = small puffs are thrown on ahead: { the lens, him }, for they keep off the line between the two
--   CloudWall.Hide()
--   CloudWall.Puff(pic, wide, color, parent) -> { P = its place, a part, Im, Wide, Size = fn(k) }   one soft heap by itself, `wide` studs across; pic 1 to 3, or 4, 5
--                                       = out of focus; below 0 = mirrored. Its light is its colour: no lamp or evening makes bricks of it
--   CloudWall.Skin(part)                lays small soft cubes over a great cloud's faces (its lumps, Sea, SeaFar): FilmSets.CloudTile, a picture that tiles
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))

local CloudWall = {}

local V = Vector3.new
local BITS = 9
local AWAY = CFrame.new(0, -4000, 0)
local WHITE = Color3.new(1, 1, 1)
local LIGHT = 1.35 -- what the films' dark grades take away from a picture, it has more
local PALE = Color3.fromRGB(150, 190, 250) -- the air between him and the far ones

-- { picture, x, y, width, height of it in the file }; 4 and 5 = the two out of focus
local PIC = { { "cover_a", 0, 0, 1024, 768 }, { "cover_b", 0, 0, 768, 1024 }, { "cover_c", 0, 0, 1024, 512 }, { "cover_soft", 0, 0, 512, 512 }, { "cover_soft", 512, 0, 512, 512 } }
-- the three depths: { how many, studs before the middle (toward him), how far they reach, size in the middle, size at the rim, how see-through, how pale, pictures }
local DEPTHS = {
	{ 9, -36, 150, 92, 122, 0.3, 0.6, { 3, 4, 1, 5 } },
	{ 13, 0, 138, 52, 104, 0.04, 0.12, { 1, 3, 2 } },
	{ 6, 22, 150, 96, 136, 0.34, 0, { 5, 4 } },
}

local folder = nil
local parts, cfs, list = {}, {}, {} -- list[i] = the cloud of parts[i]
local size, tint, glow = 1, WHITE, WHITE

local function smooth(u)
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end

function CloudWall.Puff(pic, wide, color, parent)
	local o = PIC[math.abs(pic)]
	local tall = wide * o[5] / o[4]
	local p, g, im = Instance.new("Part"), Instance.new("BillboardGui"), Instance.new("ImageLabel")
	p.Size, p.Transparency, p.CFrame = Vector3.one * 0.05, 1, AWAY
	p.Name, g.Name = "CloudPuff", "CloudPuff" -- (FlightFilm hides the world's other pictures, which are signs)
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	g.LightInfluence, g.Brightness, g.ClipsDescendants, g.Active, g.Size = 0, LIGHT, false, false, UDim2.fromScale(wide, tall)
	im.BackgroundTransparency, im.Image, im.Size, im.ImageColor3 = 1, UITheme.asset(o[1]) or "", UDim2.fromScale(1, 1), color
	im.ImageRectOffset, im.ImageRectSize = Vector2.new(o[2] + (if pic < 0 then o[4] else 0), o[3]), Vector2.new(if pic < 0 then -o[4] else o[4], o[5])
	im.Parent, g.Parent, p.Parent = g, p, parent
	return { P = p, Im = im, Wide = wide, Size = function(k)
		g.Size = UDim2.fromScale(wide * k, tall * k)
	end }
end

function CloudWall.Skin(p)
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local skin = assets and assets:FindFirstChild("FilmSets") and assets.FilmSets:FindFirstChild("CloudTile")
	if skin and p then
		skin:Clone().Parent = p
	end
	return p
end

function CloudWall.Build()
	if folder then
		return
	end
	folder = Instance.new("Folder")
	folder.Name = "CloudWall"
	local n = 0
	local function draw(a, b) -- an even spread, the same bank every time
		n += 1
		return a + (b - a) * (n * 0.7548776662466927 % 1)
	end
	local function add(c, at)
		c.at, c.Spin, c.Late, c.Fast = at, draw(-1, 1), 0.3 * math.clamp(1 - math.sqrt(at.X * at.X + at.Y * at.Y) / 170, 0, 1), draw(70, 150)
		table.insert(parts, c.P)
		table.insert(cfs, AWAY)
		table.insert(list, c)
	end
	for d, o in DEPTHS do
		for i = 1, o[1] do -- as the seeds of a sunflower lie: no rows, no two at one place
			local u, a = math.sqrt((i - 0.4) / o[1]), 2.39996 * i + 1.3 * d
			local c = CloudWall.Puff(o[8][(i - 1) % #o[8] + 1] * (if i % 2 == 0 then -1 else 1), (o[4] + (o[5] - o[4]) * u) * draw(0.9, 1.1), tint, folder)
			c.Im.Rotation, c.Clear, c.Pale = draw(-9, 9), o[6], o[7]
			add(c, V(1.15 * o[3] * u * math.cos(a), 0.85 * o[3] * u * math.sin(a), o[2] + draw(-7, 7)))
		end
	end
	for i = 1, BITS do
		local a, r = draw(0, 2 * math.pi), draw(3, 9)
		local c = CloudWall.Puff(1 + i % 3, draw(5, 10), tint, folder)
		c.Bit, c.Clear, c.Pale = true, draw(0.05, 0.4), 0
		add(c, V(math.cos(a) * r, math.sin(a) * r, -4))
	end
end

function CloudWall.Tint(color, light)
	CloudWall.Build()
	tint, glow = color, light or color
end

local ROOM = 9 -- studs
local function beside(p, eye, him) -- from the line between the lens and him to there
	local d = him - eye
	return p - eye - d * math.clamp((p - eye):Dot(d) / math.max(d:Dot(d), 1), 0, 1)
end
local function aside(p, eye, him)
	local off = beside(p, eye, him)
	local m = off.Magnitude
	return if m >= ROOM then p elseif m < 0.01 then p + Vector3.yAxis * ROOM else p + off * (ROOM / m - 1)
end

-- how far the bank is pushed apart `far` studs from where he came through it
local function shove(far, open)
	return (44 * math.exp(-far / 36) + 6) * (1 - math.exp(-open * 5)) + 8 * open
end

function CloudWall.Move(frame, t, gather, open, hx, hy, fat, bits)
	CloudWall.Build()
	hx, hy, fat = hx or 0, hy or 0, fat or 1
	local fresh = folder.Parent == nil
	if fat ~= size or fresh then
		size = fat
		for _, c in list do
			c.Size(fat)
		end
	end
	open = open and math.max(open, 0)
	if fresh then
		folder.Parent = FlightFilm.Room()
	end
	local eye = workspace.CurrentCamera.CFrame.Position
	for i, c in list do
		if c.Bit and not bits then
			cfs[i] = AWAY
			continue
		end
		local x, y, z = c.at.X * fat, c.at.Y * fat, c.at.Z * fat
		local there = 1
		if gather < 1 then -- in from all round, the outer ones first: apart in the same measure, so none runs into its neighbour
			local u = 1 - math.clamp((gather - c.Late) / (1 - c.Late), 0, 1)
			local k = 1 + 1.7 * u * u * u
			x, y = x * k, y * k - 26 * u * u * u
			there = smooth((1 - u) * 2)
		end
		local dx, dy = x - hx, y - hy
		local d = math.max(math.sqrt(dx * dx + dy * dy), 1)
		if open then
			if c.Bit then
				x, y, z = hx + x * (1 + open * 3.2), hy + y * (1 + open * 3.2), z - c.Fast * open
				c.Im.Rotation = c.Spin * open * 90
			else
				local push, e = shove(d, open), 1 - math.exp(-open * 5)
				x, y, z = x + dx / d * push, y + dy / d * push, z - 40 * math.exp(-d / 30) * e
				there *= 1 - 0.85 * smooth(open / 0.5) * math.exp(-d / 40) -- those he burst through come apart
			end
		elseif c.Bit then
			x, y = x * 0.7, y * 0.7
		end
		y += math.sin(t * 1.3 + (if c.Bit then 0 else i)) * 0.8
		local p = frame * V(x, y, z)
		if c.Bit then
			p = aside(p, bits[1], bits[2])
		elseif bits then -- and a heap that comes between them thins out
			there *= 0.12 + 0.88 * smooth((beside(p, bits[1], bits[2]).Magnitude / (c.Wide * fat) - 0.12) / 0.4)
		end
		local near = smooth(((p - eye).Magnitude - 8) / (if c.Bit then 10 else 34)) -- one that the lens goes through fades before it: it would fill the picture
		c.Im.ImageTransparency = 1 - (1 - c.Clear) * there * near
		c.Im.ImageColor3 = tint:Lerp(tint:Lerp(PALE, 0.7), c.Pale):Lerp(glow, 0.5 * math.exp(-d / 46) * smooth(gather))
		cfs[i] = CFrame.new(p)
	end
	workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
end

function CloudWall.Hide()
	if folder and folder.Parent then
		folder.Parent = nil
	end
end

return CloudWall
