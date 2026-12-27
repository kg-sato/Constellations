--!nocheck
-- Cine/SetsCallBack (owner, 2026-12-27: "For the call them back to save them all, make a seperate cutscene"): the pets that ran away
-- after a landing come back to him. He stands on the brink of a high cloud cliff, the pets he has behind him. He fills his chest,
-- cups both hands round his mouth and calls; the call rolls out over the clouds as rings of cloud blocks and takes the lens with it.
-- Nothing. He leans far out and looks. On the farthest bank they stop, turn round and come: from bank to bank, the lens beside them.
-- He throws his arms wide and they bowl him over. Last picture: he sits laughing between all three, "CALLED BACK!" and their names.
-- data: Pets = those that come back, With = those he has already; three in all, of any kind and size.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local Client = script.Parent.Parent
local BodyPose = require(Client:WaitForChild("Flight"):WaitForChild("BodyPose"))
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit"))
local BlockFx = require(Client:WaitForChild("Pets"):WaitForChild("BlockFx"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local CallBack = { Slot = "CallBack" }
local TX = FXKit.T
local V, CF, ANG, rad, PI = Vector3.new, CFrame.new, CFrame.Angles, math.rad, math.pi
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, CLOUD, SHADE = Color3.new(1, 1, 1), Color3.fromRGB(246, 243, 253), Color3.fromRGB(206, 212, 246)
local GONE = CF(0, -900, 0)

do -- his poses, in degrees
	local function D(x, y, z)
		return V(rad(x), rad(y or 0), rad(z or 0))
	end
	local P = BodyPose.POSES
	P.cbFill = { Waist = D(16), Neck = D(14), LArm = D(-30, 0, -30), RArm = D(-30, 0, 30), LElbow = D(46), RElbow = D(46), LLeg = D(10, 0, -8), RLeg = D(-6, 0, 8), LKnee = D(-8), RKnee = D(-4) }
	P.cbCall = { RootDrop = V(0.08), Waist = D(-14), Neck = D(10), LArm = D(54, -10, 40), RArm = D(54, 10, -40), LElbow = D(114), RElbow = D(114), LLeg = D(30, 0, -6), RLeg = D(-22, 0, 8), LKnee = D(-40), RKnee = D(-8) }
	P.cbHark = { RootDrop = V(0.16), Waist = D(-34), Neck = D(28), LArm = D(-34, 0, -40), RArm = D(118, 18, -34), LElbow = D(18), RElbow = D(112), LLeg = D(50, 0, -6), RLeg = D(-34, 0, 8), LKnee = D(-66), RKnee = D(-12) }
	P.cbWide = { RootDrop = V(0.06), Waist = D(10), Neck = D(10), LArm = D(-12, 0, -78), RArm = D(-12, 0, 78), LElbow = D(8), RElbow = D(8), LLeg = D(16, 0, -16), RLeg = D(-4, 0, 16), LKnee = D(-24), RKnee = D(-14) }
	P.cbOver = { Root = D(48), Waist = D(-20), Neck = D(-12), LArm = D(-30, 0, -62), RArm = D(-30, 0, 62), LElbow = D(18), RElbow = D(18), LLeg = D(60, 0, -16), RLeg = D(44, 0, 16), LKnee = D(-20), RKnee = D(-36) }
	P.cbSit = { Root = D(10), RootDrop = V(1), Waist = D(4), Neck = D(8), LArm = D(20, -4, 40), RArm = D(20, 4, -40), LElbow = D(72), RElbow = D(72), LLeg = D(80, 0, -20), RLeg = D(92, 0, 20), LKnee = D(-16), RKnee = D(-50) }
end
local JOY = { JawDrop = 0.6, LeftLipCornerPuller = 1, RightLipCornerPuller = 1, LeftCheekRaiser = 0.8, RightCheekRaiser = 0.8 } -- for a head that has a face to move

-- key times in scene seconds; a beat the short cut leaves out lies before 0
local WHOLE = { fill = 0.1, call = 0.85, ride = 1.15, hark = 1.9, turn = 2.45, run = 2.92, race = 2.98, see = 3.88, hit = 4.28, sit = 4.55, Length = 6.5 }
local SHORT = { fill = 0, call = 0.72, ride = -9, hark = -9, turn = -9, run = 1.0, race = 1.1, see = 1.85, hit = 2.2, sit = 2.42, Length = 4.6 }

-- the banks they come over, the farthest first: where, how high, how far to both sides of its middle a walker's feet are on it
local BANKS = { { -205, 0, 12 }, { -163, -3, 9 }, { -122, 2, 9 }, { -82, -3, 9 }, { -42, 1, 9 }, { 16, 0, 22 } }
local FAR = BANKS[1][1]
local SEA = -60
local HOOPS, STONES = 4, 14 -- the rings of his call
local SEAT = V(0, 0, 7) -- where he sits at the end
local LATITUDE = -28 -- the sun stands before him and to his left: on his face and on the side of the pets the lens sees

function CallBack.Build(w)
	local S = { hoops = {} }
	local function cloud(name, at, turn, scale)
		return w.Cloud(name, CF(at) * ANG(0, rad(turn), 0), scale, CLOUD)
	end
	-- W14 is the block cloud with a broad flat top (within 0.3 of 38.7 studs over 28 x 16): one is the cliff, one each bank
	local function stand(z, top, k, high, turn)
		return w.Cloud("W14", CF(0, top + 0.3 - 19.35 * high, z) * ANG(0, rad(turn), 0), V(k, high, k), CLOUD)
	end
	stand(16, 0, 2.2, 1.7, 0)
	S.step = w.Cloud("W14", GONE, 1, CLOUD) -- the step the pet behind him stands on in the last picture
	S.stepSize = S.step.Size
	for i = 1, #BANKS - 1 do
		stand(BANKS[i][1], BANKS[i][2], if i == 1 then 1.5 else 1.2, 1.7, if i % 2 == 0 then 180 else 0)
	end
	-- the cliff goes on to both sides; heaps of blocks lie on it and on the last bank
	for _, c in { { "W15", -66, -26, 20, 20, 1.3 }, { "W23", 68, -28, 30, -64, 1.2 }, { "Bank", -34, -3, 46, 20, 0.36 }, { "Bank", 32, -4, 50, 200, 0.4 }, { "Bank", 0, -8, 66, 90, 0.5 }, { "Puff1", 27, 0.6, 8, 60, 0.3 },
		{ "Puff2", -27, 0.6, 4, 10, 0.34 }, { "Puff1", -18, 0.4, -203, 0, 0.35 }, { "Puff2", 17, 0.6, -213, 60, 0.45 }, { "Puff1", 3, 0.3, -225, 60, 0.4 } } do
		cloud(c[1], V(c[2], c[3], c[4]), c[5], c[6])
	end
	for _, c in { { "Tower1", -420, 20, 520, 1 }, { "Tower2", 440, 10, 560, 1.1 }, { "Tower2", 430, 0, -120, 1.2 }, { "Tower1", 380, -10, -470, 1.2 }, { "Tower2", -300, 0, -620, 1.3 }, { "Tower1", -470, 0, -160, 1.3 } } do
		cloud(c[1], V(c[2], c[3] + 60, c[4]), 0, c[5])
	end
	for i, c in { { 130, -46, -250 }, { -140, -42, -150 }, { 150, -40, -70 }, { -120, -44, -330 }, { 110, -36, 150 }, { -150, -36, 140 }, { 20, -32, 190 }, { -90, -34, 250 }, { 130, -30, 280 } } do
		cloud("Bank", V(c[1], c[2], c[3]), 34 * i, V(1, 1.2, 1.3))
	end
	w.Sea(SEA, 4, CLOUD, 3, V(0, 0, -60))
	w.Prop("TreeIslet", CF(120, 14, -150) * ANG(0, 0.8, 0))
	w.Prop("TreeIslet", CF(-118, 26, 120) * ANG(0, 2.4, 0), 0.9)
	w.Prop("FarTemple", CF(180, 40, 250) * ANG(0, 2.6, 0), 0.6)
	w.Prop("FarTemple", CF(-210, 30, -400) * ANG(0, -0.4, 0), 0.8)
	w.Band({ At = V(0, 330, 0), R = 1500, H = 460, Lean = ANG(0.03, 0, 0.02), Tex = Sets.CLOUDS, Speed = 40, Glow = 0.2 }).Set(CLOUD:Lerp(WHITE, 0.3), 0.6)
	for i, c in { { 90, 26 }, { 210, 44 } } do -- the sun comes in slanting
		w.Flow({ From = V(c[1], 420, -520), To = V(c[1] - 330, -60, -220 + 60 * i), W0 = c[2], W1 = 5 * c[2], Tex = TX.godray or TX.beamSoft, Tile = 900, Speed = 0.02 * i, Alpha = 0.76, Fade = 1 }).Color = ColorSequence.new(Color3.fromRGB(255, 240, 214))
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
			local u = (z - from) / long
			return last[2] + (b[2] - last[2]) * u + 17 * u * (1 - u), (b[2] - last[2] + 17 * (1 - 2 * u)) / long, nil
		end
	end
	return 0, 0, #BANKS
end

function CallBack.Film(w)
	local K, me, st, d = if w.Short then SHORT else WHOLE, w.Me, w.St, w.Data
	w.K, w.ran = K, nil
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
			w.Set.step.CFrame = w.Space * CF(0, lift + 0.3 - 29, mid.sits.Z - mid.front - 0.8 + 10.9 * k) * ANG(0, PI, 0)
		end
	end
	-- before: those he has stand behind him, out of the way of the call and of what comes
	local n = 0
	for _, p in w.pets do
		if not p.come then
			n += 1
			p.waits = CF((if n == 1 then 1 else -1) * (4.6 + p.half), 0, (if n == 1 then 9 else 12) + p.front) * ANG(0, if n == 1 then 0.12 else -0.12, 0)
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
	sound(K.call, "SpiritCall", { Volume = 0.5, Pitch = 0.95 })
	sound(K.call, "BreathPuff", { Volume = 0.8 })
	sound(K.ride, "WhooshBig", { Land = 0.35 })
	sound(K.hark, "WindHiss", { For = K.turn - K.hark, Volume = 0.35 })
	for i in w.back do
		sound(K.turn + 0.1 + 0.1 * i, "PetGreet", { Volume = 0.5, Pitch = 0.95 + 0.12 * i })
	end
	sound(K.race, "SpeedRush")
	sound(K.race + 0.1, "CrowdPets", { Volume = 0.6, For = K.see - K.race })
	sound(K.see, "PetJoy", { Volume = 0.6 })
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
	-- 1: before him and below, in the air over the drop: he breathes in, the first ring leaves his mouth
	shot(0, { Cam = { V(-13, 2.4, -19), V(-8, 3.4, -13.5) }, Look = { V(0, 4.6, 1), V(0, 4.3, 0) }, Mm = { 26, 30 }, Hand = 0.2, Ease = "InOut" })
	-- 2: from his mouth out with the call, the rings opening round the lens
	shot(K.ride, { Cam = { V(0.4, 5.2, -3.4), V(0.3, 6, -22), V(0, 9, -92) }, Look = { V(0, 4, -40), V(0, 0, -260) }, Mm = { 24, 22 }, Ease = "In" })
	-- 3: nothing. His face over the brink
	shot(K.hark, { Cam = { V(-7.6, 3.4, -9.8), V(-5.8, 4, -8.8) }, Look = function()
		return me.Head.Position
	end, Mm = 41, Hand = 0.3, Soft = 0.3 })
	-- 4: far out they stop, and turn round
	shot(K.turn, { Cam = { V(-15 * g, 4.4 * g, FAR + 54 * g), V(-9 * g, 3.4 * g, FAR + 37 * g) }, Look = { V(0, 7.5 * g, FAR), V(0, 7 * g, FAR) }, Mm = { 44, 38 }, Ease = "Out", Hand = 0.2 })
	-- 5: beside them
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
		shot(K.race, { Cam = V(-8, 9, -36), Look = V(0, 5, -90), Mm = 40 }) -- one still picture: small and far off, they come up to it
	else
		shot(K.race, { Cam = function()
			local at, u = pack(), span(w.Film.T, K.race, K.see)
			return w.P((2 * u - 22) * g, 5 - u, at.Z + (17 - 4 * u) * g)
		end, Look = function()
			local at = pack()
			return w.P(0, at.Y + 0.5, at.Z)
		end, Mm = 27, Hand = 0.4 })
	end
	-- 6: his arms wide; they come in from the left and take him along
	local off, mark = lead.half + math.max(15.5, 1.33 * (lead.tall + 5)), math.max(4.2, 0.5 * (lead.tall + 4))
	shot(K.see, { Cam = { V(-off, 3, -10), V(0.5 - off, 3.4, -6) }, Look = { V(0, mark, -4), V(0, mark, 1) }, Mm = { 30, 27 }, Hand = 0.4 })
	-- 7: all of them, clear of the title above and the edge below, on every screen
	local mm, eye, far, aim = 34, 6.5, 0, 0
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
	shot(K.sit, { Cam = { SEAT + V(-0.3 * far, eye - 1.5, -0.9 * far), SEAT + V(-0.1 * far, eye, -far), SEAT + V(0.04 * far, eye + 0.3, -1.02 * far) }, Look = { SEAT + V(0, aim - 1, 0), SEAT + V(0, aim, 0) }, Mm = mm, Ease = "Out", Hand = 0.12 })
	local track = { { -99, "stand", 0.01 } }
	for _, p in { { K.fill, "cbFill", 0.4 }, { K.call - 0.18, "cbCall", 0.16 }, { K.hark - 0.05, "cbHark", 0.14 }, { K.see - 0.06, "cbWide", 0.16 }, { K.hit, "cbOver", 0.08 }, { K.sit, "cbSit", 0.01 } } do
		if p[1] >= 0 then
			table.insert(track, p)
		end
	end
	return {
		Length = K.Length, Settle = K.sit + 0.35, Shots = shots, Cues = cues,
		Track = track,
		Look = { Sky = 2, Turn = 0, Haze = CLOUD, Cloud = CLOUD, Light = { ClockTime = 14.2, Brightness = 1.7, ExposureCompensation = -0.12, FogEnd = 9000, Ambient = Color3.fromRGB(96, 94, 128), OutdoorAmbient = Color3.fromRGB(118, 114, 150),
			AtmosphereDensity = 0.2, AtmosphereColor = Color3.fromRGB(236, 236, 255), AtmosphereDecay = Color3.fromRGB(150, 164, 224) } },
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
	-- the rings of the call: from his mouth, wider and faster. The fourth is what still reaches them on the last bank
	local mouth = V(0, 1.5 * me.StandY + 0.2, -1.8)
	for i, h in S.hoops do
		local q = T - (if i == HOOPS then K.turn - 0.62 else K.call + 0.24 * (i - 1))
		local on = q > 0 and q < 1 and (i < HOOPS or T > K.turn) and (T < (if K.hark > 0 then K.hark else K.race) or K.turn > 0 and T > K.turn and i == HOOPS)
		if on or h.on then
			h.on = on
			local r, k = 0.8 + 13 * q + 12 * q * q, (0.06 + 0.42 * q) * (1 - smooth(span(q, 0.7, 1)))
			for j, b in ipairs(h) do
				local a = 2 * PI * j / STONES + 0.5 * i + 0.8 * q
				b.p.Size = b.size * (if on then math.max(k * b.k, 0.02) else 0.02)
				b.p.CFrame = w.Space * (if on then CF(mouth + V(math.cos(a) * r, math.sin(a) * r, -44 * q - 260 * q * q)) * ANG(3 * q + j, a, 2 * q) else GONE)
			end
		end
	end

	-- him
	local x, now = {}, film.Real
	local over = span(T, K.hit, K.sit + 0.15)
	if T < K.hit then
		me.Feet = w.Space * ANG(0, if T >= K.see - 0.06 then 0.4 else 0, 0) -- for them he turns half to the lens
		local breath, shout = smooth(span(T, K.fill, K.call - 0.18)), 0
		for i = 0, 2 do -- each call throws him a little forward
			local q = T - K.call - 0.24 * i
			shout += if q > 0 then math.exp(-9 * q) * math.min(1, q * 30) else 0
		end
		x.Waist, x.Neck = V(rad(-9 * shout + 3 * breath)), V(rad(8 * shout))
		x.RootMove = V(0, 0.18 * breath * (1 - span(T, K.call - 0.18, K.call)), 0)
		if T >= K.hark and T < K.see - 0.1 then -- he looks along the horizon
			x.Neck += V(0, rad(20 * math.sin(5 * (T - K.hark))), 0)
		elseif T >= K.see - 0.06 then -- he cannot stand still
			x.RootMove = V(0, 0.8 * math.abs(math.sin(13 * (T - K.see))), 0)
		end
	elseif T < K.sit then
		me.Feet = w.Space * CF(0, 3.2 * over * (1 - over) * 2, 8 * over) * ANG(0, 0.4, 0) * ANG(0.5 * over, 0, 0)
	else -- he laughs: it shakes him, he rocks and kicks his legs
		me.Feet = w.Space * CF(SEAT)
		local ha, rock = math.sin(24 * now), math.sin(3.2 * now)
		x.Waist, x.Neck = V(rad(3 * ha + 5 * rock), 0, rad(3 * rock)), V(rad(2 * ha + 6 * rock), rad(10 * math.sin(2.1 * now)), 0)
		x.LLeg, x.RLeg = V(rad(9 * math.max(0, math.sin(9 * now)))), V(rad(9 * math.max(0, -math.sin(9 * now))))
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
			local side = p.lane * (p.half + 0.8) * (1 - smooth(span(T, K.see - 0.2, K.hit - 0.05)))
			if go < 0 then -- walks off, hears it, stops, turns round
				local stop = K.turn + 0.1 + 0.08 * n
				local z = FAR + p.ahead - 6 * (math.min(T, stop) - K.turn)
				put(w, p, CF(side, if p.flies then 3 else 0, z) * ANG(0, p.lane * -0.25 * (1 - smooth(span(T, stop, stop + 0.2))) + PI * smooth(span(T, stop, stop + 0.24)), 0), p.flies, 6 * (math.min(T, stop) - K.turn), T < stop)
				p.at, p.from = V(side, 0, z), z
			else
				local from = p.from or FAR + p.ahead
				local e, all = 0.09, K.hit - K.run
				local speed = (p.stop - from) / (all - e * (1 - math.exp(-all / e)))
				local u = math.min(go, all)
				local z = from + speed * (u - e * (1 - math.exp(-u / e))) + 5 * smooth(over)
				local y, slope, bank = step(z)
				if p.flies then
					y, slope = 3 + 2 * smooth(span(z, FAR, FAR + 60)) - 3 * smooth(span(z, -46, -8)) + 0.8 * math.sin(9 * T + i), 0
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
		w.fx.Cut(true)
		for j = 1, if w.Calm then 6 else 18 do
			local a = PI * (j / 18 * 1.3 - 0.15)
			puff(w, SEAT + V(math.cos(a) * 9, 1 + j % 3, 3 + math.sin(a) * 9), V(math.cos(a) * 9, 5 + j % 3 * 3, 3 + 4 * math.sin(a)), 2.2 + 0.4 * (j % 4), 1.3)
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
