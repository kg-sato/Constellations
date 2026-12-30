--!nocheck
-- Cine/SetsTomb (2026-12-25; recut 2026-12-27, owner: "Should be 10 - 15 sec max, change the cutscene to be more basic"; docs/SET_FILMS.md
-- "13 Sandglass"): "The tomb". One place, a buried hall. He slides down a rope with the light that falls through the roof, creeps between four
-- falcons as high as houses, and takes a feather of amber out of the great glass whose sand has stopped. Their eyes light up, every wheel turns,
-- and the glass turns over. Its sand comes to him and hardens on his back, blade by blade, into wings; one beat, and he hangs high in the hall
-- before the glass. The short cut begins at the feather.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local WingsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WingsConfig"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))
local WingStage = require(script.Parent:WaitForChild("WingStage"))

local X = { Slot = "Tomb", Once = true }
local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, rad = Vector3.new, CFrame.new, CFrame.Angles, math.rad
local smooth, span = Sets.Smooth, Sets.Span
local rgb = Color3.fromRGB
local UP = Vector3.yAxis
local SAND, PALE, OCHRE, AMBER, GOLD, TURQ, DUSK = rgb(250, 190, 108), rgb(255, 226, 158), rgb(214, 132, 72), rgb(255, 158, 44), rgb(255, 206, 110), rgb(84, 244, 220), rgb(60, 40, 66)

do -- this film's own poses, in degrees
	local function D(x, y, z)
		return V(rad(x), rad(y or 0), rad(z or 0))
	end
	for name, p in {
		-- down the rope: one hand over the other, his feet crossed round it
		tombRope = { Waist = D(6), Neck = D(-24, 14), LArm = D(164, 0, 14), RArm = D(142, 0, -12), LElbow = D(18), RElbow = D(48), LLeg = D(58, 0, 12), RLeg = D(44, 0, -12), LKnee = D(-74), RKnee = D(-62) },
		tombLand = { RootDrop = V(0.5), Root = D(-14), Waist = D(-22), Neck = D(28), LArm = D(38, 0, -34), RArm = D(30, 0, 30), LElbow = D(20), RElbow = D(24), LLeg = D(84, 0, -14), RLeg = D(56, 0, 18), LKnee = D(-104), RKnee = D(-100) },
		-- the dust off his hands: he claps it off, low before him; then his head goes round
		tombClapA = { Waist = D(-8), Neck = D(-16), LArm = D(58, -10, 4), RArm = D(58, 10, -4), LElbow = D(46), RElbow = D(46), LLeg = D(4, 0, -8), RLeg = D(-4, 0, 8), LKnee = D(-8), RKnee = D(-6) },
		tombClapB = { Waist = D(-10), Neck = D(-20), LArm = D(62, -10, 22), RArm = D(50, 10, -22), LElbow = D(44), RElbow = D(52), LLeg = D(4, 0, -8), RLeg = D(-4, 0, 8), LKnee = D(-8), RKnee = D(-6) },
		-- on tiptoe, his knees high, his hands hanging before him
		tombTipA = { RootDrop = V(0.04), Waist = D(-14, 8), Neck = D(12, -8), LArm = D(62, 0, -10), RArm = D(84, 0, 8), LElbow = D(44), RElbow = D(38), LLeg = D(76, 0, -4), RLeg = D(-8, 0, 4), LKnee = D(-92), RKnee = D(-14) },
		tombTipB = { RootDrop = V(0.04), Waist = D(-14, -8), Neck = D(12, 8), LArm = D(84, 0, -8), RArm = D(62, 0, 10), LElbow = D(38), RElbow = D(44), LLeg = D(-8, 0, -4), RLeg = D(76, 0, 4), LKnee = D(-14), RKnee = D(-92) },
		-- half inside the glass, his arm as long as it goes; then what he has
		tombReach = { Root = D(-22), RootDrop = V(0.08), Waist = D(-12, 24), Neck = D(26, -16), LArm = D(40, 0, -58), RArm = D(104, 0, 4), LElbow = D(34), RElbow = D(6), LLeg = D(34, 0, -10), RLeg = D(-6, 0, 8), LKnee = D(-34), RKnee = D(-14) },
		tombMine = { Waist = D(6, -10), Neck = D(4, 14, 10), LArm = D(20, 0, -34), RArm = D(74, 0, 44), LElbow = D(46), RElbow = D(44), LLeg = D(6, 0, -10), RLeg = D(-4, 0, 8), LKnee = D(-10), RKnee = D(-8) },
		-- the wings grow: his arms open, his head goes back
		tombGrow = { Waist = D(8), Neck = D(16), LArm = D(18, 0, -54), RArm = D(18, 0, 54), LElbow = D(16), RElbow = D(16), LLeg = D(2, 0, -12), RLeg = D(-2, 0, 12), LKnee = D(-6), RKnee = D(-6) },
		tombCoil = { RootDrop = V(0.4), Root = D(-8), Waist = D(-20), Neck = D(36), LArm = D(-42, 0, -22), RArm = D(-42, 0, 22), LElbow = D(16), RElbow = D(16), LLeg = D(70, 0, -12), RLeg = D(64, 0, 12), LKnee = D(-100), RKnee = D(-96) },
		tombShoot = { Waist = D(8), Neck = D(30), LArm = D(-12, 0, -10), RArm = D(172, 0, 6), LElbow = D(6), RElbow = D(4), LLeg = D(-6, 0, -4), RLeg = D(20, 0, 4), LKnee = D(-8), RKnee = D(-44) },
		tombHang = { Waist = D(20), Neck = D(18), LArm = D(-8, 0, -108), RArm = D(-8, 0, 104), LElbow = D(12), RElbow = D(12), LLeg = D(14, 0, -10), RLeg = D(-20, 0, 10), LKnee = D(-54), RKnee = D(-36) },
	} do
		BodyPose.POSES[name] = p
	end
