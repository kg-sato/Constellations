--!nocheck
-- Cine/SetsBoss (30 December 2026, docs/BOSS_REVEALS.md; owner: "Can you do something like this where it feels less like a monster pet anymore and more like a boss"):
-- the entrance of a creature of the highest rarities. Seven slow, low pictures: its sign alone in a storm, the light in the sign wakes, the light goes up into the eye
-- of the sky with a coil in it, inside the light its flank slides past the lens, it rises before the eye, a stroke lights its crown and it bends down and swallows the
-- lens, and it stands in its home with rarity, name, money and chance over its head. It is never seen whole before that. A click goes to the last picture.
-- A sample: NOTHING in the game calls it yet. Studio: python tools/film_lab.py <worker> boss_AuroraWyrm [boss_AuroraWyrm_r] ; without Studio: tools/film_preview.py SetsBoss 8.
-- BOSSES has a row for each: its sign, body, ring and home are models (tools/art/film_sets_boss.py), its two skies six pictures each (tools/section_sky.py BossPolar,
-- BossHall; the storm's eye is painted at the zenith and tilted to where a picture wants it). A next boss is another row with models of its own; the pictures stay.
-- Set space: the sea is y 0, the sign stands at 0, the lens looks toward -Z. The home lies HIGH studs over the sea, the inside of the light higher still.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Config = ReplicatedStorage:WaitForChild("Config")
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local Client = script.Parent.Parent
local BodyPose = require(Client:WaitForChild("Flight"):WaitForChild("BodyPose"))
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit"))
local Shine = require(Client:WaitForChild("Flight"):WaitForChild("Shine"))
local RevealBolt = require(Client:WaitForChild("Pets"):WaitForChild("RevealBolt"))
local ScreenKit = require(Client:WaitForChild("UI"):WaitForChild("ScreenKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local X = { Slot = "Egg", Once = true } -- (it plays where the Winter Eggs hatch: never both at a time)
local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, RGB, rad, PI = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB, math.rad, math.pi
local smooth, span = Sets.Smooth, Sets.Span
local UP, WHITE = Vector3.yAxis, Color3.new(1, 1, 1)
local STRANDS, FAR, SPRAY = FXKit.tex("vfx_strands") or "rbxassetid://118807239361255", FXKit.tex("vfx_strands_far") or "rbxassetid://78204377889696", FXKit.tex("vfx_spray") or "rbxassetid://70562744252954" -- tools/art/vfx_boss.py

------------------------------------------------------------------------------------------------------------ the bosses

local HIGH, INSIDE = V(0, 500, 0), V(0, 1100, 0)
local BOSSES = {
	AuroraWyrm = {
		Sign = "BossCrown", SignAt = V(0, 10, 0), Fire = V(0, 17, 7), Tips = { V(-34, 46, 7), V(-19, 60, 3), V(0, 70, 0), V(19, 60, 3), V(34, 46, 7) },
		Rock = "BossRock", Stand = V(5, 6, 23), -- where he stands before the sign
		Body = "BossWyrm", Ring = "BossRing", Rings = 38, Long = 7.6, -- how many rings the snake has, how long each is
		Light = RGB(92, 255, 176), High = RGB(150, 116, 255), Pale = RGB(206, 255, 236), Dead = 0.1,
		Bands = { RGB(40, 205, 120), RGB(36, 190, 160), RGB(36, 150, 205), RGB(92, 104, 226), RGB(132, 76, 232) },
		Sky = { "97805831165320", "96130853994944", "130992995822913", "135627491762820", "91775431827974", "105716542501168" }, -- Bk Dn Ft Lf Rt Up
		HomeSky = { "80409445732485", "89663803033855", "136290055431817", "83022648089859", "91140613006832", "77723549216443" },
		-- the light comes out of the eye, from behind everything
		Storm = { ClockTime = 10.6, Brightness = 1.5, ExposureCompensation = 0, FogEnd = 9000, Ambient = RGB(74, 84, 140), OutdoorAmbient = RGB(84, 96, 156), AtmosphereDensity = 0.31, AtmosphereColor = RGB(206, 222, 255), AtmosphereDecay = RGB(120, 136, 200) },
		Hall = { ClockTime = 11, Brightness = 1.7, ExposureCompensation = 0, FogEnd = 9000, Ambient = RGB(96, 136, 176), OutdoorAmbient = RGB(104, 146, 184), AtmosphereDensity = 0.24, AtmosphereColor = RGB(96, 190, 206), AtmosphereDecay = RGB(40, 90, 140) },
		HallLat = 62,
		Sea = { Color = RGB(4, 9, 24), Far = RGB(20, 28, 58), Mist = RGB(150, 172, 222) },
		Floes = { { "BossFloe", -92, 4, 20, 1 }, { "BossFloe", 74, -22, 200, 1.15 }, { "BossFloeSmall", 52, 84, 60, 1 }, { "BossFloeSmall", -62, 96, 130, 1.1 }, { "BossFloe", -104, -52, 80, 1.3 }, { "BossFloeSmall", 84, 40, 10, 1.2 },
			{ "BossFloe", 130, -120, 140, 1.6 }, { "BossFloeSmall", 14, 150, 250, 0.8 } }, -- model, x, z, turn, size
		Breaks = V(-54, 0, 40), -- the floe that breaks in the first picture
		Bergs = { { -430, -520, 24, 1.5 }, { 470, -560, -30, 1.7 }, { -760, -340, 60, 1.6 }, { 800, -260, -64, 1.6 } }, -- x, z, turn, size
	},
}

-- the seconds of the pictures and of what happens in them
local K = { wake = 2.9, sign = 2.6, light = 4.1, coil = 4.7, far = 5.65, inside = 6.4, rise = 7.8, strike = 8.95, bolt = 9.15, roar = 9.65, gulp = 10.35, home = 11.1, word = 11.62, still = 12.5, End = 14.4 }
local STILL = { 1.6, 3.9, 5.35, 7.1, 8.7, 9.9, 13 } -- Reduced Motion: the second each picture stands at
-- where the eye of the storm stands in each picture: degrees to the right of -Z, over the horizon
local EYES = { { 13, 34 }, { 22, 47 }, { 58, 36 }, { 0, 12 }, { 7, 33 }, { 19, 50 }, { 0, 40 } }
-- where the sun stands in each picture: hour, latitude, how bright. In 1 to 4 it comes out of the eye, in 5 from the side as a rim, in 6 it is on its face
local SUNS = { { 10.6, -25, 1.5 }, { 10.6, -25, 1.5 }, { 10.6, -25, 1.5 }, { 10.6, 50, 1.5 }, { 15.2, 10, 1.9 }, { 9.4, 58, 1.7 } }
local SEA_AT = V(0, 0, -78) -- where it rises

do -- his poses, in degrees
	local function D(x, y, z)
		return V(rad(x), rad(y or 0), rad(z or 0))
	end
	local P = BodyPose.POSES
	P.bossSmall = { Waist = D(10), Neck = D(26), LArm = D(6, 0, -20), RArm = D(6, 0, 20), LElbow = D(16), RElbow = D(16), LLeg = D(4, 0, -7), RLeg = D(-6, 0, 7), LKnee = D(-6), RKnee = D(-8) }
	P.bossWind = { RootDrop = V(0.25), Root = D(-12), Waist = D(-20), Neck = D(10), LArm = D(96, 0, 24), RArm = D(112, 0, -20), LElbow = D(78), RElbow = D(70), LLeg = D(52, 0, -10), RLeg = D(-26, 0, 12), LKnee = D(-56), RKnee = D(-24) }
	P.bossAwe = { RootDrop = V(0.08), Waist = D(16), Neck = D(24), LArm = D(36, 0, -46), RArm = D(30, 0, 48), LElbow = D(30), RElbow = D(34), LLeg = D(20, 0, -10), RLeg = D(-22, 0, 10), LKnee = D(-20), RKnee = D(-14) }
end

------------------------------------------------------------------------------------------------------------ the creature as a puppet
-- Its parts hang on hinges (BossWyrm_At<Joint>); Late turns each about its own. It looks toward -Z in its model

local TREE = { Tail = "Body", Tail2 = "Tail", Chest = "Body", Neck = "Chest", Head = "Neck", Jaw = "Head", WingL = "Chest", WingR = "Chest", FinL = "Head", FinR = "Head" }
local ORDER = { "Body", "Tail", "Tail2", "Chest", "Neck", "Head", "Jaw", "WingL", "WingR", "FinL", "FinR" }
local MARKS = { EyeL = "Head", EyeR = "Head", Crown = "Head", Mouth = "Jaw" } -- places on it: Mark(boss, name)
local FRONT = { Head = true, Jaw = true, FinL = true, FinR = true, WingL = true, WingR = true } -- what the snake in the sky wears of it
local ALONG = CFrame.fromMatrix(Vector3.zero, V(1, 0, 0), V(0, 0, -1), V(0, 1, 0)) -- its column stands up in the model, a snake lies along -Z, its belly down
local parts, places = {}, {}

local function put(p, cf)
	table.insert(parts, p)
	table.insert(places, cf)
end
local function settle()
	if #parts > 0 then
		workspace:BulkMoveTo(parts, places, Enum.BulkMoveMode.FireCFrameChanged)
		table.clear(parts)
		table.clear(places)
	end
end

local function puppet(w, name)
	local m = w.Prop(name, CF())
	local b = { at = {}, list = {}, frame = {}, glow = {}, eyes = {}, crown = {}, trunk = {}, front = {} }
	for _, g in Sets.Parts(m, "At") do
		b.at[g.Name:sub(#name + 4)] = w.Space:PointToObjectSpace(g.Position)
	end
	for _, j in ORDER do
		b.list[j] = {}
	end
	for _, p in Sets.Parts(m) do
		local key = p.Name:sub(#name + 2)
		if key:sub(1, 2) == "At" then
			p.Parent = nil
			continue
		end
		local lit = key:sub(1, 4) == "Glow"
		local joint = if key == "GlowEyes" or key == "GlowCrown" then "Head" elseif lit then key:sub(5) else key
		local rel = CF(-b.at[joint]) * w.Space:ToObjectSpace(p.CFrame)
		table.insert(b.list[joint], { p = p, pos = rel.Position, rot = rel.Rotation, size = p.Size, k = 1 })
		table.insert(if key == "GlowEyes" then b.eyes elseif key == "GlowCrown" then b.crown elseif lit then b.glow else {}, p)
		table.insert(if FRONT[joint] then b.front else b.trunk, p)
	end
	return b
end
local function hang(b, joint, frame, k) -- a joint and what is on it, its hinge at `frame` (world), k times as large
	b.frame[joint], b.k = frame, k or 1
	for _, e in b.list[joint] do
		if e.k ~= b.k then
			e.k, e.p.Size = b.k, e.size * b.k
		end
		put(e.p, frame * (e.rot + e.pos * b.k))
	end
end
local function mark(b, name)
	return b.frame[MARKS[name]] * ((b.at[name] - b.at[MARKS[name]]) * b.k)
end
-- all of it: root = where its foot is (world), turns = { Joint = CFrame }
local function stand(b, root, turns)
	for _, j in ORDER do
		local up = TREE[j]
		local at = if up then b.frame[up] * CF(b.at[j] - b.at[up]) else root * CF(b.at[j])
		hang(b, j, at * (turns[j] or CFrame.identity))
	end
end

-- the same body as a long snake: a chain of rings on a way. s = how far along the way its head is; back(p, dir) = the way its back lies there (world)
local function snake(w, S, way, long, s, o)
	local B = w.B
	for i, q in S.rings do
		local at = s - (i + 0.5) * B.Long * (o.Size or 1)
		local on = at > 0 and at < long
		w.Show(q, on)
		if on then
			local p, dir = way(at / long)
			local k = (o.Size or 1) * (0.3 + 0.7 * smooth((#S.rings - i) / 13)) -- thinner toward the tail
			local cf = CFrame.lookAlong(w.Space * p, dir, o.Back(p, dir))
			for n, r in q do
				if type(n) == "number" then
					if q.k ~= k then
						r.Size = q.size[n] * k
					end
					put(r, cf * (q.rel[n].Rotation + q.rel[n].Position * k))
				end
			end
			q.k = k
			if i == 5 and o.Head then
				for _, j in { "WingL", "WingR" } do
					hang(S.boss, j, cf * ALONG * CF(S.boss.at[j].X * k, 0, 0) * ANG(0, 0, (if j == "WingL" then 1 else -1) * rad(o.Flap or 0)), k)
				end
			end
		end
	end
	if o.Head then
		local p, dir = way(math.clamp(s / long, 0, 1))
		local a, b, k = S.boss.at, S.boss, o.Size or 1
		hang(b, "Head", CFrame.lookAlong(w.Space * p, dir, o.Back(p, dir)), k)
		hang(b, "Jaw", b.frame.Head * CF((a.Jaw - a.Head) * k) * ANG(rad(o.Jaw or 14), 0, 0), k)
		for _, j in { "FinL", "FinR" } do
			hang(b, j, b.frame.Head * CF((a[j] - a.Head) * k), k)
		end
	end
end

------------------------------------------------------------------------------------------------------------ light and water that stream: Beams

local function grey(k)
	return Color3.new(k, k, k)
end

-- a Beam in set space. At(p0, p1, p2, p3): along that bow; Fade({ time, see-through ... })
local function stream(w, S, o)
	local a, b, x = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
	a.Parent, b.Parent = S.hold, S.hold
	x.Attachment0, x.Attachment1, x.Texture = a, b, o.Tex
	x.TextureMode, x.TextureLength, x.TextureSpeed, x.Segments = Enum.TextureMode.Wrap, o.Tile or 60, o.Speed or 1, o.Segments or 20
	x.LightEmission, x.LightInfluence, x.FaceCamera, x.ZOffset = o.Glow or 0.5, 0, true, o.Z or 0
	x.Width0, x.Width1, x.Enabled = o.W0, o.W1 or o.W0, false
	if o.Color then
		x.Color = if typeof(o.Color) == "Color3" then ColorSequence.new(o.Color) else o.Color
	end
	x.Transparency = FXKit.seqT(o.Fade or { 0, 1, 0.12, o.Alpha or 0.3, 0.8, o.Alpha or 0.3, 1, 1 })
	x.Parent = S.hold
	local r = { x = x }
	local function lay(at, p, d)
		at.CFrame = CFrame.lookAlong(p, d, if math.abs(d.Unit.Y) > 0.98 then Vector3.xAxis else UP) * ANG(0, PI / 2, 0) -- (a Beam leaves along an attachment's X)
	end
	function r.At(p0, p1, p2, p3)
		local d0, d1 = (p1 - p0) * 1, (p3 - p2) * 1
		if d0.Magnitude < 0.01 or d1.Magnitude < 0.01 then
			return
		end
		lay(a, p0, d0)
		lay(b, p3, d1)
		x.CurveSize0, x.CurveSize1 = d0.Magnitude, d1.Magnitude
	end
	return r
end
-- the first `u` of a bow (de Casteljau)
local function first(u, a, b, c, d)
	local ab, bc, cd = a:Lerp(b, u), b:Lerp(c, u), c:Lerp(d, u)
	local abc, bcd = ab:Lerp(bc, u), bc:Lerp(cd, u)
	return a, ab, abc, abc:Lerp(bcd, u)
end
local function toward(az, el) -- a direction: degrees to the right of -Z, over the horizon
	az, el = rad(az), rad(el)
	return V(math.sin(az) * math.cos(el), math.sin(el), -math.cos(az) * math.cos(el))
end

-- water: the engine's own, black, with its glints; under it and beyond it a dark plain
local function sea(w, on)
	local T = workspace.Terrain
	if not T then
		return
	end
	T:FillBlock(w.Space * CF(0, -4, -4), V(500, 8, 480), if on then Enum.Material.Water else Enum.Material.Air)
	if on then
		w.water = { WaterColor = T.WaterColor, WaterReflectance = T.WaterReflectance, WaterTransparency = T.WaterTransparency, WaterWaveSize = T.WaterWaveSize, WaterWaveSpeed = T.WaterWaveSpeed }
		T.WaterColor, T.WaterReflectance, T.WaterTransparency, T.WaterWaveSize, T.WaterWaveSpeed = w.B.Sea.Color, 0.7, 0, if w.Calm then 0.05 else 0.62, if w.Calm then 1 else 16
	else
		for k, v in w.water or {} do
			T[k] = v
		end
	end
end

------------------------------------------------------------------------------------------------------------ the set

function X.Build(w)
	local B = BOSSES[w.Data.Pets[1].SpeciesId]
	w.B = B
	local S = { sea = {}, place = {}, home = {}, rings = {} } -- place = the sign on its rock: away when the creature rises
	local few = FXKit.DeviceScale < 1
	S.hold = w.Light(0).Parent -- what every stream and stroke hangs on: set space is its own
	S.hold.Name, S.hold.CFrame = "Streams", w.Space
	-- the sea
	S.sign = w.Prop(B.Sign, CF(B.SignAt))
	S.veins, S.fire = Sets.Parts(S.sign, "GlowVein"), Sets.Parts(S.sign, "GlowFire")
	for _, p in Sets.Parts(S.sign) do
		if not p.Name:find("Glow", 1, true) then
			p.Color = RGB(150, 158, 196) -- as tall as a tower its clear ice was too pale before this sky
		end
	end
	S.place[1], S.place[2] = S.sign, w.Prop(B.Rock, CF())
	S.floes = {}
	for i, f in B.Floes do
		S.floes[i] = { m = w.Prop(f[1], CF(f[2], 0, f[3]) * ANG(0, rad(f[4]), 0), f[5]), at = CF(f[2], 0, f[3]) * ANG(0, rad(f[4]), 0) }
		table.insert(S.sea, S.floes[i].m)
	end
	S.halves = { w.Prop("BossFloeA", CF(B.Breaks)), w.Prop("BossFloeB", CF(B.Breaks)) }
	S.raft = w.Prop("BossFloe", CF(16, 0, 14), 0.62) -- what is left for him to stand on when it rises
	table.insert(S.sea, S.raft)
	for _, b in B.Bergs do
		table.insert(S.sea, w.Prop("BossBerg", CF(b[1], -4, b[2]) * ANG(0, rad(b[3]), 0), b[4]))
	end
	local plain = Instance.new("Part")
	plain.Name, plain.Size, plain.CFrame, plain.Color, plain.Material = "Plain", V(2040, 1, 2040), w.Space * CF(0, -3, -500), B.Sea.Far, Enum.Material.SmoothPlastic
	plain.Anchored, plain.CanCollide, plain.CanQuery, plain.CanTouch, plain.CastShadow, plain.Parent = true, false, false, false, false, w.Folder
	table.insert(S.sea, plain)
	S.mist = w.Band({ At = V(0, 26, -60), R = 760, H = 190, Tex = Sets.CLOUDS, Speed = 26 })
	-- its body, and the rings of the snake
	S.boss = puppet(w, B.Body)
	for i = 1, B.Rings do
		local q = { size = {}, rel = {}, glow = {} }
		for k, p in Sets.Parts(w.Prop(B.Ring, CF())) do
			q[k], q.size[k], q.rel[k] = p, p.Size, w.Space:ToObjectSpace(p.CFrame)
			if p.Name:find("Glow", 1, true) then
				table.insert(q.glow, p)
				local u = (1 - i / B.Rings) * (#B.Bands - 1) -- green at the tail, violet toward the head
				local n = math.min(math.floor(u) + 1, #B.Bands - 1)
				p.Color = B.Bands[n]:Lerp(B.Bands[n + 1], u - n + 1)
			end
		end
		S.rings[i] = q
	end
	-- the light of the sign
	S.spark = w.Light(70)
	S.spark.Color, S.spark.Parent.CFrame = B.Light, w.Space * CF(B.Fire + V(0, 0, 14))
	local behind = w.Light(0).Parent
	behind.CFrame = w.Space * CF(B.Fire + V(0, 20, -62))
	S.aura, S.core = Shine.Halo(behind, { Color = B.Light, Size = 60, Alpha = 0.85 }), Shine.Halo(S.spark.Parent, { Color = B.Light, Size = 18, Alpha = 0.6 })
	S.arcs, S.last = {}, {}
	for i = 1, if few then 2 else 3 do
		S.arcs[i] = RevealBolt.New(S.hold, { Links = 7, Forks = if few then 1 else 2 })
		S.arcs[i].Color(B.Light)
	end
	S.bolt = RevealBolt.New(S.hold, { Links = 13, Forks = if few then 3 else 6 })
	S.bolt.Color(B.Light)
	-- the ribbon: many sheets of fine lines, each on a way of its own
	S.ribbon = {}
	for i = 1, if few then 12 else 20 do
		local u, dark, veil = i / 20, i % 5 == 0, i % 4 == 1 -- a veil of fine lines, broad ones that one can follow, and dark ones between them
		local c = if dark then RGB(10, 58, 92) elseif i % 3 == 0 then B.High else B.Light:Lerp(B.Pale, 0.5 * (i % 2))
		local clear = if veil then 0.35 elseif dark then 0.15 else 0.05
		S.ribbon[i] = stream(w, S, { Tex = if veil then STRANDS else FAR, Tile = 170 + 25 * (i % 4), Speed = 1.1 + 0.25 * (i % 5), W0 = 24 + 7 * (i % 3), W1 = 60, Segments = 34, Glow = if dark then 0 elseif veil then 0.3 else 0.5, Z = if dark then 0.5 else 0,
			Color = if dark then c else ColorSequence.new(B.Light, c), Fade = { 0, 0.9, 0.08, clear, 0.75, clear + 0.08, 0.94, 0.5, 1, 1 } })
		S.ribbon[i].a, S.ribbon[i].r = 2 * PI * 0.618 * i, 0.35 + 0.65 * u
	end
	-- water that is thrown up
	S.spray = {}
	for i = 1, 12 do
		S.spray[i] = stream(w, S, { Tex = SPRAY, Tile = 52, Speed = 1.5 + 0.3 * (i % 3), W0 = 20, W1 = 34, Segments = 6, Glow = 0.3, Color = ColorSequence.new(RGB(214, 236, 250), RGB(176, 206, 236)), Fade = { 0, 0.05, 0.4, 0.15, 0.75, 0.55, 1, 1 }, Z = 1 })
	end
	-- the inside of the light: a tunnel of sheets that rush away
	S.tunnel = {}
	local n = if few then 14 else 24
	for i = 1, n do
		local a, out = 2 * PI * i / n, if i % 2 == 0 then 1 else 1.3
		local d = V(math.cos(a), math.sin(a), 0)
		local side = V(-d.Y, d.X, 0)
		local b = w.Flow({ From = INSIDE + d * (46 * out) + V(0, 0, 40), To = INSIDE + d * (17 * out) + V(0, 0, -430), Side = side, W0 = 2 * PI * 46 * out / n * 1.5, W1 = 2 * PI * 17 * out / n * 1.5, Tex = STRANDS, Tile = 170, Speed = 1.7 + 0.5 * (i % 3), Alpha = 0.04 + 0.13 * (i % 4), Fade = 0.1 })
		b.Segments, b.LightEmission, b.Enabled = 14, 0.55, false
		b.Color = ColorSequence.new(if i % 5 == 0 then B.High else B.Light:Lerp(B.Pale, 0.5 * (i % 3) / 2), B.Pale)
		S.tunnel[i] = b
	end
	local far = w.Light(0).Parent
	far.CFrame = w.Space * CF(INSIDE + V(0, 0, -420))
	S.exit = Shine.Halo(far, { Color = B.Pale, Size = 74, Alpha = 1 })
	S.exit2 = Shine.Halo(far, { Color = WHITE, Size = 40, Alpha = 1 })
	S.lamp = w.Light(60) -- on its flank in there, under its chin at the stroke
	S.lamp.Color = RGB(206, 220, 255)
	S.rims = { w.Light(60), w.Light(60) }
	S.rims[1].Color, S.rims[2].Color = B.Light, B.High
	-- its roar: rings of air
	S.roar = {}
	for i = 1, 3 do
		local p = w.Light(0).Parent
		local g, im = Instance.new("BillboardGui"), Instance.new("ImageLabel")
		g.Name, g.LightInfluence, g.Size, g.Enabled, g.Adornee, g.Parent = "Roar", 0, UDim2.fromScale(10, 10), false, p, p
		im.BackgroundTransparency, im.Image, im.ImageColor3, im.Size, im.Parent = 1, TX.ringHd or TX.ring or "", RGB(222, 244, 255), UDim2.fromScale(1, 1), g
		S.roar[i] = { p = p, g = g, im = im }
	end
	-- its home
	local function home(name, cf, k)
		local m = w.Prop(name, cf + HIGH, k)
		table.insert(S.home, m)
		return m
	end
	S.seams = Sets.Parts(home("BossFloor", CF()), "GlowSeam")
	S.hallVeins = {}
	for i, q in { { -44, 82 }, { -92, 82 }, { -132, 82 }, { -160, 82 }, { -4, 122 }, { 46, 134 } } do -- the nave behind it, and two pairs that stand wider before it
		local z = q[1]
		for _, side in { -1, 1 } do
			table.move(Sets.Parts(home("BossPillar", CF(q[2] * side, 0, z) * ANG(0, if side < 0 then 0 else -PI / 2, 0)), "GlowVein"), 1, 9, #S.hallVeins + 1, S.hallVeins)
		end
		if i < 5 then
			home("BossRib", CF(0, 138, z))
		end
	end
	for _, m in S.home do
		for _, p in Sets.Parts(m) do
			if not p.Name:find("Glow", 1, true) then
				p.Color = RGB(176, 184, 214)
			end
		end
	end
	S.shafts = {}
	for i, q in { { -40, -70, 1 }, { 34, -120, 2 }, { -12, -150, 1 }, { 52, -40, 2 }, { -66, -10, 1 } } do
		S.shafts[i] = Shine.Shaft(w.Folder, w.Space * (HIGH + V(q[1] * 0.6, 240, q[2] - 40)), w.Space * (HIGH + V(q[1], 0, q[2])), { Color = if q[3] == 1 then B.Light else B.High, Width = 22, Spread = 1.8, Alpha = 0.34 })
	end
	S.motes = w.Emitter(CF(HIGH + V(0, 40, -20)), V(150, 80, 190), { tex = TX.twinkle or TX.glow, book = if TX.twinkle then "loop" else nil, rate = 26, life = NumberRange.new(1.6, 3), size = FXKit.seq({ 0, 1.8, 0 }, 0.6), alpha = FXKit.fade(0, 0.2, 0.7),
		speed = NumberRange.new(0.5, 2.5), color = ColorSequence.new(B.Pale), light = 1 })
	S.crownFire = w.Light(60)
	S.crownFire.Color = B.Light
	S.halo = Shine.Halo(S.crownFire.Parent, { Color = B.Light, Size = 60, Alpha = 0.6 })
	S.mawAt = w.Light(0).Parent
	S.maw = Shine.Halo(S.mawAt, { Color = B.High, Size = 15, Alpha = 0.85 }) -- the light far down in its throat
	S.gaze = {}
	for i = 1, 2 do
		local p = w.Light(0).Parent
		S.gaze[i] = { p = p, h = Shine.Halo(p, { Color = B.Light, Size = 15, Alpha = 0.6 }) }
	end
	return S
end

------------------------------------------------------------------------------------------------------------ the film

local function pane(w) -- white over the whole picture as it swallows us: the cut to its home
	local gui = Players.LocalPlayer.PlayerGui:FindFirstChild("CineUI")
	if not gui then
		return nil
	end
	local f = Instance.new("Frame")
	f.Name, f.Size, f.BorderSizePixel, f.BackgroundTransparency, f.ZIndex = "BossPane", UDim2.fromScale(1, 1), 0, 1, 2
	f.BackgroundColor3, f.Parent = RGB(206, 246, 236), gui
	return f
end

function X.Film(w)
	local me, FX, S = w.Me, w.FX, w.Set
	local pet = w.Data.Pets[1]
	local def, B = PetsConfig.Get(pet.SpeciesId), BOSSES[pet.SpeciesId]
	w.B, w.pane, w.words = B, pane(w), {}
	w.lat = Lighting.GeographicLatitude
	task.spawn(function() -- both skies and the two strips, while he is on his way
		local list = { STRANDS, FAR, SPRAY }
		for _, sky in { B.HomeSky, B.Sky } do
			for _, id in sky do
				table.insert(list, "rbxassetid://" .. id)
			end
		end
		FXKit.load(list)
	end)

	for _, x in if w.Calm then w.Folder:GetDescendants() else {} do -- Reduced Motion: what streams stands
		if x:IsA("Beam") then
			x.TextureSpeed = 0
		end
	end

	---------------------------------------------------------------- the ways of the snake (set space)
	local cam3 = V(-44, 5, 116)
	w.eye3 = cam3 + toward(EYES[3][1], EYES[3][2]) * 620 -- where the ribbon ends: before the eye, not at its true distance, or the last half would run along the lens' own ray
	local coil = {}
	for i = 0, 16 do -- round the ribbon and up with it: out of the sea behind the sign, across before the light, and behind it again
		local a = -560 + 52 * i
		coil[i + 1] = V(46 + 66 * math.sin(rad(a)), 122 + 200 * a / 360, -74 + 60 * math.cos(rad(a)))
	end
	w.coil, w.coilLong = Sets.Curve(coil)
	local e = toward(EYES[3][1], EYES[3][2])
	local right = e:Cross(UP).Unit
	w.right3 = right
	local over = right:Cross(e)
	local far = {}
	for i = 0, 10 do
		local u = i / 10
		far[i + 1] = cam3 + e * 900 + right * (-560 + 960 * u) + over * (-190 + 230 * u + 78 * math.sin(6.6 * u + 0.4))
	end
	w.far, w.farLong = Sets.Curve(far)
	local tube = {}
	-- past the lens on its left, so close that it fills half of the picture; ahead it bends over and turns across the bright end
	for i, q in { V(-28, -2, 420), V(-28, -2, 200), V(-27, -2, 60), V(-26, -2, 0), V(-24, -5, -50), V(-15, -14, -100), V(6, -19, -146), V(28, -10, -182), V(36, 8, -206), V(26, 25, -222), V(4, 31, -228), V(-20, 25, -224), V(-46, 12, -214) } do
		tube[i] = INSIDE + q
	end
	w.tube, w.tubeLong = Sets.Curve(tube)

	local cues, shots = {}, {}
	local function cue(t, o)
		o.At = t
		table.insert(cues, o)
	end
	local function sound(t, key, volume, pitch)
		cue(t, { Sfx = key, Opts = { Volume = volume, Pitch = pitch } })
	end

	---------------------------------------------------------------- what is heard, and what flies
	sound(0, "BedStorm", 0.5)
	sound(0, "CueDread")
	sound(0.3, "StormGust", 0.35)
	cue(1.15, { Sfx = "IceCrack", Opts = { Volume = 0.5 }, Shake = { 0.3, 0.5 }, Do = function()
		FX.Chunks({ At = w.Space * (B.Breaks + V(-2, 3, 0)), N = 22, R = 7, Dir = UP, Spread = 0.7, Speed = 44, Size = { 0.7, 2.6 }, Life = 1.5, G = 60, Colors = { RGB(178, 232, 246), RGB(128, 164, 214), RGB(74, 104, 164) } })
	end })
	sound(1.25, "WaterSplash", 0.4, 0.8)
	sound(K.wake, "CrystalRing", 0.4, 0.55)
	sound(K.wake + 0.1, "ChoirSwell", 0.35, 0.8)
	sound(K.wake + 0.55, "CloudCrackle", 0.3)
	sound(K.light - 0.05, "WhooshBig", 0.45, 0.7)
	cue(K.light, { Sfx = "HitSub", Opts = { Volume = 0.5 }, Shake = { 0.6, 0.9 } })
	sound(K.light + 0.2, "StormGust", 0.4, 0.8)
	sound(K.coil + 0.1, "MonsterBreath", 1.6, 0.6)
	sound(K.inside - 0.1, "WhooshBy", 0.45, 0.7)
	sound(K.inside + 0.35, "WhooshLow", 0.4, 0.7)
	cue(K.rise, { Sfx = "IceBurst", Opts = { Volume = 0.6, Pitch = 0.75 }, Shake = { 1, 1.1 }, Do = function()
		FX.Chunks({ At = w.Space * (SEA_AT + V(0, 3, 34)), N = 34, R = 40, Dir = UP, Spread = 0.9, Speed = 84, Size = { 2, 7 }, Life = 1.5, G = 90, Near = 9, Colors = { RGB(178, 232, 246), RGB(128, 164, 214), RGB(74, 104, 164) } })
	end })
	sound(K.rise + 0.05, "WaterSplash", 0.5, 0.6)
	sound(K.rise + 0.2, "StoneRise", 0.35, 0.7)
	cue(K.bolt, { Sfx = "BoltStrike", Opts = { Volume = 0.8, Pitch = 0.8 }, Shake = { 0.7, 0.35 } })
	sound(K.bolt + 0.12, "EyeOpen", 0.5, 0.7)
	cue(K.roar, { Sfx = "VoiceDragon", Opts = { Volume = 1, Pitch = 0.62 }, Shake = { 1.3, 1 } })
	sound(K.roar + 0.05, "HitBraam", 0.4)
	sound(K.gulp + 0.2, "WhooshBig", 0.5, 0.6)
	sound(K.home - 0.06, "ChoirHit", 0.5)
	cue(K.home, { Keep = true, Do = function()
		FX.Air({ tex = TX.dust or TX.glow, Box = V(120, 70, 120), rate = 30, life = NumberRange.new(3, 5), size = FXKit.seq({ 0.3, 0.5, 0.3 }, 0.2), alpha = FXKit.fade(0.2, 0.2, 0.6), speed = NumberRange.new(0.5, 2), accel = V(0, 0.6, 0), light = 0.8, color = ColorSequence.new(B.Pale) })
	end })
	sound(K.home + 0.2, "BedIce", 0.4)
	sound(K.word, "RevealSecret", 0.6)

	---------------------------------------------------------------- the words, over its head
	local chance = ""
	for _, h in EventsConfig.WinterEgg.Hatch do
		if h.Id == def.Id then
			chance = EventsConfig.WinterEggPercent(h.Parts)
		end
	end
	local money = "$" .. UITheme.fmtShort(ScreenKit.PetIncome({ SpeciesId = def.Id, SizeTier = "Normal", MutMod = "None" })) .. "/s"
	for i, q in { { "Rarity", string.upper(def.Rarity), "gold", 0.1, 0.052, 0.5, 0.5 }, { "Name", string.upper(def.Name), "white", 0.172, 0.105, 0.86, 0.5 }, { "Money", money, "cash", 0.254, 0.062, 0.2, 0.41 }, { "Chance", chance, "sky", 0.254, 0.062, 0.2, 0.59 } } do
		cue(K.word + 0.12 * (i - 1), { Keep = true, Sfx = if i > 1 then "RevealPop" else nil, Opts = { Volume = 0.3, Pitch = 0.85 + 0.08 * i }, Do = function()
			local gui = Players.LocalPlayer.PlayerGui:FindFirstChild("CineUI")
			if not gui or w.words[i] then
				return
			end
			local l = UITheme.label(gui, { Name = "Boss" .. q[1], Text = q[2], Position = UDim2.fromScale(q[7], q[4]), Size = UDim2.fromScale(q[6], q[5]), ZIndex = 6, Stroke = 0.13, Caps = true })
			l:FindFirstChildOfClass("UITextSizeConstraint"):Destroy()
			l:SetAttribute("SculptPaint", q[3])
			l:SetAttribute("SculptGlint", i < 3)
			UITheme.pop(l, 0.3, 0.36)
			w.words[i] = l
		end })
	end

	---------------------------------------------------------------- how it is seen
	local GRADE = { Tint = RGB(236, 244, 255), Contrast = 0.1, Saturation = -0.14, Brightness = 0, In = 0.05 }
	local function shot(t, o)
		o.At = t
		table.insert(shots, o)
	end
	-- 1: wide, low over the water: the sign on its rock, he at its foot
	shot(0, { Cam = { V(-30, 4.2, 222), V(-19, 4.8, 178) }, Look = { V(7, 62, 0), V(6, 56, 0) }, Mm = { 21, 21.5 }, Hand = 0.12, Ease = "Out", Grade = GRADE })
	-- 2: behind him, up at it
	shot(K.sign, { Cam = { V(-11, 7.4, 68), V(-8, 8, 60) }, Look = { V(2.5, 39, 0), V(2.5, 41, 0) }, Mm = { 18.6, 19.4 }, Hand = 0.12 })
	-- 3: wide: the light goes up
	shot(K.light, { Cam = { V(-52, 4, 124), cam3 }, Look = { V(48, 56, -40), V(56, 66, -40) }, Mm = { 19, 19 }, Hand = 0.35 })
	-- 4: inside of it
	shot(K.inside, { Cam = { INSIDE + V(1, 2, 6), INSIDE + V(3, 2, -8) }, Look = { INSIDE + V(-46, 0, -100), INSIDE + V(-6, 1, -120), INSIDE + V(-4, 2, -200) }, Mm = { 17, 20 }, Roll = { -7, 6 }, Hand = 0.4, Ease = "InOut" })
	-- 5: from the water up
	shot(K.rise, { Cam = { V(-9, 2.8, 92), V(-9, 3.2, 84) }, Look = { V(0, 44, -78), V(0, 58, -78) }, Mm = { 22, 22 }, Hand = 0.4, Ease = "Out" })
	-- 6: under its chin
	local under = V(-33, 5, 58)
	w.lens = under + V(5, 2, -8)
	shot(K.strike, { Cam = { under, w.lens }, Look = function()
		local h = S.boss.frame.Head
		local at = (if h then h.Position else w.P(0, 80, -70)) + UP * (13 - 15 * smooth(span(w.now or 0, K.bolt + 0.35, K.roar + 0.2))) -- first with sky over it for the stroke
		return if w.throat then at:Lerp(w.throat, smooth(span(w.now, K.gulp, K.gulp + 0.3))) else at -- its face; then its throat
	end, Mm = { 31, 18 }, Hand = 0.3, Ease = "InOut" })
	-- 7: its home
	local function back(from, to) -- one slow step back, then it stands still for the words
		return function()
			local u = span(w.now or 0, K.home, K.still - 0.2)
			return w.Space * (HIGH + from:Lerp(to, 1 - (1 - u) ^ 2))
		end
	end
	shot(K.home, { Cam = back(V(7, 2.4, 116), V(0, 2.7, 130)), Look = back(V(0, 71, 4), V(0, 78, 4)), Mm = 15, Grade = { Contrast = 0.08, Saturation = 0.1, In = 0.05 } })

	return {
		Length = K.End, Settle = K.still, Shots = shots, Cues = cues,
		Track = { { 0, "bossSmall", 0.01 }, { K.light + 0.05, "bossWind", 0.16 }, { K.inside + 0.3, "bossAwe", 0.1 } },
		Look = { Sky = 8, Turn = 0, Haze = B.Sea.Mist, Cloud = RGB(120, 130, 176), Light = B.Storm },
		Start = function()
			sea(w, true)
			me:Mode("idle")
			FX.Air({ tex = TX.line or TX.streak, Box = V(150, 60, 120), rate = 60, life = NumberRange.new(0.5, 0.8), size = FXKit.seq({ 1.6, 2.4 }, 0.5), alpha = FXKit.fade(0.62, 0.15, 0.7), speed = NumberRange.new(1, 3), accel = V(150, -34, 40),
				orient = Enum.ParticleOrientation.VelocityParallel, light = 0.3, color = ColorSequence.new(RGB(220, 236, 255)) })
		end,
	}
end

------------------------------------------------------------------------------------------------------------ once a frame

-- something struck at 0 comes to rest
local function swing(t, speed, dies)
	return if t < 0 then 0 else math.sin(t * speed) * math.exp(-dies * t)
end

-- water thrown up at `at` (set space), `h` high; k = the first of its `n` streams
local function throw(S, k, n, at, wide, h, on)
	for i = 0, n - 1 do
		local q = S.spray[k + i]
		q.x.Enabled = on and h > 1
		if q.x.Enabled then
			local a = 2 * PI * i / n
			local p = at + V(wide * math.cos(a), -4, 0.7 * wide * math.sin(a))
			local top = h * (0.72 + 0.28 * math.sin(2.4 * i + 1))
			q.x.Width0, q.x.Width1 = 0.75 * h ^ 0.5 * 2.6 + 0.3 * wide, 0.75 * h ^ 0.5 * 4.6 + 0.4 * wide
			local out = V(0.34 * wide * math.cos(a), 0, 0.3 * wide * math.sin(a))
			q.At(p, p + UP * top * 0.4, p + out * 0.6 + UP * top * 0.7, p + out + UP * top)
		end
	end
end

function X.Step(w, film, dt)
	local S, B, me = w.Set, w.B, w.Me
	local shot = film:Shot()
	local T = if w.Calm then STILL[shot] else film.T -- Reduced Motion: each picture stands
	w.now, w.shot = T, shot
	local t = T -- what goes on by itself: waves, breath

	-- which places are there
	local out, home, inside = shot <= 3 or shot == 5 or shot == 6, shot == 7, shot == 4
	if home and not w.homed then
		w.homed = true
		Sets.Look({ Light = B.Hall }, 0)
		Lighting.GeographicLatitude = B.HallLat
	end
	w.Show(S.sea, out)
	w.Show(S.home, home)
	w.Show(S.place, shot <= 3)
	w.Show(S.halves, shot == 1)
	S.mist.Set(B.Sea.Mist, if out then 0.5 else 0)
	S.motes.Enabled = home and not w.Calm
	for _, s in S.shafts do
		s.Show(if home then 1 else 0)
	end

	-- the sea: floes that rock; one breaks in the first picture
	if out then
		for i, f in S.floes do
			f.m:PivotTo(w.Space * CF(0, 0.5 * math.sin(1.1 * t + i), 0) * f.at * ANG(0.025 * math.sin(0.9 * t + 2 * i), 0, 0.03 * math.sin(1.2 * t + i)))
		end
		local b = math.max(T - 1.15, 0)
		local gap, tip = 7 * (1 - math.exp(-1.6 * b)), 0.34 * (1 - math.exp(-2.4 * b)) + 0.1 * swing(b, 5, 1.4)
		S.halves[1]:PivotTo(w.Space * CF(B.Breaks) * CF(-gap, 0.4 - 2 * tip, 0) * ANG(0, 0.1 * tip, -tip))
		S.halves[2]:PivotTo(w.Space * CF(B.Breaks) * CF(gap, 0.4 - 1.4 * tip, 0) * ANG(0, -0.1 * tip, 0.8 * tip))
		
		S.raft:PivotTo(w.Space * CF(19, 0.6 * math.sin(1.3 * t), 44) * ANG(0.05 * math.sin(1.6 * t), 0.5, 0.07 * math.sin(1.9 * t + 1)))
	end

	-- the sign wakes
	local wake = smooth(span(T, K.wake, K.wake + 0.75))
	local beat = if w.Calm then 1 else 0.93 + 0.07 * math.sin(7 * t)
	local lit = (B.Dead + (1 - B.Dead) * wake) * beat
	Sets.Paint(S.veins, RGB(24, 44, 92):Lerp(B.Light, lit))
	Sets.Paint(S.fire, RGB(40, 92, 128):Lerp(B.Light:Lerp(WHITE, 0.35), lit))
	local seen = out and shot <= 3
	S.aura.Show(if seen then 0.12 + 0.88 * wake * beat else 0)
	S.core.Show(if seen then 0.25 + 0.6 * wake else 0)
	S.aura.Size(60 + 150 * wake)
	S.core.Size(12 + 14 * wake)
	S.spark.Brightness = if seen then 0.08 + 0.3 * wake * beat else 0
	for i, a in S.arcs do -- small strokes between its points
		local on = shot == 2 and T > K.wake + 0.35 + 0.18 * i or shot == 3
		if on and math.abs(t - (S.last[i] or -9)) > (if w.Calm then 99 else 0.16) then
			S.last[i] = t + 0.05 * i
			local k = (i + math.floor(t * 3.1)) % 4 + 1
			local eye = w.Space:PointToObjectSpace(workspace.CurrentCamera.CFrame.Position)
			a.At(B.Tips[k], B.Tips[k + 1], 0.42, eye - B.Tips[k])
		end
		a.Show(if on then 0.85 else 0)
	end

	-- the ribbon: out of the fire, up, and away into the eye
	local up = if shot ~= 3 then 0 else span(T, K.light + 0.02, K.light + 0.85)
	up = 1 - (1 - up) ^ 2.2
	for i, q in S.ribbon do
		q.x.Enabled = up > 0.02
		if up > 0.02 then
			local a = q.a + (if w.Calm then 0 else 0.5 * t)
			local c, s = math.cos(a) * q.r, math.sin(a) * q.r
			local foot = B.Fire + V(9 + 7 * c, -4, -14 + 5 * s) -- up behind the middle blade, turning, then over to the right and into the eye
			q.At(first(up, foot, foot + V(34 * c + 16, 165 + 26 * s, 34 * s - 50), w.eye3 + w.right3 * (-250 + 40 * c) + UP * (50 + 60 * s), w.eye3 + w.right3 * 14 * c + UP * 16 * s))
			q.x.Width1 = 40 + 34 * up
		end
	end

	-- the tunnel
	for _, b in S.tunnel do
		b.Enabled = inside
	end
	S.exit.Show(if inside then 1 else 0)
	S.exit2.Show(if inside then 1 else 0)

	-- water
	if shot == 1 then
		throw(S, 1, 5, B.Breaks + V(0, 0, -4), 12, 40 * smooth(span(T, 1.15, 1.5)) * (1 - span(T, 1.6, 2.7) ^ 1.6), true)
	elseif shot == 5 or shot == 6 then
		throw(S, 1, 12, SEA_AT, 46, 66 * smooth(span(T, K.rise - 0.1, K.rise + 0.35)) * (1 - 0.94 * smooth(span(T, K.rise + 0.7, K.bolt + 0.4))), true)
	else
		throw(S, 1, 12, Vector3.zero, 1, 0, false)
	end

	-- him
	local feet, yaw = B.Stand, 0
	if shot == 3 then -- the light throws him back
		feet = B.Stand + V(3, 0, 4.5) * (1 - math.exp(-5 * math.max(T - K.light, 0)))
	elseif shot == 5 then
		feet = V(19, 2 * 0.62 + 0.6 * math.sin(1.3 * t), 44)
	elseif home then
		feet, yaw = HIGH + V(-21, 0, 90), -0.25
	end
	me.Feet = w.Space * CF(feet) * ANG(0, yaw, 0)
	me.Look = if shot <= 2 then w.Space * (B.SignAt + V(0, 40, 0)) elseif shot == 3 then w.P(40, 90, -60) elseif home then w.Space * (HIGH + V(0, 100, 4)) else w.P(0, 90, -78)
	me:Mode(if shot == 3 and T < K.light + 0.8 then "flare" else "idle")
end

function X.Late(w, film)
	local S, B = w.Set, w.B
	local T, shot, boss = w.now, w.shot, S.boss
	local lens = workspace.CurrentCamera.CFrame.Position

	-- the storm turns round its eye; at home the sky is the ceiling
	local sky = Lighting:FindFirstChild("FilmSky")
	if sky then
		local ids = if shot == 7 then B.HomeSky else B.Sky
		if w.sky ~= ids then
			w.sky = ids
			for i, f in { "Bk", "Dn", "Ft", "Lf", "Rt", "Up" } do
				sky["Skybox" .. f] = "rbxassetid://" .. ids[i]
			end
		end
		local turn = CFrame.identity
		if shot ~= 7 then
			local e = toward(EYES[shot][1], EYES[shot][2])
			turn = CFrame.fromAxisAngle(UP:Cross(e).Unit, math.acos(e.Y)) * ANG(0, 0.6 + 0.11 * T + 0.9 * shot, 0)
		end
		local x, y, z = turn:Inverse():ToOrientation() -- (RareWorldKit's TurnSky: the engine turns it about Y, X, Z of the world)
		sky.SkyboxOrientation = -V(math.deg(x), math.deg(y), math.deg(z))
	end

	if w.sun ~= shot and SUNS[shot] then
		w.sun = shot
		Lighting.ClockTime, Lighting.GeographicLatitude, Lighting.Brightness = SUNS[shot][1], SUNS[shot][2], SUNS[shot][3]
	end

	-- the snake: a coil in the mist, all of it far off before the eye, its flank inside the light
	local chain, head = false, false
	local function facing(p, dir) -- its belly half to the lens
		local d = (w.Space * p - lens).Unit
		return (d + 0.8 * d:Cross(dir)).Unit
	end
	if shot == 3 and T >= K.coil and T < K.far then
		chain = true
		snake(w, S, w.coil, w.coilLong, 0.68 * w.coilLong + 250 * (T - K.coil), { Back = facing, Size = 2.1 })
	elseif shot == 3 and T >= K.far then
		chain, head = true, true
		snake(w, S, w.far, w.farLong, 560 + 400 * (T - K.far), { Back = facing, Head = true, Flap = 16 * math.sin(9 * T), Size = 2.2 })
	elseif shot == 4 then
		chain, head = true, true
		local s = 548 + 148 * (T - K.inside)
		snake(w, S, w.tube, w.tubeLong, s, { Head = true, Size = 1.5, Jaw = 6, Back = function(p, dir)
			local d = INSIDE + V(0, 0, p.Z - INSIDE.Z) - p -- its belly to the middle, a little down
			return (UP * 0.75 - d.Unit).Unit
		end })
		S.lamp.Parent.Position, S.lamp.Brightness = w.Space * (INSIDE + V(4, 6, -16)), 1.1
	end
	local thin = if shot == 3 and T < K.far then 0.12 + 0.88 * (1 - smooth(span(T, K.coil, K.coil + 0.22))) else 0 -- it comes out of the mist
	if w.thin ~= thin then
		w.thin = thin
		for _, q in S.rings do
			for n, p in ipairs(q) do
				p.Transparency = thin
			end
		end
	end
	if not chain then
		for _, q in S.rings do
			w.Show(q, false)
		end
	end

	-- the creature itself
	local whole = shot >= 5
	w.Show(boss.trunk, whole)
	w.Show(boss.front, whole or head)
	local eyes, crown, belly = if head then 1 else 0, if head then 0.8 else 0, if chain then 0.9 else 0
	if whole then
		local home = shot == 7
		local breath = if w.Calm then 0 else math.sin(1.7 * T)
		local rise = 1 - (1 - span(T, K.rise - 0.05, K.strike + 0.1)) ^ 2.1
		local root = if home then CF(HIGH + V(0, 0, 4)) * ANG(0, PI + 0.1, 0) else CF(SEA_AT + V(0, -128 + 108 * rise, 0)) * ANG(0, PI - (if shot == 5 then 0.5 else 0.12), 0)
		local struck, roar, g = smooth(span(T, K.bolt, K.bolt + 0.14)), smooth(span(T, K.roar - 0.1, K.roar + 0.16)), if home then 0 else smooth(span(T, K.gulp, K.gulp + 0.34))
		local tremble = if home or w.Calm then 0 else roar * (1 - g) * math.sin(38 * T)
		local open = if home then 0 else roar * (1 - g)
		-- forward is below 0. Bent over like this its crown stands up behind its brow for a lens that is low; as it roars the head comes up, or the jaw would go into its neck
		local function bend(rise_, struck_, roar_, gulp_, home_)
			return if home then home_ else rise_ + (struck_ - rise_) * struck + (roar_ - struck_) * open + (gulp_ - struck_) * g
		end
		local d = {
			Chest = ANG(rad(1.2 * breath + bend(-6, -12, -14, -18, -9)), 0, rad(0.8 * tremble)),
			Neck = ANG(rad(1.6 * breath + bend(-6, -10, -18, -2, -13)), rad((if home then 5 else 9 * (1 - open)) * math.sin(0.9 * T) + 1.2 * tremble), 0),
			Head = ANG(rad(2 * math.sin(1.7 * T - 0.8) + bend(-6, -12, 29, 10, -8)), rad(2 * tremble), rad(1.4 * tremble)),
			Jaw = ANG(rad(bend(24, 16, -30, -32, -12 + 4 * breath)), 0, 0),
			WingL = ANG(0, 0, rad(5 * breath + 9 * open)), WingR = ANG(0, 0, -rad(5 * breath + 9 * open)),
			FinL = ANG(0, rad(5 * breath - 16 * roar), 0), FinR = ANG(0, -rad(5 * breath - 16 * roar), 0),
			Tail2 = ANG(0, rad(5 * math.sin(1.3 * T)), 0),
		}
		root = w.Space * root
		stand(boss, root, d)
		if g > 0 then -- and its mouth comes over the lens
			-- first it is all round the picture, fangs above and below, then we are drawn into its throat. out = the way its mouth looks, halfway between its jaws
			local out = (boss.frame.Head * ANG(rad(-48), 0, 0)).LookVector
			local mouth = mark(boss, "Mouth")
			local shift = (w.Space * w.lens - out * (21 - 17 * smooth(span(T, K.gulp + 0.3, K.home))) - mouth) * g
			w.throat = mouth + shift - out * 20
			table.clear(parts)
			table.clear(places)
			stand(boss, root + shift, d)
		end
		eyes, crown = if home then 1 else 0.55 + 0.45 * struck, if home then 0.9 + 0.1 * breath else 0.4 + 0.6 * struck
		belly = if home then 0.9 + 0.06 * breath else 0.62 + 0.36 * struck
		-- the stroke out of the sky
		local top = mark(boss, "Crown")
		if shot == 6 and T >= K.bolt - 0.03 and not w.struck then
			w.struck = true
			local a, z = V(48, 400, -112), w.Space:PointToObjectSpace(top)
			S.bolt.At(a, z, 3.4, w.Space:PointToObjectSpace(lens) - z)
		end
		S.crownFire.Parent.Position = top - UP * 8 + (lens - top).Unit * 6
	end
	S.bolt.Show(if shot == 6 then 1 - smooth(span(T, K.bolt + 0.2, K.bolt + 0.55)) else 0)
	S.crownFire.Brightness = if whole then (if shot == 7 then 0.35 else 0.5) * crown else 0
	S.halo.Show(if whole then (if shot == 7 then 0.3 else 0.75) * crown else 0)
	Sets.Paint(boss.eyes, grey(0.05 + 0.95 * eyes))
	Sets.Paint(boss.crown, grey(crown))
	Sets.Paint(boss.glow, grey(belly))
	for i, q in S.gaze do -- the light of its eyes
		q.h.Show(if whole or head then eyes else 0)
		if whole or head then
			local at = mark(boss, if i == 1 then "EyeL" else "EyeR")
			q.p.Position = at + (lens - at).Unit * 2.5
		end
	end
	local near = 1 - 0.8 * smooth(span(T, K.gulp, K.gulp + 0.3)) -- close to the lens the same light would burn its fangs out
	for i, l in S.rims do -- the sea throws green and violet on its flanks
		l.Brightness = if shot == 5 then 2.4 elseif shot == 6 then 1.5 * near else 0
		if l.Brightness > 0 then
			l.Parent.Position = boss.frame.Neck.Position + V(if i == 1 then -44 else 42, if i == 1 then -34 else -4, if i == 1 then 10 else -14)
		end
	end
	local deep = if shot == 6 then smooth(span(T, K.roar - 0.05, K.roar + 0.2)) else 0
	S.maw.Show(deep)
	if deep > 0 then
		S.mawAt.Position = (boss.frame.Head * CF(0, -5, 1)).Position
	end
	if shot == 6 then
		S.lamp.Parent.Position, S.lamp.Brightness = mark(boss, "Mouth") + V(-10, -26, 34), (0.3 + 0.3 * eyes) * near
	elseif shot ~= 4 then
		S.lamp.Brightness = 0
	end
	-- at home small strokes run off its crown
	if shot == 7 then
		for i, a in S.arcs do
			if math.abs(T - (S.last[i] or -9)) > (if w.Calm then 99 else 0.42) then
				S.last[i] = T + 0.13 * i
				local from = mark(boss, "Crown") - UP * 4
				local side = if (i + math.floor(T * 2)) % 2 == 0 then 1 else -1
				local p = w.Space:PointToObjectSpace(from)
				a.At(p, p + V(side * (30 + 9 * i), 8 - 9 * i, 6), 0.42, w.Space:PointToObjectSpace(lens) - p)
			end
			a.Show(0.8)
		end
		Sets.Paint(S.seams, grey(0.55))
		Sets.Paint(S.hallVeins, RGB(44, 120, 160))
	end
	settle()

	-- its roar: rings that run out from its mouth
	for i, r in S.roar do
		local u = span(T, K.roar + 0.1 + 0.2 * (i - 1), K.roar + 0.75 + 0.2 * (i - 1))
		local on = shot == 6 and u > 0 and u < 1
		r.g.Enabled = on
		if on then
			r.p.Position = mark(boss, "Mouth")
			local s = 14 + 210 * u ^ 0.8
			r.g.Size, r.im.ImageTransparency = UDim2.fromScale(s, s), 0.35 + 0.65 * u
		end
	end
	-- white as we are swallowed, and out of it into its home
	if w.pane then
		w.pane.BackgroundColor3 = if shot == 1 then RGB(20, 26, 66) else RGB(206, 246, 236)
		w.pane.BackgroundTransparency = if shot == 1 and not w.Calm then 0.35 + 0.65 * smooth(span(T, 0.75, 1.5)) else if w.Calm then 1 else 1 - (if T < K.home then smooth(span(T, K.home - 0.2, K.home - 0.04)) else 1 - smooth(span(T, K.home + 0.05, K.home + 0.6)))
	end
end

function X.Clean(w)
	sea(w, false)
	Lighting.GeographicLatitude = w.lat or Lighting.GeographicLatitude
	for _, l in w.words or {} do
		l:Destroy()
	end
	if w.pane then
		w.pane:Destroy()
	end
end

return X
