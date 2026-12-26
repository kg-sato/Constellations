--!nocheck
-- Cine/SetsTomb (2026-12-25, docs/SET_FILMS.md "13 Sandglass"): "The tomb", an old adventure film. He slides down a rope into a buried hall, creeps
-- between four falcons as high as houses and steps on the one stone that gives way. Nothing happens; behind him their eyes light up. In the great
-- glass whose sand has stopped stands a feather of amber: he takes it, and every wheel turns, and the glass with them. He runs up a stairway that
-- slides back under him, a wheel behind him, through three doors that shut; the last one shuts before his nose, and the sand rises to his chest.
-- He looks at the feather and turns it over like a sandglass. Silence; then all of it runs backward, and the sand that goes by him hardens on his
-- back, blade by blade, into wings. Up through the shaft into the evening; he looks at the sun through the feather; and he sits on the highest falcon.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local WingsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WingsConfig"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local X = { Slot = "Tomb", Once = true }
local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, rad = Vector3.new, CFrame.new, CFrame.Angles, math.rad
local smooth, span = Sets.Smooth, Sets.Span
local rgb = Color3.fromRGB
local WHITE, UP = Color3.new(1, 1, 1), Vector3.yAxis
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
		-- the stone gives way: like a stork, his arms out, only his eyes move
		tombStork = { Waist = D(2, 0, 5), Neck = D(4, 0, -5), LArm = D(6, 0, -92), RArm = D(6, 0, 86), LElbow = D(8), RElbow = D(8), LLeg = D(82, 0, -12), RLeg = D(-2, 0, 3), LKnee = D(-108), RKnee = D(-4) },
		tombPhew = { RootDrop = V(0.02), Waist = D(-12), Neck = D(-14, 0, 8), LArm = D(10, 0, -12), RArm = D(12, 0, 14), LElbow = D(12), RElbow = D(14), LLeg = D(22, 0, -8), RLeg = D(-2, 0, 6), LKnee = D(-30), RKnee = D(-6) },
		-- half inside the glass, his arm as long as it goes; then what he has
		tombReach = { Root = D(-22), RootDrop = V(0.08), Waist = D(-12, 24), Neck = D(26, -16), LArm = D(40, 0, -58), RArm = D(104, 0, 4), LElbow = D(34), RElbow = D(6), LLeg = D(34, 0, -10), RLeg = D(-6, 0, 8), LKnee = D(-34), RKnee = D(-14) },
		tombMine = { Waist = D(6, -10), Neck = D(4, 14, 10), LArm = D(20, 0, -34), RArm = D(74, 0, 44), LElbow = D(46), RElbow = D(44), LLeg = D(6, 0, -10), RLeg = D(-4, 0, 8), LKnee = D(-10), RKnee = D(-8) },
		tombSlide = { Root = D(16), RootDrop = V(0.2), Waist = D(-20), Neck = D(6), LArm = D(120, 0, -62), RArm = D(96, 0, 74), LElbow = D(18), RElbow = D(26), LLeg = D(78, 0, -20), RLeg = D(46, 0, 22), LKnee = D(-30), RKnee = D(-64) },
		-- flat out; the feather goes with his right hand
		tombRunA = { Root = D(-20), Waist = D(-4, 16), Neck = D(26, -10), LArm = D(-52, 0, -14), RArm = D(74, 0, 6), LElbow = D(80), RElbow = D(74), LLeg = D(92, 0, -3), RLeg = D(-40, 0, 3), LKnee = D(-82), RKnee = D(-52) },
		tombRunB = { Root = D(-20), Waist = D(-4, -16), Neck = D(26, 10), LArm = D(74, 0, -6), RArm = D(-40, 0, 16), LElbow = D(82), RElbow = D(66), LLeg = D(-40, 0, -3), RLeg = D(92, 0, 3), LKnee = D(-52), RKnee = D(-82) },
		-- sideways through the gap: thin as a board, chin up
		tombSlip = { Waist = D(10), Neck = D(16, 40), LArm = D(168, 0, -10), RArm = D(160, 0, 8), LElbow = D(6), RElbow = D(10), LLeg = D(4, 0, -26), RLeg = D(4, 0, 22), LKnee = D(-8), RKnee = D(-34) },
		tombDive = { Root = D(-52), Waist = D(8), Neck = D(40), LArm = D(158, 0, -12), RArm = D(166, 0, 10), LElbow = D(8), RElbow = D(4), LLeg = D(-22, 0, -8), RLeg = D(26, 0, 8), LKnee = D(-26), RKnee = D(-70) },
		tombBump = { Root = D(5), Waist = D(8), Neck = D(10, 54), LArm = D(104, 0, -40), RArm = D(116, 0, 38), LElbow = D(42), RElbow = D(38), LLeg = D(12, 0, -14), RLeg = D(-10, 0, 14), LKnee = D(-16), RKnee = D(-10) },
		-- up to his chest in it; the feather high; it lies upright on his hand; he turns it over
		tombStuck = { Waist = D(4, 14), Neck = D(-18, -14), LArm = D(62, 0, -76), RArm = D(120, 0, 34), LElbow = D(26), RElbow = D(30) },
		tombWhat = { Waist = D(-2, -8), Neck = D(-6, -20, 8), LArm = D(52, 0, -66), RArm = D(78, 0, 12), LElbow = D(20), RElbow = D(44) },
		tombIdea = { Waist = D(6, -8), Neck = D(10, -8, -6), LArm = D(70, 0, -70), RArm = D(92, 0, 20), LElbow = D(40), RElbow = D(34) },
		-- the wings grow: his arms open, his head goes back
		tombGrow = { Waist = D(8), Neck = D(16), LArm = D(18, 0, -54), RArm = D(18, 0, 54), LElbow = D(16), RElbow = D(16), LLeg = D(2, 0, -12), RLeg = D(-2, 0, 12), LKnee = D(-6), RKnee = D(-6) },
		tombCoil = { RootDrop = V(0.4), Root = D(-8), Waist = D(-20), Neck = D(36), LArm = D(-42, 0, -22), RArm = D(-42, 0, 22), LElbow = D(16), RElbow = D(16), LLeg = D(70, 0, -12), RLeg = D(64, 0, 12), LKnee = D(-100), RKnee = D(-96) },
		tombShoot = { Waist = D(8), Neck = D(30), LArm = D(-12, 0, -10), RArm = D(172, 0, 6), LElbow = D(6), RElbow = D(4), LLeg = D(-6, 0, -4), RLeg = D(20, 0, 4), LKnee = D(-8), RKnee = D(-44) },
		tombHang = { Waist = D(20), Neck = D(18), LArm = D(-8, 0, -108), RArm = D(-8, 0, 104), LElbow = D(12), RElbow = D(12), LLeg = D(14, 0, -10), RLeg = D(-20, 0, 10), LKnee = D(-54), RKnee = D(-36) },
		tombGaze = { Waist = D(4, 10), Neck = D(6, -16, -8), LArm = D(16, 0, -30), RArm = D(84, 0, 2), LElbow = D(20), RElbow = D(56), LLeg = D(16, 0, -8), RLeg = D(-12, 0, 8), LKnee = D(-40), RKnee = D(-28) },
		-- on the falcon's head: one knee up, sand from his right hand into his left
		tombThrone = { Root = D(8), RootDrop = V(1), Waist = D(-10, -6), Neck = D(-6, 12, 5), LArm = D(38, 0, -2), RArm = D(82, 0, 6), LElbow = D(48), RElbow = D(38), LLeg = D(78, 0, -14), RLeg = D(128, 0, 10), LKnee = D(-84), RKnee = D(-118) },
		tombThrone2 = { Root = D(8), RootDrop = V(1), Waist = D(-6, 6), Neck = D(6, -20, -4), LArm = D(38, 0, -2), RArm = D(90, 0, 4), LElbow = D(48), RElbow = D(36), LLeg = D(78, 0, -14), RLeg = D(128, 0, 10), LKnee = D(-76), RKnee = D(-118) },
	} do
		BodyPose.POSES[name] = p
	end
