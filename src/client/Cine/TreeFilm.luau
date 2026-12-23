--!nocheck
-- Cine/TreeFilm (2026-12-22, docs/FILM_PLAN.md row 13): the Sky Tree takes wing. Two films at the tree in the hub, with the whole
-- hub as the set:
--   Buy      the hero comes up to the trunk and lays a hand on its rune; the lens rides the light up the bark and out along the bought
--            upgrade's bough; the day goes out, the leaves hang still; then the window's own wings (UI/SkyTreeWings, the look the tree
--            is growing toward) burst out of the crown as giants 230 studs wide under a night sky and beat once, and the gust runs over
--            the whole hub; they come down behind the hero and sink into one hand as a light. The window opens on that light: it
--            reaches the wings there. Short (2.8 s) for an ordinary level. The whole one (8 s) stands in for the big film of a
--            group's first level and of a new look (Cine/SetsTree) while that one's sets are not loaded.
--   Arrive   the tree wakes as the hero walks up: both boughs lift like wings, the window's wings open behind it, and the lens goes
--            in to the rune, whose light stands where the window's heart will. About 4 s, Short 1.9 s.
-- TreeFilm.Play({ Kind = "Buy" | "Arrive", Look (a number of SkyTreeWings.LOOKS), Short, Key, Group = "Pens" | "Wings" | "Pets", Color (Buy),
-- Colors = { Pens, Wings, Pets } (Arrive), Mark (where the window's heart stands, as shares of the screen: the last picture has its light
-- there), Done = fn(why) }) through FlightFilm.Run; UI/SkyTreeScreen decides and calls. Everything that moves is worked out from the film's
-- own second (film.T), so slow motion slows all of it and a skip lands in the right state.
-- Space: the tree's stand (WorldConfig.StationCFrame("SkyTree")): the floor at y 0, -Z the plaza, +X the pens' boughs, the trunk at z 5.6.
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local Client = script.Parent.Parent
local Flight = Client:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local LightingFx = require(Flight:WaitForChild("LightingFx"))
local HubAmbience = require(Flight:WaitForChild("HubAmbience"))
local Wings = require(Client:WaitForChild("UI"):WaitForChild("SkyTreeWings"))
local WorldConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WorldConfig"))

local TreeFilm = {}

local V = Vector3.new
local C = Color3.fromRGB
local ZERO, WHITE = Vector3.zero, Color3.new(1, 1, 1)
local GOLD = C(255, 206, 92)
local lp = Players.LocalPlayer
local S = CFrame.identity -- the tree's stand
local set = nil -- the running film's folder: all it builds is in it and goes with it
local lens = V(0, 500, 0) -- where the lens is, in S: things that fly keep clear of it

-- the tree as it is built (tools/art/hub_shops.py HubSkyTree)
local RUNE = V(-0.14, 3, 4.27)
local BARK = { { 0.62, 1.8, 0 }, { 2.2, 1.48, -0.1 }, { 4, 1.3, -0.18 }, { 5.8, 1.14, -0.1 }, { 7.6, 1, 0.04 }, { 9.6, 0.82, 0.1 } } -- height, radius, lean
local LOW, HIGH = { V(0.6, 5.4, 5.6), V(3.1, 6.45, 5.6), V(5.3, 7.25, 5.6), V(5.3, 7.8, 5.6) }, { V(0.4, 7.4, 5.6), V(1.85, 9, 5.6), V(3.05, 10.2, 5.6), V(3.05, 10.7, 5.7) }
local BOUGH = { Space = LOW, Bag = LOW, Income = HIGH, Luck = HIGH, Training = { V(0, 9.4, 4.6), V(0, 10.6, 4.3), V(0, 11.6, 4.1) } }

-- the night the giants open in: the moon of section 5 stands to the north, behind them (Flight/EventSky.SECTIONS)
local NIGHT = { Bk = "111504294427364", Dn = "138812003300977", Ft = "136018210753245", Lf = "106314906501938", Rt = "133966636020269", Up = "100967476698804" }

------------------------------------------------------------------------------------------------ curves

local function R(t, a, b)
	return math.clamp((t - a) / (b - a), 0, 1)
end
local function E(t, a, b) -- soft at both ends
	local u = R(t, a, b)
	return u * u * (3 - 2 * u)
end
local function O(t, a, b) -- fast, then slow
	local u = 1 - R(t, a, b)
	return 1 - u * u * u
end
local function dying(t, a, fade) -- 1 at second a, then gone at `fade` a second
	return if t < a then 0 else math.exp(-fade * (t - a))
end
local function thrown(t, a, b) -- 0 to 1, a good way past it and back
	local x = R(t, a, b) - 1
	return 1 + 3.2 * x ^ 3 + 2.2 * x ^ 2
end
local function rnd(i, k) -- 0..1, the same every time
	return (math.sin(i * 127.1 + k * 311.7) * 43758.5453) % 1
end
local function keys(t, list) -- a smooth line through { { second, value }, ... }
	local n = #list
	if t <= list[1][1] or t >= list[n][1] then
		return if t <= list[1][1] then list[1][2] else list[n][2]
	end
	local i = 1
	while list[i + 1][1] < t do
		i += 1
	end
	local a, b = list[i], list[i + 1]
	return a[2] + (b[2] - a[2]) * E(t, a[1], b[1])
end

------------------------------------------------------------------------------------------------ poses

