--!nocheck
-- Cine/CloudWall (2026-12-22): a wall of sculpted cloud, the fall film's own (CutsceneArt.FilmCloud), that the flight's films fly through
-- (TakeoffFilm, OpeningFilm). It closes ahead of him, hides a change of place or light behind it, and is torn open in a ring where he
-- comes through. Soft clouds lie between its bulges and rush past the lens inside it, a haze takes the hardness off its faces, and a
-- lamp on the side he comes out on throws light along them. Built once and kept.
--   CloudWall.Build()                   ahead of time (42 cloud parts, 55 000 triangles)
--   CloudWall.Tint(color, light?, mist?, seen?)   the clouds' colour, the lamp's, the haze's and the soft clouds'; seen = -1: the lens
--       looks at it from the side he comes out on
--   CloudWall.Move(frame, t, gather, open?, hx?, hy?, fat?, bits?, hang?)   shows it in `frame` (X right, Y up, the look = the way through it):
--       gather 0..1 = the clouds rushing in; open = seconds since it was punched at (hx, hy), nil = shut; fat = the clouds' size;
--       bits = small ones are thrown on ahead: { the lens, him }, for they keep off the line between the two; hang = studs the soft
--       clouds stay above a wall that falls
--   CloudWall.Hide()
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ContentProvider = game:GetService("ContentProvider")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))

local CloudWall = {}

local V = Vector3.new
-- rings round the line of flight: { radius, count, scale, cloud }. Each cloud lies along its ring with its bulges to the middle. The
-- first ring stops the hole he breaks through; it lies at the far side, so that he is seen before it until he does.
local RINGS = { { 3, 2, 0.85, "Puff1" }, { 11, 5, 1.25, "Puff2" }, { 24, 7, 1.45, "Puff1" }, { 44, 7, 2, "Puff1" }, { 72, 6, 0.75, "Bank" }, { 110, 6, 1, "Bank" } }
local BOX = { Puff1 = V(43.3, 13.2, 15.1), Puff2 = V(30.5, 6.7, 8.8), Bank = V(215.7, 46, 55.9), Wad1 = V(10.4, 7, 9.2) } -- studs
local BITS = 9
local SOFT, FACE = 8, 24 -- soft clouds: round his line, past the lens; and between the bulges on the side it sees
local WIDE, TALL = 1.3, 1.7 -- the second kind where the wall stands behind him: it fills the whole picture, and its top comes down through it
local NEAR = 34 -- studs from the lens to the nearest of those once the wall goes: before its bulges, behind him
local POWER = 2.3 -- the lamp's brightness; it is gone soon after the punch, or he burns out white as he passes it
local HAZE = 0.6 -- the haze's transparency
local AWAY = CFrame.new(0, -4000, 0)
local WHITE = Color3.new(1, 1, 1)

local folder, clouds, haze, lamp, glow = nil, nil, nil, nil, nil
local parts, cfs, list = {}, {}, {} -- list[i] = the cloud of parts[i]
local soft = {} -- { at, gui, im, x, y, z, w, white, face }: its place in the wall and its width, studs
local size, tint, mist, toward = 1, WHITE, nil, 1

local function smooth(u)
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end

local function cloud(name, scale)
	local p = FlightFilm.Cloud(name, scale, AWAY, tint)
	if not p then -- that art is not installed: the map's own cumulus, as large
		local assets = ReplicatedStorage:FindFirstChild("Assets")
		local props = assets and assets:FindFirstChild("CorridorProps")
		local src = props and props:FindFirstChild("FlatCumulus")
		local mesh = src and src:FindFirstChildWhichIsA("MeshPart", true)
		if not mesh then
			return nil
		end
		p = mesh:Clone()
		p:ClearAllChildren()
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	end
	p.Name, p.Size, p.Parent = "WallCloud", BOX[name] * scale, clouds
	return p
end