end

------------------------------------------------------------------------------------------------------------ times and places

-- scene seconds. What the short cut leaves out lies before 0: it begins as he reaches for the feather
local WHOLE = { land = 1.05, creep = 1.5, glass = 3.3, grab = 4.05, turn = 4.75, grow = 6.15, up = 7.95, hero = 8.5, Length = 11.4 }
local SHORT = { land = -9, creep = -8, glass = -0.4, grab = 0.35, turn = 0.95, grow = 2.1, up = 3.5, hero = 4.05, Length = 6 }

-- set space: the hall. He comes from +Z, the great glass stands at -Z
local AXLE, QUILL = V(0, 26, -46), V(0, 12.6, -40.4) -- the great glass turns about it; where the feather stands in its sand
local FALCONS = { { 20, 26, 0 }, { -20, 26, 0 }, { 20, -14, 180 }, { -20, -14, 180 } }
local WHEELS = { { -37, 44, 6, 90, 1, 1 }, { -37, 24.5, 24.5, 90, 0.68, -1 }, { 37, 40, 0, 90, 1, -1 }, { 37, 57, 22, 90, 0.72, 1 }, { -22, 60, -82, 0, 1.1, 1 }, { 21, 57, -82, 0, 1.2, -1 } } -- x, y, z, turn, size, way
local FLOOR, HANG = V(0, 0, -19), V(0, 30, -11) -- where the sand finds him; where he hangs at the end
local ROOF, TURN, LONG = V(0, 118, 41), 2.4, 9 -- the rope: where it comes out of the shaft in the roof; one turn of it (TombRope); how many of its thirty pieces, high up, are drawn out to three times that
local CARDS = { UDim2.fromScale(0.2, 0.35), UDim2.fromScale(0.215, 0.555), UDim2.fromScale(0.195, 0.755) }
local LEAN = { -8, 5, -6 }

-- something struck at 0 swings and comes to rest
local function swing(t, speed, dies)
	return if t < 0 then 0 else math.sin(t * speed) * math.exp(-dies * t)
end

------------------------------------------------------------------------------------------------------------ loose models