end

------------------------------------------------------------------------------------------------------------ times and places

-- scene seconds. What the short cut leaves out lies before 0: it begins on the stairs
local WHOLE = { land = 1.05, clap = 1.3, creep = 2.05, press = 2.95, eyes = 3.7, glass = 4.1, grab = 4.75, turn = 5.2, run = 6.35, doors = { 7.15, 8.0, 8.85 }, shut = 9.6, what = 10.35, flip = 10.95, back = 11.4, grow = 11.6, up = 12.5, out = 12.8, gaze = 13.55, hero = 14.45, Length = 16.3 }
local SHORT = { land = -9, clap = -8.8, creep = -8, press = -7, eyes = -6.4, glass = -6, grab = -5.6, turn = -5, run = -0.2, doors = { 0.6, 1.2, 1.8 }, shut = 2.35, what = 2.5, flip = 2.85, back = 3.15, grow = 3.25, up = 3.85, out = 4.05, gaze = -1, hero = 4.75, Length = 6.45 }

-- set space. Three places one after the other round the same 0, only one of them is ever there: the hall (he comes from +Z), the stairway (it climbs
-- toward -Z, one up for two along), the desert (the sun stands low at -Z)
local AXLE, QUILL = V(0, 26, -46), V(0, 12.6, -40.4) -- the great glass turns about it; where the feather stands in its sand
local FALCONS = { { 20, 26, 0 }, { -20, 26, 0 }, { 20, -14, 180 }, { -20, -14, 180 } }
local WHEELS = { { -37, 44, 6, 90, 1, 1 }, { -37, 24.5, 24.5, 90, 0.68, -1 }, { 37, 40, 0, 90, 1, -1 }, { 37, 57, 22, 90, 0.72, 1 }, { -22, 60, -82, 0, 1.1, 1 }, { 21, 57, -82, 0, 1.2, -1 } } -- x, y, z, turn, size, way
local DOORS, LAND = { -14, -32, -50, -74 }, 26
local ROOM = V(0, LAND, -61.6) -- the middle of the last room, under its shaft
local HANG, HEAD = V(27, 31, 12), V(0, 27, 6.6) -- in the sky; on the falcon's head
local CARDS = { UDim2.fromScale(0.2, 0.35), UDim2.fromScale(0.215, 0.555), UDim2.fromScale(0.195, 0.755) }
local LEAN = { -8, 5, -6 }

-- a way through keys { second, value ... }: every value at T. e: "hit" speeds up into the key, "out" shoots off and slows down, "even" = at one speed
local function glide(keys, T)
	local n, i = #keys, 1
	while i < n and T >= keys[i + 1][1] do
		i += 1
	end
	local a, b = keys[i], keys[math.min(i + 1, n)]
	local u = if a == b then 0 else span(T, a[1], b[1])
	u = if b.e == "hit" then u * u * u elseif b.e == "out" then 1 - (1 - u) ^ 3 elseif b.e == "even" then u else smooth(u)
	local out = {}
	for c = 2, #a do
		out[c - 1] = a[c] + (b[c] - a[c]) * u
	end
	return table.unpack(out)
end

-- something struck at 0 swings and comes to rest
local function swing(t, speed, dies)
	return if t < 0 then 0 else math.sin(t * speed) * math.exp(-dies * t)
end

