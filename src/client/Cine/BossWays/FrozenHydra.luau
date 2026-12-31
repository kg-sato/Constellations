--!nocheck
-- Cine/BossWays/FrozenHydra (docs/BOSS_REVEALS.md): a gorge of black basalt at whose end a waterfall froze as it fell; the only film between walls. Its sign is a frozen pillar with three crowns; one
-- after the other lights up. 3 Behind the ice of the fall a head passes, dark, with burning eyes; a second one the other way and higher; a third comes up to the ice and looks at us. 4 Close: an eye as
-- large as a door behind the ice, which cracks from three places until the cracks meet, and bursts. 5 Out of the white come three heads, left, right, and high in the middle the king.
-- 6 Three strokes, three voices, and the middle one takes us. Its home is the hall behind the waterfall. All things happen three times here: that is how it moves.
-- Models: tools/art/boss_sets/FrozenHydra.py, skies: tools/boss_skies/FrozenHydra.py
local Flight = script.Parent.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local Shine = require(Flight:WaitForChild("Shine"))
local Sets = require(script.Parent.Parent:WaitForChild("Sets"))
local Stage = require(script.Parent.Parent:WaitForChild("BossStage"))

local TX = FXKit.T
local V, CF, ANG, RGB, rad, PI = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB, math.rad, math.pi
local smooth, span = Sets.Smooth, Sets.Span
local UP, WHITE = Vector3.yAxis, Color3.new(1, 1, 1)
local INSIDE, HIGH = Stage.INSIDE, Stage.HIGH

local LIGHT, BLUE, PALE = RGB(126, 226, 255), RGB(76, 140, 255), RGB(226, 246, 255)
local NEON = RGB(96, 184, 214) -- the same light as a neon part has to have it
local SNOW = RGB(220, 238, 250)
local ICE = { RGB(206, 234, 248), RGB(110, 176, 220), RGB(52, 104, 164) }
local STAND = V(9.4, 5.2, 9.6)
local FALL = V(0, 0, -98) -- where the frozen water stands
local COMES = V(6, 0, -84) -- where it stands once it is out
local SKY = { { 3, -4 }, { -10, 0 }, { 6, 2 }, { 0, 0 }, { 16, 4 }, { 12, 8 } } -- the light over the fall, painted 40 degrees over -Z: degrees to the right, lifted by
local CROWNS = { { "GlowWatch", 0, V(-20, 24, 6) }, { "GlowRoar", 0.36, V(22, 37, 6) }, { "GlowKing", 0.72, V(0, 62, 4) } } -- its lights in the order in which they wake: when, and where
local HEADS = { "R", "L", "" } -- the one that watches (on the left of the picture), the one that roars, the king
local FAR = CF(0, -4000, 0)
local CRACKS = { A = 0.3, B = 0.42, C = 0.54 } -- when each crack begins in the fourth picture

local function tint(list, color)
	for _, p in ipairs(list) do
		p.Color = color
	end
end

-- a soft ring in the air that turns to the lens: (at, size, how much of it shows)
local function airring(w, color)
	local a, g, im = Instance.new("Attachment"), Instance.new("BillboardGui"), Instance.new("ImageLabel")
	a.Parent = w.Hold
	g.LightInfluence, g.Brightness, g.Enabled, g.Adornee, g.Parent = 0, 1.2, false, a, a
	im.BackgroundTransparency, im.Image, im.ImageColor3, im.Size, im.Parent = 1, FXKit.tex("vfx_airring") or "", color, UDim2.fromScale(1, 1), g
	return function(at, size, much)
		g.Enabled = much > 0.01
		if g.Enabled then
			a.Position, g.Size, im.ImageTransparency = at, UDim2.fromScale(size, size), 1 - much
		end
	end
end

local function shaded(a, b)
	return Color3.new(a.R * b.R, a.G * b.G, a.B * b.B)
end