-- a model whose parts move on their own: where each one sits in it, by name
local function kit(w, name)
	local m = w.Prop(name, CF())
	local k = { box = { m }, all = {} }
	for _, p in Sets.Parts(m) do
		local rel = w.Space:ToObjectSpace(p.CFrame)
		local e = { p = p, rot = rel.Rotation, pos = rel.Position, size = p.Size, color = p.Color, s = 1 }
		k[p.Name:sub(#name + 2)] = e
		table.insert(k.all, e)
	end
	return k
end

local parts, places = {}, {}
-- the part goes where the model's own frame `cf` (world), made s times as large, has it
local function put(e, cf, s)
	s = s or 1
	if s ~= e.s then
		e.s, e.p.Size = s, e.size * s
	end
	table.insert(parts, e.p)
	table.insert(places, cf * (e.rot + e.pos * s))
end
local function putAll(k, cf, s)
	for _, e in k.all do
		put(e, cf, s)
	end
end
local function settle()
	if #parts > 0 then
		workspace:BulkMoveTo(parts, places, Enum.BulkMoveMode.FireCFrameChanged)
		table.clear(parts)
		table.clear(places)
	end
end

------------------------------------------------------------------------------------------------------------ the set

function X.Build(w)
	local S = {}
	-- the hall
	S.hall, S.falcons, S.wheels = { w.Prop("TombHall", CF()), w.Prop("TombPosts", CF(AXLE)) }, {}, {}
	for _, f in FALCONS do
		local k = kit(w, "TombFalcon")
		k.at = w.Space * CF(f[1], 0, f[2]) * ANG(0, rad(f[3]), 0)
		putAll(k, k.at)
		table.insert(S.hall, k.box[1])
		table.insert(S.falcons, k)
	end
	for _, c in WHEELS do
		local k = kit(w, "TombCog")
		k.at, k.scale, k.way = w.Space * CF(c[1], c[2], c[3]) * ANG(0, rad(c[4]), 0), c[5], c[6]
		k.GlowGem.p.Color = TURQ
		table.insert(S.hall, k.box[1])
		table.insert(S.wheels, k)
	end
	S.glass = kit(w, "TombGlass")
	S.glass.Glass.p.Transparency, S.glass.Shine.p.Transparency = 0.84, 0.62
	S.rope, S.knots, S.tail = {}, {}, kit(w, "TombRopeEnd")
	for i = 1, 30 do
		local e = kit(w, "TombRope")[""]
		if i <= LONG then
			e.pos *= V(1, 3, 1)
			e.p.Size = e.size * V(1, 3, 1)
		end
		S.rope[i] = e
	end
	for _, n in { 12, 19, 25 } do -- under which piece each knot sits
		S.knots[n] = kit(w, "TombKnot")[""]
	end
	for _, p in Sets.Parts(S.hall[1], "GlowLamp") do
		p.Color = GOLD
	end
	S.falls = {}
	for i = 1, 4 do
		S.falls[i] = kit(w, "TombFall")
	end
	S.feather = kit(w, "TombFeather")
	S.feather.GlowQuill.p.Color = rgb(255, 226, 150)
	S.feather[""].p.Transparency = 0.35
	S.heap = { S.feather.Heap.p } -- the dent it stands in stays in the sand
	table.remove(S.feather.all, table.find(S.feather.all, S.feather.Heap))
	-- the light that falls in, with its dust
	local ray = TX.godray or TX.beamSoft
	S.shaft = { w.Flow({ From = V(0, 128, 42), To = V(0, 0.4, 42), W0 = 19, W1 = 25, Tex = ray, Speed = 0.02, Tile = 128, Alpha = 0.5, Fade = 0.8 }), w.Flow({ From = V(3, 128, 41), To = V(6, 0.4, 38), W0 = 9, W1 = 13, Tex = ray, Speed = -0.03, Tile = 128, Alpha = 0.6, Fade = 0.86 }) }
	S.beams = { w.Flow({ From = V(-26, 80, -40), To = V(-6, 0.4, -34), W0 = 9, W1 = 20, Tex = ray, Speed = 0.02, Tile = 90, Alpha = 0.72, Fade = 0.92 }), w.Flow({ From = V(28, 80, -58), To = V(8, 6, -48), W0 = 8, W1 = 18, Tex = ray, Speed = 0.025, Tile = 90, Alpha = 0.72, Fade = 0.92 }) }
	for _, l in { S.shaft, S.beams } do
		for _, b in l do
			b.Color = ColorSequence.new(rgb(255, 214, 140))
		end
	end
	S.motes = w.Emitter(CF(0, 24, 40), V(20, 46, 20), { tex = TX.dust or TX.glow, rate = 24, life = NumberRange.new(4, 7), size = FXKit.seq({ 0.16 }, 0.08), alpha = FXKit.fade(0.1, 0.2, 0.8), color = ColorSequence.new(PALE), light = 0.9,
		speed = NumberRange.new(0.3, 1.1), accel = V(0, -0.25, 0), spin = NumberRange.new(-40, 40) })
	S.eyes, S.warm = w.Light(70), w.Light(26)
	S.eyes.Color, S.warm.Color = TURQ, GOLD
	return S
end

------------------------------------------------------------------------------------------------------------ where he is

local function body(w, T)
	local K = w.K
	local at
	if T < K.creep then -- down the rope
		local y = 34 * (1 - span(T, -0.15, K.land)) ^ 0.8
		at = CF(0, y, 42) * ANG(0, 0.35 * (1 - span(T, 0, K.land)), 0)
	elseif T < K.glass then
		at = CF(0, 0, 33 - 15 * span(T, K.creep, K.glass))
	elseif T < K.up then -- on the glass's lower lid; as it begins to turn he leaps back onto the floor
		local u = math.clamp((T - K.turn + 0.12) / 0.5, 0, 1)
		at = CF(0, 9 * (1 - u) + 13 * u * (1 - u), -35.2 + (FLOOR.Z + 35.2) * u) * ANG(0, math.pi * smooth(u * 1.2), 0)
	else
		local u = 1 - (1 - math.clamp((T - K.up) / (K.hero - K.up), 0, 1)) ^ 2.2
		at = CF(FLOOR:Lerp(HANG, u) + V(0, 0.45 * math.sin((T - K.up) * 2.2) * u, 0)) * ANG(0, math.pi, 0)
	end
	w.Me.Feet = w.Space * at
end

-- the rope: from the roof to his two hands, before his chest and between his feet; under him it hangs slack and whips. When he lets go it swings aside
local function rope(w, T)
	local S, me, t = w.Set, w.Me, math.max(T - w.K.land, 0)
	local held, line = 1 - smooth(span(T, w.K.land - 0.05, w.K.land + 0.2)), { ROOF }
	if held > 0 then
		local function at(p)
			return w.Space:PointToObjectSpace(p)
		end
		local left = me.Model:FindFirstChild("LeftHand") or me.Model:FindFirstChild("Left Arm") or me.Hand
		for i, h in { me.Hand, left } do
			line[1 + i] = at(h.CFrame * V(0, if h.Name:find("Arm") then -1 else -0.1, 0))
		end
		if line[2].Y < line[3].Y then
			line[2], line[3] = line[3], line[2]
		end
		line[4], line[5], line[6] = at(me.Feet * V(-1.05, 4.7, -0.7)), at(me.Feet * V(-0.7, 3, -0.95)), at(me.Feet * V(0, 0.9, -1)) -- past his face, not over it
	end
	local function where(y)
		local low = 1 - y / ROOF.Y
		local free = V(low * (0.25 * math.sin(0.5 * y - 9 * T) * math.exp(-2 * t) - 2.6 * math.sin(1.3 * t) * math.exp(-0.35 * t)), y, ROOF.Z)
		if held <= 0 then
			return free
		end
		local p = line[#line]
		if y < p.Y then
			local d = p.Y - y
			p = p:Lerp(ROOF, math.min(d / 9, 1)) + V(0.8 * math.min(d / 4, 1) * math.sin(0.8 * d - 11 * T), 0, 0)
		else
			local i = 1
			while y < line[i + 1].Y do
				i += 1
			end
			local u = (line[i].Y - y) / math.max(line[i].Y - line[i + 1].Y, 0.01)
			p = line[i]:Lerp(line[i + 1], if i == 1 then u else smooth(u))
		end
		return free:Lerp(V(p.X, y, p.Z), held)
	end
	local y, a = ROOF.Y, where(ROOF.Y)
	for i, e in S.rope do
		local long = if i <= LONG then 3 * TURN else TURN
		y -= long * long / (a - where(y - long)).Magnitude -- as far down as the piece is long
		local b = where(y)
		local up = (a - b).Unit
		local x = (V(1, 0, 0) - up * up.X).Unit
		local cf = w.Space * CFrame.fromMatrix(b, x, up, x:Cross(up))
		put(e, cf)
		if S.knots[i] then
			put(S.knots[i], cf)
		end
		a = b
		if i == #S.rope then
			put(S.tail[""], cf)
		end
	end
end

------------------------------------------------------------------------------------------------------------ the film

function X.Film(w)
	local tier = w.Data.Tier or 13
	local def, old = WingsConfig.List[tier], WingsConfig.List[w.Data.Worn or tier - 1] -- tiers may be skipped
	local K, me, FX, S = if w.Short then SHORT else WHOLE, w.Me, w.FX, w.Set
	w.K, w.def = K, def
	w.old, w.new = Sets.Wings(old.Tier, w.Folder), Sets.Wings(tier, w.Folder) -- the pair he comes in; the pair that grows on his back
	w.new:Show(false)
	-- from the shoulder out: when each blade is there
	local far = 0
	for _, e in w.new.all do
		e.far = e.p.Position.Magnitude
	end
	local rows = table.clone(w.new.all)
	local piv = w.new.Model:GetPivot().Position
	for _, e in rows do
		e.far = (e.p.Position - piv).Magnitude
		far = math.max(far, e.far)
	end
	for _, e in rows do
		e.due = 0.62 * (e.far / far) ^ 1.2
	end
	w.deck = w.St.cine.WingStats(w.St, tier)
	local shots, cues, track = {}, {}, {}
	local function shot(o)
		if o.At >= 0 then
			table.insert(shots, o)
		end
	end
	local function cue(t, o)
		if t >= 0 then
			o.At = t
			table.insert(cues, o)
		end
	end
	local function sound(t, key, opts)
		cue(t, { Sfx = key, Opts = opts })
	end
	local function pose(t, name, sec)
		table.insert(track, { t, name, sec })
	end

	local HALL = { ClockTime = 13, Brightness = 2, ExposureCompensation = 0.05, FogEnd = 9000, Ambient = rgb(142, 122, 142), OutdoorAmbient = rgb(150, 128, 146), AtmosphereDensity = 0.24, AtmosphereColor = rgb(255, 190, 130), AtmosphereDecay = rgb(130, 60, 80) }

	---------------------------------------------------------------- what he does
	pose(-20, "tombRope", 0.01)
	pose(K.land, "tombLand", 0.07)
	for i = 0, 8 do
		pose(K.creep - 0.05 + 0.2 * i, if i % 2 == 0 then "tombTipA" else "tombTipB", 0.17)
	end
	pose(K.glass, "tombReach", 0.01)
	pose(K.grab, "tombMine", 0.2)
	pose(K.turn - 0.12, "tombHang", 0.12)
	pose(K.turn + 0.36, "tombLand", 0.08)
	pose(K.turn + 0.7, "tombMine", 0.24)
	pose(K.grow + 0.1, "tombGrow", 0.35)
	pose(K.up - 0.24, "tombCoil", 0.18)
	pose(K.up, "tombShoot", 0.07)
	pose(K.hero - 0.1, "tombHang", 0.26)
	-- of the beats before 0 only the last one counts
	while track[2] and track[2][1] <= 0 do
		table.remove(track, 1)
	end
	track[1][1], track[1][3] = 0, 0.01

	---------------------------------------------------------------- what is heard, and what flies
	sound(0, "BedTomb")
	sound(0, "CueTomb", { Land = K.up })
	if not w.Short then
		sound(0.02, "ClothRush", { Pitch = 0.9 })
	end
	cue(K.land, { Sfx = "BodyThud", Opts = { Volume = 0.5 }, Shake = { 0.35, 0.25 }, Do = function()
		FX.Dust({ At = w.P(0, 0.4, 42), N = 14, R = 2, Out = 18, S0 = 1, S1 = 3.6, Life = 0.9, Color = PALE, Alpha = 0.45 })
	end })
	cue(K.grab, { Sfx = "SparkleRise", Do = function()
		FX.Burst("TombGrab", function()
			return FXKit.layers(R.twinkles(10), Sets.Core(3, 0.4))
		end, S.feather.at or CF(w.P(0, 13, -40)), AMBER, 1)
	end })
	sound(K.turn - 0.25, "CrystalRing", { Pitch = 0.6 })
	cue(K.turn, { Sfx = "CogTurn", Shake = { 0.8, 1.1 }, Do = function()
		for _, f in FALCONS do
			FX.Dust({ At = w.P(f[1], 38, f[2]), N = 5, R = 6, Out = 5, S0 = 1.6, S1 = 4, Life = 1.1, Color = SAND, Alpha = 0.5 })
		end
	end })
	cue(K.turn + 0.3, { Sfx = "SandPour", Do = function()
		FX.Chunks({ At = w.P(0, 76, -20), N = 22, R = 34, Dir = -UP, Spread = 0.2, Speed = 26, Size = { 0.8, 2.6 }, Life = 1.6, G = 80, Drag = 0, Near = 12, Colors = { OCHRE, SAND, DUSK } })
	end })
	cue(K.turn + 0.38, { Sfx = "BodyThud", Opts = { Volume = 0.5 }, Shake = { 0.3, 0.2 }, Do = function()
		FX.Dust({ At = w.P(0, 0.4, FLOOR.Z), N = 12, R = 2, Out = 16, S0 = 1, S1 = 3.2, Life = 0.8, Color = PALE, Alpha = 0.45 })
	end })
	-- the sand streams onto his back out of the glass
	for i, from in { V(-6, 30, -40), V(6, 32, -40), V(-9, 18, -38), V(9, 16, -38) } do
		cue(K.grow - 0.2 + 0.08 * i, { Do = function()
			FX.Stream({ From = function()
				return w.P(from.X, from.Y, from.Z)
			end, To = function()
				return me.Torso.CFrame * V(if i % 2 == 0 then 3 else -3, 1, 1.4)
			end, N = 16, Sec = 0.9, Size = { 0.25, 0.7 }, Colors = { SAND, PALE, AMBER } })
		end })
	end
	cue(K.grow + 0.05, { Sfx = "HarpGliss", Opts = { Pitch = 0.9 } })
	cue(K.up - 0.14, { Sfx = "HitMagic", Do = function()
		FX.Burst("TombWings", function()
			return FXKit.layers(R.twinkles(16), R.embers(14, 30), Sets.Core(9, 2))
		end, me.Torso.CFrame, def.Colors.Primary, 1)
	end })
	cue(K.up, { Sfx = "WingFlapBig", Shake = { 0.8, 0.3 }, Do = function()
		me:Mode("flare")
		FX.Dust({ At = w.P(0, 0.5, FLOOR.Z), N = 16, R = 3, Out = 30, S0 = 1.4, S1 = 5, Life = 0.7, Color = PALE, Alpha = 0.4 })
		FX.Chunks({ At = w.P(0, 1, FLOOR.Z), N = 26, R = 4, Dir = UP, Spread = 0.6, Speed = 46, Size = { 0.3, 1 }, Life = 0.8, G = 60, Near = 6, Colors = { SAND, PALE, OCHRE }, Clear = me.Feet.Position + UP * 5 })
	end })
	sound(K.up + 0.02, "WhooshBig")
	sound(K.hero - 0.1, "WingUnfurl")
	-- the three stats, one after the other
	for i = 1, 3 do
		cue(K.hero + 0.1 + 0.32 * i, { Sfx = "RingChime", Opts = { Pitch = 0.85 + 0.12 * i }, Do = function()
			w.deck.enter(i, CARDS[i], "Bottom", 0.26, LEAN[i])
			w.deck.count(i, 0.45)
		end })
	end
	cue(K.hero, { Keep = true, Sfx = "Fanfare", Do = function(film)
		local skipped = film.T > K.hero + 0.3
		me:Mode("idle")
		w.St.cine.Title({ Line1 = string.upper(def.Name), Paint = w.St.cine.WingPaint[def.Tier] or "gold", At = UDim2.fromScale(0.655, 0.735), Size = UDim2.fromScale(0.52, 0.16) })
		if skipped then
			w.deck.final()
			for i = 1, 3 do
				w.deck.enter(i, CARDS[i], "Bottom", 0.3, LEAN[i])
			end
		end
	end })

	---------------------------------------------------------------- how it is seen
	local function chest()
		return me.Feet.Position + V(0, 3.8, 0)
	end
	if not w.Short then
		shot({ At = 0, Cam = { V(12, 2.2, 19), V(8.5, 3, 26) }, Look = chest, Mm = { 21, 30 }, Soft = 0.12, Hand = 0.2, Grade = { Tint = rgb(255, 246, 232), Contrast = 0.1, Saturation = 0.12, In = 0.05 } })
		shot({ At = K.creep, Cam = { V(9, 11, 60), V(6.5, 8.4, 52) }, Look = { V(-1, 17, -30), V(-1, 15, -30) }, Mm = { 19, 21 }, Hand = 0.1 }) -- the hall, and he is small in it
	end
	shot({ At = math.max(K.glass, 0), Cam = { V(-3.6, 16.4, -44.6), V(-2.9, 15.9, -43.9) }, Look = { V(0.4, 13.6, -38), V(0.2, 13.9, -36.6) }, Mm = { 20, 25 }, Hand = 0.12 }) -- out of the glass at his face, over the feather in its sand
	shot({ At = K.turn - 0.14, Cam = { V(-5, 3, -1), V(-3, 4.2, 6) }, Look = { V(0.5, 21, -42), V(0.5, 19, -40) }, Mm = { 19, 21 }, Hand = 0.3 }) -- all of it turns
	shot({ At = K.grow - 0.12, Cam = { V(-6, 2.6, -4), V(-1.6, 3.6, 0) }, Look = { V(0, 5.4, -19), V(0, 6.8, -19) }, Mm = { 25, 20 }, Hand = 0.12 }) -- his wings grow
	shot({ At = K.up - 0.05, Cam = { V(-8, 21, 12), V(-8.8, 24, 15) }, Look = WingStage.Up(w, K, V(-3.6, 11, -17), V(-5.6, 34.4, -14)), Mm = { 24, 26 }, Hand = 0.1, Ease = "Out" })

	return {
		Length = K.Length, Settle = K.hero + 1.6, Shots = shots, Cues = cues, Pace = 1, Track = track,
		Look = { Sky = tier, Turn = 0, Haze = rgb(255, 176, 120), Cloud = rgb(250, 176, 128), Light = HALL },
		Start = function() -- behind the cloud, just before the film
			me:Wear(tier) -- he came wearing the old pair
			me:ShowWings(false)
			me:Mode("idle")
		end,
	}
end

------------------------------------------------------------------------------------------------------------ once a frame

function X.Step(w, film, dt)
	local T, K, S, me = film.T, w.K, w.Set, w.Me
	body(w, T)

	-- their eyes: dark; then one pair after the other
	local wake = K.turn - 0.3
	for i, k in S.falcons do
		k.GlowEye.p.Color = DUSK:Lerp(TURQ, smooth(span(T, wake + 0.07 * i, wake + 0.07 * i + 0.12)))
	end
	S.eyes.Parent.CFrame, S.eyes.Brightness = w.Space * CF(0, 30, 14), 0.5 * smooth(span(T, wake, wake + 0.2))
	-- the wheels and the great glass
	local go = math.max(0, T - K.turn)
	local spin = 70 * (go - 0.3 * (1 - math.exp(-go / 0.3)))
	for _, k in S.wheels do
		putAll(k, k.at * ANG(0, 0, rad(k.way * spin / k.scale)), k.scale)
	end
	local turn = 180 * smooth(span(T, K.turn + 0.05, K.turn + 1.25)) + 3 * swing(T - K.turn, 30, 6)
	putAll(S.glass, w.Space * CF(AXLE) * ANG(-rad(turn), 0, 0))
	for i, k in S.falls do
		w.Show(k.box, T >= K.turn + 0.15 + 0.1 * i)
		local p = ({ V(-27, 78, -26), V(28, 78, -2), V(-14, 78, -66), V(15, 78, -70) })[i]
		local s = ({ 1, 1.1, 0.8, 0.8 })[i]
		put(k[""], w.Space * CF(p + V(0, 78 * (1 - math.clamp((T - K.turn - 0.15 - 0.1 * i) / 0.5, 0, 1)) - (T * 60) % (8 * s), 0)), s)
	end
	settle()

	me:ShowWings(T >= K.up)
	me.Look = if T >= K.creep and T < K.glass then w.P(40 * math.sin((T - K.creep) * 4), 26, -20) else nil
	if T >= K.up then
		local breath = 3 * math.sin(T * 2.2)
		me:Bend({ breath, 0, breath, 0 }, { breath, 0, breath, 0 })
	end
end

function X.Late(w, film)
	local T, K, S, me = film.T, w.K, w.Set, w.Me
	local back = me.Torso.CFrame
	-- the pair he came in, folded so that it goes through the doors with him
	local on = T < K.grow
	w.old:Show(on)
	if on then
		local rope = 1 - span(T, K.land, K.land + 0.25)
		local beat = 2 * math.sin(T * 2)
		w.old:Pose(back * w.old.Attach, -20 + beat + 8 * rope, 50, -14 + beat, 34, 0.76)
	end
	-- sand hardens on his back, from the shoulders to the tips
	local growing = T >= K.grow and T < K.up
	w.new:Show(growing)
	if growing then
		local open = smooth(span(T, K.grow + 0.1, K.up - 0.15))
		w.new:Pose(back * w.new.Attach, -4 + 8 * open, 34 - 26 * open, -6 + 10 * open, 26 - 22 * open)
		for _, e in w.new.all do
			local u = (T - K.grow) / (K.up - K.grow - 0.1) - e.due
			e.p.Transparency = if u < 0 then 1 else e.trans or 0
			e.p.Color = SAND:Lerp(e.color, smooth(u / 0.3))
		end
	end
	if T < K.turn or not S.hung then -- later nobody sees it
		S.hung = true
		rope(w, T)
	end
	-- the feather: in the sand of the glass; in his hand; it goes into his wings
	local k = S.feather
	local cf = w.Space * CF(QUILL) * ANG(rad(-6), 0.3, rad(8))
	if T >= K.grab then
		local hand = me.Hand.CFrame * V(0, if me.Hand.Name == "Right Arm" then -1 else -0.2, 0)
		cf = CF(hand) * me.Torso.CFrame.Rotation * ANG(0, 0, rad(-8)) * CF(0, -0.35, 0)
	end
	S.feather.at = cf
	w.Show(k.box, T < K.grow + 0.3)
	putAll(k, cf, if T >= K.grab then 0.95 else 1.15)
	w.Show(S.heap, T < K.turn)
	put(k.Heap, w.Space * CF(QUILL.X, 12.93, QUILL.Z) * ANG(rad(28), 0, 0), 1.15) -- as the sand slopes there
	S.warm.Parent.CFrame = CF(me.Head.CFrame * V(-0.4, 0.2, -2.2))
	S.warm.Brightness = if T >= K.glass and T < K.up then 0.4 else 0
	S.warm.Range = 18
	settle()
end

function X.Stand(w, char) -- in the hub, before he goes up: he still wears the old pair
	local me, back = w.Me, char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso")
	if me.held then
		me:Vanish(me.held)
	end
	if back then
		w.old:Pose(back.CFrame * w.old.Attach, 12, 0, 6, 0)
	end
end
function X.Door(w) -- while he rises into the cloud
	w.Me:ShowWings(false)
	w.old:Pose(w.Me.Torso.CFrame * w.old.Attach, 12, 0, 6, 0)
end

function X.Clean(w)
	w.old.Model:Destroy()
	w.new.Model:Destroy()
	w.deck.hide()
end

return X