local function slope(z)
	return -0.5 * z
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
	S.plate, S.glass, S.flood = kit(w, "TombPlate"), kit(w, "TombGlass"), kit(w, "TombFlood")
	S.glass.Glass.p.Transparency = 0.78
	S.rope = Instance.new("Part")
	S.rope.Anchored, S.rope.CanCollide, S.rope.CanQuery, S.rope.CanTouch, S.rope.CastShadow = true, false, false, false, false
	S.rope.Material, S.rope.Color = Enum.Material.SmoothPlastic, rgb(232, 178, 112)
	S.rope.Size, S.rope.Parent = V(0.42, 118, 0.42), w.Folder
	for _, k in { S.plate, S.glass } do
		table.insert(S.hall, k.box[1])
	end
	table.insert(S.hall, S.rope)
	-- the way out
	S.stairs = { w.Prop("TombRun", CF()) }
	S.steps, S.roller, S.fill, S.doors = kit(w, "TombSteps"), kit(w, "TombRoller"), kit(w, "TombFill"), {}
	S.roller.GlowGem.p.Color = TURQ
	for i, z in DOORS do
		local k = kit(w, "TombDoor")
		k.at = w.Space * CF(0, if i < 4 then slope(z) else LAND, z)
		table.insert(S.doors, k)
	end
	for _, m in { S.hall[1], S.stairs[1] } do
		for _, p in Sets.Parts(m, "GlowLamp") do
			p.Color = GOLD
		end
	end
	S.falls = {}
	for i = 1, 4 do
		S.falls[i] = kit(w, "TombFall")
	end
	S.feather = kit(w, "TombFeather")
	S.feather.GlowQuill.p.Color = rgb(255, 226, 150)
	for _, e in S.feather.all do
		if e ~= S.feather.GlowQuill then
			e.p.Transparency = 0.35
		end
	end
	-- above
	S.desert = { w.Prop("TombDesert", CF()), w.Prop("TombPyramid", CF(-196, 4, -300) * ANG(0, 0.5, 0), 2.3), w.Prop("TombPyramid", CF(158, 6, -330) * ANG(0, 0.9, 0), 1.7), w.Prop("TombPyramid", CF(300, 16, -210) * ANG(0, 0.3, 0), 1.2),
		w.Prop("TombFalcon", CF(0, -48, 0) * ANG(0, math.pi, 0), 2), w.Prop("TombFalcon", CF(96, -30, -118) * ANG(0, 2.6, 0.2), 1.5), w.Prop("TombCog", CF(-74, 7, -96) * ANG(0.12, 0.5, 0.2), 1.7), w.Prop("TombCog", CF(64, 2, -44) * ANG(-1.1, 0.2, 0.3), 0.9) }
	for _, m in S.desert do
		for _, p in Sets.Parts(m, "Glow") do
			p.Color = TURQ
		end
	end
	-- the light that falls in, with its dust
	local ray = TX.godray or TX.beamSoft
	S.shaft = { w.Flow({ From = V(0, 128, 42), To = V(0, 0.4, 42), W0 = 19, W1 = 25, Tex = ray, Speed = 0.02, Tile = 128, Alpha = 0.5, Fade = 0.8 }), w.Flow({ From = V(3, 128, 41), To = V(6, 0.4, 38), W0 = 9, W1 = 13, Tex = ray, Speed = -0.03, Tile = 128, Alpha = 0.6, Fade = 0.86 }) }
	S.beams = { w.Flow({ From = V(-26, 80, -40), To = V(-6, 0.4, -34), W0 = 9, W1 = 20, Tex = ray, Speed = 0.02, Tile = 90, Alpha = 0.72, Fade = 0.92 }), w.Flow({ From = V(28, 80, -58), To = V(8, 6, -48), W0 = 8, W1 = 18, Tex = ray, Speed = 0.025, Tile = 90, Alpha = 0.72, Fade = 0.92 }) }
	S.sky = { w.Flow({ From = ROOM + V(0, 66, 0), To = ROOM + V(0, 0.4, 0), W0 = 18, W1 = 20, Tex = ray, Speed = 0.02, Tile = 66, Alpha = 0.8, Fade = 0.95 }) }
	for _, l in { S.shaft, S.beams, S.sky } do
		for _, b in l do
			b.Color = ColorSequence.new(rgb(255, 214, 140))
		end
	end
	S.motes = w.Emitter(CF(0, 24, 40), V(20, 46, 20), { tex = TX.dust or TX.glow, rate = 24, life = NumberRange.new(4, 7), size = FXKit.seq({ 0.16 }, 0.08), alpha = FXKit.fade(0.1, 0.2, 0.8), color = ColorSequence.new(PALE), light = 0.9,
		speed = NumberRange.new(0.3, 1.1), accel = V(0, -0.25, 0), spin = NumberRange.new(-40, 40) })
	S.trickle = w.Emitter(CF(), V(0.25, 0.1, 0.25), { tex = TX.grains or TX.dust, rate = 40, life = NumberRange.new(0.32, 0.4), size = FXKit.seq({ 0.34 }, 0.06), alpha = FXKit.fade(0.05, 0.05, 0.9), color = ColorSequence.new(SAND), light = 0.3, influence = 0,
		speed = NumberRange.new(0.2, 0.6), accel = V(0, -16, 0), dir = Enum.NormalId.Bottom, spread = Vector2.new(4, 4) })
	S.eyes, S.warm = w.Light(70), w.Light(26)
	S.eyes.Color, S.warm.Color = TURQ, GOLD
	return S
end

------------------------------------------------------------------------------------------------------------ where he is

local function walk(w, T) -- on the stairs: how far along he is
	return (glide(w.way, T))
end

local function body(w, T)
	local K, me = w.K, w.Me
	local at
	if T < K.creep then -- down the rope
		local y = 34 * (1 - span(T, -0.15, K.land)) ^ 0.8
		at = CF(0, y, 42) * ANG(0, 0.35 * (1 - span(T, 0, K.land)), 0)
	elseif T < K.press - 0.3 then
		at = CF(0, 0, 34 - 9 * span(T, K.creep, K.press - 0.3))
	elseif T < K.glass then
		at = CF(0, 0.3 - 0.9 * smooth(span(T, K.press, K.press + 0.07)), 3.4 * (1 - smooth(span(T, K.press - 0.3, K.press - 0.04)))) * ANG(0, 0, rad(3.5 * swing(T - K.press, 9, 1.6)))
	elseif T < K.turn + 0.12 then
		at = CF(0, 9, -35.2)
	elseif T < K.run then -- the glass lifts him off, he comes down running
		local u = math.clamp((T - K.turn - 0.12) / 0.42, 0, 1)
		local z = -35.2 + 15 * u
		if u >= 1 then
			at = CF(0, 0, z + 27 * (T - K.turn - 0.54)) * ANG(0, math.pi, 0)
		else
			at = CF(0, 9 * (1 - u) + 13 * u * (1 - u), z) * ANG(0, math.pi * smooth(u * 1.4), 0)
		end
	elseif T < K.shut + 0.16 then
		local z = walk(w, T)
		local y = if z > -51 then slope(z) + 0.3 else LAND
		at = CF(0, y, z)
		for i = 1, 3 do -- a quarter turn in the gap
			local u = math.clamp(1 - math.abs(T - K.doors[i] + 0.1) / 0.16, 0, 1)
			if i < 3 and u > 0 then
				at *= ANG(0, rad((if i == 1 then 78 else -78) * smooth(u * 1.6)), 0)
			end
		end
	elseif T < K.up then
		at = CF(ROOM) * CF(0, 0.5 * smooth(span(T, K.shut + 0.2, K.what)), 0) * ANG(0, math.pi, 0)
	elseif T < K.out then
		local u = span(T, K.up, K.out)
		at = CF(ROOM + V(0, 74 * u * u, 0)) * ANG(0, math.pi - 1.2 * u, 0)
	elseif T < K.hero then
		local u = 1 - (1 - math.clamp((T - K.out) / 0.42, 0, 1)) ^ 2.4
		at = CF(HANG + V(0, -38 * (1 - u) + 0.5 * math.sin((T - K.out) * 2.4), 0)) * ANG(0, math.pi + 2.6 * (1 - u), 0)
	else
		at = CF(HEAD) * ANG(0, math.pi - 0.16, 0)
	end
	me.Feet = w.Space * at