local function pictures()
	local all = {}
	for i = 0, SOFT + FACE - 1 do
		local k = i - SOFT
		local q
		if k < 0 then
			q = { x = 13 * math.cos(i * 2.399), y = 7.5 * math.sin(i * 2.399), z = -15 + 30 * (i * 3 % SOFT + 0.5) / SOFT, w = 17 + 6 * (i * 0.37 % 1) }
		else
			local r = 9 + 60 * math.sqrt((k + 0.5) / FACE)
			q = { x = r * 1.15 * math.cos(k * 2.399), y = r * 0.8 * math.sin(k * 2.399), z = 7 + r * 0.17 + 6 * (k * 0.61 % 1), w = 20 + r * (0.55 + 0.35 * (k * 0.37 % 1)), face = true }
		end
		q.white = 0.2 + 0.6 * (i * 0.29 % 1)
		q.at, q.gui, q.im = Instance.new("Attachment"), Instance.new("BillboardGui"), Instance.new("ImageLabel")
		q.gui.Name, q.gui.LightInfluence, q.gui.ClipsDescendants, q.gui.Enabled = "SoftCloud", 0, false, false
		q.gui.Size = UDim2.fromScale(q.w, q.w / 2) -- studs
		q.im.BackgroundTransparency, q.im.Size, q.im.Image = 1, UDim2.fromScale(1, 1), UITheme.image(if i % 2 == 0 then "ui_cloud_a" else "ui_cloud_b") or ""
		q.im.Rotation = i * 47 % 31 - 15
		q.im.Parent, q.gui.Parent, q.at.Parent = q.gui, q.at, lamp
		table.insert(all, q.im)
		table.insert(soft, q)
	end
	task.spawn(function()
		pcall(ContentProvider.PreloadAsync, ContentProvider, all)
	end)
end

function CloudWall.Build()
	if folder then
		return
	end
	folder, clouds, haze = Instance.new("Folder"), Instance.new("Model"), Instance.new("Highlight")
	folder.Name, clouds.Name = "CloudWall", "Clouds"
	haze.FillTransparency, haze.OutlineTransparency, haze.DepthMode = HAZE, 1, Enum.HighlightDepthMode.Occluded
	haze.Parent, clouds.Parent = clouds, folder
	lamp = Instance.new("Part")
	lamp.Name, lamp.Size, lamp.Transparency = "WallLamp", Vector3.one, 1
	lamp.Anchored, lamp.CanCollide, lamp.CanTouch, lamp.CanQuery, lamp.CastShadow = true, false, false, false, false
	glow = Instance.new("PointLight")
	glow.Range, glow.Brightness, glow.Shadows = 60, 0, false
	glow.Parent, lamp.Parent = lamp, folder
	pictures()
	local n = 0
	local function draw(a, b) -- an even spread, the same wall every time: the opening's joins were checked against this one for gaps
		n += 1
		return a + (b - a) * (n * 0.7548776662466927 % 1)
	end
	local function add(x, y, z, name, scale, rot, spin, late, fast, bit)
		local p = cloud(name, scale)
		if p then
			table.insert(parts, p)
			table.insert(cfs, AWAY)
			table.insert(list, { x = x, y = y, z = z, Size = p.Size, r = math.max(math.sqrt(x * x + y * y), 1), Rot = rot, Spin = spin, Late = late, Fast = fast, Bit = bit })
		end
	end
	for i, ring in RINGS do
		for k = 1, ring[2] do
			local a = (k + 0.5 * (i % 2)) / ring[2] * 2 * math.pi + draw(-0.12, 0.12)
			local z = if i == 1 then draw(-12, -8) else draw(-7, 7)
			local scale = ring[3] * draw(0.88, 1.14)
			local roll = a + math.pi / 2 + draw(-0.4, 0.4)
			local turn = draw(-0.35, 0.35)
			turn += if draw(0, 1) < 0.5 then math.pi else 0
			local rot = CFrame.Angles(0, 0, roll) * CFrame.Angles(0, turn, 0) * CFrame.Angles(draw(-0.5, 0.3), 0, 0)
			local spin, late, fast = draw(-1, 1), draw(0, 0.3), draw(70, 150)
			add(math.cos(a) * ring[1] * 1.15, math.sin(a) * ring[1] * 0.85, z, ring[4], scale, rot, spin, late, fast, false)
		end
	end
	for _ = 1, BITS do
		local a, r = draw(0, 2 * math.pi), draw(3, 9)
		add(math.cos(a) * r, math.sin(a) * r, -4, "Wad1", draw(0.4, 0.8), CFrame.Angles(0, draw(0, 2 * math.pi), 0), draw(-1, 1), 0, draw(70, 150), true)
	end
end

