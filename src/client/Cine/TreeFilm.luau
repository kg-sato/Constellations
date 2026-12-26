--!nocheck
-- Cine/TreeFilm (2026-12-22, docs/FILM_PLAN.md row 13): the Sky Tree wakes as the hero walks up to it, with the whole hub as the set.
-- Its lights climb the bark, both boughs lift like wings, painted wings (UI/SkyTreeWings) open behind it against a night sky, and the
-- lens goes in to the rune, whose light stands where the window's heart will. About 4 s, Short 1.9 s. The short one takes turns with two
-- others (Cine/TreeWays); a test asks for one with the player's attribute QATreeVisit = 1, 2 or 3. It is the tree's only film (owner,
-- 2026-12-24: "Just have the opening one and nothing else"): the window itself answers a buy.
-- TreeFilm.Play({ Look (a number of SkyTreeWings.LOOKS), Short, Colors = { Pens, Wings, Pets }, Mark (where the window's heart stands, as
-- shares of the screen: the last picture has its light there), Done = fn(why) }) through FlightFilm.Run; UI/SkyTreeScreen decides and
-- calls. Everything that moves is worked out from the film's own second, so a skip lands in the right state.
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

-- the tree as it is built (tools/art/hub_shops.py HubSkyTree)
local RUNE = V(-0.14, 3, 4.27)
local BARK = { { 0.62, 1.8, 0 }, { 2.2, 1.48, -0.1 }, { 4, 1.3, -0.18 }, { 5.8, 1.14, -0.1 }, { 7.6, 1, 0.04 }, { 9.6, 0.82, 0.1 } } -- height, radius, lean
local LOW = { V(0.6, 5.4, 5.6), V(3.1, 6.45, 5.6), V(5.3, 7.25, 5.6), V(5.3, 7.8, 5.6) }
local BOUGH = { Pens = LOW, Pets = LOW, Wings = { V(0, 9.4, 4.6), V(0, 10.6, 4.3), V(0, 11.6, 4.1) } }

-- the night the giants open in: the moon of section 5 stands to the north, behind them (Flight/EventSky.SECTIONS)
local NIGHT = { Bk = "70702829844126", Dn = "83465928597667", Ft = "94843145047439", Lf = "93097677591902", Rt = "98175553013145", Up = "88414355294124" }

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
	tfAwe = { Waist = V(8), Neck = V(28), LArm = V(18, 0, -34), RArm = V(18, 0, 34), LElbow = V(34), RElbow = V(34), LLeg = V(6, 0, -8), RLeg = V(-6, 0, 8), LKnee = V(-8), RKnee = V(-8) },
} do
	for k, v in p do
		p[k] = v * D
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
-- one cell of a look's sheet on the front of an unseen part
local function picture(p, sheet, cell, mirror)
	local g, l = Instance.new("SurfaceGui"), Instance.new("ImageLabel")
	g.Face, g.SizingMode, g.CanvasSize, g.ClipsDescendants = Enum.NormalId.Front, Enum.SurfaceGuiSizingMode.FixedSize, Vector2.new(1000, 1000), false
	g.LightInfluence = 0
	l.BackgroundTransparency, l.AnchorPoint, l.Position, l.Size = 1, Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1)
	l.Image = FXKit.tex("tree_wings_" .. sheet) or ""
	Wings.Aim(l, Wings.Cells[cell], mirror)
	l.Parent = g
	g.Parent = p
	return l, g
end

-- The painted wings as giants. Every piece of Wings.Pose lies on a square panel of its own whose middle is the wing's shoulder, so all
-- the panels of a wing share one middle and stand a hair apart: whatever the lens does, the game draws them in that order. A panel
-- turns about the upright line through the shoulder, the outer ones farther: the wings are hollow, not flat. Behind them a soft
-- light and slow rays.
local HALF = 25 -- units from the shoulder to beyond any look's farthest tip
local function giants(n, tints, color)
	local L = Wings.LOOKS[n]
	local recs, parts, now = { [-1] = {}, [1] = {} }, {}, {}
	local out, pose = {}, { Size = 1, Open = 1 }
	local size = nil
	local hinge = Wings.ARM[1]
	local function panel(sheet, cell, mirror)
		local r = { Part = unseen("Giant", V(1, 1, 0.05)) }
		r.Label, r.Gui = picture(r.Part, sheet, cell, mirror)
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
	return G
end

------------------------------------------------------------------------------------------------ the light

-- its way: from the rune round the trunk, out along the group's bough and into the leaves (side: 1 the pens', -1 the pets', 0 up)
local function way(group)
	local side = if group == "Pens" then 1 elseif group == "Pets" then -1 else 0
	local bough = BOUGH[group]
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
	return FlightFilm.Path(list)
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
local function night(color, sun) -- sun: below 0.7 the tree's own lights carry the picture
	FlightFilm.Sky(NIGHT)
	local k = (sun - 0.7) / 0.3
	light({ ClockTime = 10.5, Brightness = sun, ExposureCompensation = -0.2, OutdoorAmbient = C(66, 80, 146):Lerp(C(104, 112, 168), k):Lerp(color, 0.16), Ambient = C(46, 54, 104):Lerp(C(70, 76, 124), k), Haze = 0 }, 0.01)
end