end

------------------------------------------------------------------------------------------------------------ the film

function X.Film(w)
	local tier = w.Data.Tier or 13
	local def, old = WingsConfig.List[tier], WingsConfig.List[tier - 1]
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
	local d = K.doors
	w.way = { { K.run, 3, e = "even" }, { d[1], -17.5, e = "even" }, { d[2], -35.5, e = "even" }, { d[3], -54, e = "even" }, { K.shut - 0.04, -72.2, e = "even" }, { K.shut + 0.1, -70.9 } }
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

	-- light: the hall, the stairs, the evening
	local HALL = { ClockTime = 13, Brightness = 2, ExposureCompensation = 0.05, FogEnd = 9000, Ambient = rgb(142, 122, 142), OutdoorAmbient = rgb(150, 128, 146), AtmosphereDensity = 0.24, AtmosphereColor = rgb(255, 190, 130), AtmosphereDecay = rgb(130, 60, 80) }
	local STAIRS = table.clone(HALL)
	STAIRS.Ambient, STAIRS.OutdoorAmbient, STAIRS.AtmosphereDensity = rgb(150, 130, 146), rgb(158, 136, 150), 0.1
	local EVENING = { ClockTime = 16.6, Brightness = 2.4, ExposureCompensation = 0.05, FogEnd = 9000, Ambient = rgb(150, 124, 150), OutdoorAmbient = rgb(160, 130, 152), AtmosphereDensity = 0.3, AtmosphereColor = rgb(255, 150, 104), AtmosphereDecay = rgb(160, 60, 90) }
	local function light(t, l)
		cue(t, { Do = function()
			Sets.Look({ Light = l }, 0)
		end })
	end
	light(K.run, STAIRS)
	light(K.out, EVENING)

	---------------------------------------------------------------- what he does
	pose(0, if w.Short then "tombRunA" else "tombRope", 0.01)
	pose(K.land, "tombLand", 0.07)
	pose(K.clap, "tombClapA", 0.16)
	for i = 1, 4 do
		pose(K.clap + 0.12 * i, if i % 2 == 1 then "tombClapB" else "tombClapA", 0.09)
	end
	for i = 0, 3 do
		pose(K.creep - 0.05 + 0.2 * i, if i % 2 == 0 then "tombTipA" else "tombTipB", 0.17)
	end
	pose(K.press - 0.28, "tombTipA", 0.12)
	pose(K.press, "tombStork", 0.08)
	pose(K.eyes - 0.2, "tombPhew", 0.24)
	pose(K.glass, "tombReach", 0.01)
	pose(K.grab, "tombMine", 0.2)
	pose(K.turn + 0.1, "tombSlide", 0.12)
	local step, foot = K.turn + 0.52, true
	while step < K.shut - 0.1 do
		local near = false
		for i = 1, 3 do
			near = near or math.abs(step - d[i] + 0.1) < 0.17
		end
		if not near and (step < K.run - 0.1 or step >= K.run) then
			pose(step, if foot then "tombRunA" else "tombRunB", 0.13)
		end
		foot = not foot
		step += 0.15
	end
	pose(d[1] - 0.24, "tombSlip", 0.1)
	pose(d[2] - 0.24, "tombSlip", 0.1)
	pose(d[3] - 0.26, "tombDive", 0.12)
	pose(K.shut - 0.04, "tombBump", 0.05)
	pose(K.shut + 0.16, "tombStuck", 0.02)
	pose(K.what, "tombWhat", 0.22)
	pose(K.flip - 0.22, "tombIdea", 0.14)
	pose(K.grow - 0.05, "tombGrow", 0.3)
	pose(K.up - 0.2, "tombCoil", 0.16)
	pose(K.up, "tombShoot", 0.07)
	pose(K.out + 0.22, "tombHang", 0.2)
	pose(K.gaze - 0.02, "tombGaze", 0.02)
	pose(K.hero, "tombThrone", 0.01)
	pose(K.hero + 0.75, "tombThrone2", 0.5)
	table.sort(track, function(a, b)
		return a[1] < b[1]
	end)
	-- of the beats before 0 only the last one counts
	while track[2] and track[2][1] <= 0 do
		table.remove(track, 1)
	end
	track[1][1] = 0

	---------------------------------------------------------------- what is heard, and what flies
	sound(0, "BedTomb")
	sound(0, "CueTomb", { Land = K.back })
	sound(0.02, "ClothRush", { Pitch = 0.9 })
	cue(K.land, { Sfx = "BodyThud", Opts = { Volume = 0.5 }, Shake = { 0.35, 0.25 }, Do = function()
		FX.Dust({ At = w.P(0, 0.4, 42), N = 14, R = 2, Out = 18, S0 = 1, S1 = 3.6, Life = 0.9, Color = PALE, Alpha = 0.45 })
	end })
	for i = 1, 3 do
		cue(K.clap + 0.12 * i, { Do = function()
			FX.Dust({ At = me.Hand.Position + V(0, 0.1, -0.6), N = 5, R = 0.3, Out = 5, S0 = 0.4, S1 = 1.3, Life = 0.7, Color = PALE, Alpha = 0.4 })
		end })
	end
	cue(K.press, { Sfx = "StoneRise", Opts = { Pitch = 1.4, Volume = 0.7 }, Shake = { 0.3, 0.2 }, Do = function()
		FX.Dust({ At = w.P(0, 0.3, 0), N = 12, R = 4.6, Out = 7, S0 = 0.7, S1 = 2, Life = 0.7, Color = SAND, Alpha = 0.5 })
	end })
	sound(K.press + 0.12, "Hush", { For = 0.4, To = 0.12 })
	sound(K.eyes, "CrystalRing", { Pitch = 0.6 })
	cue(K.grab, { Sfx = "SparkleRise", Do = function()
		FX.Burst("TombGrab", function()
			return FXKit.layers(R.twinkles(10), Sets.Core(3, 0.4))
		end, S.feather.at or CF(w.P(0, 13, -40)), AMBER, 1)
	end })
	cue(K.turn, { Sfx = "CogTurn", Shake = { 0.8, 1.1 }, Do = function()
		for _, f in FALCONS do
			FX.Dust({ At = w.P(f[1], 38, f[2]), N = 5, R = 6, Out = 5, S0 = 1.6, S1 = 4, Life = 1.1, Color = SAND, Alpha = 0.5 })
		end
	end })
	cue(K.turn + 0.3, { Sfx = "SandPour", Do = function()
		FX.Chunks({ At = w.P(0, 76, -20), N = 22, R = 34, Dir = -UP, Spread = 0.2, Speed = 26, Size = { 0.8, 2.6 }, Life = 1.6, G = 80, Drag = 0, Near = 12, Colors = { OCHRE, SAND, DUSK } })
	end })
	sound(K.run, "CogTurn", { Pitch = 1.15 })
	-- each door as it shuts stamps its stat into the picture
	for i = 1, 3 do
		cue(d[i], { Sfx = "HitCrater", Opts = { Volume = 0.7, Pitch = 1 + 0.1 * i }, Shake = { 0.9, 0.3 }, Do = function()
			local at = S.doors[i].at
			FX.Chunks({ At = at * V(0, 8, -1.4), N = 14, R = 4, Dir = V(0, 0.2, -1), Spread = 0.9, Speed = 22, Size = { 0.2, 0.8 }, Life = 0.8, G = 50, Near = 4, Colors = { SAND, PALE, OCHRE } })
			FX.Dust({ At = at * V(0, 1, -1.6), N = 10, R = 4, Out = 16, S0 = 1, S1 = 3.4, Life = 0.6, Color = PALE, Alpha = 0.45 })
			w.deck.enter(i, CARDS[i], "Bottom", 0.26, LEAN[i])
			w.deck.count(i, 0.45)
		end })
		sound(d[i] + 0.03, "RingChime", { Pitch = 0.85 + 0.12 * i })
	end
	cue(d[1] + 0.1, { Sfx = "HitMetal", Shake = { 1.2, 0.35 }, Do = function()
		FX.Chunks({ At = S.doors[1].at * V(0, 14, -1.4), N = 16, R = 5, Dir = V(0, -0.2, -1), Spread = 0.8, Speed = 20, Size = { 0.4, 1.2 }, Life = 0.9, G = 60, Near = 4, Colors = { OCHRE, SAND, DUSK } })
	end })
	cue(K.shut, { Sfx = "HitBoom", Shake = { 1.1, 0.35 }, Do = function()
		FX.Dust({ At = S.doors[4].at * V(0, 3, 1.8), N = 10, R = 5, Out = 14, S0 = 1, S1 = 3, Life = 0.6, Color = PALE, Alpha = 0.45 })
	end })
	cue(K.shut + 0.12, { Sfx = "SandPour", Opts = { Pitch = 1.1 }, Do = function() -- the stats make room; in the last picture they stand in the sand
		for i, c in w.deck.cards do
			c.free = true
			TweenService:Create(c.holder, TweenInfo.new(0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = CARDS[i] - UDim2.fromScale(0.7, 0) }):Play()
		end
	end })
	sound(K.what, "Heartbeat")
	-- he turns it over: everything stops
	sound(K.flip, "TimeStop")
	sound(K.flip + 0.02, "Hush", { For = K.back - K.flip, To = 0.02 })
	cue(K.back, { Sfx = "TimeResume", Shake = { 0.5, 0.5 }, Flash = nil, Do = function()
		FX.Ring({ At = w.P(0, LAND + 4, ROOM.Z), R0 = 2, R1 = 22, Sec = 0.4, H = 5, Color = GOLD })
		FX.Chunks({ At = me.Torso.CFrame * V(0, 0.4, 1), N = 26, R = 3, Dir = UP, Spread = 1, Speed = 20, Size = { 0.2, 0.6 }, Life = 0.8, G = -20, Near = 6, Colors = { rgb(200, 180, 255), SAND, PALE } }) -- his old wings go up with the sand
	end })
	-- the sand streams onto his back, from the shaft and from the open doors
	for i, from in { V(-7, 22, 2), V(7, 24, -2), V(-4, 3, 13), V(5, 4, 13) } do
		cue(K.grow - 0.12 + 0.06 * i, { Do = function()
			FX.Stream({ From = function()
				return w.P(ROOM.X + from.X, LAND + from.Y, ROOM.Z + from.Z)
			end, To = function()
				return me.Torso.CFrame * V(if i % 2 == 0 then 3 else -3, 1, 1.4)
			end, N = 14, Sec = 0.75, Size = { 0.25, 0.7 }, Colors = { SAND, PALE, AMBER } })
		end })
	end
	cue(K.grow + 0.05, { Sfx = "HarpGliss", Opts = { Pitch = 0.9 } })
	cue(K.up - 0.14, { Sfx = "HitMagic", Do = function()
		FX.Burst("TombWings", function()
			return FXKit.layers(R.twinkles(16), R.embers(14, 30), Sets.Core(9, 2))
		end, me.Torso.CFrame, def.Colors.Primary, 1)
	end })
	cue(K.up, { Sfx = "WhooshBig", Shake = { 0.9, 0.3 }, Do = function()
		FX.Dust({ At = w.P(0, LAND + 0.5, ROOM.Z), N = 16, R = 3, Out = 30, S0 = 1.4, S1 = 5, Life = 0.7, Color = PALE, Alpha = 0.4 })
		FX.Chunks({ At = w.P(0, LAND + 1, ROOM.Z), N = 26, R = 4, Dir = UP, Spread = 0.6, Speed = 60, Size = { 0.3, 1 }, Life = 0.7, G = 60, Near = 6, Colors = { SAND, PALE, OCHRE } })
	end })
	cue(K.out, { Do = function()
		FX.Air({ tex = TX.grains or TX.dust, rate = 26, life = NumberRange.new(2, 4), size = FXKit.seq({ 0.5 }, 0.2), alpha = FXKit.fade(0.1, 0.2, 0.8), color = ColorSequence.new(PALE), light = 0.7,
			speed = NumberRange.new(1, 4), accel = V(3, 0.6, 0), spin = NumberRange.new(-60, 60), Box = V(110, 60, 110) })
	end })
	cue(K.out + 0.05, { Sfx = "RockDebris", Shake = { 1.3, 0.5 }, Do = function()
		local at = w.P(HANG.X, 0, HANG.Z)
		FX.Chunks({ At = at, N = 48, R = 6, Dir = UP, Spread = 0.42, Speed = 92, Size = { 0.6, 2.8 }, Life = 1.5, G = 84, Near = 10, Colors = { SAND, PALE, OCHRE } })
		FX.Dust({ At = at, N = 16, R = 8, Out = 34, S0 = 3, S1 = 10, Life = 1.1, Color = SAND, Alpha = 0.4 })
		FX.Ring({ At = at + V(0, 1, 0), R0 = 6, R1 = 60, Sec = 0.7, H = 6, Color = PALE })
	end })
	cue(K.out + 0.24, { Sfx = "WingUnfurl", Do = function()
		me:Mode("flare")
		FX.Burst("TombOpen", function()
			return FXKit.layers(R.embers(22, 46), R.twinkles(12))
		end, me.Torso.CFrame, def.Colors.Primary, 1)
	end })
	sound(K.gaze, "GlideShimmer")
	cue(K.hero, { Keep = true, Sfx = "Fanfare", Do = function(film)
		local skipped = film.T > K.hero + 0.3
		me:Mode("idle")
		w.St.cine.Title({ Line1 = string.upper(def.Name), Paint = "gold", At = UDim2.fromScale(0.655, 0.735), Size = UDim2.fromScale(0.52, 0.16) })
		if skipped then
			Sets.Look({ Light = EVENING }, 0)
			w.deck.final()
		end
		for i = 1, 3 do
			w.deck.enter(i, CARDS[i], "Bottom", 0.3 + 0.12 * i, LEAN[i])
		end
	end })

	---------------------------------------------------------------- how it is seen
	local function chest()
		return me.Feet.Position + V(0, 3.8, 0)
	end
	local function on(x, y, z) -- beside him on the stairs, the lens goes with him
		return function()
			return me.Feet.Position + V(x, y, z)
		end
	end
	local calm = w.Calm
	shot({ At = 0.0, Cam = if w.Short then { V(3, slope(-20) + 8.8, -19.4), V(-1.6, slope(-28) + 5.8, -27) } else { V(12, 2.2, 19), V(8.5, 3, 26) }, Look = if w.Short then { V(0, 5, -4), V(0, slope(-17) + 3.4, -16) } else chest, Mm = if w.Short then { 22, 24 } else { 21, 30 }, Soft = 0.12, Hand = 0.2,
		Grade = { Tint = rgb(255, 246, 232), Contrast = 0.1, Saturation = 0.12, In = 0.05 } })
	if not w.Short then
		shot({ At = K.clap - 0.06, Cam = { V(-5, 3.6, 33.6), V(-4.2, 4.2, 34.6) }, Look = { V(0.2, 3.8, 42), V(0.1, 4.4, 42) }, Mm = { 33, 38 }, Hand = 0.15 })
		shot({ At = K.creep, Cam = { V(9, 11, 60), V(6.5, 8.4, 53) }, Look = { V(-1, 17, -30), V(-1, 15, -30) }, Mm = { 19, 21 }, Hand = 0.1 }) -- the hall, and he is small in it
		shot({ At = K.press - 0.3, Cam = { V(-5, 2.2, -15), V(-3.8, 2.4, -12.4) }, Look = { V(0.6, 5.6, 6), V(0.2, 9.8, 6) }, Mm = { 20, 18.5 }, Hand = 0.12 })
		shot({ At = K.glass, Cam = { V(-5.4, 19.6, -61), V(-4.2, 18.9, -60) }, Look = { V(-0.8, 13.9, -38), V(-0.3, 14, -36.5) }, Mm = { 36, 43 }, Hand = 0.15 }) -- through the glass
		shot({ At = K.turn, Cam = { V(-13, 3, 6), V(-8, 4.6, 16) }, Look = { V(0, 21, -42), V(1, 17, -34) }, Mm = { 19, 21 }, Hand = 0.4 })
		shot({ At = K.run, Cam = { V(3, slope(-20) + 8.8, -19.4), V(-1.6, slope(-28) + 5.8, -27) }, Look = { V(0, 4, 0), V(0, slope(-17) + 3.4, -16) }, Mm = { 21, 24 }, Hand = 0.4 })
	end
	shot({ At = d[1] + 0.34, Cam = { V(4.4, slope(-17.5) + 4.4, -17), V(0.6, slope(-24.6) + 5.6, -23) }, Look = { V(0, slope(-30) + 5, -30), V(0, slope(-32) + 7.4, -32) }, Mm = { 20, 26 }, Hand = 0.55 }) -- at his heels
	shot({ At = d[2] + 0.22, Cam = { V(-4, LAND + 3, -62), V(-6.5, LAND + 4.4, -65.5) }, Look = { V(0, LAND + 4, -50), V(0, LAND + 4, -55) }, Mm = { 26, 22 }, Hand = 0.35 })
	shot({ At = d[3] + 0.2, Cam = { V(9.8, LAND + 4.2, -68), V(8.6, LAND + 4.9, -69.4) }, Look = { V(0, LAND + 3.6, -60), V(-0.4, LAND + 4.4, -71) }, Mm = { 20, 24 }, Hand = 0.35 })
	shot({ At = K.shut + 0.2, Cam = { V(5.6, LAND + 9, -46.4 - 6), V(3.4, LAND + 7.4, -54.4) }, Look = { V(0, LAND + 3.4, -62), V(0, LAND + 4.6, -61.6) }, Mm = { 24, 32 }, Hand = 0.2 })
	shot({ At = K.flip - 0.12, Cam = { V(-4.2, LAND + 6, -55.4), V(-3.4, LAND + 6, -56) }, Look = { V(-0.5, LAND + 5, -61), V(-0.4, LAND + 5.1, -61) }, Mm = { 38, 46 }, Hand = 0.06 })
	shot({ At = K.back + 0.06, Cam = { V(-3.6, LAND + 11, -71), V(-0.8, LAND + 12.6, -71.2) }, Look = { V(0, LAND + 3.4, -60), V(0, LAND + 3.8, -57) }, Mm = { 20, 17 }, Hand = 0.15 }) -- his back; behind him the doors open again
	shot({ At = K.up - 0.12, Cam = { V(6.8, LAND + 1.4, -55), V(6, LAND + 1.2, -55.6) }, Look = function()
		return me.Feet.Position + V(0, 5, 0)
	end, Mm = 19, Soft = 0.08, Hand = 0.3 })
	shot({ At = K.out, Cam = { V(24, 15, 47), V(26, 20, 43), V(26.8, 21, 41) }, Look = { V(25, 14, 12), V(27, 33.6, 12), V(27, 34.6, 12) }, Mm = { 24, 30 }, Hand = 0.25, Ease = "Out" })
	if not w.Short then
		shot({ At = K.gaze, Cam = { HANG + V(-5.4, 3.8, 8.4), HANG + V(-3.4, 4.2, 8.2) }, Look = { HANG + V(-0.1, 5.3, 0), HANG + V(-0.3, 5.3, 0) }, Mm = { 38, 46 }, Hand = 0.1 })
	end
	shot({ At = K.hero, Cam = { V(-7.6, 20, 29.6), V(-10, 21, 32) }, Look = { V(-5.8, 28.4, 4), V(-6, 27.8, 4) }, Mm = 27, Hand = 0.1, Ease = "Out" })

	return {
		Length = K.Length, Settle = K.hero + 0.4, Shots = shots, Cues = cues, Pace = 1, Track = track,
		Slow = { { At = K.out + 0.36, Speed = 0.2, For = if w.Short then 0.4 else 0.62, In = 0.08, Out = 0.06 } },
		Look = { Sky = tier, Turn = 0, Haze = rgb(255, 176, 120), Cloud = rgb(250, 176, 128), Light = if w.Short then STAIRS else HALL },
		Start = function() -- behind the cloud, just before the film
			me:Wear(tier) -- only a test needs it: after a purchase he has them already
			me:ShowWings(false)
			me:Mode("idle")
		end,
	}