function CloudWall.Tint(color, light, fog, seen)
	CloudWall.Build()
	glow.Color = light or color
	if (seen or 1) ~= toward then
		toward = seen or 1
		for _, q in soft do
			local w = q.w * (if q.face and toward < 0 then WIDE else 1)
			q.gui.Size = UDim2.fromScale(w, w / 2)
		end
	end
	if color ~= tint then
		tint = color
		for _, p in parts do
			p.Color = color
		end
	end
	fog = fog or color
	if fog ~= mist then
		mist, haze.FillColor = fog, fog
		for _, q in soft do
			q.im.ImageColor3 = fog:Lerp(WHITE, q.white)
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

local function drift(frame, gather, open, hx, hy, hang)
	local view = workspace.CurrentCamera.CFrame -- last frame's
	local behind = toward < 0 -- the soft clouds hang on in the hole then: the wall alone is a few large faces as it goes
	local there = 0.94 * smooth(gather) * (1 - smooth((open - (if behind then 0.45 else 0.25)) / 0.3))
	for _, q in soft do
		local x, y, w = q.x, q.y, q.w
		if q.face then
			if behind then
				x, y, w = x * WIDE, y * WIDE * TALL, w * WIDE
			end
			local dx, dy = x - hx, y - hy
			local d = math.max(math.sqrt(dx * dx + dy * dy), 1)
			local push = if open > 0 then shove(d, open) * (if behind then 0.4 else 1) else 0
			x, y = x + dx / d * push, y + dy / d * push - 20 * (1 - gather) ^ 3
		else
			x, y = hx + x * (1 + 2 * open), hy + y * (1 + 2 * open)
		end
		local p = frame * V(x, y + hang, q.z * toward)
		local v = view:PointToObjectSpace(p)
		local far = -v.Z
		if behind and far > 1 then -- up to the lens along its own line of sight: the same picture, no longer hidden in the wall
			local k = 1 + ((NEAR + 0.6 * (25 - q.z)) / far - 1) * smooth(open / 0.15)
			far, p = far * k, view * (v * k)
			q.gui.Size = UDim2.fromScale(w * k, w * k / 2)
		end
		local a = there * smooth((far - 1.5) / 5)
		local off = smooth((math.sqrt(v.X * v.X + 2 * v.Y * v.Y) / w - 0.3) / 0.35)
		a *= off + (1 - off) * smooth((far - 20) / 8) -- none between the lens and him
		q.gui.Enabled = a > 0.02
		if a > 0.02 then
			q.at.WorldPosition, q.im.ImageTransparency = p, 1 - a
		end
	end
end

function CloudWall.Move(frame, t, gather, open, hx, hy, fat, bits, hang)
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
		local x, y, z, spin = c.x, c.y, c.z, 0
		if gather < 1 then
			local u = 1 - math.clamp((gather - c.Late) / (1 - c.Late), 0, 1)
			u = u * u * u
			x, y = x + x / c.r * 130 * u, y + y / c.r * 70 * u - 26 * u
		end
		y += math.sin(t * 1.3 + i) * 0.8
		if open then
			if c.Bit then
				x, y, z = hx + x * (1 + open * 3.2), hy + y * (1 + open * 3.2), z - c.Fast * open
				spin = c.Spin * open * 5
			else
				local dx, dy = x - hx, y - hy
				local d = math.max(math.sqrt(dx * dx + dy * dy), 1)
				local push, e = shove(d, open), 1 - math.exp(-open * 5)
				x, y, z = x + dx / d * push, y + dy / d * push, z - 16 * math.exp(-d / 30) * e
				spin = c.Spin * 0.8 * e
			end
		elseif c.Bit then
			x, y = x * 0.7, y * 0.7
		end
		local p = frame * V(x, y, z)
		if c.Bit then
			p = aside(p, bits[1], bits[2])
		end
		cfs[i] = CFrame.new(p) * way * c.Rot * CFrame.Angles(spin * 0.6, spin, spin * 0.4)
	end
	workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
	lamp.CFrame = frame * CFrame.new(hx + 11, hy + 13, -16)
	glow.Brightness = POWER * smooth(gather) * (1 - smooth((open or 0) / 0.4))
	drift(frame, math.clamp(gather, 0, 1), open or 0, hx, hy, hang or 0)
end

function CloudWall.Hide()
	if folder and folder.Parent then
		folder.Parent = nil
	end
end

return CloudWall
