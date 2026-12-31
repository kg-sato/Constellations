--!nocheck
-- Cine/BossWays/AuroraWyrm (docs/BOSS_REVEALS.md): the frozen sea at the end of the world, polar night. Its sign is a crown of five blades of ice on a black rock, a piece of northern
-- light burns in it. 3 The light goes up as a ribbon into the eye of the sky; a coil winds round it, then all of it once, far off. 4 Inside the ribbon its flank passes the lens, an
-- eye glows ahead. 5 The ice breaks and it rises out of the sea. Its home is a hall under the ice. Models: tools/art/boss_sets/AuroraWyrm.py, skies: tools/boss_skies/AuroraWyrm.py
local Flight = script.Parent.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local Shine = require(Flight:WaitForChild("Shine"))
local Sets = require(script.Parent.Parent:WaitForChild("Sets"))
local Stage = require(script.Parent.Parent:WaitForChild("BossStage"))

local TX = FXKit.T
local V, CF, ANG, RGB, rad, PI = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB, math.rad, math.pi
local smooth, span, grey, toward = Sets.Smooth, Sets.Span, Stage.Grey, Stage.Toward
local UP, WHITE = Vector3.yAxis, Color3.new(1, 1, 1)
local HIGH, INSIDE = Stage.HIGH, Stage.INSIDE

local LIGHT, VIOLET, PALE = RGB(92, 255, 176), RGB(150, 116, 255), RGB(206, 255, 236)
local BANDS = { RGB(40, 205, 120), RGB(36, 190, 160), RGB(36, 150, 205), RGB(92, 104, 226), RGB(132, 76, 232) } -- the snake's belly from the tail to the head
local RINGS, LONG = 38, 7.6 -- how many rings the snake has, how long each is
local FIRE, STAND = V(0, 17, 7), V(5, 6, 23)
local EYES = { { 13, 34 }, { 22, 47 }, { 58, 36 }, { 0, 12 }, { 7, 33 }, { 19, 50 } }
local SEA_AT = V(0, 0, -78) -- where it rises
local BREAKS = V(-54, 0, 40) -- the floe that breaks in the first picture
local FLOES = { { "Floe", -92, 4, 20, 1 }, { "Floe", 74, -22, 200, 1.15 }, { "FloeSmall", 52, 84, 60, 1 }, { "FloeSmall", -62, 96, 130, 1.1 }, { "Floe", -104, -52, 80, 1.3 }, { "FloeSmall", 84, 40, 10, 1.2 },
	{ "Floe", 130, -120, 140, 1.6 }, { "FloeSmall", 14, 150, 250, 0.8 } } -- model, x, z, turn, size
local BERGS = { { -430, -520, 24, 1.5 }, { 470, -560, -30, 1.7 }, { -760, -340, 60, 1.6 }, { 800, -260, -64, 1.6 } } -- x, z, turn, size
local ICE = { RGB(178, 232, 246), RGB(128, 164, 214), RGB(74, 104, 164) }
local CAM3 = V(-44, 5, 116)
local FRONT = { Head = true, Jaw = true, FinL = true, FinR = true, WingL = true, WingR = true } -- what the snake in the sky wears of the creature
local SPRAY = RGB(214, 232, 246)
local ALONG = CFrame.fromMatrix(Vector3.zero, V(1, 0, 0), V(0, 0, -1), V(0, 1, 0)) -- its column stands up in the model, a snake lies along -Z, its belly down

