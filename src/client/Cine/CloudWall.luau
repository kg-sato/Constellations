--!nocheck
-- Cine/CloudWall (2026-12-22): a wall of cloud that the flight's films fly through (TakeoffFilm, OpeningFilm). It closes ahead of
-- him, hides a change of place or light behind it, and is torn open in a ring where he comes through. It is made of 44
-- lumps that reach into one another, each a cloud of soft cubes on every side, so a torn rim is cubes too (tools/art/film_clouds.py wall()), with the light of the screen's clouds baked
-- into its colours (UI/CloudCover), and a lamp on the side he comes out on throws light along them. Built once and kept.
--   CloudWall.Build()                   ahead of time (some 50 parts, 63 000 triangles)
--   CloudWall.Tint(color, light?)       the clouds' colour and the lamp's
--   CloudWall.Move(frame, t, gather, open?, hx?, hy?, fat?, bits?)   shows it in `frame` (X right, Y up, the look = the way through it):
--       gather 0..1 = the lumps rushing in; open = seconds since it was punched at (hx, hy), nil = shut; fat = the wall's size;
--       bits = small ones are thrown on ahead: { the lens, him }, for they keep off the line between the two
--   CloudWall.Hide()
--   CloudWall.Skin(part)                lays small soft cubes over a great cloud's faces (its lumps, Sea, SeaFar): FilmSets.CloudTile, a picture that tiles
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local CutsceneArt = require(script.Parent.Parent:WaitForChild("Pets"):WaitForChild("CutsceneArt"))

local CloudWall = {}

local V = Vector3.new
local BITS = 9
local POWER = 2.3 -- the lamp's brightness; it is gone soon after the punch, or he burns out white as he passes it
local AWAY = CFrame.new(0, -4000, 0)
local WHITE = Color3.new(1, 1, 1)

local folder, lamp, glow = nil, nil, nil
local parts, cfs, list = {}, {}, {} -- list[i] = the cloud of parts[i]
local size, tint = 1, WHITE

local function smooth(u)
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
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
	lamp = Instance.new("Part")
	lamp.Name, lamp.Size, lamp.Transparency = "WallLamp", Vector3.one, 1
	lamp.Anchored, lamp.CanCollide, lamp.CanTouch, lamp.CanQuery, lamp.CastShadow = true, false, false, false, false
	glow = Instance.new("PointLight")
	glow.Range, glow.Brightness, glow.Shadows = 60, 0, false
	glow.Parent, lamp.Parent = lamp, folder
	local n = 0
	local function draw(a, b) -- an even spread, the same wall every time
		n += 1
		return a + (b - a) * (n * 0.7548776662466927 % 1)
	end
	local function add(name, k, at, bit)
		local p = FlightFilm.Cloud(name, k, AWAY, tint)
		if not p then
			return false
		end
		p.Name, p.Parent = "WallCloud", folder
		CloudWall.Skin(p)
		local r = math.max(math.sqrt(at.X * at.X + at.Y * at.Y), 1)
		table.insert(parts, p)
		table.insert(cfs, AWAY)
		table.insert(list, { at = at, r = r, Size = p.Size, Spin = draw(-1, 1), Late = 0.3 * math.clamp(1 - r / 170, 0, 1), Fast = draw(70, 150), Bit = bit })
		return true
	end
	repeat
		local name = string.format("T%02d", #list + 1)
		local _, at = CutsceneArt.FilmCloud(name)
	until not add(name, 1, at, false)
	for _ = 1, BITS do
		local a, r = draw(0, 2 * math.pi), draw(3, 9)
		add("T05", draw(0.12, 0.23), V(math.cos(a) * r, math.sin(a) * r, -4), true) -- a lump made small: one of these comes close to the lens, and it was a bare block there
	end
end

function CloudWall.Tint(color, light)
	CloudWall.Build()
	glow.Color = light or color
	if color ~= tint then
		tint = color
		for _, p in parts do
			p.Color = color
		end
	end
end

local ROOM = 9 -- studs
local function aside(p, eye, him)
	local d = him - eye
	local off = p - eye - d * math.clamp((p - eye):Dot(d) / math.max(d:Dot(d), 1), 0, 1)
	local m = off.Magnitude
	return if m >= ROOM then p elseif m < 0.01 then p + Vector3.yAxis * ROOM else p + off * (ROOM / m - 1)
end

-- how far the wall is pushed apart `far` studs from where he came through it
local function shove(far, open)
	return (44 * math.exp(-far / 36) + 6) * (1 - math.exp(-open * 5)) + 8 * open
end

function CloudWall.Move(frame, t, gather, open, hx, hy, fat, bits)
	CloudWall.Build()
	hx, hy, fat = hx or 0, hy or 0, fat or 1
	if fat ~= size then
		size = fat
		for i, c in list do
			parts[i].Size = c.Size * fat
		end
	end
	open = open and math.max(open, 0)
	if folder.Parent == nil then
		folder.Parent = FlightFilm.Room()
	end
	local way = frame.Rotation
	for i, c in list do
		if c.Bit and not bits then
			cfs[i] = AWAY
			continue
		end
		local x, y, z, spin = c.at.X * fat, c.at.Y * fat, c.at.Z * fat, 0
		if gather < 1 then -- in from all round, the outer ones first: apart in the same measure, so none runs into its neighbour
			local u = 1 - math.clamp((gather - c.Late) / (1 - c.Late), 0, 1)
			local k = 1 + 1.7 * u * u * u
			x, y = x * k, y * k - 26 * u * u * u
		end
		if open then
			if c.Bit then
				x, y, z = hx + x * (1 + open * 3.2), hy + y * (1 + open * 3.2), z - c.Fast * open
				spin = c.Spin * open * 5
			else
				local dx, dy = x - hx, y - hy
				local d = math.max(math.sqrt(dx * dx + dy * dy), 1)
				local push, e = shove(d, open), 1 - math.exp(-open * 5)
				x, y, z = x + dx / d * push, y + dy / d * push, z - 40 * math.exp(-d / 30) * e
				spin = c.Spin * 0.8 * e * math.exp(-d / 60)
			end
		elseif c.Bit then
			x, y = x * 0.7, y * 0.7
		end
		y += math.sin(t * 1.3) * 0.8
		local p = frame * V(x, y, z)
		if c.Bit then
			p = aside(p, bits[1], bits[2])
		end
		cfs[i] = CFrame.new(p) * way * CFrame.Angles(spin * 0.6, spin, spin * 0.4)
	end
	workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
	lamp.CFrame = frame * CFrame.new(hx + 11, hy + 13, -16)
	glow.Brightness = POWER * smooth(gather) * (1 - smooth((open or 0) / 0.4))
end

function CloudWall.Hide()
	if folder and folder.Parent then
		folder.Parent = nil
	end
end

return CloudWall