local function build(w, S, home)
	local few = S.few
	S.voices = {} -- three voices instead of the stage's one: rings out of each mouth, no mist before the faces
	for i = 1, 9 do
		S.voices[i] = airring(w, PALE)
	end
	w.air.rings = { Play = function(T, t0)
		for i, show in S.voices do
			local h, n = (i - 1) % 3, (i - 1) // 3
			local u = (T - t0 - 0.1 * h - 0.2 * n) / 0.9
			local on = u > 0 and u < 1 and w.shot == 6
			show(if on then w.Space:PointToObjectSpace(w.boss.Mark(({ "Mouth", "MouthR", "MouthL" })[h + 1])) else UP, 10 + (if h == 0 then 190 else 110) * math.clamp(u, 0, 1) ^ 0.8, if on then 0.7 * math.min(u / 0.12, 1) * (1 - u) ^ 1.2 else 0)
		end
	end }
	for _, side in { -1, 1 } do
		local m = w.Prop("FrozenHydraCliff", CF(88 * side, 0, -8) * ANG(0, if side < 0 then 0 else PI, 0))
		tint(Sets.Parts(m), RGB(128, 156, 212)) -- (the sun is warm, the rock must not be)
		table.insert(S.out, m)
	end
	table.insert(S.out, w.Prop("FrozenHydraPool", CF()))
	S.fall = w.Prop("FrozenHydraFall", CF(FALL))
	table.insert(S.out, S.fall)
	tint(Sets.Parts(S.fall), RGB(84, 114, 168)) -- deep enough that the pillar stands out before it
	S.pane = Sets.Parts(S.fall, "Pane")
	S.stump = w.Prop("FrozenHydraStump", CF(FALL + V(0, 0, 14)))
	S.sheet = w.Prop("FrozenHydraSheet", CF(INSIDE))
	S.clear = Sets.Parts(S.sheet, "Pane")
	for _, list in { S.pane, S.clear } do
		for _, p in list do
			p.Transparency, p.Reflectance, p.CastShadow = if list == S.pane then 0.7 else 0.55, 0.04, false
		end
	end
	S.crack = {}
	for name in CRACKS do
		for i = 1, 5 do
			table.insert(S.crack, { list = Sets.Parts(S.sheet, "Glow" .. name .. i), name = name, i = i })
		end
	end
	S.crowns = {}
	for i, q in CROWNS do
		local at = w.Light(0).Parent
		at.CFrame = w.Space * CF(q[3] + V(0, 0, 4))
		S.crowns[i] = { list = Sets.Parts(S.sign, q[1]), halo = Shine.Halo(at, { Color = LIGHT, Size = 46, Alpha = 0.75 }), at = q[2] }
	end
	S.shards = {}
	for i = 1, 6 do
		S.shards[i] = w.Prop("FrozenHydraShard", CF(), 0.28 + 0.07 * (i % 5))
	end
	local plain = Instance.new("Part") -- beyond everything a plain of snow
	plain.Name, plain.Size, plain.CFrame, plain.Color, plain.Material = "Plain", V(2040, 1, 2040), w.Space * CF(0, -6, -500), RGB(60, 84, 122), Enum.Material.SmoothPlastic
	plain.Anchored, plain.CanCollide, plain.CanQuery, plain.CanTouch, plain.CastShadow, plain.Parent = true, false, false, false, false, w.Folder
	table.insert(S.out, plain)
	-- snow that pours over the edges of the gorge in long veils, mist that lies at the foot of the fall and creeps toward us
	S.pour = {}
	for i, q in { { -62, 150, -40, 26 }, { 64, 176, -70, 30 }, { -70, 200, -84, 22 }, { 58, 120, 10, 20 }, { -54, 96, 40, 16 } } do
		if not few or i < 4 then
			local r = Stage.Stream(w, { Tex = Stage.SPRAY, Tile = 120, Speed = 0.5 + 0.08 * i, W0 = 0.6 * q[4], W1 = 1.8 * q[4], Segments = 10, Glow = 0.2, Color = ColorSequence.new(RGB(170, 204, 232), RGB(96, 136, 184)), Fade = { 0, 0.7, 0.15, 0.35, 0.7, 0.6, 1, 1 } })
			local a = V(q[1], q[2], q[3])
			r.At(a, a + V(-0.12 * q[1], -0.2 * q[2], 6), V(0.72 * q[1], 0.3 * q[2], q[3] + 10), V(0.66 * q[1], 2, q[3] + 14))
			S.pour[i] = r
		end
	end
	S.creep = { Stage.Mist(w, { High = 34, Color = RGB(118, 154, 190), Speed = 0.05, Tile = 200, Glow = 0.15 }), Stage.Mist(w, { High = 22, Color = RGB(92, 128, 170), Speed = -0.07, Tile = 150, Glow = 0.12 }) }
	S.creep[1].At(FALL + V(-120, 12, 26), FALL + V(120, 12, 26), 2)
	S.creep[2].At(FALL + V(-120, 8, 58), FALL + V(120, 8, 58), 1)
	S.burst = { Stage.Splash(w, if few then 7 else 12, { Color = SNOW }), Stage.Splash(w, if few then 5 else 9, { Color = SNOW }), Stage.Splash(w, if few then 4 else 6, { Color = SNOW }) }
	S.throw = Stage.Spray(w, 10, RGB(224, 240, 252), RGB(150, 186, 226))
	-- the light behind the ice, by which one sees what moves there
	local lit, gui, glow = Instance.new("Part"), Instance.new("SurfaceGui"), Instance.new("ImageLabel")
	lit.Name, lit.Size, lit.Color, lit.Material = "Behind", V(270, 220, 1), RGB(14, 40, 58), Enum.Material.Neon
	lit.Anchored, lit.CanCollide, lit.CanQuery, lit.CanTouch, lit.CastShadow = true, false, false, false, false
	gui.Face, gui.LightInfluence, gui.Brightness, gui.CanvasSize, gui.Parent = Enum.NormalId.Back, 0, 1.4, Vector2.new(512, 512), lit
	glow.BackgroundTransparency, glow.Image, glow.ImageColor3, glow.Size, glow.Parent = 1, TX.glow or "", RGB(110, 206, 246), UDim2.fromScale(1, 1), gui
	S.lit, S.glow = lit, glow
	-- its home, dark and still: a floor, four pillars, a black frame, and in it the falling water as one pale sheet. Before that its heads stand dark
	for _, q in { { "Hall", CF() }, { "Mouth", CF(0, -6, -70) }, { "Pier", CF(-196, -6, -10) }, { "Pier", CF(196, -6, -10) }, { "Pier", CF(-190, -6, 70) }, { "Pier", CF(190, -6, 70) }, { "Shard", CF(15.5, 7.6, 70) * ANG(PI / 2, 0, -0.4), 0.42 } } do
		tint(Sets.Parts(home("FrozenHydra" .. q[1], q[2], q[3])), if q[1] == "Mouth" then RGB(64, 80, 120) else RGB(120, 140, 190)) -- (nothing light behind the words)
	end
	-- soft light on the pillar, on the ice before us, on its breast and at home. Each burns from the beginning: the engine needs about a second until a lamp lights anything
	for _, q in { { V(0, 26, 48), 0.6 }, { INSIDE + V(-14, 24, 34), 0.9 }, { COMES + V(4, 44, 74), 0.5 }, { HIGH + V(0, 40, 70), 0.7 } } do
		local l = w.Light(60)
		l.Color, l.Brightness, l.Parent.Position = RGB(190, 226, 255), q[2], w.Space * q[1]
	end
	S.shaft = Stage.Shafts(w, { Color = RGB(176, 222, 255) }) -- what falls through the gorge onto the pillar
	S.shaft.x.Width0, S.shaft.x.Width1 = 50, 120
	S.shaft.At(V(20, 330, -170), V(0, 6, -8))
	local pale, shine, veil = Instance.new("Part"), Instance.new("SurfaceGui"), Instance.new("ImageLabel")
	pale.Name, pale.Size, pale.CFrame, pale.Color, pale.Material = "PaleFall", V(470, 260, 1), w.Space * CF(HIGH + V(0, 124, -112)), RGB(74, 108, 126), Enum.Material.Neon
	pale.Anchored, pale.CanCollide, pale.CanQuery, pale.CanTouch, pale.CastShadow = true, false, false, false, false
	shine.Face, shine.LightInfluence, shine.Brightness, shine.CanvasSize, shine.Parent = Enum.NormalId.Back, 0, 1.3, Vector2.new(512, 512), pale
	veil.BackgroundTransparency, veil.Image, veil.ImageColor3, veil.ImageTransparency, veil.Size, veil.Parent = 1, TX.glow or "", RGB(232, 248, 255), 0.25, UDim2.fromScale(1, 1), shine
	table.insert(S.home, pale)
	pale.Parent = w.Folder
	-- cold that lies on the floor and creeps toward us
	S.cold = {}
	for i, q in { { -40, 26, 62, 0.05 }, { 24, 20, 46, -0.07 }, { 74, 11, 26, 0.09 } } do -- z, how high its middle lies, how high it is, how fast
		S.cold[i] = Stage.Mist(w, { High = q[3], Color = RGB(150, 190, 220), Speed = q[4], Tile = 3 * q[3], Glow = 0.2, Tex = "vfx_fog" })
		S.cold[i].At(HIGH + V(-210, q[2], q[1]), HIGH + V(210, q[2], q[1]), 2)
	end
	S.water = {}
	for i = 1, if few then 6 else 9 do -- broad quiet strands that run down before it
		local r = Stage.Stream(w, { Tex = Stage.SPRAY, Tile = 190, Speed = 0.9 + 0.2 * (i % 3), W0 = 84, W1 = 92, Segments = 6, Glow = 0.5, Color = if i % 2 == 0 then RGB(236, 250, 255) else RGB(120, 178, 214), Fade = { 0, 0.6, 0.3, 0.5, 0.8, 0.6, 1, 1 } })
		local a = HIGH + V((i - 0.5) / (if few then 6 else 9) * 300 - 150, 250, -106 + 2 * (i % 2))
		r.At(a, a - UP * 80, a - UP * 170, a - UP * 250)
		S.water[i] = r
	end
	-- how dark its body is: what passes behind the ice is only an outline
	local dark, body = nil, {}
	S.ice = {} -- the ice of its crowns, by itself
	for _, j in w.boss.order do
		for _, p in ipairs(w.boss.list[j]) do
			if p.Name:find("_P__", 1, true) then
				table.insert(body, p)
			elseif p.Name:find("_Crown__", 1, true) then
				table.insert(S.ice, p)
			end
		end
	end
	S.shade = function(c)
		if not S.own then -- what the stage has painted it in: white, or the colour of a rare one, which its crowns wear too
			S.own = {}
			for _, p in ipairs(body) do
				S.own[p] = p.Color
			end
			for _, p in S.ice do
				S.own[p] = body[1].Color
				p.TextureID = body[1].TextureID
			end
		end
		if dark ~= c then
			dark = c
			for _, p in ipairs(body) do
				p.Color = shaded(S.own[p], c)
			end
		end
	end
