--!nocheck
-- Cine/TreeFilm (2026-12-22, docs/FILM_PLAN.md row 13): the Sky Tree wakes as the hero walks up to it, with the whole hub as the set.
-- The first visit: its lights climb the bark, both boughs lift like wings, and against a night sky a great pair of wings grows out behind it
-- like branches (the model SkyTreeWings, tools/art/wing_looks.py): shoulder, elbow and hand one after the other, then its leaves sprout along the
-- arm, light runs out through their veins, chains and lanterns swing, blossoms open at the tips and butterflies fly up. The lens is near for a
-- second, then the whole of it, and in to the rune, whose light stands where the window's heart will. Later visits (owner, 2026-12-27: "Just
-- have a 1 really simple short animation and the first visit one"): by day, the wings grow out behind the tree, 1.3 s. It is the tree's only
-- film; the window itself answers a buy.
-- TreeFilm.Play({ Short, Colors = { Pens, Wings, Pets }, Mark (where the window's heart stands, as shares of the screen: the first visit's last
-- picture has its light there), Done = fn(why) }) through FlightFilm.Run; UI/SkyTreeScreen decides and calls. Everything that moves is
-- worked out from the film's own second, so a skip lands in the right state.
-- Space: the tree's stand (WorldConfig.StationCFrame("SkyTree")): the floor at y 0, -Z the plaza, +X the pens' boughs, the trunk at z 5.6.
local ContentProvider = game:GetService("ContentProvider")
local HttpService = game:GetService("HttpService")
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
local function thrown(t, a, b) -- 0 to 1, a good way past it and back
	local x = R(t, a, b) - 1
	return 1 + 3 * x ^ 3 + 2 * x ^ 2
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

------------------------------------------------------------------------------------------------ the wings behind it

local AWAY = CFrame.new(0, -90, 0)
local function unseen(name, size)
	local p = Instance.new("Part")
	p.Name, p.Size, p.Transparency = name, size, 1
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	p.CFrame = S * AWAY
	p.Parent = set
	return p
