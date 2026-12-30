--!nocheck
-- Cine/SetsCallBack (owner, 2026-12-27: "For the call them back to save them all, make a seperate cutscene"): the pets that ran away
-- after a landing come back to him. Homecoming Hill, a shepherd's isle at sundown (owner, 2026-12-28: "The map / setting looks really
-- weak and undetailed"; models: tools/art/home_set.py): he stands on the brink of its paved court, the Bell Tree with the great bell and
-- the pets he has behind him. He fills his chest, cups both hands round his mouth and calls; the bell swings with it, the lanterns in the
-- tree come on, and the call goes out as rings of cloud. On the far pasture, by the gate out, they stop, hear it and turn round. They
-- come home over the bridges from isle to isle, the lens beside them, and each lantern of the row lights as they pass it. He throws his
-- arms wide and they bowl him over. Last picture: he sits laughing between all three under the bell, "CALLED BACK!" and their names.
-- The place is built of the cubes, steps and studs of section 1, the hub's own valley, and stands in its light a little later in the
-- afternoon (docs/FILM_KIT.md): a blue sky that goes rose at the horizon, white and violet cloud, a low sun of gold blocks beside the Bell
-- Tree as the only strong gold. Round it stand three side isles set twelve times, plain hazy isles far off and banks of cloud. Life: white birds leave the bell's beam as it rings, leaves fall from the crown, the
-- falls and the pond run, one chimney smokes, the washing sways on its line.
-- Five pictures, three in the short one, and a run at the speed such a body runs (PACE): the owner, 2026-12-27, of the first version with its
-- seven: "The map should be better and the speed is too fast".
-- data: Pets = those that come back, With = those he has already; three in all, of any kind and size.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local Client = script.Parent.Parent
local BodyPose = require(Client:WaitForChild("Flight"):WaitForChild("BodyPose"))
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit"))
local Shine = require(Client:WaitForChild("Flight"):WaitForChild("Shine"))
local BlockFx = require(Client:WaitForChild("Pets"):WaitForChild("BlockFx"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local CallBack = { Slot = "CallBack" }
local TX = FXKit.T
local V, CF, ANG, rad, PI = Vector3.new, CFrame.new, CFrame.Angles, math.rad, math.pi
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, CLOUD, SHADE = Color3.new(1, 1, 1), Color3.fromRGB(248, 244, 255), Color3.fromRGB(206, 190, 246)
local UNLIT, LIT = Color3.fromRGB(122, 84, 58), Color3.fromRGB(255, 206, 96) -- a lantern asleep and alight
local GLOW, HAZY, MEADOW = Color3.fromRGB(255, 226, 236), Color3.fromRGB(196, 204, 242), Color3.fromRGB(192, 222, 214) -- a bank of cloud the sun lights from below; an isle far off, its rock and its green in the haze
local SUN = V(300, 95, 300) -- the low sun of gold blocks, beside the Bell Tree
-- the light of section 1, later in the afternoon; the horizon goes rose
local AIR = Sets.Section(1, { ClockTime = 16.5, Brightness = 1.55, Ambient = Color3.fromRGB(138, 140, 158), OutdoorAmbient = Color3.fromRGB(186, 186, 204), AtmosphereDensity = 0.2, AtmosphereColor = Color3.fromRGB(255, 214, 224), AtmosphereDecay = Color3.fromRGB(255, 176, 196) }) -- thinner air than the section's: the court stood pale in it
-- the side isles: model, where, turned by degrees, scale; and the plain ones far off (tools/art/home_set.py shows the same rows)
local SIDES = { { "HomeSideA", 64, -10, -132, -60, 1.3 }, { "HomeSideC", 94, 8, -92, -80, 1.7 }, { "HomeSideB", 60, -16, -56, 200, 1.1 }, { "HomeSideA", 102, 0, -24, -90, 1.8 }, { "HomeSideC", 70, 6, 16, -120, 1.2 },
	{ "HomeSideB", -62, 14, 88, 150, 1.5 }, { "HomeSideC", 66, 10, 98, 190, 1.4 }, { "HomeSideA", -50, 2, -216, 20, 1.5 }, { "HomeSideB", 46, -10, -224, 0, 1.3 }, { "HomeSideC", 86, -6, -186, -30, 1.2 },
	{ "HomeSideC", -106, 12, 8, 90, 1.3 }, { "HomeSideA", -98, -12, -82, 70, 1.4 } }
local HAZE = { { 300, 10, -200, 30, 3.5 }, { 360, -20, 60, 120, 4 }, { 430, 10, 200, 200, 3.5 }, { -60, 40, 400, 80, 4.5 }, { -320, 0, 220, 300, 4 }, { -380, 20, -80, 10, 4 }, { -260, -10, -330, 150, 3.5 }, { 40, 30, -430, 60, 4.5 },
	{ 220, -20, -380, 250, 3.2 } }
local SMOKES = 4 -- the side isle whose chimney smokes: the large one beside the stair
local LINE = { V(-23.4, 9.6, 16.4), V(-21.9, 10.6, 25.8) } -- the washing line
local PERCH = { -16, -12, -9, 9.5, 13, 17 } -- where on the bell's beam a bird sits
local GONE = CF(0, -900, 0)

do -- his poses, in degrees
	local function D(x, y, z)
		return V(rad(x), rad(y or 0), rad(z or 0))
	end
	local P = BodyPose.POSES
	P.cbFill = { Waist = D(16), Neck = D(14), LArm = D(-30, 0, -30), RArm = D(-30, 0, 30), LElbow = D(46), RElbow = D(46), LLeg = D(10, 0, -8), RLeg = D(-6, 0, 8), LKnee = D(-8), RKnee = D(-4) }
	P.cbCall = { RootDrop = V(0.08), Waist = D(-14), Neck = D(10), LArm = D(54, -10, 40), RArm = D(54, 10, -40), LElbow = D(114), RElbow = D(114), LLeg = D(30, 0, -6), RLeg = D(-22, 0, 8), LKnee = D(-40), RKnee = D(-8) }
	P.cbWide = { RootDrop = V(0.06), Waist = D(10), Neck = D(10), LArm = D(-12, 0, -78), RArm = D(-12, 0, 78), LElbow = D(8), RElbow = D(8), LLeg = D(16, 0, -16), RLeg = D(-4, 0, 16), LKnee = D(-24), RKnee = D(-14) }
	P.cbOver = { Root = D(48), Waist = D(-20), Neck = D(-12), LArm = D(-30, 0, -62), RArm = D(-30, 0, 62), LElbow = D(18), RElbow = D(18), LLeg = D(60, 0, -16), RLeg = D(44, 0, 16), LKnee = D(-20), RKnee = D(-36) }
	P.cbSit = { Root = D(10), RootDrop = V(1), Waist = D(4), Neck = D(8), LArm = D(20, -4, 40), RArm = D(20, 4, -40), LElbow = D(72), RElbow = D(72), LLeg = D(80, 0, -20), RLeg = D(92, 0, 20), LKnee = D(-16), RKnee = D(-50) }
end
local JOY = { JawDrop = 0.6, LeftLipCornerPuller = 1, RightLipCornerPuller = 1, LeftCheekRaiser = 0.8, RightCheekRaiser = 0.8 } -- for a head that has a face to move

-- key times in scene seconds; a beat the short cut leaves out lies before 0
local WHOLE = { fill = 0.1, call = 1.0, turn = 2.35, run = 3.45, race = 3.6, see = 5.1, hit = 6.45, sit = 6.85, Length = 8.8 }
local SHORT = { fill = 0, call = 0.55, turn = -9, run = 1.15, race = -9, see = 1.35, hit = 2.75, sit = 3.1, Length = 5.1 }
local PACE = 46 -- studs a second they run, four of their own lengths: at three times that it looked like a film run too fast

-- the isles they come over, the farthest first: where, how high, how far to both sides of its middle a walker's feet are on it, and
-- how high the bridge to it humps (17 where nothing is said); the bridges of tools/art/home_set.py are built from the same numbers
local BANKS = { { -150, -3, 17 }, { -111, -1, 9 }, { -83, 2, 9 }, { -55, -1, 9 }, { -27, 2, 9 }, { 22, 0, 24, 7 } }
local LAMPS = { -136.5, -108.5, -84.5, -52.5, -28.5 } -- how far along the way each lantern of the row stands (HomeLamps Glow1 ..)
local FAR = BANKS[1][1]
local SEA = -74
local BELL = V(0, 30.6, 30) -- what the great bell hangs from
local HOOPS, STONES = 3, 14 -- the rings of his call
local RUNS = 1.5 -- seconds each of them is on its way
local SEAT = V(0, 0, 7) -- where he sits at the end
local LATITUDE = -42 -- the evening sun stands before him and to his left: on his face, and on theirs once they are with him; straight behind the lens it glared on them

function CallBack.Build(w)
	local S = { hoops = {}, lamps = {}, birds = {} }
	-- every model of the place has the set's own middle as its origin
	-- water that runs: a strip of light that falls with each fall, and one that lies on the pond
	local function runs(from, to, wide, side)
		w.Flow({ From = from, To = to, Side = side, W0 = wide, Tex = Sets.CLOUDS, Tile = 26, Speed = 1.4, Alpha = 0.55 }).Color = ColorSequence.new(Color3.fromRGB(206, 236, 255))
	end
	local court = w.Prop("HomeCourt", CF())
	Sets.Paint(Sets.Parts(w.Prop("HomeFar", CF()), "Glow"), LIT) -- the gate's lantern is alight from the first, and so are the huts' windows
	w.Prop("HomeWayA", CF())
	w.Prop("HomeWayB", CF())
	runs(V(23.2, -5, 9.7), V(24.4, -64, 9), 3.6)
	runs(V(18, -5.5, -126.8), V(18, -61, -125.4), 8.5)
	runs(V(17.5, -2.68, -144), V(17.9, -2.68, -131), 9, V(1, 0, 0))
	for i, s in SIDES do
		local cf = CF(s[2], s[3], s[4]) * ANG(0, rad(s[5]), 0)
		Sets.Paint(Sets.Parts(w.Prop(s[1], cf, s[6]), "Glow"), LIT)
		if s[1] ~= "HomeSideB" then
			runs(cf * (V(3, -2.2, 15.8) * s[6]), cf * (V(3, -55, 17.2) * s[6]), 6.5 * s[6])
		end
		if i == SMOKES then -- smoke stands over its chimney
			w.Emitter(cf * CF(V(10.96, 10.4, -5.4) * s[6]), V(1, 1, 1), { tex = TX.smoke, book = "once", rate = 4, light = 0.2, influence = 0.3, life = NumberRange.new(3, 4.5), size = FXKit.seq({ 2, 6 }, 0.2), alpha = FXKit.fade(0.45, 0.1, 0.5),
				speed = NumberRange.new(3, 5), dir = Enum.NormalId.Top, drag = 0.4, accel = V(1.4, 1.2, 0), color = ColorSequence.new(Color3.fromRGB(255, 238, 222)) }).Enabled = true
		end
	end
	for _, h in HAZE do
		local isle = w.Prop("HomeHaze", CF(h[1], h[2], h[3]) * ANG(0, rad(h[4]), 0), h[5])
		Sets.Paint(Sets.Parts(isle, "TintHaze"), HAZY)
		Sets.Paint(Sets.Parts(isle, "TintTop"), MEADOW)
	end
	-- the washing on its line, and the birds on the beam
	local hinge = w.Space * CFrame.lookAt(LINE[1], LINE[2])
	S.wash = { p = Sets.Parts(court, "Sway")[1], hinge = hinge }
	S.wash.rel = hinge:ToObjectSpace(S.wash.p.CFrame)
	for i, x in PERCH do
		local m = w.Prop("HomeBird", CF(x, 34.5, BELL.Z))
		local at, b = m:GetPivot(), { from = V(x, 34.5, BELL.Z), parts = {} }
		for _, p in m:GetChildren() do
			table.insert(b.parts, { p = p, rel = at:ToObjectSpace(p.CFrame), side = if string.sub(p.Name, -2) == "_L" then 1 elseif string.sub(p.Name, -2) == "_R" then -1 else 0 })
		end
		S.birds[i] = b
	end
	local sun = w.Prop("HomeSun", CFrame.lookAt(SUN, V(0, 20, 0)))
	for key, c in { GlowRim = Color3.fromRGB(255, 184, 84), GlowSun = Color3.fromRGB(255, 212, 112), GlowCore = Color3.fromRGB(255, 240, 186) } do
		Sets.Paint(Sets.Parts(sun, key), c)
	end
	local core = Sets.Parts(sun, "GlowCore")[1]
	Shine.Halo(core, { Color = Color3.fromRGB(255, 196, 110), Size = 190, Alpha = 0.75, Offset = w.Space:VectorToWorldSpace(SUN).Unit * 12 }) -- its glow on the haze and the clouds round it
	Shine.Halo(core, { Color = Color3.fromRGB(255, 226, 160), Size = 100, Alpha = 0.7, Offset = w.Space:VectorToWorldSpace(SUN).Unit * -8 })
	S.treeLamps = Sets.Parts(w.Prop("HomeTree", CF()), "GlowLamps")
	local row = w.Prop("HomeLamps", CF())
	for i, z in LAMPS do
		S.lamps[i] = { p = Sets.Parts(row, "Glow" .. i)[1], z = z, k = 0 }
	end
	S.bell = w.Prop("HomeBell", CF(BELL))
	S.step = w.Cloud("W14", GONE, 1, CLOUD) -- the step of cloud the pet behind him stands on in the last picture
	S.stepSize = S.step.Size
	-- life: leaves sail down from the crown, and motes of light rise along the way
	-- (they begin anywhere under the crown, so the air is full of them from the first picture)
	local leaf = Sets.Flutter(TX.cubefeather or TX.petal, 0, 1.5, 3, Color3.fromRGB(120, 204, 132))
	if leaf then
		leaf.spec.rate, leaf.spec.life, leaf.spec.accel, leaf.spec.drag, leaf.spec.dir = 16, NumberRange.new(4, 6), V(-0.5, -1.6, -0.9), 0.5, Enum.NormalId.Bottom
		leaf.spec.color = ColorSequence.new(Color3.fromRGB(120, 204, 132), Color3.fromRGB(240, 214, 110))
		w.Emitter(CF(0, 24, BELL.Z - 8), V(60, 36, 36), leaf.spec).Enabled = true
	end
	S.motes = w.Emitter(CF(4, -1, -74), V(40, 2, 150), { tex = TX.glow, rate = 12, life = NumberRange.new(3, 5), size = FXKit.seq({ 0.5 }, 0.2), alpha = FXKit.fade(0.2, 0.15, 0.7), color = ColorSequence.new(LIT), light = 1,
		speed = NumberRange.new(1, 3), dir = Enum.NormalId.Top, spread = Vector2.new(20, 20), accel = V(0, 0.4, 0) })
	S.motes.Enabled = true
	-- the sky round it: clouds that tower between the isles, a temple far off and the hub's wings on the horizon
	w.Prop("FarTemple", CF(250, 70, 430) * ANG(0, 2.6, 0), 0.8)
	w.Prop("FarWings", CF(150, SEA + 64, 900) * ANG(0, PI, 0))
	local banks = {}
	for i, c in { { 130, -62, -150 }, { -80, -58, -92 }, { 150, -60, -10 } } do -- few banks of cloud, low under the isles, lit from below (4,400 triangles each)
		banks[i] = w.Cloud("Bank", CF(c[1], c[2], c[3]) * ANG(0, rad(34 * i), 0), V(0.9, 0.8, 0.9), GLOW)
	end
	w.Drift(banks, 0.8)
	w.Sea(SEA, 6, CLOUD, 2, V(0, 0, -60)) -- four wide tiles: nine cost 40,000 triangles
	w.Band({ At = V(0, 40, 0), R = 1500, H = 200, -- low: blue sky over it, and the far isles stand before it
		 Lean = ANG(0.03, 0, 0.02), Tex = Sets.CLOUDS, Speed = 40, Glow = 0.2 }).Set(CLOUD:Lerp(WHITE, 0.3), 0.5)
	for i, c in { { -70, 26 }, { 60, 40 } } do -- the sun comes in low from beside the Bell Tree
		w.Flow({ From = SUN, To = V(2.2 * c[1], -30, -60 * i), W0 = c[2], W1 = 4 * c[2], Tex = TX.godray or TX.beamSoft, Tile = 900, Speed = 0.02 * i, Alpha = 0.8, Fade = 1 }).Color = ColorSequence.new(Color3.fromRGB(255, 226, 170))
	end
	for i = 1, HOOPS do
		local h = { on = false }
		for j = 1, STONES do
			local p = w.Cloud(if j % 2 == 0 then "Wad1" else "Wad2", GONE, 1, if j % 3 == 0 then SHADE else WHITE)
			h[j] = { p = p, size = p.Size, k = 0.75 + 0.5 * ((j * 5 + i) % 7) / 6 }
		end
		S.hoops[i] = h
	end
	return S
end

-- a pet as the film shows it: half its width, its height, its front and back, read off its parts, and how many times its own size it
-- is here: always taller or longer than he is, and a bigger size tier visibly bigger
local function measure(st, src, tall)
	local m = st.pvc.BuildPetModel(src.SpeciesId, 1, "None", true)
	local base = m:GetPivot()
	local half, high, front, back, chin = 0, 0, 0, 0, nil
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") and p.Transparency < 1 then
			local at, h = base:PointToObjectSpace(p.Position), p.Size / 2
			half, high = math.max(half, math.abs(at.X) + h.X), math.max(high, at.Y + h.Y)
			front, back = math.max(front, h.Z - at.Z), math.max(back, h.Z + at.Z)
			chin = if p.Name == "Head" then at.Y - h.Y else chin
		end
	end
	local flies = m:GetAttribute("Flying") == true
	m:Destroy()
	local size = PetsConfig.Sizes[src.SizeTier or "Normal"] or PetsConfig.Sizes.Normal
	local want = tall * (1.35 + 0.65 * math.log(size.Scale) / math.log(PetsConfig.Sizes.Colossal.Scale))
	local k = want / math.max(high, front + back, 1.5 * half, 0.1)
	local rp = table.clone(src)
	rp.Scale = k
	return { rp = rp, half = half * k, tall = high * k, front = front * k, back = back * k, chin = k * (chin or 0.3 * high), flies = flies, bank = 0 }
end

-- where a walker's feet are when it has come as far as z: on a bank, or in a leap to the next one. Returns the height, the way up or
-- down (the tangent), and the bank it stands on (nil = in the air)
local function step(z)
	for i, b in BANKS do
		if z <= b[1] + b[3] then
			local last = BANKS[i - 1]
			if z >= b[1] - b[3] or not last then
				return b[2], 0, i
			end
			local from = last[1] + last[3]
			local long = b[1] - b[3] - from
			local u, hump = (z - from) / long, b[4] or 17
			return last[2] + (b[2] - last[2]) * u + hump * u * (1 - u), (b[2] - last[2] + hump * (1 - 2 * u)) / long, nil
		end
	end
	return 0, 0, #BANKS
end

function CallBack.Film(w)
	local K, me, st, d = if w.Short then SHORT else WHOLE, w.Me, w.St, w.Data
	w.K, w.ran, w.swing = K, nil, 0
	w.fx = BlockFx.New(w.Space, w.Calm)
	w.pets, w.back = {}, {}
	for k, list in { d.Pets or {}, d.With or {} } do
		for _, src in list do
			if type(src) == "table" and type(src.SpeciesId) == "string" and #w.pets < 3 then
				local p = measure(st, src, 1.83 * me.StandY)
				p.come = k == 1
				table.insert(w.pets, p)
				if p.come then
					table.insert(w.back, p)
				end
			end
		end
	end
	-- the last picture: the two he called at his sides, each under its name, and the one he had behind him; where only one came, that
	-- one is behind him, under the only name. Those at his sides turn a little to him. Nobody cuts anybody
	local rows, near, deep = table.clone(w.pets), 4, 0
	local mid = if #rows > 2 then table.remove(rows, if #w.back == 1 then 1 else 3) else nil
	for i, p in rows do
		local side, a = if i == 1 then 1 else -1, rad(16) -- the first name stands on the left, and the left of the picture is +X
		p.out = p.half * math.cos(a) + math.max(p.front, p.back) * math.sin(a)
		p.sits = CF(SEAT + V(side * (3.2 + p.out), 0, 0)) * ANG(0, side * a, 0)
		near, deep = math.max(near, p.front), math.max(deep, p.back * math.cos(a) + p.half * math.sin(a))
	end
	w.Set.step.CFrame = w.Space * GONE
	if mid then -- its chin above his hair: a low one stands on a step of cloud
		local lift, long = math.max(0, 4.4 - mid.chin), mid.front + mid.back
		mid.out, mid.sits = mid.half, CF(SEAT + V(0, lift, math.max(deep + 2.2, 5.2) + mid.front))
		if lift > 0.2 then
			local k = (long + 1.6) / 21 -- W14 is flat over 35 x 21 of its 43 x 41 studs
			w.Set.step.Size = w.Set.stepSize * V((2 * mid.half + 2) / 35, 1.5, k)
			w.stepAt = w.Space * CF(0, lift + 0.3 - 29, mid.sits.Z - mid.front - 0.8 + 10.9 * k) * ANG(0, PI, 0) -- it comes with the last picture: before that it lay on the court like a slab
		end
	end
	-- before: those he has stand behind him, out of the way of the call and of what comes
	local n = 0
	for _, p in w.pets do
		if not p.come then
			n += 1
			p.waits = CF(if n == 1 then -4.4 - 0.3 * p.half else 4.6 + p.half, 0, (if n == 1 then 9 + 0.6 * p.half else 12) + p.front) * ANG(0, if n == 1 then -0.12 else 0.12, 0)
		end
	end
	local lead, last = w.back[1], w.back[2]
	local big = lead.tall + 2 -- the room they need in a picture, and how much farther off the lens is for large ones
	lead.lane, lead.ahead, lead.stop = 0, 0, -1.4 - lead.front -- the first strikes him with its nose
	if last then -- the second comes a length behind it on the lens's side, and in its track at the end
		local gap = lead.back + last.front + 1
		lead.lane, lead.ahead = 1, gap / 2
		last.lane, last.ahead, last.stop = -1, -gap / 2, lead.stop - gap
		big = math.max(big, last.tall + 2)
	end
	local g = math.max(1, big / 9.6)

	local cues, shots, wide = {}, {}, 0.9 -- wide: the title's share of the picture's width
	w.from = if K.turn >= 0 then FAR else lead.stop - PACE * (K.hit - K.run) -- the short one begins on the way
	local function cue(t, o)
		if t >= 0 then
			o.At = t
			table.insert(cues, o)
		end
	end
	local function sound(t, key, opts)
		cue(t, { Sfx = key, Opts = opts })
	end
	local function shot(t, o)
		if t >= 0 then
			o.At = t
			table.insert(shots, o)
		end
	end
	sound(0, "BedSky")
	sound(K.fill, "GiantInhale", { Land = K.call - 0.12 - K.fill, Volume = 0.55 })
	for i = 0, 1 do
		sound(K.call + 0.42 * i, "SpiritCall", { Volume = 0.5 - 0.1 * i, Pitch = 0.95 + 0.06 * i })
		sound(K.call + 0.42 * i, "BreathPuff", { Volume = 0.8 })
	end
	sound(K.call + 0.16, "BellToll", { Volume = 0.55 })
	sound(K.call + 0.5, "WindHiss", { For = 1.6, Volume = 0.35 })
	for i in w.back do
		sound(K.turn + 0.45 + 0.12 * i, "PetGreet", { Volume = 0.5, Pitch = 0.95 + 0.12 * i })
	end
	sound(K.race + 0.05, "CrowdPets", { Volume = 0.6, For = K.see - K.race })
	sound(K.see + 0.1, "PetJoy", { Volume = 0.6 })
	sound(K.hit, "BodyThud")
	sound(K.hit, "WhooshFast", { Land = 0.02 })
	cue(K.hit, { Sfx = "CloudShatter", Shake = { 0.8, 0.35 } })
	sound(K.sit + 0.25, "BoyGiggle", { Pitch = 1.1 })
	cue(K.sit, { Keep = true, Do = function()
		for _, p in w.pets do
			if p.m then
				st.pvc.SetRevealPose(p.m, if p.come then "hop" else "nuzzle")
			end
		end
	end })
	cue(K.sit + 0.05, { Keep = true, Sfx = "Fanfare", Opts = { Volume = 0.6 }, Do = function()
		local names = {}
		for i, p in w.back do
			local def = PetsConfig.Get(p.rp.SpeciesId)
			names[i] = { Text = string.upper(def and def.Name or p.rp.SpeciesId), Paint = Sets.RarityColor(p.rp.Rarity), After = 0.3 + 0.15 * i }
		end
		st.cine.Title({ Line1 = "CALLED BACK!", Paint = "gold", At = UDim2.fromScale(0.5, 0.1), Size = UDim2.fromScale(wide, 0.25), Beats = names })
	end })

	local function chest()
		return me.Feet.Position + V(0, 4.2, 0)
	end
	-- 1: before him and below, in the air over the drop: him, the bell over him, the rings coming out of his mouth at us
	shot(0, { Cam = { V(-14.5, 8, -24), V(-11, 5.6, -14.5) }, Look = { V(1, 11.5, 6), V(1.4, 7.4, 2) }, Mm = { 23, 26 }, Hand = 0.2, Ease = "InOut" })
	-- 2: far out, by the fall, they stop, hear it and turn round
	local by = BANKS[1][2]
	shot(K.turn, { Cam = { V(-17 * g, by + 11.5 * g, FAR + 52 * g), V(-12 * g, by + 10 * g, FAR + 41 * g) }, Look = { V(1, by + 6.4 * g, FAR), V(0.5, by + 5.8 * g, FAR) }, Mm = { 34, 36 }, Ease = "Out", Hand = 0.2 })
	-- 3: beside them, from isle to isle
	local function pack() -- the middle of them all
		local z, low, high = 0, 1e3, -1e3
		for _, p in w.back do
			local at = p.at or V(0, 0, FAR)
			z += at.Z / #w.back
			low, high = math.min(low, at.Y), math.max(high, at.Y + p.tall)
		end
		return V(0, (low + high) / 2, z)
	end
	if w.Calm then
		shot(K.race, { Cam = V(-26, 10, -52), Look = V(2, 4, -98), Mm = 28 }) -- one still picture: small and far off, they come up to it
	else
		shot(K.race, { Cam = function()
			local at, u = pack(), span(w.Film.T, K.race, K.see)
			return w.P((3 * u - 27) * g, 6.5 - 1.5 * u, at.Z + (15 - 5 * u) * g)
		end, Look = function()
			local at = pack()
			return w.P(0, at.Y + 1, at.Z - 1)
		end, Mm = 25, Hand = 0.3 })
	end
	-- 4: his arms wide, the lens at his side a little behind him: they come over the last isles out of the sun and take him along
	local off, mark = lead.half + math.max(16.5, 1.4 * (lead.tall + 5)), math.max(4.6, 0.5 * (lead.tall + 5))
	shot(K.see, { Cam = { V(-off, 3.6, 1), V(0.8 - off, 3.4, -1.5) }, Look = { V(-1, mark, -15), V(0, mark, 0) }, Mm = 25, Hand = 0.25, Ease = "InOut" })
	-- 5: all of them, clear of the title above and the edge below, on every screen
	local mm, eye, far, aim = 34, 8.6, 0, 0 -- (lower, the stair before them cut off their feet)
	local view = workspace.CurrentCamera.ViewportSize
	local across = view.X / math.max(view.Y, 1)
	for _, p in w.pets do
		local before = SEAT.Z - p.sits.Z + 0.5 * p.front -- its crown is this much nearer the lens than he is
		local n, at = Sets.Frame({ Eye = eye, Mm = mm, Top = p.sits.Y + p.tall + (if p.flies then 1.2 else 0), Front = before, Near = near, FeetAt = 0.9, TopAt = 0.375, From = 14 })
		local room = before + (math.abs(p.sits.X) + p.out) * mm / 12 / (0.93 * across) -- and as far as it needs to be inside its edges
		if room > n then
			n, at = room, eye + (at - eye) * room / n
		end
		if n > far then
			far, aim = n, at
		end
	end
	if last then -- two names stand half the title's width apart: as far as their pets, but never too small to read
		wide = math.clamp(2 * (last.sits.X - lead.sits.X) / (-far * 24 / mm * across), math.min(0.9, 1.33 / across), 0.9)
	end
	shot(K.sit, { Cam = { SEAT + V(-0.3 * far, eye - 0.8, -0.9 * far), SEAT + V(-0.1 * far, eye, -far), SEAT + V(0.04 * far, eye + 0.3, -1.02 * far) }, Look = { SEAT + V(0, aim - 1, 0), SEAT + V(0, aim, 0) }, Mm = mm, Ease = "Out", Hand = 0.12 })
	local track = { { -99, "stand", 0.01 } }
	for _, p in { { K.fill, "cbFill", 0.4 }, { K.call - 0.22, "cbCall", 0.2 }, { K.see + 0.1, "cbWide", 0.3 }, { K.hit, "cbOver", 0.14 }, { K.sit, "cbSit", 0.01 } } do
		if p[1] >= 0 then
			table.insert(track, p)
		end
	end
	return {
		Length = K.Length, Settle = K.sit + 0.35, Shots = shots, Cues = cues,
		Track = track,
		Look = { Sky = 1, Turn = 90, Haze = AIR.Haze, Cloud = CLOUD, Light = AIR.Light, Grade = AIR.Grade }, -- the sky's own white sun stands to his left, in no picture
		Start = function()
			me:Mode("idle")
			w.lat = Lighting.GeographicLatitude
			Lighting.GeographicLatitude = LATITUDE
			for i, p in w.pets do
				p.m = st.pvc.SpawnAerialPet(p.rp, w.Space * (p.waits or GONE), 0, { Walk = true, GroundY = w.P(0, 0, 0).Y })
			end
		end,
	}
end

-- a pet's place this frame. In the air (its gallop without a shadow, its flight) a pet is drawn 1.2 studs higher: a walker comes down by as much
local function put(w, p, cf, air, d, moving)
	local pvc = w.St.pvc
	if p.air ~= air then
		p.air = air
		pvc.SetRevealAir(p.m, air)
	end
	pvc.MoveRevealPet(p.m, w.Space * (if air and not p.flies then cf * CF(0, -1.2, 0) else cf), true)
	pvc.SetRevealGait(p.m, d or 0, moving == true)
end

-- a puff of the see-through block smoke
local function puff(w, at, vel, size, life)
	w.fx.Add(if math.random(2) == 1 then "Boom" else "Lump", { v = at, vel = vel, size = { 0.3 * size, size, size }, life = life, drag = 2.4, grow = 0.35, tone = { cold = { WHITE, SHADE } } })
end

function CallBack.Step(w, film, dt)
	local K, me, T, S = w.K, w.Me, film.T, w.Set
	-- the rings of the call: from his mouth, wider as they go
	local mouth = V(0, 1.5 * me.StandY + 0.2, -1.8)
	for i, h in S.hoops do
		local q = (T - K.call - 0.42 * (i - 1)) / RUNS
		local on = q > 0 and q < 1 and T < (if K.turn > 0 then K.turn else K.see)
		if on or h.on then
			h.on = on
			local r, k = 0.8 + 9 * q + 8 * q * q, (0.06 + 0.42 * q) * (1 - smooth(span(q, 0.7, 1)))
			for j, b in ipairs(h) do
				local a = 2 * PI * j / STONES + 0.5 * i + 0.8 * q
				b.p.Size = b.size * (if on then math.max(k * b.k, 0.02) else 0.02)
				b.p.CFrame = w.Space * (if on then CF(mouth + V(math.cos(a) * r, math.sin(a) * r, -26 * q - 70 * q * q)) * ANG(3 * q + j, a, 2 * q) else GONE)
			end
		end
	end
	-- the bell swings with it and the lanterns in the tree come on; those of the row light one by one as the first of them passes
	local rung = T - K.call - 0.1
	S.bell:PivotTo(w.Space * CF(BELL) * ANG(if rung > 0 then 0.34 * math.sin(3.4 * rung) * math.exp(-0.28 * rung) * math.min(1, 4 * rung) else 0, 0, 0))
	Sets.Paint(S.treeLamps, UNLIT:Lerp(LIT, smooth(span(rung, 0.1, 0.8))))
	-- the washing sways, and the birds leave the beam as the bell rings: down and out to both sides, towards us
	S.wash.p.CFrame = S.wash.hinge * ANG(0, 0, 0.16 * math.sin(2.1 * film.Real) + 0.05 * math.sin(5.3 * film.Real)) * S.wash.rel
	for i, b in S.birds do
		local t = rung - 0.05 * i
		local out = if b.from.X < 0 then -1 else 1
		local cf, flap = CF(b.from), -1.1 -- on the beam, its wings laid down
		if t > 0 then
			local way = V(out * (0.35 + 0.06 * i), -0.5, -0.78).Unit -- down into the picture and past the lens
			cf = CFrame.lookAlong(b.from + way * (16 * t + 5 * t * t) + V(0, 1.2 * math.sin(3 * t + i), 0), V(way.X, -0.2, way.Z))
			flap = 0.95 * math.sin(15 * t + i)
		end
		for _, q in b.parts do
			q.p.CFrame = w.Space * cf * ANG(0, 0, q.side * flap) * q.rel
		end
	end
	local head = -1e3
	for _, p in w.back do
		head = math.max(head, if p.at and T >= K.run then p.at.Z else -1e3)
	end
	for _, o in S.lamps do
		o.k = if head >= o.z - 3 then math.min(1, o.k + 4 * dt) else 0
		o.p.Color = UNLIT:Lerp(LIT, smooth(o.k))
	end

	-- him
	local x, now = {}, film.Real
	local over = span(T, K.hit, K.sit + 0.15)
	if T < K.hit then
		me.Feet = w.Space * ANG(0, 0.4 * smooth(span(T, K.see, K.see + 0.4)), 0) -- for them he turns half to the lens
		local breath, shout = smooth(span(T, K.fill, K.call - 0.22)), 0
		for i = 0, 1 do -- each call throws him a little forward
			local q = T - K.call - 0.42 * i
			shout += if q > 0 then math.exp(-5 * q) * math.min(1, q * 14) else 0
		end
		x.Waist, x.Neck = V(rad(-9 * shout + 3 * breath)), V(rad(8 * shout))
		x.RootMove = V(0, 0.18 * breath * (1 - span(T, K.call - 0.22, K.call)), 0)
		if T >= K.see then -- he can hardly stand still: up on his toes and down
			x.RootMove = V(0, 0.45 * math.abs(math.sin(6.5 * (T - K.see))) * smooth(span(T, K.see, K.see + 0.3)), 0)
		end
	elseif T < K.sit then
		me.Feet = w.Space * CF(0, 3.2 * over * (1 - over) * 2, 8 * over) * ANG(0, 0.4, 0) * ANG(0.5 * over, 0, 0)
	else -- he laughs: it shakes him, he rocks and kicks his legs
		me.Feet = w.Space * CF(SEAT)
		local ha, rock = math.sin(17 * now), math.sin(2.8 * now)
		x.Waist, x.Neck = V(rad(3 * ha + 5 * rock), 0, rad(3 * rock)), V(rad(2 * ha + 6 * rock), rad(10 * math.sin(2.1 * now)), 0)
		x.LLeg, x.RLeg = V(rad(9 * math.max(0, math.sin(6 * now)))), V(rad(9 * math.max(0, -math.sin(6 * now))))
	end
	me.Extra = x
	me.Look = if T < K.sit and T >= K.see - 0.1 then w.P(0, 5, -60) else nil
	me.Grounded = T < K.hit or T >= K.sit
	if T >= K.see and not w.ran then
		w.ran = true
		if me.mask then
			for k, v in JOY do
				me.mask[k] = v
			end
		end
	end
	local fold = if T >= K.hit then { -14, 58, -24, 44 } else nil
	me:Bend(fold, fold)
	w.fx.Keep(1, w.Space:PointToObjectSpace(me.Torso.Position), 3.4)

	-- the pets
	for i, p in w.pets do
		if not p.m then
			continue
		end
		if T >= K.sit then
			put(w, p, p.sits, false)
			p.at = p.sits.Position
		elseif not p.come then
			put(w, p, p.waits, false)
			p.at = p.waits.Position
		elseif T < K.turn then
			put(w, p, GONE, true)
			p.at = nil
		else
			local n = table.find(w.back, p)
			local go = T - K.run
			local side = p.lane * (p.half + 0.8) * (1 - smooth(span(T, K.hit - 0.9, K.hit - 0.05)))
			if go < 0 and K.turn >= 0 then -- walks off, hears it, stops, turns round and hops for joy
				local stop, by = K.turn + 0.3 + 0.1 * n, BANKS[1][2]
				local z = FAR + p.ahead - 7 * (math.min(T, stop) - K.turn)
				local round = smooth(span(T, stop + 0.12, stop + 0.5))
				local hop = if p.flies then 0 else 2.2 * math.sin(PI * span(T, stop + 0.5, K.run)) ^ 2
				put(w, p, CF(side, by + (if p.flies then 3 else hop), z) * ANG(0, p.lane * -0.25 * (1 - round) + PI * round, 0), p.flies, 7 * (math.min(T, stop) - K.turn), T < stop)
				p.at, p.from = V(side, by, z), z
			else
				go = math.max(go, 0)
				local from = p.from or w.from + p.ahead
				local e, all = 0.2, K.hit - K.run -- they gather speed
				local speed = (p.stop - from) / (all - e * (1 - math.exp(-all / e)))
				local u = math.min(go, all)
				local z = from + speed * (u - e * (1 - math.exp(-u / e))) + 5 * smooth(over)
				local y, slope, bank = step(z)
				if p.flies then
					y, slope = math.max(3 + 2 * smooth(span(z, FAR, FAR + 40)) - 3 * smooth(span(z, -46, -8)) + 0.8 * math.sin(5 * T + i), y + 2.2), 0 -- clear of the bridges' humps
				elseif bank and bank ~= p.bank and T < K.hit then
					if p.bank > 0 then -- its feet come down: cloud flies up behind it
						for j = 1, if w.Calm then 1 else 4 do
							puff(w, V(side + (j - 2.5) * 0.5 * p.half, y + 0.8, z - 0.5 * p.back), V((j - 2.5) * 5, 7 + 3 * (j % 2), 0.25 * speed), 1.7 + 0.12 * p.tall, 0.55)
						end
						w.Sfx("PawStep", { Volume = 0.7, Pitch = 0.92 + 0.1 * n })
					end
					p.bank = bank
				end
				put(w, p, CF(side, y, z) * ANG(0, PI, 0) * ANG(0.6 * math.atan(slope), 0, 0), if T < K.hit then true else p.flies, 0.42 * (z - from), true)
				p.at = V(side, y, z)
			end
		end
		w.fx.Keep(1 + i, if p.at then p.at + V(0, 0.5 * p.tall, 0) else nil, 0.55 * math.max(p.tall, p.half + p.back))
	end

	-- the burst they bowl him over in, and what of it still flies round them at the end
	if T >= K.hit and not w.burst then
		w.burst = true
		for j = 1, if w.Calm then 8 else 26 do
			local a = 2.4 * j
			puff(w, V(math.cos(a) * 1.5, 1 + j % 3, math.sin(a) * 1.5), V(math.cos(a) * (12 + j % 5 * 4), 6 + j % 4 * 4, math.sin(a) * (12 + j % 4 * 4) + 6), 2.4 + 0.5 * (j % 4), 0.9)
		end
	end
	if T >= K.sit and not w.sat then
		w.sat = true
		S.step.CFrame = w.stepAt or w.Space * GONE
		w.fx.Cut(true)
		for j = 1, if w.Calm then 6 else 18 do
			local a = PI * (j / 18 * 1.3 - 0.15)
			puff(w, SEAT + V(math.cos(a) * 13, 0.6 + j % 3, 9 + math.sin(a) * 7), V(math.cos(a) * 10, 5 + j % 3 * 3, 6 + 4 * math.sin(a)), 2.2 + 0.4 * (j % 4), 1) -- behind them: before them it took their colours
		end
	end
	w.fx.Step(dt, w.Space:PointToObjectSpace(workspace.CurrentCamera.CFrame.Position))
end

function CallBack.Clean(w)
	if w.lat then
		Lighting.GeographicLatitude, w.lat = w.lat, nil
	end
	w.Set.step.CFrame = w.Space * GONE
	w.Me:Bend(nil, nil)
	for _, p in w.pets or {} do
		if p.m then
			w.St.pvc.RemoveRevealPet(p.m)
			p.m = nil
		end
	end
	if w.fx then
		w.fx.Destroy()
	end
	for _, h in w.Set.hoops do
		h.on = false
		for _, b in ipairs(h) do
			b.p.CFrame = w.Space * GONE
		end
	end
end

return CallBack