end

-- one of the three heads by itself, its hinge at `at` (world), its neck behind it
local function hang(boss, t, at, gape, k)
	local head = boss.at["Head" .. t]
	boss.Hang("Head" .. t, at, k)
	boss.Hang("Jaw" .. t, at * CF((boss.at["Jaw" .. t] - head) * k) * Stage.Turn({ gape }), k)
	boss.Hang("Neck" .. t, at * CF((boss.at["Neck" .. t] - head) * k), k)
end

-- far away: its eyes keep their light where a joint was last
local function away(boss, t)
	for _, n in { "Head", "Jaw", "Neck" } do
		boss.frame[n .. t] = FAR
	end
end

-- when each head comes out of the white
local function comes(K, i)
	return K.rise + 0.06 + 0.4 * (i - 1)
end

local X = Stage.New({
	Id = "FrozenHydra",
	Light = LIGHT, High = BLUE, Pale = PALE, EyeLight = RGB(150, 236, 255), LampColor = RGB(176, 220, 255), White = RGB(222, 242, 252), Dark = RGB(8, 16, 38),
	Dead = 0.05, Burn = 0.8, Dim = { 0.5, 0.6 },
	-- its own seconds: the heads pass; the ice bursts; each head comes out
	Times = { strike = 9.25, bolt = 9.42, roar = 9.9, gulp = 10.6, home = 11.3, word = 11.82, still = 12.7, End = 14.5, burst = 7.56 },
	Stills = { 1.6, 3.95, 6.2, 7.3, 9.15, 10.2, 13.2 },
	Sign = { At = V(0, 0, 0), Fire = V(0, 40, 8), Behind = V(0, 14, -44), Top = V(0, 76, 0), Spark = 20, Tint = RGB(150, 172, 206), Sleep = { RGB(20, 44, 78), RGB(20, 44, 78) },
		Tips = { V(-26, 34, 8), V(-14, 34, 8), V(38, 46, 6), V(-10, 70, 6), V(0, 76, 6), V(10, 70, 6) } },
	Stand = STAND,
	Sky = { "72226592188694", "108702277821238", "101144911116723", "81752180285501", "110917999135994", "77453320878619" }, -- Bk Dn Ft Lf Rt Up
	GreySky = { "120419133097482", "94250375295922", "92429527204098", "72217397968556", "87979715639218", "79153356941533" },
	HomeSky = { "102575822645091", "75175604523000", "92455028732466", "121784088077592", "99985064292606", "91329039080174" },
	EyeAt = function(_, shot)
		return Stage.Toward(SKY[shot][1], 44 + SKY[shot][2])
	end,
	SkyTurn = function(_, T, shot)
		return ANG(0, -rad(SKY[shot][1] + 0.4 * T), 0) * ANG(rad(SKY[shot][2]), 0, 0)
	end,
	Suns = { { 10.6, -25, 0.7 }, { 10.6, -25, 0.7 }, { 14.6, 40, 1 }, { 14.6, 46, 1.4 }, { 15.2, 10, 1.3 }, { 9.4, 58, 1.7 } },
	Storm = { ClockTime = 10.6, Brightness = 1.3, ExposureCompensation = 0, FogEnd = 9000, Ambient = RGB(84, 112, 160), OutdoorAmbient = RGB(92, 122, 172), AtmosphereDensity = 0.3, AtmosphereColor = RGB(126, 164, 204), AtmosphereDecay = RGB(60, 86, 136) },
	Hall = { ClockTime = 11, Brightness = 1.7, ExposureCompensation = 0, FogEnd = 9000, Ambient = RGB(84, 118, 166), OutdoorAmbient = RGB(92, 128, 178), AtmosphereDensity = 0.22, AtmosphereColor = RGB(120, 190, 236), AtmosphereDecay = RGB(40, 90, 160) },
	Mist = RGB(120, 156, 196), MistMuch = 0.4, MistSpeed = 14,
	Grade = { Tint = RGB(236, 244, 255), Contrast = 0.08, Saturation = -0.06, Brightness = 0, In = 0.05 },
	Air = function() -- needles of ice that sink through the gorge
		return { tex = TX.twinkle or TX.glow, book = if TX.twinkle then "loop" else nil, Box = V(120, 70, 110), rate = 60, life = NumberRange.new(1.6, 2.8), size = FXKit.seq({ 0, 0.9, 0 }, 0.5), alpha = FXKit.fade(0.1, 0.2, 0.6), speed = NumberRange.new(0.4, 1.4), accel = V(1.4, -5, 2), light = 0.8,
			color = ColorSequence.new(RGB(214, 240, 255)) }
	end,
	HomeAir = function() -- drops off the fall
		return { tex = TX.glow, Box = V(140, 90, 120), rate = 34, life = NumberRange.new(2.4, 4), size = FXKit.seq({ 0.3, 0.5, 0.3 }, 0.2), alpha = FXKit.fade(0.15, 0.2, 0.6), speed = NumberRange.new(0.5, 1.6), accel = V(0, -2, 0), light = 0.8, color = ColorSequence.new(RGB(220, 246, 255)) }
	end,
	Build = build,
	Sounds = { voice = "VoiceDragon", wake = "CrystalRing", bed = "BedIce", home = "SurfRide", choir = "ChoirSwell" },
	VoicePitch = 0.52,

	Rim = "Body", RimWide = 1.3,
	Drips = { "Mouth", "MouthL", "MouthR" },
	Floaters = { Color = RGB(222, 246, 255), Rise = -0.8 },
	Wind = V(5, -30, 6), Depth = { [4] = 60 }, ShaftMuch = 0.5, FoamColor = SNOW,
	Banks = { { 0.5, 0.45, 0.25, 0.25 }, { 0.4, 0.3, 0.2, 0.2 }, { 0, 0.1, 0, 0.1 }, { 0, 0, 0, 0 }, { 0.3, 0.5, 0.35, 0.4 }, { 0.4, 0.3, 0.2, 0.2 } },
	EyeSize = 14,
	Lens = { From = COMES + V(-4, 3.4, 92), To = COMES + V(-1, 5, 78), Sky = 10, Mm = { 22, 21 } },
	Gape = 24,
	Maw = V(0, -6, -6),
	Stroke = { From = V(6, 400, -150), To = { "Crown", "CrownR", "CrownL" } },
	Home = { At = V(0, -84, -6), Turn = 0, Scale = 1.9, Him = V(15, 9.6, 70), HimTurn = 12 },
	Poses = {
		rise = { Neck = { 4 }, Head = { 4 }, Jaw = { 2 }, HeadL = { 4 }, JawL = { -16 }, HeadR = { -4 }, JawR = { 4 } },
		struck = { Neck = { 10 }, Head = { 10 }, Jaw = { 0 }, HeadL = { 6, 0, -4 }, JawL = { -14 }, NeckR = { -2 }, HeadR = { 4 }, JawR = { 2 } },
		roar = { Neck = { 17 }, Head = { -19 }, Jaw = { 24 }, NeckL = { 0, 6, 0 }, HeadL = { -4, 0, -8 }, JawL = { 6 }, NeckR = { -8, -6, 0 }, HeadR = { -8 }, JawR = { 30 } },
		gulp = { Neck = { 24 }, Head = { -14 }, Jaw = { 24 }, HeadL = { 2, 0, -8 }, JawL = { 2 }, NeckR = { -8 }, HeadR = { -4 }, JawR = { 20 } },
		home = { Neck = { 6 }, Head = { 8 }, Jaw = { 2 }, NeckL = { 0, 12, 0 }, HeadL = { 6, 0, -14 }, JawL = { -6 }, NeckR = { -46, 0, 0 }, HeadR = { 40 }, JawR = { 8 } },
	},
	Breath = function(m) -- each head breathes in its own time
		local function s(speed, off)
			return if m.home or m.open < 0.5 then math.sin(speed * m.T + off) else 0
		end
		local t = m.tremble
		return {
			Body = { -0.5 * m.breath, 0.6 * t }, Neck = { 1.4 * s(1.7, 0), 0, 2.4 * s(0.9, 0) + 0.8 * t }, Head = { -1.6 * s(1.7, 0.8), 1.2 * t, 1.4 * t }, Jaw = { 2 * s(1.7, 0) },
			NeckL = { 1.8 * s(1.5, 2), 0, 3.4 * s(0.8, 1) - t }, HeadL = { -2 * s(1.5, 2.6), 0, 1.4 * t }, NeckR = { 1.6 * s(1.3, 4), 0, 3.4 * s(0.7, 3) + t }, HeadR = { -2 * s(1.3, 4.6), 0, -1.4 * t }, Tail2 = { 0, 0, 6 * s(1.1, 0) },
		}
	end,
	Root = function(w, T, shot, K) -- it walks out of the hole, step by step
		local u = smooth(span(T, K.rise - 0.2, K.strike))
		return CF(COMES + V(0, -10 * (1 - u), -44 * (1 - u))) * ANG(0, PI + 0.05, 0)
	end,
	Limbs = function(w, T, shot, K, turns) -- the heads come out of the white one after another
		if shot ~= 5 then
			return
		end
		for i, t in HEADS do
			local at = comes(K, i)
			local u = span(T, at, at + 0.3) ^ 1.8
			local back = (1 - u) - 0.12 * Stage.Swing(T - at - 0.3, 11, 5)
			local n, h = "Neck" .. t, "Head" .. t
			turns[n] = Stage.Turn(if t == "" then { -48 * back } else { -30 * back, 0, (if t == "L" then 1 else -1) * 34 * back }) * (turns[n] or CFrame.identity)
			turns[h] = Stage.Turn(if t == "" then { 44 * back } else { 34 * back }) * (turns[h] or CFrame.identity)
		end
	end,

	Shots = function(w, K)
		return {
			-- up the gorge, low over the ice: the pillar before the fall; close under it, from crown to crown
			{ Cam = { V(-17, 3, 156), V(-11, 3.4, 126) }, Look = { V(6, 50, -10), V(5, 46, -10) }, Mm = { 19, 19.5 }, Hand = 0.12, Ease = "Out" },
			{ Cam = { V(-13, 4.6, 60), V(-9, 4.2, 52) }, Look = function()
				local T = w.now or 0
				local at = V(-10, 30, 0):Lerp(V(10, 35, 0), smooth(span(T, K.wake + 0.1, K.wake + 0.6)))
				return w.Space * at:Lerp(V(2, 50, 0), smooth(span(T, K.wake + 0.5, K.wake + 1)))
			end, Mm = { 19, 20 }, Roll = { 2, 0 }, Hand = 0.12 },
			-- past the pillar to the ice of the fall
			{ Cam = { V(-42, 4.4, 30), V(-37, 5, -8), V(-17, 6, -38) }, Look = function()
				local T = w.now or 0
				local at = V(-4, 38, FALL.Z):Lerp(V(4, 54, FALL.Z), smooth(span(T, K.light + 0.7, K.light + 1.3)))
				return w.Space * at:Lerp(V(0, 60, FALL.Z), smooth(span(T, K.light + 1.3, K.light + 1.9)))
			end, Mm = { 18, 18.5 }, Hand = 0.2, Ease = "InOut" },
			-- before the ice
			{ Cam = { INSIDE + V(-13, 7, 47), INSIDE + V(-8, 7.6, 38) }, Look = { INSIDE + V(2, 28, 0), INSIDE + V(0, 30, 0) }, Mm = { 19, 20 }, Hand = 0.22, Ease = "Out" },
			{ Cam = { V(-7, 2.2, 12), V(-4, 2.2, -4) }, Look = { V(4, 34, -84), V(6, 42, -84) }, Mm = { 18.5, 19 }, Hand = 0.45, Ease = "Out" },
		}
	end,

	Cues = function(w, K, cue, sound)
		local FX = w.FX
		local function chunks(at, n, r, dir, speed, size, life)
			FX.Chunks({ At = w.Space * at, N = n, R = r, Dir = dir, Spread = 0.9, Speed = speed, Size = size, Life = life, G = 80, Near = 9, Colors = ICE })
		end
		sound(0, "WindLoop", 0.3)
		for i, q in CROWNS do
			sound(K.wake + q[2], "CrystalPing", 0.4, 0.6 + 0.14 * i)
			cue(K.wake + q[2] + 0.02, { Sfx = "IceCrack", Opts = { Volume = 0.35, Pitch = 0.6 + 0.1 * i }, Shake = { 0.25, 0.25 }, Do = function()
				chunks(q[3], 7, 6, UP, 16, { 0.5, 1.6 }, 1.1)
			end })
		end
		for i, at in { K.light + 0.3, K.light + 0.9, K.light + 1.6 } do
			sound(at, "MonsterBreath", 1.3, 0.62 - 0.08 * i)
			sound(at - 0.05, "WhooshLow", 0.35, 0.8 - 0.1 * i)
		end
		sound(K.light + 1.95, "EyeOpen", 0.45, 0.6)
		for name, at in CRACKS do
			cue(K.near + at, { Sfx = "IceCrack", Opts = { Volume = 0.6, Pitch = 0.6 + at }, Shake = { 0.4, 0.3 }, Do = function()
				chunks(INSIDE + (if name == "A" then V(-38, 12, 8) elseif name == "B" then V(36, 54, 8) else V(21, 2, 8)), 6, 4, V(0, 0.4, 1), 22, { 0.6, 1.8 }, 1)
			end })
		end
		cue(K.burst, { Sfx = "IceBurst", Opts = { Volume = 0.8, Pitch = 0.6 }, Shake = { 1.6, 0.7 }, Do = function()
			chunks(INSIDE + V(0, 26, 4), 30, 34, V(0, 0.2, 1), 90, { 1.5, 6 }, 1)
		end })
		sound(K.burst + 0.03, "GlassCrash", 0.45, 0.6)
		cue(K.rise, { Sfx = "SnowBurst", Opts = { Volume = 0.6, Pitch = 0.6 }, Shake = { 1.2, 0.8 }, Do = function()
			chunks(FALL + V(0, 40, 20), 12, 36, V(0, 0.5, 1), 60, { 2, 6 }, 1.4)
		end })
		for i = 1, 3 do
			local at = comes(K, i)
			cue(at + 0.24, { Sfx = if i == 3 then "HitBoom" else "WhooshBig", Opts = { Volume = 0.45, Pitch = 0.8 - 0.1 * i }, Shake = { 0.5 + 0.2 * i, 0.3 } })
			sound(at + 0.2, "VoiceScreech", 0.3, 0.6 - 0.06 * i)
		end
		sound(K.roar + 0.08, "VoiceScreech", 0.6, 0.55) -- the other two
		sound(K.roar + 0.16, "VoiceBear", 0.7, 0.55)
	end,

	Him = function(w, T, shot, K)
		if shot == 3 then
			return CF(20, 0, -52), V(0, 60, FALL.Z)
		elseif shot == 4 then
			return CF(INSIDE + V(15, 0, 14 + 9 * smooth(span(T, K.near + 0.4, K.near + 1)))), INSIDE + V(0, 34, -10)
		elseif shot >= 5 then
			return CF(24, 0, -44), COMES + V(0, 80, 0)
		end
		return nil
	end,

	Step = function(w, T, shot, K)
		local S = w.Set
		local out = shot ~= 4 and shot ~= 7
		w.Show(S.pane, shot <= 3)
		w.Show({ S.stump }, shot == 5 or shot == 6)
		-- one crown after the other
		for i, q in S.crowns do
			local t = T - K.wake - q.at
			local u = smooth(span(t, 0, 0.3))
			local lit = (0.05 + 0.95 * u) * w.beat
			for _, p in q.list do
				p.Color = RGB(18, 38, 66):Lerp(NEON:Lerp(WHITE, 0.55 * (1 - span(t, 0.05, 0.5))), lit)
			end
			q.halo.Show(if shot <= 3 then 0.9 * u * w.beat else 0)
		end
		for _, r in S.pour do
			r.x.Enabled = out
		end
		for i, m in S.creep do
			m.Show(if out then 0.6 - 0.15 * i else 0)
		end
		-- the light behind the ice
		if shot == 3 then -- the light has left the crowns: it is behind the ice now
			S.aura.Show(0.16)
			S.core.Show(0)
			for _, q in S.crowns do
				q.halo.Show(0.35)
			end
		end
		w.Show({ S.lit }, shot == 3)
		S.lit.CFrame = w.Space * CF(FALL + V(0, 78, -113))
		S.glow.ImageTransparency = 0.75 - 0.6 * smooth(span(T, K.light, K.light + 0.4))
		-- the ice before us: three cracks that run until they meet
		local whole = shot == 4 and T < K.burst
		w.Show({ S.sheet }, whole)
		for _, q in S.crack do
			local age = T - K.near - CRACKS[q.name] - 0.075 * (q.i - 1)
			for _, p in q.list do
				p.Transparency = if age > 0 then 0 else 1
				p.Color = NEON:Lerp(WHITE, 0.8 * (1 - span(age, 0, 0.3)))
			end
		end
		-- and its pieces, past us
		for i, m in S.shards do
			local on = shot == 4 and T >= K.burst or shot == 5 and T < K.rise + 0.7
			w.Show({ m }, on)
			if on then
				local t = T - (if shot == 4 then K.burst else K.rise)
				local a = 2.4 * i
				local from = if shot == 4 then INSIDE + V(30 * math.cos(a), 30 + 22 * math.sin(a), 0) else FALL + V(40 * math.cos(a), 60 + 40 * math.sin(a), 18)
				local way = V((if math.cos(a) < 0 then -1 else 1) * (70 + 30 * math.abs(math.cos(a))), 34 * math.sin(a), 150 + 30 * (i % 3)) -- to the sides, not before its heads
				m:PivotTo(w.Space * CF(from + way * t - UP * 40 * t * t) * ANG(2.2 * t + i, 1.7 * t + 2 * i, 1.3 * t))
			end
		end
		local a, b, c = S.burst[1], S.burst[2], S.burst[3]
		if shot == 5 or shot == 6 then
			a.Play(T, K.rise - 0.1, FALL + V(0, 0, 10), 74, 170)
			b.Play(T, K.rise + 0.3, COMES + V(0, 0, 8), 64, 80)
			c.Play(T, K.rise + 0.74, COMES + V(0, 0, 0), 84, 110)
			S.throw(1, 10, COMES, 60, 46 * smooth(span(T, K.rise - 0.1, K.rise + 0.25)) * (1 - 0.94 * smooth(span(T, K.rise + 0.9, K.bolt + 0.2))), true)
		else
			a.Play(-9, 0, UP, 1, 1)
			b.Play(if shot == 4 then T else -9, K.burst - 0.02, INSIDE + V(0, 8, 4), 30, 60)
			c.Play(-9, 0, UP, 1, 1)
			S.throw(1, 10, Vector3.zero, 1, 0, false)
		end
		S.shaft.Show(if shot <= 2 then 0.8 else 0)
		for _, r in S.water do
			r.x.Enabled = shot == 7
		end
		for i, m in S.cold do
			m.Show(if shot == 7 then 0.9 - 0.15 * i else 0)
		end
	end,

	Late = function(w, T, shot, K)
		local S, boss = w.Set, w.boss
		if shot <= 5 then
			S.shade(if shot == 3 then RGB(14, 24, 46) elseif shot == 4 then RGB(34, 56, 92) else WHITE)
		end
		if shot == 3 then -- a head passes, a second one, a third looks at us
			local seen = {}
			local function pass(t, u, at)
				local on = u > 0 and u < 1
				for _, n in { "Head", "Jaw", "Neck" } do
					seen[n .. t] = on or nil
				end
				if on then
					hang(boss, t, w.Space * at, if t == "L" then -14 else 4, 2.1)
				else
					away(boss, t)
				end
			end
			local a, b = span(T, K.light + 0.1, K.light + 1.05), span(T, K.light + 0.72, K.light + 1.6)
			local c = smooth(span(T, K.light + 1.3, K.light + 1.95))
			pass("R", a, CF(FALL + V(-104 + 208 * a, 34 + 6 * math.sin(3 * a), -52)) * ANG(0, -PI / 2 - 0.35, 0))
			pass("L", b, CF(FALL + V(108 - 216 * b, 66 - 6 * math.sin(3 * b), -54)) * ANG(0, PI / 2 + 0.35, 0))
			pass("", if c > 0 then 0.5 else 0, CF(FALL + V(0, 26 + 46 * c, -88 + 16 * c)) * ANG(0, PI, 0) * Stage.Turn({ 14 - 6 * c }))
			boss.Only(seen)
			w.lit = { 1, 0.3, 0.3 }
		elseif shot == 4 then -- an eye behind the ice: it comes in from the right, stands still, and then it comes through
			local u, v = 1 - (1 - span(T, K.near - 0.1, K.near + 0.75)) ^ 2.2, span(T, K.burst, K.rise + 0.05) ^ 1.5
			away(boss, "L")
			away(boss, "R")
			boss.Only({ Head = true, Jaw = true, Neck = true })
			hang(boss, "", w.Space * CF(INSIDE + V(58 - 40 * u, 26 + 2 * u, -34 + 22 * v)) * ANG(0, PI - 0.62 + 0.3 * v, 0) * Stage.Turn({ 6 - 14 * v }), 2 + 20 * v, 1.9)
			w.lit = { 1, 0.5, 0.4 }
			S.lamp.Parent.Position, S.lamp.Brightness = w.Space * (INSIDE + V(-10, 20, 24)), 0.5
		end
	end,
})