end
-- The pair of wings, put together out of the model's parts as its attribute Layout says (tools/art/wing_looks.py layout(), whose pose() does the
-- same sums for the offline pictures: keep the two alike). Set(t) = as they are t seconds after they begin to grow
local HOT = Color3.new(1, 1, 1)
local function giants(calm)
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local props = assets and assets:FindFirstChild("Props")
	local src = props and props:FindFirstChild("SkyTreeWings")
	local parts, now, lamps, L = {}, {}, {}, src and src:GetAttribute("Layout")
	L = if L then HttpService:JSONDecode(L) else nil
	-- one copy of a part and of the light in it: n = its number, Glow = { { its number, which stretch of the leaf }, ... }
	local function one(name)
		local e = { Size = 1, Glow = {} }
		for i, n in { name, name .. "Glow", name .. "Glow1", name .. "Glow2", name .. "Glow3" } do
			local p = src:FindFirstChild("SkyTreeWings" .. n)
			if p then
				local c = p:Clone()
				c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow, c.Parent = true, false, false, false, false, set
				table.insert(parts, c)
				table.insert(e, { N = #parts, At = p.Position, Size = p.Size, Part = c })
				if i > 1 then
					table.insert(e.Glow, { Part = c, K = i - 2, Color = p.Color })
				end
			end
		end
		return e
	end
	local function put(e, cf, size)
		size = math.max(size, 0.01)
		local new = math.abs(size - e.Size) > 0.002
		if new then
			e.Size = size
		end
		for _, x in e do
			if type(x) == "table" and x.N then
				if new then
					x.Part.Size = x.Size * size
				end
				now[x.N] = S * cf * CFrame.new(x.At * e.Size)
			end
		end
	end
	local function shine(e, x) -- x = seconds since the light came to it: it runs outward white, and stays as a soft line
		for _, g in e.Glow do
			local y = x - 0.09 * math.max(g.K, 0)
			g.Part.Transparency = if y < 0 then 1 else 0.5 - 0.5 * math.exp(-3 * y)
			g.Part.Color = g.Color:Lerp(HOT, if y < 0 then 0 else math.exp(-5 * y))
		end
	end
	local function lamp(range)
		local h, l = unseen("WingLamp", V(0.2, 0.2, 0.2)), Instance.new("PointLight")
		l.Range, l.Shadows, l.Color, l.Brightness, l.Parent = range, false, C(255, 222, 160), 0, h
		table.insert(lamps, l)
		return h, l
	end
	local wings = {}
	for side = 1, if L then -1 else 2, -2 do
		local w = { Side = side, Bones = {}, Leaves = {}, Hang = {}, Bloom = {}, Fly = {} }
		for i in L.Bones do
			w.Bones[i] = one(({ "Upper", "Fore", "Hand" })[i] .. (if side > 0 then "R" else "L"))
		end
		for i, l in L.Leaves do
			w.Leaves[i] = one(l[1])
		end
		for i, h in L.Hang do
			w.Hang[i] = {}
			for j = 1, h[4] do
				w.Hang[i][j] = one("Link")
			end
			if h[5] ~= "" then
				w.Hang[i].End = one(h[5])
				w.Hang[i].Lamp, w.Hang[i].Light = lamp(7)
			end
		end
		for i in L.Bloom do
			w.Bloom[i] = one("Blossom")
		end
		for i in if calm then {} else L.Fly do
			w.Fly[i] = { one("FlitBody"), one("Flit"), one("Flit") }
		end
		w.Soft, w.SoftLight = lamp(34) -- they are seen at night: a soft light on each of them
		table.insert(wings, w)
	end
	local function turn(x, y, z) -- in degrees, about one axis each
		return CFrame.Angles((x or 0) * D, (y or 0) * D, (z or 0) * D)
	end
	local G = {}
	function G.Set(o) -- o: At (between the shoulders, in S, -Z to the lens), T (seconds), Lamp
		local t = o.T
		for _, w in wings do
			local side = w.Side
			local function flip(p)
				return o.At * CFrame.new(side * p.X, p.Y, p.Z)
			end
			local at, base = V(L.Root[1], L.Root[2], 0), {}
			for i, b in L.Bones do
				local way = b[2] + (b[3] - b[2]) * thrown(t, b[4], b[5]) + (if calm then 0 else 2 * math.sin(3.2 * t - 1.1 * (i - 1)) * E(t, 0.5, 1))
				local k = 0.3 + 0.7 * O(t, 0.05 * (i - 1), 0.3 + 0.07 * (i - 1))
				local d = V(math.cos(way * D), math.sin(way * D), 0)
				base[i] = { At = at, Dir = d, Way = way, K = k }
				put(w.Bones[i], flip(at + V(0, 0, -1.05)) * turn(0, 0, if side > 0 then way else 180 - way), k)
				at += d * b[1] * k
			end
			local tips = {}
			for i, l in L.Leaves do -- { mesh, bone, along it, across it, depth, shut, open, own turn, size, when }
				local b, due, n = base[l[2] + 1], l[10], i - 1
				local g = O(t, due, due + 0.34)
				local th = b.Way + l[6] + (l[7] - l[6]) * thrown(t, due, due + 0.5) + (if calm then 0 else 1.6 * math.sin(4.6 * t - 0.5 * n) * E(t, 0.7, 1.2))
				local q = b.At + (b.Dir * l[3] + V(-b.Dir.Y, b.Dir.X, 0) * l[4]) * b.K + V(0, 0, l[5])
				local roll = l[8] + 46 * (1 - E(t, due, due + 0.45)) + (if calm then 0 else 3 * math.sin(4 * t + n))
				put(w.Leaves[i], flip(q) * turn(0, 0, if side > 0 then th else 180 - th) * turn(if side > 0 then roll else 180 - roll), l[9] * g)
				shine(w.Leaves[i], t - due - 0.2)
				tips[i] = { q + V(math.cos(th * D), math.sin(th * D), 0) * L.Long[l[1]] * l[9] * g * 0.94, due }
			end
			for i, h in L.Hang do -- { bone, along it, depth, links, what is at the end, when }
				local b, due, c = base[h[1] + 1], h[6], w.Hang[i]
				local q, g = b.At + b.Dir * h[2] * b.K + V(0, 0, h[3]), O(t, due - 0.1, due + 0.2)
				for j = 0, h[4] - (if c.End then 0 else 1) do
					local x, a = t - due - 0.05 * j, 0
					if x > 0 and not calm then
						a = 34 * math.exp(-2.1 * x) * math.sin(6.4 * x) * (1 - 0.1 * j) + 2.5 * math.sin(1.8 * t + h[1] + 0.3 * j)
					end
					local last = j == h[4]
					put(if last then c.End else c[j + 1], flip(q) * turn(0, 0, side * a) * turn(0, if j % 2 == 1 and not last then 90 else 0), g * (if last then 0.8 else 1))
					q += V(math.sin(a * D), -math.cos(a * D), 0) * 0.8 * g
				end
				if c.End then
					local lit = E(t, due + 0.15, due + 0.4)
					for _, y in c.End.Glow do
						y.Part.Color = C(120, 84, 60):Lerp(y.Color, lit)
						y.Part.Transparency = 0
					end
					c.Lamp.CFrame, c.Light.Brightness = S * flip(q + V(0, -0.6, -1)), 0.4 * lit * o.Lamp
				end
			end
			for i, b in L.Bloom do -- { the leaf, size }
				local tip = tips[b[1] + 1]
				put(w.Bloom[i], flip(tip[1] + V(0, 0, -0.3)) * turn(0, 0, side * (30 * b[1] + (if calm then 0 else 60 * t))), if t > tip[2] + 0.3 then b[2] * 1.25 * thrown(t, tip[2] + 0.3, tip[2] + 0.62) else 0)
			end
			for i, e in w.Fly do -- { bone, along it, when, how far out }
				local f = L.Fly[i]
				local b, x, n = base[f[1] + 1], t - f[3], i - 1
				local q = b.At + b.Dir * f[2] * b.K + V(f[4] * x + 0.7 * math.sin(4.2 * x + n), 5.4 * x + 0.5 * math.sin(6 * x + 2 * n), -2.6 - 1.4 * x)
				local g, beat = O(x, 0, 0.2) * 0.9, 62 * math.sin(19 * x + n)
				local cf = flip(q) * turn(-24) * turn(0, 0, side * (-14 - 12 * math.sin(4.2 * x + n)))
				put(e[1], cf, g)
				put(e[2], cf * turn(0, beat), g)
				put(e[3], cf * turn(0, 180 - beat), g)
			end
			w.Soft.CFrame, w.SoftLight.Brightness = S * o.At * CFrame.new(side * 11, 9, -13), 0.22 * o.Lamp
		end
		workspace:BulkMoveTo(parts, now, Enum.BulkMoveMode.FireCFrameChanged)
	end
	function G.Gone()
		for i in parts do
			now[i] = S * AWAY
		end
		for _, l in lamps do
			l.Brightness = 0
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

local function arrive(f) -- -> { Length, Shots, Still, Cues, Pose, Wings, Step(t) -> his root in S }
	local T = if f.Short then { Open = 0.06, End = 1.3 } else { Climb = 0.8, Fork = 1.5, Open = 2, End = 4 }
	local cues, sfx, act, burst = cueing()
	local out = { Length = T.End, Cues = cues, Wings = { { 0, "ride" } } }
	local G = giants(f.Calm)
	local HEART = CFrame.new(0, 7.4, 9.8)
	-- the three groups' lights climb the trunk side by side and run out into the leaves
	local lights = {}
	if not f.Short then
		for _, group in { "Pets", "Pens", "Wings" } do
			table.insert(lights, { Go = way(group), Spark = traveller(f.Colors[group]) })
		end
	end
	local at = V(if f.Calm then 12 else 9, f.Stand, -6) -- beside the tree, or his own wings cover the pair behind it
	-- it ends on the rune's light, where the window's heart will be
	local LAST, heart = V(0, 7, -5.6), traveller(GOLD)
	local function last()
		return framed(LAST, RUNE, 26, f.Mark)
	end
	if f.Short then
		out.Shots = { { At = 0, Cam = { V(-7.8, 9.8, -8.4), V(-8.6, 11.2, -6), V(-6, 4, -27) }, Look = { V(-7.8, 13.6, 8.4), V(-9, 14, 8.4), V(1.4, 12, 5) }, Mm = 21, Ease = "InOut" } } -- near one wing as it grows, then all of it
	else
		out.Shots = {
			-- behind him, low: the tree wakes as he comes near
			{ At = 0, Cam = { V(-4.6, 1.2, -24), V(-3.4, 1.6, -16.5) }, Look = { V(2.4, 5.4, 0), V(1.2, 7, 4) }, Mm = 24, Roll = { -3, 0 }, Hand = 0.25 },
			-- the lights climb the bark past the lens and run out along the boughs, which lift like wings
			{ At = T.Climb + 0.3, Cam = { V(-1.6, 2.4, 1), V(-0.8, 5.2, -0.4), V(0.3, 7.6, -2.2) }, Look = { V(0, 4, 5), V(0, 7, 5.4), V(0, 9.6, 5.6) }, Mm = { 20, 17 }, Roll = { -7, 2 }, Hand = 0.3 },
			-- near one wing while it grows: the joints, the leaves, the lantern that swings out
			{ At = T.Open - 0.05, Cam = { V(-8.6, 9.8, -6.4), V(-9.2, 11.6, -3.8), V(-9.6, 12.4, -3) }, Look = { V(-7.8, 13.4, 9), V(-9.4, 14.2, 8.4), V(-10, 14, 8.4) }, Mm = { 20, 20 }, Roll = { 3, 0 }, Hand = 0.2 },
			-- from the plaza: all of it, and the lens goes in where the window's heart is
			{ At = T.Open + 0.92, Cam = { V(-3.4, 5.4, -28), V(-2.6, 5.8, -23), LAST }, Look = { V(0, 12.4, 5), V(0, 11, 5.4), last }, Mm = { 20, 26 }, Ease = "InOut", Hand = 0.15 },
		}
	end
	out.Still = { { At = 0, Cam = V(-7, 3.8, -28), Look = V(1.8, 12, 5), Mm = 21 } }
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
	if not f.Short then
		act(if f.Calm then 0 else T.Open - 0.1, function() night(C(96, 120, 220), 0.5) end, true)
	end
	sfx(T.Open, "WingUnfurl", { Volume = 0.7 })
	sfx(T.Open + 0.05, "HitMagic", { Volume = 0.4 })
	sfx(T.Open + 0.15, "HarpGliss", { Volume = 0.45 })
	sfx(T.Open + 0.1, "FeatherFlutter", { Volume = 0.5 })
	burst(T.Open + 0.1, "TfLeaves", HEART.Position + V(0, 4, -3), 1.6)

	local o = { At = HEART, T = 0, Lamp = if f.Short then 0 else 1 }
	G.Set(o)
	G.Gone()
	function out.Step(t)
		for i, l in lights do
			local a = T.Climb + 0.14 * i
			l.Spark(l.Go(E(t, a, T.Fork + 0.1 + 0.1 * i)), t > a and t < T.Fork + 0.6, 0.5 * E(t, a, a + 0.2) * (1 - E(t, T.Fork + 0.4, T.Fork + 0.8)))
		end
		heart(RUNE, not f.Short and t > T.End - 0.9, if f.Short then 0 else 0.9 * E(t, T.End - 0.9, T.End - 0.3))
		if t < T.Open then
			G.Gone()
		else
			o.T = if f.Calm then 3 else (t - T.Open) * (if f.Short then 1.3 else 1.15)
			G.Set(o)
		end
		HubAmbience.Act.HubSkyTree = if f.Calm then 0 else 13 * thrown(t, (T.Climb or 0) + 0.3, T.Open + 0.4)
		return CFrame.new(V(10.4, at.Y, -15):Lerp(at, if f.Short then 1 else O(t, -0.4, 1.15))) * CFrame.Angles(0, math.pi + 0.35, 0)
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
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local props = assets and assets:FindFirstChild("Props")
	local src = props and props:FindFirstChild("SkyTreeWings")
	table.insert(list, src)
	if src then -- a picture comes up only once it is drawn: a small copy of every part stands inside the trunk, or the first wings would grow grey
		local seeds = Instance.new("Folder")
		seeds.Name = "SkyTreeSeeds"
		for _, p in src:GetChildren() do
			if p:IsA("BasePart") then
				local c = p:Clone()
				c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow = true, false, false, false, false
				c.Size *= 0.8 / p.Size.Magnitude
				c.CFrame = WorldConfig.StationCFrame("SkyTree") * CFrame.new(0, 4.4, 5.6)
				c.Parent = seeds
			end
		end
		seeds.Parent = workspace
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
	local f = { Colors = o.Colors, Short = o.Short == true, Calm = calm, T = 0, Mark = o.Mark or Vector2.new(0.35, 0.82),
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
		Film = { Pace = if f.Short then 1 else 1.25, Least = if f.Short then nil else 1.15, Space = S, Length = film.Length, Shots = if calm then film.Still else film.Shots, Cues = film.Cues },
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
