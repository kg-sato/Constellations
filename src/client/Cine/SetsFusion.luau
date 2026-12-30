--!nocheck
-- Cine/SetsFusion (2026-12-21, docs/FILM_PLAN.md row 4): three pets become one. He stands on a marble dais in the middle of a
-- ruined ring theatre, in the eye of a storm: a ring of thunderclouds turns round it. The three pets come as comets from three
-- horizons, each through a gap of the ring, the first past the lens, and each lights a feather of the dais. They circle him, spiral up,
-- the sky holds its breath, and they rush at each other. The player strikes that beat with him (UI/QteUI; owner, 2026-12-22: "also add
-- QTEs somewhere else in the game"): how well he hits it (w.power, 0 to 1) is how hard they fuse, in the picture only. The
-- bigger pet opens its wings in the burst that throws the storm wide open: a clear sky, and the mountain and the isles that stood
-- behind it. The wave bowls him over backwards onto his seat, it drops onto the dais before him, bows its head down to him, and he
-- jumps at its nose and lays both arms round it; then it takes its head up again, with him on it.
-- A later merge plays a short film: by turns this story without its beginning, and the two of Cine/FusionWays, on the same set.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local FXKit = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local BodyPose = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose"))
local Shine = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("Shine"))
local QteUI = require(script.Parent.Parent:WaitForChild("UI"):WaitForChild("QteUI"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local Fusion = { Slot = "Fusion" }

local R, TX = FXKit.recipe, FXKit.T
local V, CF = Vector3.new, CFrame.new
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, STORM, DEEP, PUFF, GOLD, LAMP = Color3.new(1, 1, 1), Color3.fromRGB(104, 94, 158), Color3.fromRGB(58, 48, 110), Color3.fromRGB(168, 158, 220), Color3.fromRGB(255, 206, 110), Color3.fromRGB(255, 236, 208)
local FLAME = Color3.fromRGB(255, 184, 104)
local STONE = Color3.fromRGB(150, 138, 200) -- the theatre in the storm's light
local ORBIT, APEX, TURN = 46, 36, 2.5 -- the circle they fly, the height they meet at, radians a second round it
local BEAT = 1.2 -- the real seconds the player's ring takes to close
local STAND, STRIKE = V(0, 0, 9), V(-3, 0, 22.5) -- his place, and the one for the strike: close to the lens, so that they meet right over him
-- how he gathers his strength for it, degrees: elbows out, fists at his ribs, low in the knees
local GATHER = { Waist = V(-10), Neck = V(18), LArm = V(-24, 0, -40), RArm = V(-24, 0, 40), LElbow = V(108), RElbow = V(108), LLeg = V(40, 0, -20), RLeg = V(34, 0, 20), LKnee = V(-72), RKnee = V(-66) }
-- and how he lets it go: arms and legs fly apart as the three become one
local STAR = { Waist = V(10), Neck = V(18), LArm = V(8, 0, -128), RArm = V(8, 0, 128), LElbow = V(6), RElbow = V(6), LLeg = V(-4, 0, -44), RLeg = V(10, 0, 36), LKnee = V(-6), RKnee = V(-28) }
local GEMS = { V(0, 9.5, -23), V(19.9, 9.5, 11.5), V(-19.9, 9.5, 11.5) } -- the crystals in the shrines before the three winged stones
-- the end: where he meets the new pet's nose and where he sits before that, on the dais towards the lens; how high that nose is then,
-- how much higher it takes him, and how far the pet bows at the most, degrees
local HUG, SEAT, NOSE, RISE, BOW = 12, V(0, 0, 16), 3.7, 1.6, 52

local EYE = 620 -- how far out the mist races round: behind the theatre, before the storm, and no lens is ever that far out
local ARENA, SEA = 205, -112 -- the theatre's inner edge; the highest heads of the cloud sea
-- the four fronts of the storm: degrees to the right of -Z when the film starts, and how wide. They stand RIM studs out and turn as one;
-- the comets come in through the gaps between them
local FRONTS, RIM, SPIN = { { -44.5, 0.95 }, { 52, 0.95 }, { 139.5, 0.8 }, { -135.7, 0.8 } }, 880, 3

local WHOLE = { pass = 0.95, join = { 1.75, 2.75, 3.8 }, spiral = 5.1, core = 6.5, burst = 7.3, snap = 7.6, land = 8.35, hero = 9.0, up = 10.2, Length = 11.5 }
local SHORT = { pass = -9, join = { -9, -9, -9 }, spiral = 0.3, core = 1.55, burst = 2.0, snap = 2.27, land = 2.95, hero = 3.4, up = 4.4, Length = 5.4 }

-- his own poses for the end, degrees: heels over head onto his seat, sitting there, the leap, the hug, and hanging on the nose
local THUD = { Root = V(30), RootDrop = V(1), Waist = V(-14), Neck = V(-20), LArm = V(-30, 0, -52), RArm = V(-30, 0, 52), LElbow = V(14), RElbow = V(14), LLeg = V(112, 0, -26), RLeg = V(98, 0, 24), LKnee = V(-22), RKnee = V(-40) }
local SITS = { Root = V(30), RootDrop = V(1), Waist = V(-4), Neck = V(2), LArm = V(-62, 0, -24), RArm = V(-62, 0, 24), LElbow = V(2), RElbow = V(2), LLeg = V(66, 0, -22), RLeg = V(92, 0, 16), LKnee = V(-6), RKnee = V(-74) }
local LEAPS = { Root = V(-22), Waist = V(10), Neck = V(24), LArm = V(84, 0, -74), RArm = V(84, 0, 74), LElbow = V(14), RElbow = V(14), LLeg = V(-34, 0, -10), RLeg = V(30, 0, 10), LKnee = V(-30), RKnee = V(-62) }
local HUGS = { Waist = V(-6), Neck = V(4, -56, -8), LArm = V(86, 0, -44), RArm = V(56, 0, 44), LElbow = V(6), RElbow = V(6), LLeg = V(-6, 0, -8), RLeg = V(8, 0, 8), LKnee = V(-4), RKnee = V(-14) }
local HANGS = { Root = V(-6), Waist = V(-2), Neck = V(8, -56, -8), LArm = V(96, 0, -44), RArm = V(60, 0, 44), LElbow = V(6), RElbow = V(6), LLeg = V(-12, 0, -12), RLeg = V(26, 0, 10), LKnee = V(-26), RKnee = V(-58) }
local GALE = { Sky = 3, Turn = 0, Haze = STORM, Cloud = Color3.fromRGB(198, 190, 236), Light = { ClockTime = 15.6, Brightness = 1.7, ExposureCompensation = 0, FogEnd = 9000, Ambient = Color3.fromRGB(122, 112, 166), OutdoorAmbient = Color3.fromRGB(134, 126, 182),
	AtmosphereDensity = 0.26, AtmosphereColor = Color3.fromRGB(150, 140, 205), AtmosphereDecay = Color3.fromRGB(60, 50, 110) } }
local JOINTS = { "Root", "Waist", "Neck", "LArm", "RArm", "LElbow", "RElbow", "LLeg", "RLeg", "LKnee", "RKnee" }

-- a pose of his own stands in the track under the name of a shared one, for the face that goes with that name (Sets: MOOD); what his own
-- differs from it lies on top. acts = { { scene second, shared pose, own pose, seconds into it } }
local function own(me, x, acts, T)
	local n = 0
	for i, a in acts do
		n = if T >= a[1] then i else n
	end
	local drop = 0
	for back = 0, 1 do
		local a = acts[n - back]
		if a then
			local e = smooth((T - acts[n][1]) / acts[n][4])
			e = if back == 0 then e else 1 - e
			local shared = BodyPose.POSES[a[2]]
			for _, j in JOINTS do
				x[j] = (x[j] or V()) + ((a[3][j] or V()) * math.rad(1) - (shared[j] or V())) * e
			end
			drop += (a[3].RootDrop or V()).X * e
		end
	end
	x.RootMove = (x.RootMove or V()) - V(0, drop * me.rig.drop, 0)
end

local function blow(w) -- the wind the film opens with
	w.FX.Air({ tex = TX.line or TX.spark, Box = V(150, 80, 150), rate = 40, life = NumberRange.new(0.5, 0.9), size = FXKit.seq({ 0, 2.2, 0 }, 0.4), alpha = FXKit.fade(0.3, 0.2, 0.6), speed = NumberRange.new(60, 110), orient = Enum.ParticleOrientation.VelocityParallel,
		spread = Vector2.new(12, 12), dir = Enum.NormalId.Left, color = ColorSequence.new(WHITE) })
	w.Me:Mode("idle")
end

-- where front i of the storm stands when the ring has turned that many degrees and reaches that far out
local function front(i, turned, far)
	return CFrame.Angles(0, math.rad(turned - FRONTS[i][1]), 0) * CF(0, SEA + 390 - 90 * span(far, 2890, 3000), -far) * CFrame.Angles(0, math.pi, 0)
end

function Fusion.Build(w)
	local S = { bays = {}, stone = {}, storm = {}, land = {}, gems = {}, comet = { {}, {}, {} } }
	-- az = degrees to the right of -Z, r = studs from the dais; the front of what stands there looks to the dais
	local function round(az, r, y)
		local a = math.rad(az)
		return CF(math.sin(a) * r, y, -math.cos(a) * r) * CFrame.Angles(0, math.pi - a, 0)
	end
	local function paint(list, m)
		for _, p in Sets.Parts(m) do
			if string.find(p.Name, "Glow") then
				p.Color = FLAME
			else
				table.insert(list, p)
			end
		end
		return m
	end
	-- the theatre, from the bay right of -Z on: A two storeys, B one arch and a tree, C stone wings. It is low where the comets come in,
	-- and where the mountain and the winged statue will stand behind the last picture
	for i, kind in { "B", "B", "A", "B", "A", "C", "B", "A", "C", "B", "A", "B", "A", "B", "C", "B" } do
		local cf = round(22.5 * i - 11.25, ARENA, -14 + 5 * ((i * 3) % 4 - 1.5))
		S.bays[i] = { m = paint(S.stone, w.Prop("FusionArena" .. kind, cf)), cf = cf }
	end
	for i, c in FRONTS do
		S.storm[i] = w.Cloud("Thunderhead", front(i, 0, RIM), V(c[2], 0.9, 0.95))
	end
	S.edge = { S.storm[3] } -- the first picture has only a corner of it
	S.sea = w.Sea(SEA, 6.3, WHITE, 2)
	S.pit = {} -- what drifts round in the deep under the dais, between it and the theatre
	for i, c in { { 20, 118, "Puff1", 3.2 }, { 82, 96, "Wad1", 4.4 }, { 140, 122, "Puff1", 3 }, { 205, 100, "Wad2", 4.6 }, { 262, 116, "Puff1", 3.4 }, { 322, 98, "Wad1", 4 } } do
		S.pit[i] = w.Cloud(c[3], CFrame.Angles(0, math.rad(-c[1]), 0) * CF(0, -78, -c[2]), c[4])
	end
	w.Drift(S.pit, 6)
	for i, c in { { "FarWings", -50, 1240, SEA + 64, 1380 }, { "FarPeak", 26, 1540, SEA + 60, 1820 } } do -- the last number: how far out it ends
		S.land[i] = { w.Prop(c[1], round(c[2], c[3], c[4])), r = c[5] }
	end
	local dais = w.Prop("FusionDais", CF() * CFrame.Angles(0, math.pi, 0)) -- the open side of its three winged stones to the camera
	S.shrine, S.halo, S.glint = {}, {}, {}
	for i, at in GEMS do
		local foot = V(at.X, 3, at.Z) * V(24 / 23, 1, 24 / 23)
		local m = w.Prop("FusionLamp", CFrame.lookAt(foot, V(0, 3, 0)))
		S.gems[i] = Sets.Parts(m, "Glow")
		for _, p in Sets.Parts(m) do
			if not table.find(S.gems[i], p) then
				table.insert(S.shrine, p)
			end
		end
		S.halo[i] = Shine.Halo(S.gems[i][1], { Size = 14, Alpha = 0.5, Offset = w.Space:VectorToWorldSpace(-at * V(1, 0, 1)).Unit * 1.6 }) -- its glow, and what of it lies on the stone round it
		S.glint[i] = w.Light(16)
		S.glint[i].Parent.Position = w.Space * (at * V(0.8, 1, 0.8))
	end
	S.ring = Sets.Parts(dais, "GlowR")
	S.pale, S.shaded = dais:FindFirstChild("FusionDais"), Sets.Parts(w.Prop("FusionDaisDusk", CF() * CFrame.Angles(0, math.pi, 0)))[1]
	S.floorAt = S.pale.CFrame
	S.mist = w.Band({ At = V(0, 55, 0), R = EYE, H = 410, Tex = TX.beamSoft, Speed = 90, Glow = 0.2 }) -- the feet of the storm stand in it
	S.sun = {} -- the morning comes in slanting when the storm is gone
	for i, c in { { -520, 460, 30 }, { -250, 620, 46 } } do
		S.sun[i] = w.Flow({ From = V(c[1], c[2], -640), To = V(c[1] + 330, -100, -330), W0 = c[3], W1 = 4 * c[3], Tex = TX.godray or TX.beamSoft, Tile = 700, Speed = 0.02 * i, Alpha = 0.7, Fade = 1 })
	end
	S.light, S.lamp = w.Light(60), w.Light(60)
	return S
end

-- where comet i is at scene second T: down from its horizon, then round the dais with the others, then up, and from K.core on at each
-- other. more = the seconds they have circled on while the clock stood still for the player
local function circle(K, T, i, more)
	local v = span(T, K.spiral, K.core)
	local r = ORBIT * (1 - 0.75 * smooth(v)) * (1 - span(T, K.core, K.burst) ^ 3)
	local a = TURN * (T - K.spiral) + 4 * v * v + 6 * (math.max(0, T - K.core) + (more or 0)) + math.pi * 2 / 3 * i
	return V(math.sin(a) * r, 11 + 2.5 * math.sin(T * 2.1 + i * 2) * (1 - v) + (APEX - 11) * v ^ 1.4, math.cos(a) * r)
end

local function comet(K, T, i, more)
	local J = K.join[i]
	if T >= J then
		return circle(K, T, i, more)
	end
	local at = circle(K, J, i)
	local along = circle(K, J + 0.02, i) - at
	local s = J - T
	return at - V(along.X, 0, along.Z).Unit * (ORBIT * TURN * s + 230 * s * s) + V(0, (if i == 1 then 210 else 100) * s ^ 1.5, 0)
end

local function knotBreaks()
	return FXKit.layers(Sets.Core(44, 26), R.embers(46, 90), R.twinkles(24), Sets.Flutter(TX.feather, 16, 5, 120, WHITE, 45), Sets.Flutter(TX.feather, 20, 4, 130, nil, 45)) -- the new pet's face stays clear
end

-- the new pet's nose, from the boxes of the small one that is f times smaller. Y = how high, Z = how far before its middle, Feet = how
-- far before it the front feet stand that it bows over, Side = how far out it reaches where the low lens stands beside those feet,
-- Half = half the width of its head, Eye = its left eye, Lift = how much higher a pet without legs has to lie
local function noseOf(m, f, tall)
	local head = m:FindFirstChild("Head", true) or m:FindFirstChild("Body", true)
	if not head then
		return { Y = 0.5 * tall, Z = 0.4 * tall, Feet = 0, Side = 0.4 * tall, Half = 0.2 * tall, Eye = V(0, 0.6 * tall, -0.3 * tall), Low = 0, Lift = 0 }
	end
	local base, boxes, low, legs = m:GetPivot(), {}, {}, false
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") and not string.find(p.Name, "Glow") and not string.find(p.Name, "Lid") then
			local at, half = base:PointToObjectSpace(p.Position) * f, p.Size * (0.5 * f)
			table.insert(boxes, { at, half })
			local leg = string.match(p.Name, "^Leg(.+)")
			if leg or string.find(p.Name, "^Shin") then
				legs = true
				low[p.Name] = -at.Z
				if leg and m:FindFirstChild("Shin" .. leg, true) then
					low[p.Name] = nil -- it stands on its shin
				end
			end
		end
	end
	local at, lid = base:PointToObjectSpace(head.Position) * f, m:FindFirstChild("LidL", true)
	local eye = if lid then base:PointToObjectSpace(lid.Position) * f else at
	local n = { Y = math.max(eye.Y - 0.1 * tall, at.Y - 0.38 * f * head.Size.Y), Z = 0, Feet = 0, Side = 0, Half = 0.5 * f * head.Size.X, Eye = eye, Lift = 0 }
	for _, z in low do
		n.Feet = math.max(n.Feet, z)
	end
	n.Low = n.Feet -- as far ahead as it reaches down to the floor: without legs that is coils, a cloud, claws
	for _, b in boxes do
		n.Low = if not legs and b[1].Y - b[2].Y < 3 then math.max(n.Low, b[2].Z - b[1].Z + 3.5) else n.Low -- the lens has to be before all that
	end
	for _, b in boxes do
		local c, h = b[1], b[2]
		if math.abs(c.X) - h.X < 1.2 and c.Y - h.Y < n.Y + 2.5 and c.Y + h.Y > n.Y - 1.5 then
			n.Z = math.max(n.Z, h.Z - c.Z)
		end
		if c.Y - h.Y < 2.4 and math.abs(c.Z + n.Low - 2.5) < h.Z + 1 then
			n.Side = math.max(n.Side, math.abs(c.X) + h.X)
		end
	end
	if not legs then
		n.Lift = math.max(0, NOSE - n.Y)
	end
	return n
end

-- that nose when the pet has bowed deg degrees over its front feet: how high, how far before its middle, and how far before it he stands
local function bowed(n, deg)
	local c, s, ahead = math.cos(math.rad(deg)), math.sin(math.rad(deg)), n.Z - n.Feet
	return n.Y * c - ahead * s + n.Lift, n.Feet + ahead * c + n.Y * s, math.clamp(1.3 * s / c - 0.6, 0.1, 1.2) + 0.75
end

local function bowFor(n, y) -- how far it bows to bring its nose down to y
	local ahead = n.Z - n.Feet
	return math.clamp(math.deg(math.acos(math.min(1, (y - n.Lift) / math.sqrt(n.Y ^ 2 + ahead ^ 2))) - math.atan2(ahead, n.Y)), 0, BOW)
end

local function bolt()
	return FXKit.layers(if TX.lightning then { n = 2, tint = "soft", flash = true, spec = { tex = TX.lightning, light = 1, life = NumberRange.new(0.1, 0.22), size = FXKit.seq({ 90, 100, 96 }, 0.1), alpha = FXKit.fade(0, 0.02, 0.5) } } else nil)
end

-- the pet's name and what it earns now; at = another place for them (the form without a camera)
function Fusion.Words(st, at)
	local d = st.data
	local def, size = PetsConfig.Get(d.SpeciesId), PetsConfig.Sizes[d.SizeTier or ""] or PetsConfig.Sizes.Massive
	st.cine.Title({ Line1 = string.upper((d.SizeTier or "") .. " " .. (def and def.Name or "")), Paint = size.Pair[2], At = at, Size = UDim2.fromScale(0.9, 0.25), Beats = { { Text = "x" .. size.IncomeMult .. " INCOME", Paint = "cash", After = 0.45 } } })
end

-- a later merge has three stories, by turns: the comets, and the two of FusionWays (docs/FILM_VARIETY.md, section 10). nil = the comets.
-- The whole film has the comets too, so after it come the other two first; where a session begins, and which way round it goes, is luck
local turn, step = math.random(3), math.random(2)
local function pick(w)
	local want = if RunService:IsStudio() then Players.LocalPlayer:GetAttribute("QAFilmWay") else nil
	if not w.Short then
		turn = 1
	end
	if w.Calm or not (w.Short or want == 2 or want == 3) then
		return nil
	end
	turn = (turn + step - 1) % 3 + 1
	local ok, ways = pcall(function()
		local found = script.Parent:FindFirstChild("FusionWays") -- looked up at each play: the tests swap it in the running game
		return if found then require(found) else {}
	end)
	if not ok then
		warn("FusionWays:", ways)
	end
	return if ok then ways[want or turn] else nil
end

function Fusion.Film(w)
	local K, S, me, FX, st, d = if w.Short then SHORT else WHOLE, w.Set, w.Me, w.FX, w.St, w.Data
	local size = PetsConfig.Sizes[d.SizeTier or ""] or PetsConfig.Sizes.Massive
	local def = PetsConfig.Get(d.SpeciesId)
	w.big = Sets.Pet(d.SpeciesId, d.SizeTier, d.MutMod)
	w.small = Sets.Pet(d.SpeciesId, if PetsConfig.Sizes[d.From or ""] then d.From else "Normal", d.MutMod)
	-- a film's pets are larger than life, but keep their true size to each other
	local real = Sets.PetWidth(w.big)
	local wide = math.clamp(real * 1.7, 8, 15)
	local k = math.min(wide / real, 11.5 / Sets.PetShape(w.big).Y) -- a tall one no higher than in the two shorts: the winged stones keep the last lens near
	w.big.Scale *= k
	w.small.Scale *= k
	w.wide, w.cw = real * k, math.max(Sets.PetWidth(w.small), 4)
	w.K, w.pets, w.pet = K, {}, nil
	w.color, w.sizeColor = Sets.RarityColor(w.big.Rarity), size.Pair[2]
	w.lit, w.flash, w.quake, w.settled = { 0, 0, 0 }, 0, 0, false
	w.hold, w.power, w.struck, w.more, w.real, w.extra = K.burst - 0.24, 0, false, 0, 0, {}
	-- the comets burn in the pet's own colour (a white pet: its second one). Strong, or the glow turns them white
	local colors = def and def.Colors or { Primary = w.color, Secondary = w.color }
	local h, sat = colors.Primary:ToHSV()
	local hot = Sets.Vivid(if sat > 0.25 then colors.Primary else colors.Secondary, 0.72, 1, 0.88)
	w.hot = hot
	-- the sky behind the storm is the one this pet stands out from: evening gold for a blue or violet one, else clear blue
	local cool = sat > 0.2 and h > 0.42 and h < 0.86
	w.day = if cool then Color3.fromRGB(255, 216, 194) else Color3.fromRGB(228, 235, 255)
	w.dawn = { Sky = if cool then 11 else 1, Turn = 0, Haze = w.day, Light = { ClockTime = 9.6, Brightness = 1.45, ExposureCompensation = -0.12, FogEnd = 9000, -- the marble must not outshine the pet
		Ambient = if cool then Color3.fromRGB(126, 106, 112) else Color3.fromRGB(104, 108, 134), OutdoorAmbient = if cool then Color3.fromRGB(148, 126, 130) else Color3.fromRGB(124, 130, 158), AtmosphereDensity = 0.2,
		AtmosphereColor = if cool then Color3.fromRGB(255, 226, 200) else Color3.fromRGB(205, 226, 255), AtmosphereDecay = if cool then Color3.fromRGB(214, 160, 140) else Color3.fromRGB(130, 170, 230) } }
	w.Way = pick(w)
	if w.Way then
		w.Short = true
		return w.Way.Film(w, Fusion.Kit)
	end
	for i, c in S.comet do
		c.fire = FX.Fire(i, { Size = w.cw, Color = hot, Wake = 0.6, Smoke = STORM:Lerp(DEEP, 0.5) })
		c.at, c.dir = comet(K, 0, i), nil
		w.pets[i] = st.pvc.SpawnAerialPet(w.small, w.Space * CF(c.at), 0, { Walk = true, GroundY = w.P(0, 0, 0).Y })
		if w.pets[i] then
			st.pvc.SetRevealAir(w.pets[i], true)
		end
	end
	local shape = if w.pets[1] then w.pets[1]:GetExtentsSize() * (w.big.Scale / w.small.Scale) else V(wide, 1.6 * wide, wide)
	local tall = shape.Y
	w.tall = tall
	w.gold = nil
	-- it lands where its bowed nose just reaches him, whatever it is
	local n = if w.pets[1] then noseOf(w.pets[1], w.big.Scale / w.small.Scale, tall) else { Y = 0.5 * tall, Z = 0.4 * wide, Feet = 0, Side = 0.4 * wide, Half = 0.2 * wide, Eye = V(0, 0.6 * tall, -0.3 * wide), Low = 0, Lift = 0 }
	w.nose, w.bow = n, bowFor(n, NOSE)
	local noseY, noseZ, gap = bowed(n, w.bow)
	w.up = math.min(bowFor(n, noseY + RISE), w.bow)
	w.landAt = V(0, n.Lift, HUG - gap - noseZ)
	w.spread = math.rad(math.clamp(10 + 8 * n.Half, 28, 56) - 44) -- his arms go as wide as its head

	local cues, shots = {}, {}
	local function shot(o)
		table.insert(shots, o)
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
	local function eyes()
		return me.Head.Position
	end
	local function strike(t, x, y, z)
		cue(t, { Sfx = "HitThunder2", Opts = { Volume = 0.5 }, Shake = { 0.35, 0.3 }, Do = function()
			FX.Burst("FusionBolt", bolt, w.P(x, y, z), Color3.fromRGB(190, 170, 255), 1)
			w.flash = 0.5
		end })
	end

	sound(0, "BedStorm")
	sound(0, "CueFusion", { Land = K.burst })
	for i, J in K.join do
		sound(J - 0.75, "WhooshBig", { Land = 0.7 })
		cue(J, { Sfx = "CrystalRing", Opts = { Pitch = 0.8 + 0.2 * i }, Shake = { 0.55, 0.3 }, Do = function()
			w.lit[i] = 1
			local at = w.Space * GEMS[i]
			FX.Stream({ From = function()
				return w.Space * S.comet[i].at
			end, To = function()
				return at
			end, N = 20, Sec = 0.35, Over = 0.25, Arc = 8, R = 3, Size = { 0.5, 1.3 }, Near = 20, Colors = { hot, WHITE }, Glow = true })
			FX.Burst("FusionGem", function()
				return FXKit.layers(Sets.Core(22), R.embers(16, 30), R.twinkles(12))
			end, at, hot, 1)
		end })
		sound(J, "SpiritCall", { Volume = 0.5, Pitch = 0.9 + 0.1 * i })
	end
	-- the pull
	sound(K.core - 4, "RiserLong", { Land = 4 })
	sound(K.core - 1.5, "RiserShort", { Land = 1.5, Volume = 0.6 })
	cue(K.spiral + 0.25, { Sfx = "TornadoLoop", Opts = { FadeIn = 0.4, For = K.core - K.spiral, FadeOut = 0.8 }, Do = function()
		FX.Stream({ From = function()
			return w.P(0, 14, 0)
		end, To = function()
			return w.P(0, APEX, 0)
		end, N = 56, Sec = 0.75, Over = 0.7, Arc = 26, R = 150, Size = { 0.7, 2.1 }, Near = 34, Colors = { hot, WHITE, STORM:Lerp(WHITE, 0.4) }, Glow = true })
	end })
	cue(K.core, { Sfx = "Hush", Opts = { For = K.burst - K.core + 0.3, To = 0.04 }, Do = function() -- the hits of the burst end it
		FX.Burst("FusionCore", function()
			return FXKit.layers(R.twinkles(10), if TX.star4 then { n = 1, tint = "soft", flash = true, spec = { tex = TX.star4, light = 1, life = NumberRange.new(0.7), size = FXKit.seq({ 34, 22, 9 }), alpha = FXKit.fade(0, 0.1, 0.8), rot = NumberRange.new(0), spin = NumberRange.new(60) } } else nil)
		end, w.P(0, APEX, 0), hot, 1)
	end })
	sound(K.core + 0.15, "Heartbeat", { Volume = 0.6, Over = true }) -- the one thing heard in the silence
	for _, x in if w.Short then {} else { { 5.5, -64, 34, 170 }, { 5.82, 92, 26, 160 } } do -- lightning without its thunder, in the wall behind his face
		cue(x[1], { Do = function()
			FX.Burst("FusionBolt", bolt, w.P(x[2], x[3], x[4]), Color3.fromRGB(190, 170, 255), 1)
			w.flash = 0.4
		end })
	end
	-- the burst: from here on there is one pet
	cue(K.burst, { Keep = true, Do = function()
		for i, m in w.pets do
			st.pvc.RemoveRevealPet(m)
			w.pets[i] = nil
		end
		w.pet = st.pvc.SpawnAerialPet(w.big, w.Space * CF(0, APEX - 0.45 * tall, 0) * CFrame.Angles(0, math.pi, 0), 0, { Walk = true, GroundY = w.P(0, 0, 0).Y })
		if w.pet then
			st.pvc.SetRevealAir(w.pet, true)
			w.head = w.pet:FindFirstChild("Head", true) or w.pet:FindFirstChild("Body", true)
			w.tip = w.head and w.head.CFrame:PointToObjectSpace(w.pet:GetPivot() * V(0, n.Y, -n.Z)) -- the nose, in its head's own space
		end
		w.lit = { 1, 1, 1 }
		Sets.Look(w.dawn, 0.5)
	end })
	cue(K.burst, { Sfx = "HitBoom", Do = function()
		local at, p = w.P(0, APEX, 0), w.power
		if not w.Calm then
			w.Shake(1.8 + 0.5 * p, 0.7)
		end
		w.Flash(hot:Lerp(WHITE, 0.5), 0.28 + 0.04 * p)
		FX.Burst("FusionBurst", knotBreaks, at, w.sizeColor, 1 + 0.25 * p)
		FX.Ring({ At = at, R0 = 2.4 * tall + 8, R1 = 190 + 40 * p, Sec = 0.9, H = 28 + 7 * p, Color = hot, Floor = false })
		if p >= 1 then -- struck right on the beat: the storm strikes with him
			w.Sfx("HitThunder2")
			for i = -1, 1 do
				FX.Burst("FusionBolt", bolt, w.P(52 * i, APEX + 16 - 22 * i * i, -60), Color3.fromRGB(190, 170, 255), 1)
			end
		end
		for _, gem in GEMS do -- the three stones have given their light: they break with the storm
			FX.Chunks({ At = w.Space * gem, N = 7, R = 2, Dir = V(0, 1, 0), Spread = 1, Speed = 40, Size = { 0.5, 1.5 }, Life = 1.4, G = 60, Colors = { hot, WHITE }, Glow = true })
		end
		FX.Chunks({ At = at, N = 16 + math.floor(8 * p), R = 3, Speed = 150 + 40 * p, Size = { 0.5, 1.4 }, Near = 20, Life = 0.9, G = 46, Drag = 1.1, Colors = { hot, w.sizeColor }, Glow = true })
		FX.Chunks({ At = at, N = 18 + math.floor(8 * p), R = 5, Speed = 140 + 40 * p, Size = { 0.7, 2 }, Near = 20, Life = 0.9, G = 46, Drag = 1.1, Colors = { hot, w.sizeColor, GOLD, w.day } })
		FX.Dust({ At = w.P(0, -10, 0), N = 26, R = 70, Out = 190, S0 = 22, S1 = 70, Life = 1.8, Color = w.day, Alpha = 0.45, Rise = 10 })
		w.flash = 1
	end })
	sound(K.burst, "HitMagic")
	sound(K.burst, "ChoirHit")
	sound(K.burst + 0.03, "HitThunder1", { Volume = 0.7 })
	sound(K.snap, "WingFlapBig")
	sound(K.snap + 0.05, "PetJoy")
	sound(K.land - 0.6, "WhooshBig", { Land = 0.6 })
	cue(K.land, { Keep = true, Do = function()
		if w.pet then
			st.pvc.SetRevealAir(w.pet, false)
		end
	end })
	cue(K.land - 0.08, { Sfx = "BodyThud", Do = function() -- he comes down first, on his seat
		FX.Dust({ At = w.Space * (SEAT - V(0, -0.4, 1)), N = 10, R = 1.4, Out = 9, S0 = 0.8, S1 = 2.4, Life = 0.7, Color = w.day, Alpha = 0.6, Clear = V(0.7, 0, -0.7) })
	end })
	sound(K.land - 0.2, "Hush", { For = 0.22, To = 0.25 })
	sound(K.land, "HitCrater", { Volume = 0.6 })
	cue(K.land, { Sfx = "LandingBoom", Shake = { 2.2, 0.75 }, Do = function()
		local p = w.Space * w.landAt
		FX.Burst("FusionLand", function()
			return FXKit.layers(Sets.Core(8), R.embers(16, 40), R.twinkles(10))
		end, p + V(0, 1, 0), w.sizeColor, 1)
		FX.Ring({ At = p, R0 = 18, R1 = 74, Sec = 0.7, H = 9, Color = w.sizeColor }) -- it starts beyond him and the lens
		-- the whole crater feels it: stone and cloud shaken loose above come down round them
		FX.Chunks({ At = p + V(0, 58, -14), N = 20, R = 40, Dir = V(0, -1, 0), Spread = 0.4, Speed = 24, Size = { 0.6, 1.9 }, Near = 16, Life = 1.7, G = 80, Colors = { WHITE, w.day, Color3.fromRGB(226, 218, 240) } })
		w.quake = 1
		FX.Chunks({ At = p, N = 28, R = 0.3 * wide, Dir = V(0, 1, 0), Spread = 1.1, Speed = 52, Size = { 0.4, 1.2 }, Near = 16, Life = 1.3, G = 90, Colors = { WHITE, Color3.fromRGB(226, 218, 240), GOLD } })
		FX.Dust({ At = p + V(0, 0.6, 0), N = 16, R = 0.4 * wide, Out = 28, S0 = 2, S1 = 6, Life = 0.9, Color = w.day, Alpha = 0.55, Clear = V(0.7, 0, 0.7) })
		w.flash = 0.6
	end })
	cue(K.hero, { Keep = true, Do = function()
		Fusion.Words(st, UDim2.fromScale(0.5, 0.655)) -- under his feet: the pet fills the rest
	end })
	sound(K.hero, "Fanfare", { Volume = 0.6 })
	sound(K.hero, "WingFlapBig", { Volume = 0.7 })
	sound(K.hero + 0.4, "ClothRush")
	sound(K.hero + 0.42, "PetJoy", { Pitch = 0.85 })
	sound(K.up, "FeatherFlutter")
	cue(K.hero + 0.4, { Sfx = "SparkleRise", Do = function()
		FX.Burst("FusionHero", function()
			return FXKit.layers(R.confetti(26, w.sizeColor, GOLD, 34), R.twinkles(14))
		end, w.Space * (w.landAt + V(0, 0.5 * tall, 0)), w.sizeColor, 1 + 0.3 * w.power)
	end })

	local face = { Pace = 1.5, Cam = { V(2.3, 4.6, 2.4), V(1.6, 4.4, 3.4) }, Look = eyes, Mm = { 48, 60 }, Hand = 0.4, Soft = 0.2, Ease = "InOut" }
	-- before him, low: he gathers his strength beside the player's button, over it they rush at each other
	local wind = { Pace = 1.23, Cam = { V(3.4, 1.2, 32), V(2.6, 1, 31) }, Look = { V(2.4, 15, 0), V(2.4, 19, 0) }, Mm = { 20, 17.5 }, Roll = { 0, 5 }, Hand = 0.45, Ease = "InOut" }
	cue(w.hold - BEAT / wind.Pace, { Do = function()
		w.q = QteUI.Start({ Kind = "Ring", At = UDim2.fromScale(0.5, 0.74), Beat = BEAT })
	end })
	-- it hangs in the light, whole in the picture; the lens waits at its feet, and it comes down and stands over him
	local burst = { Pace = 1.1, Cam = { V(5, 31, 2 * tall), V(2, 15, 2.35 * tall + 2) }, Look = { V(0, APEX, 0), V(0, APEX - 0.05 * tall, 0) }, Mm = { 34, 30 }, Ease = "Out", Grade = { Tint = WHITE:Lerp(w.day, 0.3), Contrast = 0.12, Saturation = 0.15, In = 0.1 } }
	-- the wave has bowled him over; the lens lies beside its front foot, and that comes down between them
	local side, front = math.max(4.5, n.Side + 1.8), w.landAt.Z + n.Low
	local land = { Pace = if w.Short then 1.3 else 1.15, Cam = { V(side, 1.3, front - 2.5), V(side - 0.5, 1.5, front - 1.5) }, Look = V(-1.3, 3, SEAT.Z - 0.5), Mm = 25, Hand = 0.5 }
	-- low at his back and round to his side, near enough that the pet fills the picture, far enough that both its eyes and his feet are in it
	local function eyeAt(deg)
		return n.Eye.Y * math.cos(math.rad(deg)) + (n.Eye.Z + n.Feet) * math.sin(math.rad(deg)) + n.Lift
	end
	local d0 = math.clamp(1.4 * (eyeAt(w.bow) + 1.2), 9.5, 13)
	local d1 = math.clamp(1.4 * (eyeAt(w.up) + 1.6), d0 + 0.5, 15.5)
	local want = (tall + n.Lift - 1.8) / 0.75 + 0.35 * shape.X -- farther off, and wider, for one whose horns or wings go up higher than its eyes
	d1 = math.clamp(want, d1, 15.5)
	d0 = math.max(d0, 0.85 * d1)
	local hero = { Cam = {}, Look = {}, Mm = math.clamp(18 * 15.5 / want, 14, 18), Ease = "Out", Hand = 0.25, Grade = { Tint = WHITE:Lerp(w.day, 0.2), Contrast = 0.06, Saturation = 0.12, In = 0.5 } }
	for i, c in { { 30, d0 + 3.5, 1.3, 1 }, { 47, d0, 1.3, -1 }, { 64, 0.5 * (d0 + d1), 1.5, -2 }, { 80, d1, 1.8, -2.5 } } do -- degrees off his back, how far, how high, what it looks at
		local a = math.rad(c[1])
		hero.Cam[i], hero.Look[i] = V(c[2] * math.sin(a), c[3], HUG + c[2] * math.cos(a)), V(0, 0.18 * c[2], HUG + c[4])
	end
	if w.Calm then -- a still picture: from the side, where no wing is before his face
		hero.Cam, hero.Look = hero.Cam[4], hero.Look[4]
	end
	local stormy = { Tint = Color3.fromRGB(214, 206, 255), Contrast = 0.16, Saturation = -0.05, In = 0.1 }
	local function put(o, t)
		o.At = t
		shot(o)
	end
	if w.Short then
		sound(0, "WhooshBig")
		put({ Pace = 1.5, Cam = function()
			local b = 0.6 - 0.5 * w.Film.T
			return w.P(math.sin(b) * 62, 13, math.cos(b) * 62)
		end, Look = { V(0, 9, 5), V(0, 15, 0) }, Mm = { 26, 24 }, Hand = 0.25, Grade = stormy }, 0)
		w.feetAt, w.windAt = 0.76, 0.76
		put(wind, w.windAt)
		put(burst, K.burst)
		put(land, K.snap + 0.2)
		put(hero, K.hero)
	else
		-- 1: down over the storm's rim into its eye; the first comet goes past the lens
		local by = comet(K, K.pass, 1) + V(-4, -9, 9)
		strike(0.35, 330, 70, -210)
		sound(K.pass - 0.45, "WhooshBy", { Land = 0.45 })
		cue(K.pass, { Shake = { 0.8, 0.35 } })
		put({ Pace = 1.2, Cam = { by + V(-46, 6, 30), by + V(40, -34, -24) }, Look = { V(0, 170, 0), V(0, 16, 6) }, Mm = { 22, 27 }, Hand = 0.2, Ease = "Move", Grade = stormy }, 0)
		-- 2: his face from the edge of the dais: the first sweeps round behind him, the second goes past the lens
		put({ Pace = 1.2, Cam = { V(-37, 4, -13), V(-35, 4.6, -11) }, Look = { V(0, 6, 9), V(-1, 5.4, 9) }, Mm = { 46, 60 }, Hand = 0.5 }, 1.55)
		sound(K.join[2] - 0.4, "WhooshBy", { Land = 0.35, Volume = 0.7 })
		strike(2.3, 330, 60, 260)
		-- 3: ahead of the third, the pet's face before its fire. A still lens (Reduced Motion) would lose it at once: 4 comes sooner there
		sound(2.85, "WhooshFast")
		local chase = { Pace = 1.25, Cam = function()
			local c = S.comet[3]
			local d = c.dir or V(-1, 0, 0)
			return w.Space * (c.at + d * (w.cw * 1.4 + 8) + d:Cross(V(0, 1, 0)).Unit * (w.cw * 0.7 + 5) + V(0, 1.5, 0))
		end, Look = function()
			local c = S.comet[3]
			return w.Space * (c.at + (c.dir or V(-1, 0, 0)) * (w.cw * 0.6) + V(0, w.cw * 0.12, 0))
		end, Mm = { 27, 34 }, Hand = 0.7, Roll = { -6, 5 }, Ease = "Linear" }
		if not w.Calm then
			put(chase, K.join[2] + 0.06)
		end
		-- 4: they circle him
		sound(4.0, "WhooshLow")
		put({ Pace = 1.1, Cam = function()
			local t = if w.Calm then 0.7 else w.Film.T - 4
			local b = 0.45 - 0.42 * t -- between the two stones in front
			return w.P(math.sin(b) * 63, 15 - 3 * t, math.cos(b) * 63)
		end, Look = { V(0, 7, 7), V(0, 10, 5) }, Mm = 27, Hand = 0.25, Ease = "Linear" }, if w.Calm then K.join[2] + 0.06 else 3.95)
		strike(4.7, 260, 80, -380)
		w.feetAt = 5.35
		put(face, w.feetAt)
		w.windAt = 6.05
		put(wind, w.windAt)
		put(burst, K.burst)
		put(land, K.snap + 0.3)
		put(hero, K.hero)
	end
	local track = if w.Short then { { 0, "reachUp", 0.05 } }
		else { { 0, "stand", 0.01 }, { 1.5, "gasp", 0.2 }, { 2.15, "reachOut", 0.35 }, { 2.75, "shield", 0.12 }, { 3.3, "reachUp", 0.4 }, { 4.2, "cheer", 0.35 }, { 5.25, "awe", 0.25 }, { 5.95, "reachUp", 0.3 } }
	-- he strains while the ring closes ("fallBrace" for its face, GATHER lies on top), jumps at the sky when it is struck ("cheer" for its
	-- face, STAR on top), and the light bowls him over
	for _, k in { { w.windAt, "fallBrace", 0.3 }, { w.hold + 0.01, "cheer", 0.08 }, { K.burst + 0.02, if w.Calm then "shield" else "flail", 0.1 }, { K.snap + 0.1, if w.Calm then "gasp" else "tumble", 0.2 } } do
		table.insert(track, k)
	end
	w.struckAs = { { w.hold + 0.01, "cheer", STAR, 0.08 } }
	w.acts = { { K.land - 0.12, "gasp", THUD, 0.08 }, { K.land + 0.28, "gasp", SITS, 0.16 }, { K.hero - 0.04, "cheer", LEAPS, 0.14 }, { K.hero + 0.36, "cheer", HUGS, 0.12 }, { K.up, "cheer", HANGS, 0.4 } }
	for _, a in w.acts do
		table.insert(track, { a[1], a[2], a[4] })
	end
	return {
		Length = K.Length, Settle = K.hero + 0.5, Track = track, Shots = shots, Cues = cues,
		Slow = { { At = K.burst + 0.1, Speed = 0.19, For = if w.Short then 0.7 else 1.1, In = 0.06, Out = 0.12 } },
		Look = GALE,
		Start = function()
			blow(w)
		end,
	}
end

-- the player's ring. The clock waits just before they meet until he has pressed or let it pass, and a press before that takes it there
-- at once. Returns the scene second
local function strikes(w, film)
	local q, passed = w.q, film.Real - w.real
	w.real = film.Real
	if q and not w.struck then
		if q.Done or film.T >= w.K.burst then
			w.struck, film.T, film.Hold = true, math.max(film.T, w.hold), nil
			w.power = math.max(0, (q.Value - 0.25) / 0.75) -- nobody struck: a quarter, and the burst it always had
			if q.Done then
				w.Sfx("WhooshFast")
			else -- a skip, or a frame so long that it slept through it
				q:Stop()
			end
		elseif film.T >= w.hold then
			w.more += passed
			film.T, film.Hold = w.hold, 1
		end
	end
	return film.T
end

local function sky(w, T, dt)
	local K, S = w.K, w.Set
	w.flash, w.quake = math.max(0, w.flash - dt * 2.6), math.max(0, w.quake - dt * 1.3)
	local gold = smooth(span(T, K.burst, K.burst + 0.35))
	-- the storm turns the way the comets circle, and faster as they are drawn in; the burst throws it out to the horizon and into
	-- daylight, and gives free what stood behind it
	local v = span(T, K.spiral, K.core)
	local far = RIM + (3000 - RIM) * (1 - (1 - span(T, K.burst, K.burst + 1.3)) ^ 3)
	for i, p in S.storm do
		p.CFrame = w.Space * front(i, SPIN * (T + 2.5 * v * v), far)
		p.Color = STORM:Lerp(DEEP, if i % 2 == 0 then 0.25 else 0):Lerp(WHITE, w.flash * 0.35):Lerp(w.day, gold)
	end
	w.Show(S.edge, w.Short or T >= 1.55)
	for _, l in S.land do
		w.Show(l, far - 215 > l.r)
	end
	if w.quake > 0 then
		for i, b in S.bays do
			b.m:PivotTo(w.Space * b.cf * CF(0, 1.6 * w.quake * math.sin(T * 34 + i * 2), 0))
		end
	end
	local flare = math.floor(w.flash * 6) / 6 -- in steps: a beam is only written when its colour changes
	S.mist.Set(STORM:Lerp(WHITE, 0.3 + 0.5 * flare), 0.62 * (1 - gold))
	if w.gold ~= gold then
		w.gold = gold
		Sets.Paint(S.stone, STONE:Lerp(w.day, gold))
		Sets.Paint(S.sea, STORM:Lerp(w.day, gold))
		Sets.Paint(S.pit, PUFF:Lerp(w.day, gold))
		for _, b in S.sun do
			b.Enabled = gold > 0
		end
	end
	-- the light draws in to the comets: from the cut to their last ride on the marble stands in shade. The pale one burnt out to white
	-- beside the lens, and again in the morning
	local dusk = T >= w.feetAt
	if dusk ~= w.dusk then
		w.dusk = dusk
		S.pale.CFrame, S.shaded.CFrame = S.floorAt - V(0, if dusk then 4000 else 0, 0), S.floorAt - V(0, if dusk then 0 else 4000, 0)
		Sets.Paint(S.shrine, if dusk then Color3.new(0.6, 0.56, 0.64) else WHITE)
	end
	for i, g in S.gems do
		local color, there = Color3.fromRGB(172, 160, 248):Lerp(w.hot, w.lit[i]), T < K.burst
		for _, p in g do
			p.Color, p.Transparency = color:Lerp(WHITE, 0.6 * w.flash), if there then 0 else 1
		end
		S.halo[i].Color(color)
		S.halo[i].Show(if there then 0.4 + 0.6 * w.lit[i] else 0)
		S.glint[i].Color, S.glint[i].Brightness = color, if there then 0.8 + 1.4 * w.lit[i] else 0
	end
	Sets.Paint(S.ring, Color3.fromRGB(70, 60, 110):Lerp(w.hot, (w.lit[1] + w.lit[2] + w.lit[3]) / 3):Lerp(GOLD, gold))
end

function Fusion.Step(w, film, dt)
	if w.Way then
		return w.Way.Step(w, film, dt)
	end
	local T, K, S, me, st = strikes(w, film), w.K, w.Set, w.Me, w.St
	sky(w, T, dt)
	-- the three comets, and the knot they make
	for i, c in S.comet do
		local on = T < K.burst
		if not on then
			c.fire.Set(w.P(0, APEX, 0), false, nil)
		else
			local at = comet(K, T, i, w.more)
			local dir = comet(K, T + 0.02, i, w.more) - at
			dir = if dir.Magnitude > 1e-3 then dir.Unit else V(0, 0, -1)
			c.at, c.dir = at, dir
			local cf = w.Space * CFrame.lookAlong(at, dir) * CFrame.Angles(0, 0, if T > K.join[i] then 0.55 else 0.2 * math.sin(T * 3 + i))
			c.fire.Set(w.Space * (at - dir * (0.45 * w.cw)), true, w.Space:VectorToWorldSpace(dir))
			if w.pets[i] then
				st.pvc.MoveRevealPet(w.pets[i], cf * CF(0, -0.5 * w.cw, -0.6 * w.cw), true) -- its face goes before the fire
			end
		end
	end
	S.light.Color = w.hot
	S.light.Parent.Position = w.Space * (if T < w.windAt or T >= K.burst then V(0, 14, 6) elseif w.Short then V(0, 19, -3) else V(0, 24, -12)) -- in the strike it burnt his face white from so close
	S.light.Brightness = if T < K.burst then 0.4 + 1.5 * span(T, K.spiral, K.core) + 1.3 * w.flash else 0
	-- in its own shade the new pet's colours turned to dark red and blue: a warm light goes down with it, between it and the lens. It
	-- burns before the pet is there: on a phone a lamp reaches the picture late
	S.lamp.Color = LAMP
	S.lamp.Parent.Position = (if w.petAt then w.petAt.Position else w.P(0, APEX - 0.45 * w.tall, 0)) + V(0.25 * w.tall + 2, w.tall * (span(T, K.snap, K.land) - 0.45), 0.55 * w.tall + 6)
	S.lamp.Brightness = if T < K.core then 0 else (if T < K.burst then 0.4 else 1) * (1.2 + w.tall / 22) * (1 - 0.86 * smooth(span(T, K.land - 0.4, K.land)))

	-- the new pet: it hangs in the light, then drops onto the dais
	if w.pet then
		local u = span(T, K.snap, K.land)
		local from = V(0, APEX - 0.45 * w.tall + 1.5 * span(T, K.burst, K.snap), 0) -- its middle where the knot was
		local p = from:Lerp(w.landAt, u) + V(0, 9 * math.sin(math.pi * u) * (1 - u), 0)
		p = V(p.X, if u > 0 then w.landAt.Y + (p.Y - w.landAt.Y) * (1 - u ^ 2.2) else p.Y, p.Z)
		w.petAt = w.Space * CF(p) * CFrame.Angles(0, math.pi, 0) * CFrame.Angles(0.35 * math.sin(math.pi * math.min(1, u * 1.2)), 0, 0)
		if not w.settled then -- from its landing on it stands by itself
			st.pvc.MoveRevealPet(w.pet, w.petAt, true)
			w.settled = T > K.land
		else -- its knees give a little, it bows down to him, rubs its nose on him, and takes its head up again
			local rub = if w.Calm then 0 else 1.8 * math.sin((T - K.hero) * 8) * span(T, K.hero + 0.5, K.hero + 0.8)
			st.pvc.SetRevealPose(w.pet, "lean", 0.05, 8 * math.sin(math.pi * span(T, K.land, K.land + 0.4)) + rub
				+ w.bow * smooth(span(T, K.hero - 0.35, K.hero + 0.3)) + (w.up - w.bow) * smooth(span(T, K.up, K.up + 0.6)))
		end
	end

	-- him: at the middle; for the strike close to the lens and turned to it, for from behind there are only his wings. Then the light throws
	-- him back, once head over heels (whoever wants less motion sees him only pushed), and he comes down before the pet does
	local x, near, moves = w.extra, T >= w.windAt and T < K.burst, not w.Calm
	local fly, up = span(T, K.burst, K.land - 0.08), if near and moves then span(T, w.hold, K.burst) else 0
	local turn = if near then 160 else 0
	if not w.Short and moves and T >= 3.95 and T < w.feetAt then -- he turns with the first of them as they circle him
		local at = S.comet[1].at
		turn = -math.deg(math.atan2(-at.X, -at.Z))
	end
	local push = if moves then 1 - (1 - fly) ^ 1.6 else 1 - (1 - span(T, K.burst, K.snap + 0.2)) ^ 2
	local at = if near then STRIKE else STAND:Lerp(SEAT, 0.86 * push + 0.14 * smooth(span(T, K.land - 0.08, K.land + 0.3))) -- the last stud he slides
	local high = 0
	if moves then
		local b = span(T, K.land + 0.02, K.land + 0.34) -- its landing throws him up once more
		high = (27 + 9 * w.power) * fly * (1 - fly) + 2.6 * up * (2 - up) + 5.2 * b * (1 - b)
	end
	local leap = span(T, K.hero - 0.02, K.hero + 0.42)
	if leap > 0 and w.tip then -- at its nose, and from there on wherever that goes
		local nose = w.Space:PointToObjectSpace(w.head.CFrame * w.tip)
		local _, _, gap = bowed(w.nose, w.bow)
		local spot = V(nose.X, 0, nose.Z + gap)
		at, high = SEAT:Lerp(spot, smooth(leap)), math.max(0, nose.Y - NOSE) * leap + (if moves then 4 * leap * (1 - leap) else 0)
	end
	local H = me.StandY
	me.Feet = w.Space * CF(at + V(0, high + H, 0)) * CFrame.Angles(if moves then 2 * math.pi * smooth(fly) else 0, -math.rad(turn), 0) * CF(0, -H, 0)
	table.clear(x)
	me.Extra = x
	if near then
		local e = smooth(span(T, w.windAt, w.windAt + 0.3)) * (1 - span(T, w.hold, w.hold + 0.06))
		local shake = if moves then 1.4 * math.sin(film.Real * 52) * span(T, w.windAt, w.hold) else 0 -- the longer, the harder
		for i, v in GATHER do
			x[i] = ((v + V(shake)) * math.rad(1) - (BodyPose.POSES.fallBrace[i] or V())) * e
		end
		x.RootMove = V(0, -0.66 * e, 0)
		if moves then
			own(me, x, w.struckAs, T)
		end
	elseif T >= w.acts[1][1] then
		local e, kick = span(T, K.hero + 0.36, K.hero + 0.48), if moves then 0.5 * math.sin((T - K.up) * 9) * span(T, K.up, K.up + 0.5) else 0
		x.LArm, x.RArm = V(0, 0, -w.spread * e), V(0, 0, w.spread * e)
		x.LLeg, x.RLeg = V(kick), V(-kick)
		own(me, x, w.acts, T)
	end
	me.Look = if near then w.Space * (STRIKE + V(5, if T > w.hold then 14 else 7, 13)) elseif T < K.join[1] - 0.3 then w.Space * S.comet[1].at elseif T < K.join[2] then w.Space * S.comet[2].at elseif T < K.join[3] then w.Space * S.comet[3].at
		elseif T < K.burst then w.P(0, APEX, 0) elseif w.petAt and leap <= 0 then w.petAt * V(0, w.nose.Eye.Y, -w.nose.Z) else nil
	if near then
		me:Mode(if w.Calm then "idle" elseif T > w.hold then "launch" else "charge")
	elseif T >= K.burst and T < K.snap + 0.1 then
		me:Mode("shake")
	elseif T >= K.snap + 0.1 then
		local fold = smooth(span(T, K.hero - 0.35, K.hero + 0.1)) -- folded back, or they hide both of them from a lens at his back
		me:Mode(if fold > 0 then "ride" else "flare")
		local beat = if moves then 15 * math.sin((T - K.up) * 24) * span(T, K.up, K.up + 0.1) * (1 - span(T, K.up + 0.3, K.up + 1)) else 0 -- his feet leave the ground
		if fold ~= w.fold or beat ~= w.beat then
			w.fold, w.beat = fold, beat
			local b = { beat, 14 * fold, 0.6 * beat, 2 * fold }
			me:Bend(b, b)
		end
	end
end

function Fusion.Clean(w)
	if w.q then
		w.q:Stop()
	end
	for _, m in w.pets do
		w.St.pvc.RemoveRevealPet(m)
	end
	if w.pet then
		w.St.pvc.RemoveRevealPet(w.pet)
		w.pet = nil
	end
	table.clear(w.pets)
end

Fusion.Kit = { own = own, sky = sky, strikes = strikes, bolt = bolt, breaks = knotBreaks, blow = blow, words = Fusion.Words, Gale = GALE, Gems = GEMS, Beat = BEAT } -- what FusionWays plays with

return Fusion