-- its body as a long snake: a chain of rings on a way. s = how far along the way its head is; o.Back(p, dir) = the way its back lies there (world)
local function snake(w, way, long, s, o)
	local S, b = w.Set, w.boss
	local size = o.Size or 1
	for i, q in S.rings do
		local at = s - (i + 0.5) * LONG * size
		local on = at > 0 and at < long
		w.Show(q, on)
		if on then
			local p, dir = way(at / long)
			local k = size * (0.3 + 0.7 * smooth((#S.rings - i) / 13)) -- thinner toward the tail
			local cf = CFrame.lookAlong(w.Space * p, dir, o.Back(p, dir))
			for n, r in ipairs(q) do
				if q.k ~= k then
					r.Size = q.size[n] * k
				end
				Stage.Put(r, cf * (q.rel[n].Rotation + q.rel[n].Position * k))
			end
			q.k = k
			if o.Near then -- the plates of nine rings: each stays on its ring while that is close, then it goes to the next one
				local d = p.Z - o.Near
				if d < 4.6 * LONG * size and d > -4.4 * LONG * size then
					local f = S.flank[i % 9 + 1]
					w.Show(f, true)
					f.seen = true
					for n, r in ipairs(f) do
						r.Size = f.size[n] * k
						Stage.Put(r, cf * (f.rel[n].Rotation + f.rel[n].Position * k))
					end
					for _, g in f.glow do
						g.Color = q.band
					end
				end
			end
			if i == 5 and o.Head then
				for _, j in { "WingL", "WingR" } do
					b.Hang(j, cf * ALONG * CF(b.at[j].X * k, 0, 0) * ANG(0, 0, (if j == "WingL" then 1 else -1) * rad(o.Flap or 0)), k)
				end
			end
		end
	end
	if o.Head then
		local p, dir = way(math.clamp(s / long, 0, 1))
		b.Hang("Head", CFrame.lookAlong(w.Space * p, dir, o.Back(p, dir)), size)
		b.Hang("Jaw", b.frame.Head * CF((b.at.Jaw - b.at.Head) * size) * ANG(rad(o.Jaw or 14), 0, 0), size)
		for _, j in { "FinL", "FinR" } do
			b.Hang(j, b.frame.Head * CF((b.at[j] - b.at.Head) * size), size)
		end
	end
end

local function build(w, S, home)
	local few = S.few
	table.insert(S.place, w.Prop("AuroraWyrmRock", CF()))
	S.floes = {}
	for i, f in FLOES do
		local at = CF(f[2], 0, f[3]) * ANG(0, rad(f[4]), 0)
		S.floes[i] = { m = w.Prop("AuroraWyrm" .. f[1], at, f[5]), at = at }
		table.insert(S.out, S.floes[i].m)
	end
	S.halves = { w.Prop("AuroraWyrmFloeA", CF(BREAKS)), w.Prop("AuroraWyrmFloeB", CF(BREAKS)) }
	S.raft = w.Prop("AuroraWyrmFloe", CF(16, 0, 14), 0.62) -- what is left for him to stand on when it rises
	table.insert(S.out, S.raft)
	for _, b in BERGS do
		table.insert(S.out, w.Prop("AuroraWyrmBerg", CF(b[1], -4, b[2]) * ANG(0, rad(b[3]), 0), b[4]))
	end
	local plain = Instance.new("Part") -- under the water and beyond it a dark plain
	plain.Name, plain.Size, plain.CFrame, plain.Color, plain.Material = "Plain", V(2040, 1, 2040), w.Space * CF(0, -3, -500), RGB(20, 28, 58), Enum.Material.SmoothPlastic
	plain.Anchored, plain.CanCollide, plain.CanQuery, plain.CanTouch, plain.CastShadow, plain.Parent = true, false, false, false, false, w.Folder
	table.insert(S.out, plain)
	-- the rings of the snake
	S.rings = {}
	for i = 1, RINGS do
		local q = { size = {}, rel = {} }
		for k, p in Sets.Parts(w.Prop("AuroraWyrmRing", CF())) do
			q[k], q.size[k], q.rel[k] = p, p.Size, w.Space:ToObjectSpace(p.CFrame)
			if p.Name:find("Glow", 1, true) then
				local u = (1 - i / RINGS) * (#BANDS - 1)
				local n = math.min(math.floor(u) + 1, #BANDS - 1)
				p.Color = BANDS[n]:Lerp(BANDS[n + 1], u - n + 1)
				q.band = p.Color
			end
		end
		S.rings[i] = q
	end
	-- plates with light along their edges for the rings that are close to the lens
	S.flank = {}
	for i = 1, 9 do
		local q = { size = {}, rel = {}, glow = {} }
		for k, p in Sets.Parts(w.Prop("AuroraWyrmFlank", CF())) do
			q[k], q.size[k], q.rel[k] = p, p.Size, w.Space:ToObjectSpace(p.CFrame)
			if p.Name:find("Glow", 1, true) then
				table.insert(q.glow, p)
			end
		end
		S.flank[i] = q
	end
	S.past = {} -- spray that runs past between the lens and its flank
	for i = 1, if few then 4 else 7 do
		S.past[i] = Stage.Stream(w, { Tex = if i % 2 == 0 then Stage.SPRAY else Stage.STRANDS, Tile = 70 + 20 * (i % 3), Speed = 4.5 + i % 3, W0 = 5 + 2 * (i % 3), W1 = 12, Segments = 10, Glow = 0.5, Color = ColorSequence.new(PALE, SPRAY), Fade = { 0, 1, 0.12, 0.45, 0.7, 0.5, 1, 1 } })
		local a = 2.1 + 0.42 * i
		local d = V(math.cos(a), math.sin(a), 0)
		S.past[i].At(INSIDE + d * 11 + V(-3, 0, 16), INSIDE + d * 12 + V(-4, 0, -30), INSIDE + d * 11 + V(-5, 0, -90), INSIDE + d * 8 + V(0, 0, -190))
	end
	-- the ribbon: many sheets of fine lines, each on a way of its own
	S.ribbon = {}
	for i = 1, if few then 12 else 20 do
		local u, dark, veil = i / 20, i % 5 == 0, i % 4 == 1 -- a veil of fine lines, broad ones that one can follow, and dark ones between them
		local c = if dark then RGB(10, 58, 92) elseif i % 3 == 0 then VIOLET else LIGHT:Lerp(PALE, 0.5 * (i % 2))
		local clear = if veil then 0.35 elseif dark then 0.15 else 0.05
		S.ribbon[i] = Stage.Stream(w, { Tex = if veil then Stage.STRANDS else Stage.FAR, Tile = 170 + 25 * (i % 4), Speed = 1.1 + 0.25 * (i % 5), W0 = 24 + 7 * (i % 3), W1 = 60, Segments = 34, Glow = if dark then 0 elseif veil then 0.3 else 0.5, Z = if dark then 0.5 else 0,
			Color = if dark then c else ColorSequence.new(LIGHT, c), Fade = { 0, 0.9, 0.08, clear, 0.75, clear + 0.08, 0.94, 0.5, 1, 1 } })
		S.ribbon[i].a, S.ribbon[i].r = 2 * PI * 0.618 * i, 0.35 + 0.65 * u
	end
	S.throw = Stage.Spray(w, 12, RGB(214, 236, 250), RGB(176, 206, 236))
	-- the inside of the light: a tunnel of sheets that rush away
	S.tunnel = {}
	local n = if few then 14 else 24
	for i = 1, n do
		local a, out = 2 * PI * i / n, if i % 2 == 0 then 1 else 1.3
		local d = V(math.cos(a), math.sin(a), 0)
		local side = V(-d.Y, d.X, 0)
		local b = w.Flow({ From = INSIDE + d * (46 * out) + V(0, 0, 40), To = INSIDE + d * (17 * out) + V(0, 0, -430), Side = side, W0 = 2 * PI * 46 * out / n * 1.5, W1 = 2 * PI * 17 * out / n * 1.5, Tex = Stage.STRANDS, Tile = 170, Speed = 1.7 + 0.5 * (i % 3), Alpha = 0.04 + 0.13 * (i % 4), Fade = 0.1 })
		b.Segments, b.LightEmission, b.Enabled = 14, 0.55, false
		b.Color = ColorSequence.new(if i % 5 == 0 then VIOLET else LIGHT:Lerp(PALE, 0.5 * (i % 3) / 2), PALE)
		S.tunnel[i] = b
	end
	local far = w.Light(0).Parent
	far.CFrame = w.Space * CF(INSIDE + V(0, 0, -420))
	S.exit = { Shine.Halo(far, { Color = PALE, Size = 74, Alpha = 1 }), Shine.Halo(far, { Color = WHITE, Size = 40, Alpha = 1 }) }
	-- its home: the nave behind it, and two pairs of pillars that stand wider before it
	Sets.Paint(Sets.Parts(home("AuroraWyrmFloor", CF()), "GlowSeam"), grey(0.55))
	for i, q in { { -44, 82 }, { -92, 82 }, { -132, 82 }, { -160, 82 }, { -4, 122 }, { 46, 134 } } do
		for _, side in { -1, 1 } do
			Sets.Paint(Sets.Parts(home("AuroraWyrmPillar", CF(q[2] * side, 0, q[1]) * ANG(0, if side < 0 then 0 else -PI / 2, 0)), "GlowVein"), RGB(44, 120, 160))
		end
		if i < 5 then
			home("AuroraWyrmRib", CF(0, ({ 76, 104, 128, 138 })[i], q[1])) -- lower the nearer they are: they stand behind it, never behind the words
		end
	end
	home("AuroraWyrmFloeSmall", CF(-27, 5.6, 70) * ANG(0, 0.5, 0)) -- a block of ice for him: from down there one would not see him on the floor
	for _, m in S.home do -- a tone deeper than what stands in it
		for _, p in Sets.Parts(m) do
			if not p.Name:find("Glow", 1, true) then
				p.Color = RGB(176, 184, 214)
			end
		end
	end
	S.nets = Stage.Caustics(w, { { HIGH + V(0, 2.6, 62), 96 }, { HIGH + V(0, 2.6, -66), 96 } }, RGB(150, 255, 226))
	S.waves = { Stage.Splash(w, if few then 6 else 10, { Color = SPRAY }), Stage.Splash(w, if few then 4 else 7, { Color = SPRAY }) }
	S.lace = Stage.Foam(w, { Color = SPRAY })
	S.motes = w.Emitter(CF(HIGH + V(0, 40, -20)), V(150, 80, 190), { tex = TX.twinkle or TX.glow, book = if TX.twinkle then "loop" else nil, rate = 30, life = NumberRange.new(1.4, 2.6), size = FXKit.seq({ 0, 5, 0 }, 3), alpha = FXKit.fade(0, 0.2, 0.7),
		speed = NumberRange.new(0.5, 2.5), color = ColorSequence.new(PALE), light = 1 })

	---------------------------------------------------------------- the ways of the snake (set space)
	local e = toward(EYES[3][1], EYES[3][2])
	w.eye3 = CAM3 + e * 620 -- where the ribbon ends: before the eye, not at its true distance, or the last half would run along the lens' own ray
	local coil = {}
	for i = 0, 16 do -- round the ribbon and up with it: out of the sea behind the sign, across before the light, and behind it again
		local a = -560 + 52 * i
		coil[i + 1] = V(46 + 66 * math.sin(rad(a)), 122 + 200 * a / 360, -74 + 60 * math.cos(rad(a)))
	end
	w.coil, w.coilLong = Sets.Curve(coil)
	local right = e:Cross(UP).Unit
	local over = right:Cross(e)
	w.right3 = right
	local line = {}
	for i = 0, 10 do
		local u = i / 10
		line[i + 1] = CAM3 + e * 900 + right * (-560 + 960 * u) + over * (-190 + 230 * u + 78 * math.sin(6.6 * u + 0.4))
	end
	w.line, w.lineLong = Sets.Curve(line)
	-- past the lens on its left, so close that it fills half of the picture; ahead it bends over and turns across the bright end
	local tube = {}
	for i, q in { V(-28, -2, 420), V(-28, -2, 200), V(-27, -2, 60), V(-26, -2, 0), V(-24, -5, -50), V(-15, -14, -100), V(6, -19, -146), V(28, -10, -182), V(36, 8, -206), V(26, 25, -222), V(4, 31, -228), V(-20, 25, -224), V(-46, 12, -214) } do
		tube[i] = INSIDE + q
	end
	w.tube, w.tubeLong = Sets.Curve(tube)
end

return Stage.New({
	Id = "AuroraWyrm",
	Light = LIGHT, High = VIOLET, Pale = PALE, Dead = 0.1,
	Times = { coil = 4.7, far = 5.65 },
	Sign = { At = V(0, 10, 0), Fire = FIRE, Tint = RGB(150, 158, 196), Sleep = { RGB(24, 44, 92), RGB(40, 92, 128) }, Top = V(0, 69, 0), Tips = { V(-34, 46, 7), V(-19, 60, 3), V(0, 70, 0), V(19, 60, 3), V(34, 46, 7) } },
	Stand = STAND,
	Sky = { "97805831165320", "96130853994944", "130992995822913", "135627491762820", "91775431827974", "105716542501168" }, -- Bk Dn Ft Lf Rt Up
	GreySky = { "98490382696125", "124364512822651", "121261260094502", "126685073298319", "134758575806784", "121857919661972" },
	HomeSky = { "80409445732485", "89663803033855", "136290055431817", "83022648089859", "91140613006832", "77723549216443" },
	Eyes = EYES,
	-- in 1 to 4 the light comes out of the eye, from behind everything, in 5 from the side as a rim, in 6 it is on its face
	Suns = { { 10.6, -25, 1.5 }, { 10.6, -25, 1.5 }, { 10.6, -25, 1.5 }, { 10.6, 50, 1.5 }, { 15.2, 10, 1.9 }, { 9.4, 58, 1.7 } },
	Storm = { ClockTime = 10.6, Brightness = 1.5, ExposureCompensation = 0, FogEnd = 9000, Ambient = RGB(74, 84, 140), OutdoorAmbient = RGB(84, 96, 156), AtmosphereDensity = 0.31, AtmosphereColor = RGB(206, 222, 255), AtmosphereDecay = RGB(120, 136, 200) },
	Hall = { ClockTime = 11, Brightness = 1.7, ExposureCompensation = 0, FogEnd = 9000, Ambient = RGB(96, 136, 176), OutdoorAmbient = RGB(104, 146, 184), AtmosphereDensity = 0.24, AtmosphereColor = RGB(96, 190, 206), AtmosphereDecay = RGB(40, 90, 140) },
	Mist = RGB(150, 172, 222),
	Grade = { Tint = RGB(236, 244, 255), Contrast = 0.17, Saturation = -0.26, Brightness = -0.05, In = 0.05 },
	Air = function()
		return { tex = TX.line or TX.streak, Box = V(150, 60, 120), rate = 60, life = NumberRange.new(0.5, 0.8), size = FXKit.seq({ 1.6, 2.4 }, 0.5), alpha = FXKit.fade(0.62, 0.15, 0.7), speed = NumberRange.new(1, 3), accel = V(150, -34, 40),
			orient = Enum.ParticleOrientation.VelocityParallel, light = 0.3, color = ColorSequence.new(RGB(220, 236, 255)) }
	end,
	Build = build,
	Start = function(w)
		Stage.Sea(w, true, V(0, -4, -4), V(500, 8, 480), RGB(4, 9, 24))
	end,
	Clean = function(w)
		Stage.Sea(w, false, V(0, -4, -4), V(500, 8, 480))
	end,

	Rim = "Neck",
	Drips = { "WingTipL", "WingTipR", "FinTipL", "FinTipR", "Mouth" },
	Floaters = { Tex = TX.bubble, Color = PALE, Rise = 2.2 },
	Lens = { From = V(-33, 5, 58), To = V(-28, 7, 50) },
	Stroke = { From = V(-150, 330, -150), To = { "Crown", "Tip2", "Tip4", "Tip1", "Tip5" } },
	Home = { At = V(0, 0, 4), Turn = 5.7, Him = V(-27, 9.6, 70) },
	-- bent over like this its crown stands up behind its brow for a lens that is low; as it roars the head comes up, or the jaw would go into its neck
	Poses = {
		rise = { Chest = { 6 }, Neck = { 6 }, Head = { 6 }, Jaw = { -24 } },
		struck = { Chest = { 12 }, Neck = { 10 }, Head = { 12 }, Jaw = { -16 } },
		roar = { Chest = { 14 }, Neck = { 18 }, Head = { -29 }, Jaw = { 30 } },
		gulp = { Chest = { 18 }, Neck = { 2 }, Head = { -10 }, Jaw = { 32 } },
		home = { Chest = { 9 }, Neck = { 13 }, Head = { 8 }, Jaw = { 12 } },
	},
	Breath = function(m)
		local b, fin = m.breath, 5 * m.breath - (if m.home then 0 else 16 * m.roar)
		return {
			Chest = { -1.2 * b, 0.8 * m.tremble }, Neck = { -1.6 * b, 0, (if m.home then 5 else 9 * (1 - m.open)) * math.sin(0.9 * m.T) + 1.2 * m.tremble }, Head = { -2 * math.sin(1.7 * m.T - 0.8), 1.4 * m.tremble, 2 * m.tremble },
			Jaw = { if m.home then -4 * b else 0 }, WingL = { 0, 5 * b + 9 * m.open }, WingR = { 0, -5 * b - 9 * m.open }, FinL = { 0, 0, fin }, FinR = { 0, 0, -fin }, Tail2 = { 0, 0, 5 * math.sin(1.3 * m.T) },
		}
	end,
	Root = function(w, T, shot, K)
		local up = 1 - (1 - span(T, K.rise - 0.05, K.strike + 0.1)) ^ 2.1
		return CF(SEA_AT + V(0, -128 + 108 * up, 0)) * ANG(0, PI - (if shot == 5 then 0.5 else 0.12), 0)
	end,

	Shots = function(w, K)
		return {
			-- wide, low over the water: the sign on its rock, he at its foot; behind him, up at it
			{ Cam = { V(-30, 4.2, 222), V(-19, 4.8, 178) }, Look = { V(7, 62, 0), V(6, 56, 0) }, Mm = { 21, 21.5 }, Hand = 0.12, Ease = "Out" },
			{ Cam = { V(-11, 7.4, 68), V(-8, 8, 60) }, Look = { V(2.5, 39, 0), V(2.5, 41, 0) }, Mm = { 18.6, 19.4 }, Hand = 0.12 },
			-- wide: the light goes up; inside of it; from the water up
			{ Cam = { V(-52, 4, 124), CAM3 }, Look = { V(48, 56, -40), V(56, 66, -40) }, Mm = { 19, 19 }, Hand = 0.35 },
			{ Cam = { INSIDE + V(1, 2, 6), INSIDE + V(3, 2, -8) }, Look = { INSIDE + V(-46, 0, -100), INSIDE + V(-6, 1, -120), INSIDE + V(-4, 2, -200) }, Mm = { 17, 20 }, Roll = { -7, 6 }, Hand = 0.4, Ease = "InOut" },
			{ Cam = { V(-9, 2.8, 92), V(-9, 3.2, 84) }, Look = { V(0, 44, -78), V(0, 58, -78) }, Mm = { 22, 22 }, Hand = 0.4, Ease = "Out" },
		}
	end,

	Cues = function(w, K, cue, sound)
		local FX = w.FX
		cue(1.15, { Sfx = "IceCrack", Opts = { Volume = 0.5 }, Shake = { 0.3, 0.5 }, Do = function()
			FX.Chunks({ At = w.Space * (BREAKS + V(-2, 3, 0)), N = 22, R = 7, Dir = UP, Spread = 0.7, Speed = 44, Size = { 0.7, 2.6 }, Life = 1.5, G = 60, Colors = ICE })
		end })
		sound(1.25, "WaterSplash", 0.4, 0.8)
		sound(K.wake + 0.55, "CloudCrackle", 0.3)
		sound(K.light + 0.2, "StormGust", 0.4, 0.8)
		sound(K.coil + 0.1, "MonsterBreath", 1.6, 0.6)
		sound(K.near - 0.1, "WhooshBy", 0.45, 0.7)
		sound(K.near + 0.35, "WhooshLow", 0.4, 0.7)
		cue(K.rise, { Sfx = "IceBurst", Opts = { Volume = 0.6, Pitch = 0.75 }, Shake = { 1, 1.1 }, Do = function()
			FX.Chunks({ At = w.Space * (SEA_AT + V(0, 3, 34)), N = 34, R = 40, Dir = UP, Spread = 0.9, Speed = 84, Size = { 2, 7 }, Life = 1.5, G = 90, Near = 9, Colors = ICE })
		end })
		sound(K.rise + 0.05, "WaterSplash", 0.5, 0.6)
		sound(K.rise + 0.2, "StoneRise", 0.35, 0.7)
	end,

	Him = function(w, T, shot, K)
		if shot == 3 then -- the light throws him back
			return CF(STAND + V(3, 0, 4.5) * (1 - math.exp(-5 * math.max(T - K.light, 0)))), V(40, 90, -60)
		elseif shot == 5 then
			return CF(19, 1.24 + 0.6 * math.sin(1.3 * T), 44), V(0, 90, -78)
		end
		return nil, if shot > 3 then V(0, 90, -78) else nil
	end,

	Step = function(w, T, shot, K)
		local S = w.Set
		w.Show(S.halves, shot == 1)
		S.motes.Enabled = shot == 7 and not w.Calm
		S.nets.Show(shot == 7)
		if shot ~= 4 and shot ~= 7 then -- the floes rock; one breaks in the first picture
			for i, f in S.floes do
				f.m:PivotTo(w.Space * CF(0, 0.5 * math.sin(1.1 * T + i), 0) * f.at * ANG(0.025 * math.sin(0.9 * T + 2 * i), 0, 0.03 * math.sin(1.2 * T + i)))
			end
			local b = math.max(T - 1.15, 0)
			local gap, tip = 7 * (1 - math.exp(-1.6 * b)), 0.34 * (1 - math.exp(-2.4 * b)) + 0.1 * Stage.Swing(b, 5, 1.4)
			S.halves[1]:PivotTo(w.Space * CF(BREAKS) * CF(-gap, 0.4 - 2 * tip, 0) * ANG(0, 0.1 * tip, -tip))
			S.halves[2]:PivotTo(w.Space * CF(BREAKS) * CF(gap, 0.4 - 1.4 * tip, 0) * ANG(0, -0.1 * tip, 0.8 * tip))
			S.raft:PivotTo(w.Space * CF(19, 0.6 * math.sin(1.3 * T), 44) * ANG(0.05 * math.sin(1.6 * T), 0.5, 0.07 * math.sin(1.9 * T + 1)))
		end
		-- the ribbon: out of the fire, up behind the middle blade, turning, then over to the right and into the eye
		local up = if shot ~= 3 then 0 else span(T, K.light + 0.02, K.light + 0.85)
		up = 1 - (1 - up) ^ 2.2
		for _, q in S.ribbon do
			q.x.Enabled = up > 0.02
			if up > 0.02 then
				local a = q.a + (if w.Calm then 0 else 0.5 * T)
				local c, s = math.cos(a) * q.r, math.sin(a) * q.r
				local foot = FIRE + V(9 + 7 * c, -4, -14 + 5 * s)
				q.At(Stage.First(up, foot, foot + V(34 * c + 16, 165 + 26 * s, 34 * s - 50), w.eye3 + w.right3 * (-250 + 40 * c) + UP * (50 + 60 * s), w.eye3 + w.right3 * 14 * c + UP * 16 * s))
				q.x.Width1 = 40 + 34 * up
			end
		end
		for _, r in S.past do
			r.x.Enabled = shot == 4
		end
		for _, b in S.tunnel do
			b.Enabled = shot == 4
		end
		for _, h in S.exit do
			h.Show(if shot == 4 then 1 else 0)
		end
		-- waves that break: on the floe and the rock, round the coil, a wall of water as it rises; foam round the rock
		local a, b = S.waves[1], S.waves[2]
		if shot == 1 then
			a.Play(T, 1.12, BREAKS + V(0, 0, -6), 18, 66)
			b.Play(T, 0.5, V(58, 0, 16), 12, 44)
		elseif shot == 3 then
			a.Play(T, K.light + 0.1, V(12, 0, -34), 24, 74)
			b.Play(T, K.coil + 0.1, V(66, 0, -60), 22, 60)
		elseif shot == 5 or shot == 6 then
			a.Play(T, K.rise - 0.08, SEA_AT + V(0, 0, 4), 84, 230)
			b.Play(T, K.rise + 0.5, SEA_AT + V(0, 0, 10), 100, 150)
		else
			a.Play(-9, 0, UP, 1, 1)
			b.Play(-9, 0, UP, 1, 1)
		end
		S.lace.Play(if shot <= 3 then T else -99, -6, V(0, 0.9, 6), 58, 92, 60)
		if shot == 1 then
			S.throw(1, 5, BREAKS + V(0, 0, -4), 12, 40 * smooth(span(T, 1.15, 1.5)) * (1 - span(T, 1.6, 2.7) ^ 1.6), true)
		elseif shot == 5 or shot == 6 then
			S.throw(1, 12, SEA_AT, 46, 66 * smooth(span(T, K.rise - 0.1, K.rise + 0.35)) * (1 - 0.94 * smooth(span(T, K.rise + 0.7, K.bolt + 0.4))), true)
		else
			S.throw(1, 12, Vector3.zero, 1, 0, false)
		end
	end,

	Late = function(w, T, shot, K, lens) -- the snake: a coil in the mist, all of it far off before the eye, its flank inside the light
		local S = w.Set
		local function facing(p, dir) -- its belly half to the lens
			local d = (w.Space * p - lens).Unit
			return (d + 0.8 * d:Cross(dir)).Unit
		end
		local chain = shot == 4 or shot == 3 and T >= K.coil
		if shot == 3 and T >= K.coil and T < K.far then
			snake(w, w.coil, w.coilLong, 0.68 * w.coilLong + 250 * (T - K.coil), { Back = facing, Size = 2.1 })
			w.lit = { 0, 0, 0 }
		elseif shot == 3 and T >= K.far then
			snake(w, w.line, w.lineLong, 560 + 400 * (T - K.far), { Back = facing, Head = true, Flap = 16 * math.sin(9 * T), Size = 2.2 })
			w.lit = { 1, 0.8, 0.9 }
		elseif shot == 4 then
			snake(w, w.tube, w.tubeLong, 548 + 148 * (T - K.near), { Head = true, Size = 1.5, Jaw = 6, Near = INSIDE.Z - 22, Back = function(p)
				local d = INSIDE + V(0, 0, p.Z - INSIDE.Z) - p -- its belly to the middle, a little down
				return (UP * 0.75 - d.Unit).Unit
			end })
			w.lit = { 1, 0.8, 0.9 }
			S.lamp.Parent.Position, S.lamp.Brightness = w.Space * (INSIDE + V(-3, 7, -4)), 2.4
		end
		for _, f in S.flank do
			if not f.seen then
				w.Show(f, false)
			end
			f.seen = false
		end
		if w.lit[1] > 0 then
			w.boss.Only(FRONT)
		end
		local thin = if shot == 3 and T < K.far then 0.12 + 0.88 * (1 - smooth(span(T, K.coil, K.coil + 0.22))) else 0 -- it comes out of the mist
		if w.thin ~= thin then
			w.thin = thin
			for _, q in S.rings do
				for _, p in ipairs(q) do
					p.Transparency = thin
				end
			end
		end
		if not chain then
			for _, q in S.rings do
				w.Show(q, false)
			end
		end
	end,
})