local D = math.rad(1)
for name, p in {
	tfWalk = { Waist = V(-3, 5), Neck = V(12), LArm = V(-24, 0, -8), RArm = V(28, 0, 8), LElbow = V(14), RElbow = V(26), LLeg = V(30, 0, -2), RLeg = V(-24, 0, 2), LKnee = V(-12), RKnee = V(-30) },
	tfWalk2 = { Waist = V(-3, -5), Neck = V(12), LArm = V(28, 0, -8), RArm = V(-24, 0, 8), LElbow = V(26), RElbow = V(14), LLeg = V(-24, 0, -2), RLeg = V(30, 0, 2), LKnee = V(-30), RKnee = V(-12) },
	-- the hand on the rune: he looks at it, then up after the light
	tfTouch = { Root = V(-12), RootDrop = V(0.2), Waist = V(-12, 14), Neck = V(-10, -10), LArm = V(-10, 0, -16), RArm = V(62, 0, -6), LElbow = V(22), RElbow = V(8), LLeg = V(40, 0, -5), RLeg = V(-10, 0, 5), LKnee = V(-46), RKnee = V(-22) },
	tfUp = { Root = V(-8), RootDrop = V(0.14), Waist = V(-6, 14), Neck = V(36, -12), LArm = V(4, 0, -24), RArm = V(58, 0, -6), LElbow = V(30), RElbow = V(6), LLeg = V(32, 0, -5), RLeg = V(-10, 0, 5), LKnee = V(-36), RKnee = V(-18) },
	-- the same for a lens beside him, the other arm back and clear of his face; and with the left hand, for the pens' side
	tfReachL = { Root = V(-8), RootDrop = V(0.14), Waist = V(-6, -14), Neck = V(36, 12), LArm = V(58, 0, 6), RArm = V(-26, 0, 3), LElbow = V(6), RElbow = V(14), LLeg = V(-10, 0, -5), RLeg = V(32, 0, 5), LKnee = V(-18), RKnee = V(-36) },
	tfReach = { Root = V(-8), RootDrop = V(0.14), Waist = V(-6, 14), Neck = V(36, -12), LArm = V(-26, 0, -3), RArm = V(58, 0, -6), LElbow = V(14), RElbow = V(6), LLeg = V(32, 0, -5), RLeg = V(-10, 0, 5), LKnee = V(-36), RKnee = V(-18) },
	-- the gust: a forearm before the face, the weight against the wind
	tfBrace = { Root = V(-16), RootDrop = V(0.3), Waist = V(-14, -12), Neck = V(4, 8), LArm = V(104, 0, 26), RArm = V(-34, 0, 38), LElbow = V(74), RElbow = V(24), LLeg = V(56, 0, -8), RLeg = V(-24, 0, 10), LKnee = V(-70), RKnee = V(-26) },
	-- the giants behind him: chest out, a hand held up for the light; it closes round it
	tfHold = { Waist = V(4, 12), Neck = V(-10, 6), LArm = V(-14, 0, -30), RArm = V(56, 0, -4), LElbow = V(22), RElbow = V(26), LLeg = V(5, 0, -9), RLeg = V(-7, 0, 10), LKnee = V(-6), RKnee = V(-6) },
	tfGrasp = { Waist = V(6, 14), Neck = V(-6, 8), LArm = V(-18, 0, -34), RArm = V(64, 0, -6), LElbow = V(26), RElbow = V(34), LLeg = V(5, 0, -9), RLeg = V(-7, 0, 10), LKnee = V(-6), RKnee = V(-6) },
	tfAwe = { Waist = V(8), Neck = V(28), LArm = V(18, 0, -34), RArm = V(18, 0, 34), LElbow = V(34), RElbow = V(34), LLeg = V(6, 0, -8), RLeg = V(-6, 0, 8), LKnee = V(-8), RKnee = V(-8) },
} do
	for k, v in p do
		p[k] = if k == "RootDrop" then v else v * D
	end
	BodyPose.POSES[name] = p
end

-- the pose at second t of a list { { at, name, seconds to get there }, ... }
local mixed = {}
local function poseAt(list, t, rig)
	local i = 1
	while list[i + 1] and t >= list[i + 1][1] do
		i += 1
	end
	local to = BodyPose.Get(list[i][2], rig)
	if i == 1 then
		return BodyPose.Mix(to, to, 0, mixed)
	end
	return BodyPose.Mix(BodyPose.Get(list[i - 1][2], rig), to, E(t, list[i][1], list[i][1] + (list[i][3] or 0.2)), mixed)
end

------------------------------------------------------------------------------------------------ painted feathers in the world

local AWAY = CFrame.new(0, -90, 0)
local function unseen(name, size)
	local p = Instance.new("Part")
	p.Name, p.Size, p.Transparency = name, size, 1
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	p.CFrame = S * AWAY
	p.Parent = set
	return p
end
-- one cell of a look's sheet on a face of an unseen part
local function picture(p, face, sheet, cell, mirror, bright, influence)
	local g, l = Instance.new("SurfaceGui"), Instance.new("ImageLabel")
	g.Face, g.SizingMode, g.CanvasSize, g.ClipsDescendants = face, Enum.SurfaceGuiSizingMode.FixedSize, Vector2.new(1000, 1000), false
	g.LightInfluence, g.Brightness = influence, bright
	l.BackgroundTransparency, l.AnchorPoint, l.Position, l.Size = 1, Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1)
	l.Image = FXKit.tex("tree_wings_" .. sheet) or ""
	Wings.Aim(l, Wings.Cells[cell], mirror)
	l.Parent = g
	g.Parent = p
	return l, g
end