-- until its time comes a head is no more than a shadow in the hollow: no eyes, no crown
local late = X.Late
function X.Late(w, film)
	late(w, film)
	local boss, S = w.boss, w.Set
	if w.shot <= 4 then -- behind the ice its crowns are as dark as it is
		tint(S.ice, RGB(20, 34, 62))
	end
	if w.shot ~= 5 then
		if S.shadows then -- (also when a click jumps out of the middle of it)
			S.shadows = nil
			S.shade(RGB(254, 254, 254))
		end
		if w.shot >= 6 then -- its white teeth fill the picture as it takes us: in its own shadow they are no flash before the white that follows
			local k = if w.shot == 6 then math.floor(8 * smooth(span(w.now, w.K.gulp, w.K.gulp + 0.22))) / 8 else 0
			if S.near ~= k then
				S.near = k
				S.shade(RGB(254, 254, 254):Lerp(RGB(104, 128, 166), k))
			end
			local home = w.shot == 7 -- there it stands dark before the light; only its crowns are white, and their light is warm
			for _, p in S.ice do
				p.Color = S.own[p]
			end
			if home then
				S.shade(RGB(78, 98, 142))
				tint(boss.crown, RGB(255, 204, 180))
			end
		end
		return
	end
	S.shadows = true
	for i, t in HEADS do
		local u = smooth(span(w.now, comes(w.K, i) - 0.04, comes(w.K, i) + 0.2))
		for _, n in { "Neck", "Head", "Jaw" } do
			for _, p in ipairs(boss.list[n .. t]) do
				p.Color = if S.own[p] then shaded(S.own[p], RGB(12, 20, 40):Lerp(WHITE, u)) else Color3.new(0, 0, 0):Lerp(p.Color, u)
			end
		end
		if t == "" then -- the stage's glow round its crown
			S.halo.Show(0.38 * u)
		end
		for _, q in S.gaze do
			if boss.mark[q.name][1] == "Head" .. t then
				q.h.Show(0.55 * u)
			end
		end
	end
end

return X