local function effects()
	local T, Rc, Fx = FXKit.T, FXKit.recipe, FlightFilm.Fx
	local function feathers(n, size, speed, life)
		return if T.feather then { n = n, tint = "soft", spec = { tex = T.feather, life = life, size = FXKit.seq({ size, size * 0.9, size * 0.5 }, 0.35), alpha = FXKit.fade(0.02, 0.06, 0.75), speed = NumberRange.new(speed * 0.35, speed), drag = 1.8,
			accel = V(0, -4, 0), spin = NumberRange.new(-240, 240), light = 0.1, influence = 0.2 } } else nil
	end
	local function streaks(n, size, speed)
		return if T.streak then { n = n, flash = true, tint = "hot", spec = { tex = T.streak, life = NumberRange.new(0.25, 0.5), size = FXKit.seq({ size * 0.4, size, size * 0.2 }, 0.3), alpha = FXKit.fade(0.1, 0.1, 0.5), speed = NumberRange.new(speed * 0.6, speed), drag = 1.5,
			spread = Vector2.new(180, 180), orient = Enum.ParticleOrientation.VelocityParallel, rot = NumberRange.new(0), squash = FXKit.seq({ 1.6 }) } } else nil
	end
	Fx("TfTouch", FXKit.layers(Rc.twinkles(8), Rc.embers(12, 14), streaks(8, 1.1, 16)))
	Fx("TfLeaves", FXKit.layers(feathers(16, 0.8, 15, NumberRange.new(1.2, 2)), Rc.twinkles(12), Rc.embers(14, 20)))
end

-- where the lens at `from` looks so that `at` (both in S) lies on the mark of the picture
local function framed(from, at, mm, mark)
	local v = workspace.CurrentCamera.ViewportSize
	local far, half = (at - from).Magnitude, 12 / mm
	return (CFrame.lookAt(S * from, S * at) * CFrame.new((1 - 2 * mark.X) * half * far * v.X / math.max(v.Y, 1), (2 * mark.Y - 1) * half * far, -far)).Position
end

------------------------------------------------------------------------------------------------ the film

-- a film's list of cues, and what puts a sound, an act or a burst of particles on it
local function cueing()
	local list = {}
	local function sfx(at, key, opts)
		table.insert(list, { At = at, Sfx = key, Opts = opts })
	end
	local function act(at, fn, keep)
		table.insert(list, { At = at, Do = fn, Keep = keep })
	end
	local function burst(at, name, where, scale) -- where: a place in S
		act(at, function()
			FlightFilm.Emit(name, S * CFrame.new(where), GOLD, scale)
		end)
	end
	return list, sfx, act, burst
end

local played = math.random(3) -- the short one that played last (the whole one looks like the first of the three)
local function arrive(f) -- -> { Length, Shots, Still, Cues, Pose, Wings, Step(t) -> his root in S }
	if not f.Short then
		played = math.random(2)
	end
	if f.Short and not f.Calm then
		played = tonumber(lp:GetAttribute("QATreeVisit")) or played % 3 + 1
		local ways = script.Parent:FindFirstChild("TreeWays")
		if ways and played ~= 1 then
			local ok, film = pcall(function()
				return require(ways)[played](f, { S = S, Set = set, RUNE = RUNE, GOLD = GOLD, R = R, E = E, O = O, rnd = rnd, keys = keys, Traveller = traveller, Cueing = cueing })
			end)
			if ok then
				return film
			end
			warn("[TreeFilm] short visit " .. played .. ": " .. tostring(film))
		end
	end
	local T = if f.Short then { Open = 0.15, End = 1.9 } else { Climb = 0.9, Fork = 1.75, Open = 2.45, End = 4 }
	local cues, sfx, act, burst = cueing()
	local out = { Length = T.End, Cues = cues, Wings = { { 0, "ride" } } }
	local G = giants(f.Look, { [-1] = WHITE:Lerp(f.Colors.Pens, 0.12), [1] = WHITE:Lerp(f.Colors.Pets, 0.12) }, GOLD)
	local HEART = CFrame.new(0, 8.4, 7.6)
	-- the three groups' lights climb the trunk side by side and run out into the leaves
	local lights = {}
	if not f.Short then
		for _, group in { "Pets", "Pens", "Wings" } do
			table.insert(lights, { Go = way(group), Spark = traveller(f.Colors[group]) })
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

local WINDOW = { "tree_sky", "ui_cloud_bank", "tree_trunk", "tree_leaves", "tree_wide_1", "tree_wide_2", "tree_tall_1", "tree_tall_2", "tree_tall_3", "tree_parts", "tree_nodes" } -- the pictures of the window the film ends in
-- loads what the film shows before it is needed (the window calls it as it opens)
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
	local ways = script.Parent:FindFirstChild("TreeWays")
	local ok, pieces = pcall(function()
		return require(ways).Pieces()
	end)
	for _, p in if ok then pieces else {} do
		table.insert(list, p)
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
	local calm = State.Settings.ReducedMotion == true
	local home = root.CFrame
	set = Instance.new("Folder")
	set.Name, set.Parent = "Tree", FlightFilm.Room()
	local mine = set
	local f = { Colors = o.Colors, Look = math.clamp(o.Look or 1, 1, #Wings.LOOKS), Short = o.Short == true, Calm = calm, T = 0, Mark = o.Mark or Vector2.new(0.35, 0.82),
		Stand = (if hum.RigType == Enum.HumanoidRigType.R15 then hum.HipHeight else 2) + root.Size.Y / 2 }
	effects()
	local film = arrive(f)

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
	for _, d in film.Hide or {} do
		table.insert(hidden, d)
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
	local running = FlightFilm.Play({
		Name = if f.Short then "TreeArriveShort" else "TreeArrive",
		Mode = "Default", Hold = true, Still = true, NoSigns = true, Alone = true, Busy = "SkyTree",
		Skip = film.Length - 0.4,
		Film = { Pace = if f.Short then 1.15 else 1.25, Least = if f.Short then nil else 1.15, Space = S, Length = film.Length, Shots = if calm then film.Still else film.Shots, Cues = film.Cues },
		Step = function(fl)
			local t = fl.T
			f.T = t
			hum.PlatformStand = true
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