end

------------------------------------------------------------------------------------------------------------ once a frame

-- how far a door stands open, in studs a side
local function gap(w, i, T)
	local K = w.K
	local at = if i == 4 then K.shut else K.doors[i]
	if T >= K.back then
		return 5.4 * smooth(span(T, K.back + 0.1 + 0.13 * (4 - i), K.back + 0.4 + 0.13 * (4 - i)))
	end
	return if T < at - 0.1 then 5.4 - 3.7 * span(T, at - 0.85, at - 0.1) else 1.7 * (1 - span(T, at - 0.08, at))
end

function X.Step(w, film, dt)
	local T, K, S, me = film.T, w.K, w.Set, w.Me
	local hall, stairs, sky = T < K.run, T >= K.run and T < K.out, T >= K.out
	w.Show(S.hall, hall)
	w.Show(S.flood.box, T >= K.turn and hall)
	for _, l in { S.steps.box, S.roller.box, S.fill.box, S.stairs } do
		w.Show(l, stairs)
	end
	w.Show(S.desert, sky)
	body(w, T)
	-- time stands still between his turning it over and the first grain that moves
	local still = T >= K.flip and T < K.back
	local flow = if T >= K.back then K.flip - 1.35 * (T - K.back) else math.min(T, K.flip) -- the clock of all that runs in there

	if hall then
		S.rope.CFrame = w.Space * CF(0, 60 + 0.4, 42) * ANG(rad(0.8 * swing(T - K.land, 6, 1.5)), 0, 0)
		put(S.plate[""], w.Space * CF(0, 0.3 - 0.9 * smooth(span(T, K.press, K.press + 0.07)), 0))
		-- their eyes: dark; then one pair after the other
		for i, k in S.falcons do
			local u = smooth(span(T, K.eyes + 0.07 * (i - 1), K.eyes + 0.07 * (i - 1) + 0.12))
			k.GlowEye.p.Color = DUSK:Lerp(TURQ, u)
		end
		S.eyes.Parent.CFrame, S.eyes.Brightness = w.Space * CF(0, 30, 14), 1.6 * smooth(span(T, K.eyes, K.eyes + 0.2))
		-- the wheels and the great glass
		local go = math.max(0, T - K.turn)
		local spin = 70 * (go - 0.3 * (1 - math.exp(-go / 0.3)))
		for _, k in S.wheels do
			putAll(k, k.at * ANG(0, 0, rad(k.way * spin / k.scale)), k.scale)
		end
		local turn = 180 * smooth(span(T, K.turn + 0.05, K.turn + 1.25)) + 3 * swing(T - K.turn, 30, 6)
		putAll(S.glass, w.Space * CF(AXLE) * ANG(-rad(turn), 0, 0))
		if T >= K.turn then
			putAll(S.flood, w.Space * CF(0, -9 + 8.6 * smooth(span(T, K.turn + 0.3, K.run + 0.2)), -6))
		end
		for i, k in S.falls do
			w.Show(k.box, T >= K.turn + 0.15 + 0.1 * i)
			local p = ({ V(-27, 78, -26), V(28, 78, -2), V(-14, 78, -66), V(15, 78, -70) })[i]
			local s = ({ 1, 1.1, 0.8, 0.8 })[i]
			put(k[""], w.Space * CF(p + V(0, 78 * (1 - math.clamp((T - K.turn - 0.15 - 0.1 * i) / 0.5, 0, 1)) - (T * 60) % (8 * s), 0)), s)
		end
	end
	if stairs then
		local z = walk(w, math.min(T, K.shut))
		-- the steps slide back under him while the wheels turn
		local run = 13 * flow
		putAll(S.steps, w.Space * CF(V(0, -1.2, 2.4) * ((run / 2.68) % 1)))
		for i, k in S.doors do
			w.Show(k.box, not (i == 4 and T >= K.back)) -- the lens stands where it was
			local g = gap(w, i, T)
			local hit = if i == 1 then swing(T - K.doors[1] - 0.1, 40, 9) * 0.5 else 0
			put(k.Left, k.at * CF(-g, 0, -hit))
			put(k.Right, k.at * CF(g, 0, -hit))
		end
		-- the wheel: after him as far as the first door; when time runs backward it rolls away down the stairs
		local stop = -14 + 9.2
		local rz = if T >= K.back then stop + 34 * math.max(0, T - K.back - 0.3) else math.max(stop, z + 10.6 + 5 * (1 - span(T, K.run, K.doors[1])))
		putAll(S.roller, w.Space * CF(0, slope(rz) + 8.4, rz) * ANG(-rz / 7, 0, 0), 1.3)
		-- the sand in the last room
		local rise = smooth(span(T, K.shut + 0.18, K.what + 0.1)) * (1 - smooth(span(T, K.back + 0.02, K.back + 0.55)))
		putAll(S.fill, w.Space * CF(ROOM + V(0, -1.8 + 4.3 * rise, 0)))
		local pour = T >= K.shut + 0.1 and T < K.up
		for i, k in S.falls do
			w.Show(k.box, pour and i < 4)
			if pour and i < 4 then
				local p, s = ({ V(-7.4, 58, -3.4), V(7.2, 58, -4), V(6.4, 58, 3.6) })[i], ({ 0.8, 0.7, 0.55 })[i]
				local top = if T >= K.back then 70 * span(T, K.back + 0.04, K.back + 0.34) else 58 * (1 - span(T, K.shut + 0.1, K.shut + 0.35))
				put(k[""], w.Space * CF(ROOM + p + V(0, top - (flow * 60) % (8 * s), 0)), s)
			end
		end
		S.eyes.Parent.CFrame, S.eyes.Brightness = w.Space * CF(0, slope(z) + 12, z - 6), 0
	else
		for _, k in S.doors do
			w.Show(k.box, false)
		end
	end
	if sky then
		for _, k in S.falls do
			w.Show(k.box, false)
		end
		S.eyes.Brightness = 0
	end
	for i, l in { S.shaft, S.beams, S.sky } do
		local lit = if i == 3 then stairs and T > K.doors[3] else hall
		for _, b in l do
			b.Enabled = lit
		end
	end
	S.motes.Enabled = hall
	settle()

	me:ShowWings(T >= K.up)
	me.Look = if T >= K.clap + 0.5 and T < K.creep then w.P(40 * math.sin((T - K.clap - 0.5) * 9), 30, -20) elseif T >= K.press + 0.2 and T < K.eyes - 0.2 then w.P(if T < K.press + 0.42 then -30 else 30, 5, -20) else nil
	if T >= K.up then -- folded in the shaft; wide before the sun; hanging over the falcon's brow
		local folded = if T < K.out + 0.2 then 1 - smooth(span(T, K.out + 0.12, K.out + 0.3)) else 0
		local breath = 3 * math.sin(T * 2.2)
		if T < K.hero then
			me:Bend({ breath - 26 * folded, 44 * folded, breath - 10 * folded, 30 * folded }, { breath - 26 * folded, 44 * folded, breath - 10 * folded, 30 * folded })
		else
			me:Bend({ 6 + breath, -34, 4 + breath, -22 }, { 6 + breath, -34, 4 + breath, -22 })
		end
	end