-- The window's wings as giants. Every piece of Wings.Pose lies on a square panel of its own whose middle is the wing's shoulder, so all
-- the panels of a wing share one middle and stand a hair apart: whatever the lens does, the game draws them in that order, as the
-- window does. A panel turns about the upright line through the shoulder, the outer ones farther: the wings are hollow, not flat.
-- Behind them the window's own soft light and slow rays.
local HALF = 25 -- units from the shoulder to beyond any look's farthest tip
local function giants(n, tints, color)
	local L = Wings.LOOKS[n]
	local recs, parts, now = { [-1] = {}, [1] = {} }, {}, {}
	local out, pose = {}, { Size = 1, Open = 1 }
	local size = nil
	local hinge = Wings.ARM[1]
	local function panel(sheet, cell, mirror)
		local r = { Part = unseen("Giant", V(1, 1, 0.05)) }
		r.Label, r.Gui = picture(r.Part, Enum.NormalId.Front, sheet, cell, mirror, 1, 0)
		table.insert(parts, r.Part)
		r.N = #parts
		return r
	end
	local glow, rays = panel(L.Sheet, "bit", false), panel(L.Sheet, "bit", false)
	for r, id in { [glow] = "vfx_glow", [rays] = "ui_rays" } do
		r.Label.Image, r.Label.ImageRectSize, r.Label.ImageRectOffset = FXKit.tex(id) or "", Vector2.zero, Vector2.zero
	end
	rays.Label.ImageColor3, glow.Label.ImageColor3 = color:Lerp(WHITE, 0.45), color
	local G = {}
	-- o: At (the heart, in S, -Z to the lens), K (studs a unit), Open(s), Beat(out) (degrees lifted), Sweep(out) (radians the tips come
	-- forward), Front (where the wave of light is, 0 the shoulder .. 1 the outermost feather), Alpha, Bright, Glow, Turn (the rays', degrees)
	function G.Set(o)
		if size ~= o.K then
			size = o.K
			for _, p in parts do
				p.Size = V(2 * HALF * size, 2 * HALF * size, 0.05)
			end
		end
		local heart = S * o.At
		for s = -1, 1, 2 do
			pose.Open, pose.Beat = o.Open(s), o.Beat
			Wings.Pose(L, pose, out)
			for key, p in out do
				local r = recs[s][key]
				if not r then
					r = panel(L.Sheet, p.Cell, s < 0)
					r.Part.Size = V(2 * HALF * size, 2 * HALF * size, 0.05)
					r.Feather = type(key) == "number"
					r.Layer = if key == "arm" then 42 elseif key == "down" then 41 elseif key == "arm2" then 22 elseif key == "down2" then 21 elseif key <= L.N then 40 - key else 20 - (key - L.N)
					r.Tint = if r.Feather or key == "down" or key == "down2" then tints[s] else tints[s]:Lerp(WHITE, 0.7)
					recs[s][key] = r
				end
				now[r.N] = heart * CFrame.new(-s * hinge.X * size, -hinge.Y * size, -0.02 * r.Layer * size) * CFrame.Angles(0, -s * o.Sweep(p.Out), 0)
				local l = r.Label
				l.Position = UDim2.fromScale(0.5 + s * (p.X - hinge.X) / (2 * HALF), 0.5 + (p.Y - hinge.Y) / (2 * HALF))
				l.Size, l.Rotation = UDim2.fromScale(p.W / (2 * HALF), p.H / (2 * HALF)), s * p.Turn
				local lit = if o.Front then math.exp(-((p.Out - o.Front) / 0.2) ^ 2) else 0
				l.ImageColor3 = (if L.Rainbow and r.Feather then Color3.fromHSV((0.8 + 0.7954 * (1 - p.Out)) % 1, 0.38, 1):Lerp(r.Tint, 0.35) else r.Tint):Lerp(WHITE, 0.75 * lit)
				l.ImageTransparency = 1 - o.Alpha
				r.Gui.Brightness = o.Bright * (1 + 0.9 * lit)
			end
		end
		now[glow.N], now[rays.N] = heart * CFrame.new(0, 3 * size, 0.6 * size), heart * CFrame.new(0, 3 * size, 0.3 * size)
		glow.Label.ImageTransparency, rays.Label.ImageTransparency = 1 - 0.55 * o.Glow, 1 - 0.4 * o.Glow
		glow.Gui.Brightness, rays.Gui.Brightness = 1.6, 1.6
		rays.Label.Rotation = o.Turn
		workspace:BulkMoveTo(parts, now, Enum.BulkMoveMode.FireCFrameChanged)
	end
	function G.Gone()
		for i in parts do
			now[i] = S * AWAY
		end
		workspace:BulkMoveTo(parts, now, Enum.BulkMoveMode.FireCFrameChanged)
	end
	function G.Light(at, wide, a, turn) -- only the soft light and its rays: `wide` studs across at a place in S, turned to the lens
		size = nil
		glow.Part.Size, rays.Part.Size = V(wide, wide, 0.05), V(1.5 * wide, 1.5 * wide, 0.05)
		for i in parts do
			now[i] = S * AWAY
		end
		local cf = S * CFrame.lookAt(at, lens)
		now[glow.N], now[rays.N] = cf * CFrame.new(0, 0, -0.62), cf * CFrame.new(0, 0, -0.6)
		glow.Label.ImageTransparency, rays.Label.ImageTransparency = 1 - a, 1 - 0.7 * a
		glow.Gui.Brightness, rays.Gui.Brightness = 1.6, 1.6
		rays.Label.Rotation = turn
		workspace:BulkMoveTo(parts, now, Enum.BulkMoveMode.FireCFrameChanged)
	end
	return G
end

-- n loose feathers, each placed from the second alone: place(i, t) -> CFrame in S (+X along the quill), or nil while it is not there. None
-- comes nearer to the lens than `clear` studs and three times its size: it slides round
local function flock(n, sheet, make, place, clear)
	local parts, now, size = {}, {}, {}
	for i = 1, n do
		local long, color = make(i)
		size[i] = long
		parts[i] = unseen("Feather", V(long, long * 0.33, 0.04))
		for f, face in { Enum.NormalId.Front, Enum.NormalId.Back } do
			picture(parts[i], face, sheet, "short", f == 2, 1.1, 0.35).ImageColor3 = color
		end
	end
	return function(t)
		for i = 1, n do
			local cf = place(i, t)
			if cf then
				local d, keep = cf.Position - lens, clear + 1.5 * size[i]
				local far = d.Magnitude
				if far < keep and far > 0.01 then
					cf += d * (keep / far - 1)
				end
			end
			now[i] = S * (cf or AWAY)
		end
		workspace:BulkMoveTo(parts, now, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

------------------------------------------------------------------------------------------------ the light

-- its way: from the rune round the trunk, out along the bought upgrade's bough and into the leaves (side: 1 the pens', -1 the pets', 0 up)
local function way(key, group)
	local side = if group == "Pens" then 1 elseif group == "Pets" then -1 else 0
	local bough = BOUGH[key] or (if side == 0 then BOUGH.Training else LOW)
	local list, top = { RUNE }, bough[1].Y
	local turn = if side == 0 then 360 else 450
	for i = 1, 9 do
		local u = i / 10
		local h = RUNE.Y + (top - RUNE.Y) * u
		local k = 1
		while BARK[k + 1][1] < h do
			k += 1
		end
		local v = R(h, BARK[k][1], BARK[k + 1][1])
		local r, x = BARK[k][2] + (BARK[k + 1][2] - BARK[k][2]) * v + 0.16, BARK[k][3] + (BARK[k + 1][3] - BARK[k][3]) * v
		local a = (-90 + turn * u) * D
		table.insert(list, V((x + r * math.cos(a)) * (if side == 0 then 1 else side), h, 5.6 + r * math.sin(a)))
	end
	for _, p in bough do
		table.insert(list, V(p.X * side, p.Y, p.Z))
	end
	return FlightFilm.Path(list), list[#list]
end

local function traveller(color)
	local T = FXKit.T
	local p = unseen("Light", V(0.3, 0.3, 0.3))
	local function trail(wide, life, alpha, c)
		local a, b, t = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Trail")
		a.Position, b.Position = V(0, wide / 2, 0), V(0, -wide / 2, 0)
		a.Parent, b.Parent = p, p
		t.Attachment0, t.Attachment1, t.Lifetime, t.FaceCamera, t.LightEmission, t.LightInfluence = a, b, life, true, 0.9, 0
		t.Texture, t.TextureMode = T.trail or "", Enum.TextureMode.Stretch
		t.Color, t.Transparency, t.WidthScale = c, NumberSequence.new(alpha, 1), NumberSequence.new(1, 0.1)
		t.Parent = p
		return t
	end
	local trails = { trail(1.5, 0.7, 0.35, ColorSequence.new(color)), trail(0.45, 1.5, 0, ColorSequence.new(WHITE:Lerp(color, 0.25), color)) }
	local glints = {}
	if T.flare then
		table.insert(glints, FXKit.emitter(p, { tex = T.flare, life = NumberRange.new(0.12), size = FXKit.seq({ 1.9 }, 0.2), alpha = FXKit.seq({ 0.4, 0.65 }), color = FXKit.hot(color, 0.5), rate = 26, locked = true, zoff = 0.6 }))
	end
	if T.twinkle then
		table.insert(glints, FXKit.emitter(p, { tex = T.twinkle, book = "loop", life = NumberRange.new(0.5, 1), size = FXKit.seq({ 0.3, 0.7, 0.1 }, 0.4), alpha = FXKit.fade(0, 0.1, 0.6), color = FXKit.hot(color, 0.5), rate = 46, speed = NumberRange.new(1, 5), drag = 2, accel = V(0, -3, 0) }))
	end
	local lamp = Instance.new("PointLight")
	lamp.Color, lamp.Range, lamp.Brightness, lamp.Shadows = color:Lerp(WHITE, 0.2), 15, 0, false
	lamp.Parent = p
	return function(at, on, shine) -- a place in S; whether it trails and glitters; how brightly it lights what is round it
		p.CFrame = S * CFrame.new(at)
		lamp.Brightness = shine
		for _, x in trails do
			x.Enabled = on
		end
		for _, x in glints do
			x.Enabled = on
		end
	end
end

local function light(values, seconds)
	local own = FlightFilm.Get("CorridorVFXClient").HubLight()
	local t = table.clone(own or {})
	t.ExposureCompensation, t.Bloom = 0, 0.2
	for k, v in values do
		t[k] = v
	end
	FlightFilm.Light(t, seconds)
end
-- dusk while the light gathers, and the night the giants open against
local function dusk(seconds)
	light({ ClockTime = 17.9, Brightness = 0.9, ExposureCompensation = -0.35, OutdoorAmbient = C(92, 96, 150), Ambient = C(60, 62, 108) }, seconds)
end
local function night(color, sun) -- sun: 1 with his face before the lens, 0.7 for the wide pictures, less where the tree's own lights carry one
	FlightFilm.Sky(NIGHT)
	local k = (sun - 0.7) / 0.3
	light({ ClockTime = 10.5, Brightness = sun, ExposureCompensation = -0.2, OutdoorAmbient = C(66, 80, 146):Lerp(C(104, 112, 168), k):Lerp(color, 0.16), Ambient = C(46, 54, 104):Lerp(C(70, 76, 124), k), Haze = 0 }, 0.01)
end

local function effects(color)
	local T, Rc, Fx = FXKit.T, FXKit.recipe, FlightFilm.Fx
	local function feathers(n, size, speed, life)
		return if T.feather then { n = n, tint = "soft", spec = { tex = T.feather, life = life, size = FXKit.seq({ size, size * 0.9, size * 0.5 }, 0.35), alpha = FXKit.fade(0.02, 0.06, 0.75), speed = NumberRange.new(speed * 0.35, speed), drag = 1.8,
			accel = V(0, -4, 0), spin = NumberRange.new(-240, 240), light = 0.1, influence = 0.2 } } else nil
	end
	local function streaks(n, size, speed, spread)
		return if T.streak then { n = n, flash = true, tint = "hot", spec = { tex = T.streak, life = NumberRange.new(0.25, 0.5), size = FXKit.seq({ size * 0.4, size, size * 0.2 }, 0.3), alpha = FXKit.fade(0.1, 0.1, 0.5), speed = NumberRange.new(speed * 0.6, speed), drag = 1.5,
			spread = spread or Vector2.new(180, 180), orient = Enum.ParticleOrientation.VelocityParallel, rot = NumberRange.new(0), squash = FXKit.seq({ 1.6 }) } } else nil
	end
	Fx("TfTouch", FXKit.layers(Rc.twinkles(8), Rc.embers(12, 14), streaks(8, 1.1, 16)))
	Fx("TfLeaves", FXKit.layers(feathers(16, 0.8, 15, NumberRange.new(1.2, 2)), Rc.twinkles(12), Rc.embers(14, 20)))
	Fx("TfBurst", FXKit.layers(feathers(46, 4.6, 120, NumberRange.new(1.8, 3)), streaks(26, 16, 210), if T.twinkle then { n = 26, tint = "soft", spec = { tex = T.twinkle, book = "loop", life = NumberRange.new(1, 2), size = FXKit.seq({ 2, 5, 1 }, 0.4), alpha = FXKit.fade(0, 0.15, 0.7), speed = NumberRange.new(20, 90), drag = 1.6 } } else nil))
	Fx("TfSink", FXKit.layers(Rc.twinkles(10), Rc.embers(12, 9)))
	Fx("TfWind", FXKit.layers(feathers(14, 0.9, 70, NumberRange.new(0.6, 1.2)), if T.petal then { n = 22, spec = { tex = T.petal, life = NumberRange.new(0.6, 1.2), size = FXKit.seq({ 0.5, 0.4 }, 0.4), alpha = FXKit.fade(0, 0.05, 0.7), speed = NumberRange.new(40, 80), drag = 0.8, spread = Vector2.new(24, 24), dir = Enum.NormalId.Front,
		spin = NumberRange.new(-300, 300), light = 0.1, influence = 0.5, color = ColorSequence.new(color:Lerp(WHITE, 0.3)) } } else nil))
	for _, l in FlightFilm.Fx("TfWind").layers do
		l.e.EmissionDirection, l.e.SpreadAngle, l.e.Shape = Enum.NormalId.Front, Vector2.new(22, 22), Enum.ParticleEmitterShape.Box
	end
	FlightFilm.Fx("TfWind").part.Size = V(16, 8, 1)
	FlightFilm.GroundRing("TfRing", 30)
end

-- where the lens at `from` looks so that `at` (both in S) lies on the mark of the picture
local function framed(from, at, mm, mark)
	local v = workspace.CurrentCamera.ViewportSize
	local far, half = (at - from).Magnitude, 12 / mm
	return (CFrame.lookAt(S * from, S * at) * CFrame.new((1 - 2 * mark.X) * half * far * v.X / math.max(v.Y, 1), (2 * mark.Y - 1) * half * far, -far)).Position
end

------------------------------------------------------------------------------------------------ the films: each fn(f) -> { Length, Shots, Still, Slow, Cues, Pose, Wings, Step(t) -> root in S }

local FILM = {}

-- a film's list of cues, and what puts a sound, an act or a burst of particles on it
local function cueing(f)
	local list = {}
	local function sfx(at, key, opts)
		table.insert(list, { At = at, Sfx = key, Opts = opts })
	end
	local function act(at, fn, keep)
		table.insert(list, { At = at, Do = fn, Keep = keep })
	end
	local function burst(at, name, where, scale) -- where: a place in S, or a function that says it then
		act(at, function()
			FlightFilm.Emit(name, S * CFrame.new(if type(where) == "function" then where() else where), f.Color, scale)
		end)
	end
	return list, sfx, act, burst
end

FILM.Buy = function(f)
	local T = if f.Short then { Ride = 0, Leaf = 0.5, Burst = 0.64, Beat = 1.4, Hero = 1.8, Sink = 2, Grasp = 2.4, End = 2.75 }
		else { Touch = 1.25, Ride = 2.15, Leaf = 3.15, Hold = 3.3, Burst = 4, Beat = 5.05, Gust = 5.6, Hero = 6.3, Sink = 7.1, Grasp = 7.6, End = 8.1 }
	local side = if f.Group == "Pens" then 1 elseif f.Group == "Pets" then -1 else 0
	local s1 = if side == 0 then 1 else side
	local go, leaves = way(f.Key, f.Group)
	local spark = traveller(f.Color)
	local bright = f.Color:Lerp(WHITE, 0.12)
	-- the bought group's wing wears its colour, the other one a breath of it (both of them for the wings' own upgrades)
	local G = giants(f.Look, { [-1] = WHITE:Lerp(bright, if side == -1 then 0.2 else 0.62), [1] = WHITE:Lerp(bright, if side == 1 then 0.2 else 0.62) }, f.Color)
	local stand, DECK = f.Stand, 0.7
	local left = f.Short and side >= 0 -- the short one's lens stands on the bough's side: he reaches with that hand
	local spot = V(if left then -1.33 else 1.05, DECK + stand, 2.35) -- where he stands with the hand on the rune
	local front = V(0.3, DECK + stand, 0.6) -- and in front of the giants
	local function south(d, y) -- d studs south of the tree over the plaza: from there the moon stands behind the giants
		return S:PointToObjectSpace(S.Position + V(0, y, d))
	end
	local HEART = CFrame.new(0, 40, 3) * CFrame.Angles(0, -math.asin(S:VectorToObjectSpace(V(0, 0, 1)).X), 0)
	local LAST = front + V(-1.5, 1.3, -5.6) -- the lens at the end
	local function last()
		return framed(LAST, f.Hand(), 34, f.Mark)
	end
	local cues, sfx, act, burst = cueing(f)
	local out = { Length = T.End, Cues = cues }

	-- feathers: the light throws them out of the leaves, they hang still round him in the held breath, the gust takes them over the hub
	local feather = flock(if f.Calm then 0 else 22, Wings.LOOKS[f.Look].Sheet, function(i)
		return 0.7 + 0.5 * rnd(i, 1), if i % 3 == 0 then GOLD:Lerp(WHITE, 0.4) else WHITE:Lerp(f.Color, 0.35 + 0.4 * rnd(i, 2))
	end, function(i, t)
		if t < T.Leaf or t > T.Hero then
			return nil
		end
		local hang = V(1.2 + 7 * (rnd(i, 3) - 0.5), 6.6 + 4.4 * (rnd(i, 4) - 0.5), 2 + 7 * (rnd(i, 5) - 0.5))
		local at = leaves:Lerp(hang, O(t, T.Leaf, T.Leaf + 0.45)) - V(0, 0.14 * (t - T.Leaf), 0)
		local turn = CFrame.Angles(0.6 * math.sin(i + 0.7 * t), i * 1.7 + 0.35 * t, 0.7 * math.cos(i * 2 + 0.5 * t))
		if t > T.Beat then
			local x = t - T.Beat - 0.35 * rnd(i, 6)
			if x < 0 then
				return nil
			end
			at = V((rnd(i, 7) - 0.5) * 13, 1.4 + 6 * rnd(i, 8), 10 - 46 * x)
			turn = CFrame.Angles(x * 9 * (rnd(i, 9) - 0.5), i + x * 7, x * 8 * (rnd(i, 10) - 0.5))
		end
		return CFrame.new(at) * turn
	end, 1.1)

	if f.Short then
		out.Shots = {
			-- low beside him, under the bough: the light runs up the trunk and out over the lens into the leaves
			{ At = 0, Cam = { V(7.2 * s1, 1.7, 0.2), V(5.8 * s1, 2.2, 0.8) }, Look = { V(0.1, 4, 4.4), leaves - V(1.4 * side, 0.8, 0) }, Mm = { 22, 19 }, Ease = "In", Roll = { 0, 5 * s1 }, Hand = 0.25 },
			{ At = T.Burst, Cam = { south(70, 11), south(76, 14) }, Look = { V(0, 32, 4), V(0, 44, 4) }, Mm = { 17, 16 }, Ease = "Out", Hand = 0.4 },
			{ At = T.Hero, Cam = { front + V(-1.6, -2.4, -8.6), LAST }, Look = { front + V(0.1, 1.5, 0), last }, Mm = { 27, 34 }, Hand = 0.2 },
		}
	else
		out.Shots = {
			-- down past the crown and round the leaves, the whole hub under the lens and he a small figure walking up to it
			{ At = 0, Cam = { V(-4.4, 19.5, 9), V(-9.2, 12.6, 3.6), V(-6.4, 6.2, 3.2) }, Look = { V(4, 3.6, -19.5), V(1, 4.4, -1.5), V(0.8, 4.2, 1.6) }, Mm = { 21, 27 }, Roll = { -6, 0 }, Hand = 0.2 },
			-- the hand on the rune: it wakes
			{ At = T.Touch, Cam = { V(-3.6, 4, 2.2), V(-2.9, 3.7, 2.5) }, Look = { V(-0.1, 3.2, 3.9), V(0, 3.3, 3.9) }, Mm = { 40, 46 }, Hand = 0.15, Soft = 0.2 },
			-- up the bark after the light and out along the bough
			{ At = T.Ride, Cam = { V(-1.7, 4.4, 2.9), V(-0.9, 6.5, 2.4), V(3 * s1, leaves.Y - 1.6, 1.7) }, Look = { function()
				local u, k = R(f.T + 0.08, T.Ride, T.Leaf), E(f.T, T.Leaf - 0.5, T.Leaf - 0.1)
				local p = go(u * u * (3 - 2 * u))
				return S * V(p.X * (0.4 + 0.6 * k), p.Y + 0.2, 5.2 + (p.Z - 5.2) * k)
			end }, Mm = 19, Roll = { 9 * s1, -7 * s1 }, Hand = 0.35 },
			-- the day goes out; feathers hang in the air round his face
			{ At = T.Hold, Cam = { V(3.6, 5.2, 4.7), V(3.2, 5.3, 4.4) }, Look = { V(1, 5.6, 2.7), V(1, 5.8, 2.7) }, Mm = { 42, 46 }, Hand = 0.1, Soft = 0.25 },
			-- the giants open over the hub
			{ At = T.Burst, Cam = { south(69, 11), south(73, 13), south(80, 15) }, Look = { V(0, 24, 4), V(0, 44, 4) }, Mm = { 17, 16 }, Ease = "Out", Hand = 0.4 },
			-- the gust at him
			{ At = T.Gust, Cam = { V(-5.9, 2.3, -1), V(-5.6, 2.8, 0.9) }, Look = { V(0.9, 4.3, 1.3), V(0.9, 4.6, 0.8) }, Mm = 26, Roll = { -5, 3 }, Hand = 0.8 },
			-- they come down behind him and sink into his hand
			{ At = T.Hero, Cam = { front + V(-2.6, -3, -10.5), front + V(-2.2, -1.6, -8.2), LAST }, Look = { front + V(0, 3.4, 1), front + V(-0.2, 1.8, 0), last }, Mm = { 24, 34 }, Hand = 0.2 },
		}
		out.Slow = { { At = T.Beat - 0.12, Speed = 0.16, For = 0.7, In = 0.08, Out = 0.05 } }
	end
	out.Still = {
		{ At = 0, Cam = V(5, 4.2, 6.6), Look = V(0.7, 4.3, 3), Mm = 24 },
		{ At = T.Burst, Cam = south(78, 14), Look = V(0, 44, 4), Mm = 16 },
		{ At = T.Hero, Cam = front + V(-1.4, -1, -7), Look = front + V(0.2, 1.4, 0), Mm = 32 },
	}
	out.Pose = if f.Short then { { 0, if left then "tfReachL" else "tfReach" }, { T.Hero, "tfHold", 0.01 }, { T.Grasp - 0.05, "tfGrasp", 0.2 } }
		else { { 0, "tfWalk" }, { 0.02, "tfWalk2", 0.28 }, { 0.3, "tfWalk", 0.28 }, { 0.58, "tfWalk2", 0.28 }, { 0.86, "tfTouch", 0.4 }, { T.Ride - 0.42, "tfUp", 0.35 }, { T.Beat + 0.05, "tfBrace", 0.2 }, { T.Hero, "tfAwe", 0.01 }, { T.Hero + 0.4, "tfHold", 0.35 }, { T.Grasp - 0.05, "tfGrasp", 0.2 } }
	out.Wings = { { 0, if f.Short then "ride" else "idle" }, { 0.6, "ride" }, { T.Hero, "hover" } }

	if not f.Short then
		sfx(0, "BedSky", { For = T.Hold })
		sfx(0.1, "WhooshLow", { Volume = 0.3 })
		sfx(T.Touch, "HitMagic", { Volume = 0.35 })
		sfx(T.Touch + 0.35, "Heartbeat", { Volume = 0.8 })
		sfx(T.Hold - 1.5, "RiserShort", { Volume = 0.4, Land = 1.5 })
		sfx(T.Ride, "SparkleRise", { Volume = 0.5 })
		sfx(T.Leaf, "FeatherFlutter", { Volume = 0.5 })
		sfx(T.Hold, "Hush", { For = T.Burst - T.Hold, To = 0.05 })
		sfx(T.Hold + 0.3, "Heartbeat", { Volume = 0.9 })
		act(0, function() light({ ClockTime = 16.8, Brightness = 2, ExposureCompensation = -0.2 }, 0.8) end, true)
		act(T.Ride + 0.5, function() light({ ClockTime = 18.1, Brightness = 0.35, ExposureCompensation = -0.5, OutdoorAmbient = C(70, 82, 140), Ambient = C(48, 54, 100) }, 0.8) end)
		burst(T.Touch, "TfTouch", RUNE - V(0, 0, 0.2), 1)
	else
		act(0, function() dusk(0.1) end)
	end
	burst(T.Leaf, "TfLeaves", leaves, 1)
	act(T.Burst, function() night(f.Color, 0.7) end, true)
	burst(T.Burst + 0.16, "TfBurst", HEART.Position, 1)
	burst(T.Beat + 0.06, "TfRing", V(0, 0.6, 2), 1.4)
	act(T.Hero, function() night(f.Color, 1) end, true)
	burst(T.Grasp, "TfSink", f.Hand, 1)
	if not f.Short then
		for i = 0, 2 do
			burst(T.Gust - 0.05 + 0.2 * i, "TfWind", V(0, 4, 9), 1)
		end
	end
	sfx(T.Burst, "CueWonder", { Volume = 0.6 })
	sfx(T.Burst, "HitBoom", { Volume = 0.6 })
	sfx(T.Burst + 0.05, "WingUnfurl", { Volume = 0.9, Pitch = 0.7 })
	sfx(T.Burst + 0.05, "ChoirHit", { Volume = 0.55 })
	sfx(T.Beat + 0.02, "WingSlam", { Volume = 0.6, Pitch = 0.8 })
	sfx(T.Beat + 0.02, "HitSub", { Volume = 0.6 })
	sfx(T.Beat + 0.1, "WhooshBig", { Volume = 0.6 })
	if not f.Short then
		sfx(T.Gust, "ClothRush", { Volume = 0.7 })
		sfx(T.Gust + 0.1, "WhooshBy", { Volume = 0.5 })
	end
	sfx(T.Hero, "WhooshLow", { Volume = 0.35 })
	sfx(T.Sink, "SparkleRise", { Volume = 0.45, Pitch = 1.15 })
	sfx(T.Grasp, "CrystalRing", { Volume = 0.5 })
	table.insert(cues, { At = T.Burst + 0.1, Shake = { 0.9, 0.5 } })
	table.insert(cues, { At = T.Beat + 0.1, Shake = { 1.4, 0.6 } })

	local LIFT = { { T.Burst + 0.5, 0 }, { T.Beat - 0.05, 15 }, { T.Beat + 0.14, -17 }, { T.Beat + 0.5, 5 }, { T.Beat + 0.9, 0 } }
	local SWEEP = { { T.Burst + 0.1, -0.9 }, { T.Beat - 0.05, -0.12 }, { T.Beat + 0.14, 0.62 }, { T.Beat + 0.6, 0.24 } }
	local when = 0
	local o = { At = HEART, K = 1, Alpha = 1, Bright = 1, Glow = 1, Turn = 0, Open = function(s)
		if f.Calm then
			return 1
		elseif when >= T.Hero then
			return 1 - 0.98 * E(when, T.Sink, T.Grasp - 0.08)
		end
		return thrown(when, T.Burst + 0.12 + (if side == 0 or s == -side then 0 else 0.12), T.Burst + 0.95)
	end, Beat = function(q)
		if f.Calm then
			return 0
		elseif when >= T.Hero then
			return 3 * math.sin(when * 5 - 1.2 * q)
		end
		return keys(when - 0.07 * q, LIFT)
	end, Sweep = function(q)
		if f.Calm then
			return 0.2 * q
		elseif when >= T.Hero then
			return (0.5 + 0.4 * q) * E(when, T.Sink - 0.2, T.Grasp - 0.1) + 0.1 * q
		end
		return keys(when - 0.05 * q, SWEEP) * (0.35 + 0.65 * q)
	end }
	G.Set(o) -- makes every panel now, not on the payoff's first frame
	G.Gone()
	function out.Step(t)
		when = t
		o.Turn = 9 * t
		feather(t)
		-- the light: waiting in the rune, up the trunk, in the leaves, up to the giants' heart, gone; at the end in his hand
		if t < T.Hero then
			local at = if t < T.Ride then RUNE elseif t < T.Burst then go(E(t, T.Ride, T.Leaf)) else leaves:Lerp(HEART.Position, O(t, T.Burst, T.Burst + 0.14))
			spark(at, t >= T.Ride and t < T.Burst + 0.4, if t < T.Ride then 0.9 * E(t, (T.Touch or 0) - 0.05, (T.Touch or 0) + 0.3) else 1.3 + (if t < T.Burst then 1.7 * E(t, T.Leaf, T.Leaf + 0.15) else 0))
		else
			spark(f.Hand(), t > T.Sink, 0.9 * E(t, T.Sink, T.Grasp))
		end
		-- the giants
		if t < T.Burst + 0.1 then
			G.Gone()
		elseif t > T.Grasp then
			local k = O(t, T.Grasp, T.End)
			G.Light(f.Hand(), 1.6 + 3.6 * k, 0.85, 30 * t)
		elseif t < T.Hero then
			o.At, o.K = HEART, 6.2 * (if f.Calm then 1 else 0.3 + 0.7 * O(t, T.Burst + 0.1, T.Burst + 0.75))
			o.Front = -0.2 + 1.5 * R(t, T.Burst + 0.35, T.Burst + 1)
			o.Bright = 1.15 + 1.1 * dying(t, T.Burst + 0.1, 3)
			o.Alpha = if f.Calm then E(t, T.Burst + 0.1, T.Burst + 0.5) else 1
			o.Glow = o.Alpha * (1 - 0.5 * E(t, T.Burst + 0.4, T.Beat)) -- it flares and lets the night back in
			G.Set(o)
		else
			local down, sink = if f.Calm then 1 else O(t, T.Hero - 0.1, T.Sink), if f.Calm then 0 else E(t, T.Sink, T.Grasp)
			local from, hand = V(0, 17, 5.2):Lerp(V(front.X, 6.2, 2.4), down), f.Hand()
			local to = from:Lerp(hand, if f.Calm then 0 else E(t, T.Sink, T.Sink + 0.7 * (T.Grasp - T.Sink)))
			o.At = CFrame.new(to.X, to.Y, from.Z + (hand.Z - from.Z) * sink ^ 3) -- behind him until they are small, never across his face
			o.K = (2 - 1.05 * down) * (1 - 0.96 * sink ^ 0.7)
			o.Front = 1.2 - 1.5 * R(t, T.Sink - 0.1, T.Grasp)
			o.Bright = 1.1 + 0.8 * sink
			o.Glow = 1 - 0.6 * sink
			o.Alpha = if f.Calm then 1 - E(t, T.Sink, T.Grasp) else 1
			G.Set(o)
		end
		HubAmbience.Act.HubSkyTree = 9 * E(t, T.Ride + 0.4, T.Leaf) * (1 - E(t, T.Beat, T.Beat + 0.3)) - 5 * dying(t, T.Beat + 0.1, 3)
		-- he
		if t >= T.Hero then
			return CFrame.new(front)
		end
		local at = V(1.3, stand, -8.5):Lerp(spot, if f.Short then 1 else 1 - (1 - R(t, -0.25, 1.1)) ^ 2)
		at = V(at.X, stand + DECK * E(at.Z, -2, -1.4), at.Z - (if t > T.Beat then 0.9 * O(t, T.Beat + 0.1, T.Beat + 0.7) else 0))
		return CFrame.new(at) * CFrame.Angles(0, math.pi + (if left then -0.12 else 0.12), 0)
	end
	return out
end

FILM.Arrive = function(f)
	local T = if f.Short then { Open = 0.15, End = 1.9 } else { Climb = 0.9, Fork = 1.75, Open = 2.45, End = 4 }
	local cues, sfx, act, burst = cueing(f)
	local out = { Length = T.End, Cues = cues, Wings = { { 0, "ride" } } }
	local G = giants(f.Look, { [-1] = WHITE:Lerp(f.Colors.Pens, 0.12), [1] = WHITE:Lerp(f.Colors.Pets, 0.12) }, GOLD)
	local HEART = CFrame.new(0, 8.4, 7.6)
	-- the three groups' lights climb the trunk side by side and run out into the leaves
	local lights = {}
	for group, key in { Pens = "Space", Pets = "Bag", Wings = "Training" } do
		if not f.Short then
			local go = way(key, group)
			table.insert(lights, { Go = go, Spark = traveller(f.Colors[group]) })
		end
	end
	local at = V(5.6, f.Stand, -6)
	-- it ends on the rune's light, where the window's heart will be
	local LAST, heart = V(0, 7, -5.6), traveller(GOLD)
	local function last()
		return framed(LAST, RUNE, 26, f.Mark)
	end
	if f.Short then
		out.Shots = { { At = 0, Cam = { V(-6, 5.2, -23), V(-1.6, 5.8, -14), LAST }, Look = { V(0.6, 10.5, 5), last }, Mm = { 21, 26 }, Roll = { 3, 0 }, Hand = 0.2 } }
	else
		out.Shots = {
			-- behind him, low: the tree wakes as he comes near
			{ At = 0, Cam = { V(-4.6, 1.2, -24), V(-3.4, 1.6, -16.5) }, Look = { V(2.4, 5.4, 0), V(1.2, 7, 4) }, Mm = 24, Roll = { -3, 0 }, Hand = 0.25 },
			-- the lights climb the bark past the lens and run out along the boughs, which lift like wings
			{ At = T.Climb + 0.3, Cam = { V(-1.6, 2.4, 1), V(-0.8, 5.2, -0.4), V(0.3, 7.6, -2.2) }, Look = { V(0, 4, 5), V(0, 7, 5.4), V(0, 9.6, 5.6) }, Mm = { 20, 17 }, Roll = { -7, 2 }, Hand = 0.3 },
			-- from the plaza: the wings open behind it, and the lens goes in where the window's heart is
			{ At = T.Open - 0.1, Cam = { V(-6.4, 4.6, -31), V(-2.6, 5.8, -20), LAST }, Look = { V(0, 13, 5), V(0, 10, 5.4), last }, Mm = { 19, 26 }, Roll = { -2, 0 }, Ease = "InOut", Hand = 0.2 },
		}
	end
	out.Still = { { At = 0, Cam = V(-3.6, 4.6, -21), Look = V(0, 10.5, 5), Mm = 22 } }
	out.Pose = if f.Short then { { 0, "tfAwe" } } else { { 0, "tfWalk" }, { 0.02, "tfWalk2", 0.28 }, { 0.3, "tfWalk", 0.28 }, { 0.58, "tfWalk2", 0.28 }, { 0.86, "tfAwe", 0.4 } }
	sfx(0.02, "WhooshLow", { Volume = 0.3 })
	if not f.Short then
		sfx(T.Climb, "SparkleRise", { Volume = 0.45 })
		sfx(T.Open - 1.5, "RiserShort", { Volume = 0.35, Land = 1.5 })
		burst(T.Climb, "TfTouch", RUNE - V(0, 0, 0.2), 1)
		burst(T.Fork + 0.25, "TfLeaves", V(5.3, 7.8, 5.2), 0.7)
		burst(T.Fork + 0.3, "TfLeaves", V(-5.3, 7.8, 5.2), 0.7)
	end
	-- the daylight goes into the tree as he walks up; the wings open against the night
	if not (f.Short or f.Calm) then
		act(0, function() dusk(0.9) end)
		act(T.Climb + 0.3, function() FlightFilm.Sky(NIGHT) end) -- behind the bark: its pictures take a moment to come up
	end
	act(if f.Short or f.Calm then 0 else T.Open - 0.1, function() night(C(96, 120, 220), 0.45) end, true)
	sfx(T.Open, "WingUnfurl", { Volume = 0.7 })
	sfx(T.Open + 0.05, "HitMagic", { Volume = 0.4 })
	sfx(T.Open + 0.15, "HarpGliss", { Volume = 0.45 })
	sfx(T.Open + 0.1, "FeatherFlutter", { Volume = 0.5 })
	burst(T.Open + 0.1, "TfLeaves", HEART.Position, 1.6)

	local when = 0
	local o = { At = HEART, K = 2, Alpha = 1, Bright = 1, Glow = 1, Turn = 0, Open = function(s)
		return if f.Calm then 1 else thrown(when, T.Open + (if s < 0 then 0 else 0.06), T.Open + 0.75)
	end, Beat = function(q)
		return if f.Calm then 0 else 3.4 * math.sin((when - T.Open) * 3.2 - 1.2 * q)
	end, Sweep = function(q)
		return 0.1 + 0.3 * q
	end }
	G.Set(o)
	G.Gone()
	function out.Step(t)
		when = t
		for i, l in lights do
			local a = T.Climb + 0.14 * i
			l.Spark(l.Go(E(t, a, T.Fork + 0.1 + 0.1 * i)), t > a and t < T.Fork + 0.6, 0.5 * E(t, a, a + 0.2) * (1 - E(t, T.Fork + 0.4, T.Fork + 0.8)))
		end
		heart(RUNE, t > T.End - 0.9, 0.9 * E(t, T.End - 0.9, T.End - 0.3))
		if t < T.Open then
			G.Gone()
		else
			o.K = 2 * (if f.Calm then 1 else 0.35 + 0.65 * O(t, T.Open, T.Open + 0.6))
			o.Front = -0.2 + 1.5 * R(t, T.Open + 0.3, T.Open + 0.95)
			o.Bright = 1.05 + 0.6 * dying(t, T.Open, 3)
			o.Glow = E(t, T.Open, T.Open + 0.2) * (0.8 - 0.6 * E(t, T.Open + 0.2, T.Open + 0.8)) -- it flares and lets the night back in
			o.Alpha = if f.Calm then E(t, T.Open, T.Open + 0.4) else 1
			o.Turn = 9 * t
			G.Set(o)
		end
		HubAmbience.Act.HubSkyTree = if f.Calm then 0 else 13 * thrown(t, (T.Climb or 0) + 0.3, T.Open + 0.4)
		return CFrame.new(V(7.4, at.Y, -15):Lerp(at, if f.Short then 1 else O(t, -0.4, 1.15))) * CFrame.Angles(0, math.pi + 0.35, 0)
	end
	return out
end

------------------------------------------------------------------------------------------------ playing one

local WINDOW = { "tree_sky", "tree_clouds", "tree_parts", "tree_bough" } -- the pictures of the window a film ends in
-- loads what a film shows before it is needed (the window calls it as it opens)
local loaded = false
function TreeFilm.Load()
	if loaded then
		return
	end
	loaded = true
	local list = {}
	local function add(image)
		local d = Instance.new("ImageLabel")
		d.Image = image or ""
		table.insert(list, d)
	end
	for _, id in NIGHT do
		add("rbxassetid://" .. id)
	end
	for _, name in WINDOW do
		add(FXKit.tex(name))
	end
	task.spawn(function()
		pcall(ContentProvider.PreloadAsync, ContentProvider, list)
	end)
end

function TreeFilm.Play(o)
	local State = FlightFilm.State
	local char, root = lp.Character, FlightFilm.Root()
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not (hum and root) then
		return nil
	end
	S = WorldConfig.StationCFrame("SkyTree")
	lens = V(0, 500, 0)
	local calm = State.Settings.ReducedMotion == true
	local home = root.CFrame
	set = Instance.new("Folder")
	set.Name, set.Parent = "Tree", FlightFilm.Room()
	local mine = set
	local f = { Key = o.Key, Group = o.Group, Color = o.Color or GOLD, Colors = o.Colors, Look = math.clamp(o.Look or 1, 1, #Wings.LOOKS), Short = o.Short == true, Calm = calm, T = 0, Mark = o.Mark or Vector2.new(0.35, 0.82),
		Stand = (if hum.RigType == Enum.HumanoidRigType.R15 then hum.HipHeight else 2) + root.Size.Y / 2 }
	local hand = char:FindFirstChild("RightHand") or char:FindFirstChild("Right Arm") or root
	function f.Hand() -- his open right hand, in S
		return S:PointToObjectSpace(hand.Position) + V(0, 0.8, 0)
	end
	effects(f.Color)
	local film = FILM[o.Kind or "Buy"](f)

	-- others who stand in the set step aside on this screen, with every pet that follows someone here
	local hidden, quiet = {}, {}
	local function aside(m)
		for _, d in m:GetDescendants() do
			if d:IsA("BasePart") or d:IsA("Decal") then
				table.insert(hidden, d)
			elseif (d:IsA("ParticleEmitter") or d:IsA("Trail") or d:IsA("Beam")) and d.Enabled then
				table.insert(quiet, d)
				d.Enabled = false
			end
		end
	end
	for _, p in Players:GetPlayers() do
		local r = p ~= lp and p.Character and p.Character:FindFirstChild("HumanoidRootPart")
		if r and (r.Position - S.Position).Magnitude < 22 then
			aside(p.Character)
		end
	end
	local vis = workspace:FindFirstChild("PetVisuals")
	local pets = vis and vis:FindFirstChild("Followers")
	for _, m in if pets then pets:GetChildren() else {} do
		if m:IsA("Model") and (m:GetPivot().Position - S.Position).Magnitude < 44 then
			aside(m)
		end
	end
	ProximityPromptService.Enabled = false
	LightingFx.SuspendClockHold(true, 0)
	local function back() -- everything the film borrowed from the hub
		HubAmbience.Act.HubSkyTree = nil
		for _, d in hidden do
			d.LocalTransparencyModifier = 0
		end
		for _, e in quiet do
			e.Enabled = true
		end
		ProximityPromptService.Enabled = true
		LightingFx.SuspendClockHold(false, 0.3)
	end
	-- a loaded picture still takes a moment to come up where it is first drawn: the window's are drawn here, a dot each and all but
	-- unseen, so the window opens on its sky
	local dots = Instance.new("ScreenGui")
	dots.Name, dots.ResetOnSpawn = "TreePictures", false
	for i, name in WINDOW do
		local l = Instance.new("ImageLabel")
		l.Image, l.ImageTransparency, l.BackgroundTransparency = FXKit.tex(name) or "", 0.98, 1
		l.AnchorPoint, l.Size, l.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(0.002, 0.003), UDim2.fromScale(0.4 + 0.02 * i, 0.5)
		l.Parent = dots
	end
	dots.Parent = lp:WaitForChild("PlayerGui")
	task.delay(1.4 * film.Length + 3, dots.Destroy, dots)
	local shot = 0
	local running = FlightFilm.Play({
		Name = "Tree" .. (o.Kind or "Buy") .. (if f.Short then "Short" else ""),
		Mode = "Default", Hold = true, Still = true, NoSigns = true, Alone = true, Busy = "SkyTree",
		Skip = film.Length - 0.4,
		Film = { Pace = if f.Short then 1.15 else 1.25, Least = if f.Short then nil else 1.15, Space = S, Length = film.Length, Shots = if calm then film.Still else film.Shots, Slow = film.Slow, Cues = film.Cues },
		Step = function(fl)
			local t = fl.T
			f.T = t
			hum.PlatformStand = true
			-- the lens for this frame: where it was, or at a cut where the new shot starts
			local n = fl:Shot()
			if n ~= shot or not fl.view then
				shot = n
				local c = fl.shots[n].Cam
				c = if type(c) == "table" then c[1] else c
				lens = if type(c) == "function" then S:PointToObjectSpace(c()) else c
			else
				lens = S:PointToObjectSpace(fl.view.Position)
			end
			root.CFrame = S * film.Step(t)
			FlightFilm.Lamp()
			root.AssemblyLinearVelocity, root.AssemblyAngularVelocity = ZERO, ZERO
			local mode = nil
			for _, w in film.Wings do
				if t >= w[1] then
					mode = w[2]
				end
			end
			State.CineWings = mode
			for _, d in hidden do
				d.LocalTransparencyModifier = 1
			end
		end,
		Body = function(fl, _dt, rig)
			BodyPose.Apply(rig, poseAt(film.Pose, fl.T, rig), 1)
			BodyPose.Ground(rig)
		end,
		Done = function(why)
			State.CineWings = nil
			back()
			local r = FlightFilm.Root()
			if r and hum.Health > 0 and r:IsDescendantOf(char) then
				r.CFrame = home
				r.AssemblyLinearVelocity, r.AssemblyAngularVelocity = ZERO, ZERO
				hum.PlatformStand = false
				hum:ChangeState(Enum.HumanoidStateType.GettingUp)
			end
			mine:Destroy()
			if o.Done then
				o.Done(why)
			end
		end,
	})
	if not running then
		mine:Destroy()
		back()
	end
	return running
end

return TreeFilm