end

function X.Late(w, film)
	local T, K, S, me = film.T, w.K, w.Set, w.Me
	local back = me.Torso.CFrame
	-- the pair he came in, folded so that it goes through the doors with him
	local on = T < K.back + 0.05 and not (T > K.doors[2] and T < K.doors[2] + 0.22) -- behind the shut door, whose lens it would come through
	w.old:Show(on)
	if on then
		local beat = if T >= K.run and T < K.shut then 5 * math.sin(T * 21) else 2 * math.sin(T * 2)
		local rope = 1 - span(T, K.land, K.clap)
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
	local gazing = K.gaze > 0 and T >= K.gaze and T < K.hero
	-- the feather: in the sand of the glass; in his hand; turned over; before his eye
	local held = T >= K.grab
	local k = S.feather
	local cf, s
	if not held then
		cf, s = w.Space * CF(QUILL) * ANG(rad(-6), 0.3, rad(8)), 1.15
	else
		local hand = me.Hand.CFrame * V(0, if me.Hand.Name == "Right Arm" then -1 else -0.2, 0)
		local turn = 180 * smooth(span(T, K.flip - 0.12, K.flip + 0.02))
		local lean = if gazing then ANG(rad(4), 0, rad(47)) elseif T >= K.shut and T < K.up then ANG(0, 0, rad(-8 - turn)) else me.Hand.CFrame.Rotation * ANG(rad(-96), 0, 0)
		s = 0.95
		cf = CF(hand) * (if T >= K.shut and T < K.up or gazing then me.Torso.CFrame.Rotation * lean else lean) * CF(0, -0.35 - 0.8 * (turn / 180), 0)
	end
	S.feather.at = cf
	w.Show(k.box, T < K.hero and (T >= K.glass or T < 0))
	putAll(k, cf, s)
	local gaze = if gazing then smooth(span(T, K.gaze - 0.05, K.gaze + 0.3)) else 0
	S.warm.Parent.CFrame = CF(me.Head.CFrame * V(-0.4, 0.2, -2.2))
	S.warm.Brightness = if T >= K.glass and T < K.turn then 0.4 elseif T >= K.flip and T < K.up then 0.35 else 1.4 * gaze
	S.warm.Range = if gazing then 9 else 18
	-- on the falcon's head: sand from one hand into the other
	S.trickle.Enabled = T >= K.hero
	S.trickle.Parent.CFrame = CF(me.Hand.CFrame * V(0, -0.4, 0))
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
