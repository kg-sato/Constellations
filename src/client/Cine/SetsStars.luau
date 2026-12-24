--!nocheck
-- Cine/SetsStars (2026-12-23): tier 6, Galaxy Starlight Wings, "The drawing". He sleeps upside down among the stars until a small star
-- bumps his nose. It teases him from star to star, a golden line grows behind him, and only from very far is it plain what he has
-- drawn: a pair of wings across the whole sky. It moves with his arms, beats once, shuts over him like a book and lights up again,
-- star by star, on his back. The game is called Constellation: this film is a little its heart.
-- The trick: the pair is laid flat as the lens sees it from VIEW, then every star goes along its own ray from there, nearer or
-- farther. From VIEW it is a clean pair of wings, from anywhere else a scatter of stars.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local WingsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WingsConfig"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local X = { Slot = "Stars", Once = true }
local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, rad, rgb = Vector3.new, CFrame.new, CFrame.Angles, math.rad, Color3.fromRGB
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, UP, ZERO = Color3.new(1, 1, 1), Vector3.yAxis, Vector3.zero
local GOLD, LIT, SOFT = rgb(255, 164, 52), rgb(255, 226, 150), rgb(196, 160, 255)
local CORE = rgb(226, 164, 92) -- the heart of the cord: neon shows it half as bright again, a pale gold and no lemon
local ASLEEP, UNLIT = rgb(62, 74, 148), rgb(38, 26, 84) -- a pair of wings with its colours out: the old one, the new one
local ABOUT = ANG(0, math.pi, 0) -- turned to the lens, which stands on +Z
local AWAY = CF(0, -6000, 0)

do -- this film's own poses, in degrees
	local function D(x, y, z)
		return V(rad(x), rad(y or 0), rad(z or 0))
	end
	local P = BodyPose.POSES
	P.starsSleep = { Waist = D(-12, 0, 5), Neck = D(-20, 6, 16), LArm = D(15, -4, 47), RArm = D(12, 4, -50), LElbow = D(64), RElbow = D(58), LLeg = D(22, 0, 7), RLeg = D(6, 0, -6), LKnee = D(-62), RKnee = D(-14) }
	P.starsWake = { Waist = D(12, 14), Neck = D(22, 10), LArm = D(74, 0, -92), RArm = D(-12, 0, 108), LElbow = D(16), RElbow = D(22), LLeg = D(56, 0, -22), RLeg = D(-30, 0, 26), LKnee = D(-70), RKnee = D(-20) }
	P.starsSnatch = { Waist = D(-22), Neck = D(16), LArm = D(98, 0, 20), RArm = D(98, 0, -20), LElbow = D(6), RElbow = D(6), LLeg = D(-22, 0, -8), RLeg = D(26, 0, 10), LKnee = D(-30), RKnee = D(-62) }
	P.starsSearch = { Waist = D(-14, 6), Neck = D(8), LArm = D(30, 0, -46), RArm = D(14, 0, 60), LElbow = D(34), RElbow = D(22), LLeg = D(20, 0, -10), RLeg = D(-12, 0, 12), LKnee = D(-34), RKnee = D(-40) }
	P.starsCoil = { Waist = D(-36), Neck = D(38), LArm = D(-56, 0, -26), RArm = D(-56, 0, 26), LElbow = D(20), RElbow = D(20), LLeg = D(92, 0, -8), RLeg = D(78, 0, 8), LKnee = D(-118), RKnee = D(-104) }
	P.starsChase = { Waist = D(8, 16), Neck = D(40, -10), LArm = D(-20, 0, -46), RArm = D(142, 0, 26), LElbow = D(30), RElbow = D(4), LLeg = D(-14, 0, -8), RLeg = D(-26, 0, 9), LKnee = D(-16), RKnee = D(-58) }
	P.starsLand = { Waist = D(-26), Neck = D(8), LArm = D(40, 0, -78), RArm = D(40, 0, 78), LElbow = D(18), RElbow = D(18), LLeg = D(96, 0, -14), RLeg = D(84, 0, 14), LKnee = D(-104), RKnee = D(-92) }
	P.starsHang = { Waist = D(4), Neck = D(6), LArm = D(4, 0, -14), RArm = D(4, 0, 14), LElbow = D(14), RElbow = D(14), LLeg = D(8, 0, -6), RLeg = D(-10, 0, 7), LKnee = D(-16), RKnee = D(-32) }
	P.starsShoulder = { Waist = D(4, 8), Neck = D(2, 20, 5), LArm = D(-8, 0, -24), RArm = D(20, 0, 16), LElbow = D(20), RElbow = D(36), LLeg = D(6, 0, -7), RLeg = D(-6, 0, 7), LKnee = D(-12), RKnee = D(-22) }
	P.starsLie = { Waist = D(6), Neck = D(4), LArm = D(-6, 0, -78), RArm = D(28, 0, 16), LElbow = D(12), RElbow = D(96), LLeg = D(2, 0, -19), RLeg = D(8, 0, 17), LKnee = D(-10), RKnee = D(-26) }
	P.starsBack = { Waist = D(8, 40), Neck = D(20), LArm = D(-20, 0, -46), RArm = D(70, 0, 10), LElbow = D(30), RElbow = D(40), LLeg = D(-14, 0, -8), RLeg = D(-26, 0, 9), LKnee = D(-16), RKnee = D(-58) }
	P.starsHold = { Waist = D(6, 0, -5), Neck = D(4, 6, -5), LArm = D(16, 0, -80), RArm = D(-6, 0, 20), LElbow = D(12), RElbow = D(24), LLeg = D(6, 0, -9), RLeg = D(-6, 0, 11), LKnee = D(-10), RKnee = D(-4) }
end

------------------------------------------------------------------------------------------------------------ the drawing

local K, VIEW, MID = 36, V(0, 54, 700), V(0, 54, 0) -- how many times his own pair it is, where it is seen from, what is looked at there
-- the heart and one wing: out, up, back (studs of his own pair, from its Root), how far along its ray in the first wing and in the
-- second, the piece it rides on; the small ones are the notches between the feathers
local STARS = {
	{ 0, -0.1, 0.2, 1, 1 },
	{ 2.25, 2.05, 0.6, 0.95, 1.10, "TopOuter" },
	{ 3.5, 4.1, 1.1, 1.06, 0.88, "TopOuter" },
	{ 7.75, 7.1, 2.9, 0.84, 1.25, "TopOuter" },
	{ 5.2, 4.0, 1.8, 1.02, 0.95, "TopOuter", true },
	{ 8.3, 4.7, 3.1, 1.30, 0.70, "TopOuter" },
	{ 5.1, 2.65, 1.9, 1.0, 1.0, "TopOuter", true },
	{ 7.95, 2.3, 2.8, 0.72, 1.30, "TopOuter" },
	{ 4.6, 1.25, 1.7, 0.95, 0.96, "TopOuter", true },
	{ 6.75, 0.0, 2.2, 1.28, 0.74, "TopOuter" },
	{ 3.4, -0.55, 1.0, 1.0, 1.02, "TopInner", true },
	{ 4.65, -2.85, 3.0, 0.74, 1.30, "BottomOuter" },
	{ 2.75, -2.3, 1.9, 0.98, 1.0, "BottomOuter", true },
	{ 3.35, -4.1, 2.1, 1.26, 0.76, "BottomOuter" },
}
local N = #STARS
local stars, stroke = {}, {} -- 27 of them; the order he touches them in: the heart, one wing, the heart, the other wing, the heart
do
	local function along(flat, k)
		return VIEW + (flat - VIEW) * k
	end
	local function add(i, side)
		local s = STARS[i]
		local flat = V(-side * s[1], s[2], -s[3]) * K
		table.insert(stars, { i = i, side = side, home = along(flat, s[if side > 0 then 4 else 5]), flat = along(flat, 0.965), k = s[if side > 0 then 4 else 5], at = V(side * s[1], s[2], s[3]),
			piece = s[6] and s[6] .. (if side > 0 then "R" else "L"), small = s[7], step = i - 1 })
	end
	for i = 1, N do
		add(i, 1)
	end
	for i = 2, N do
		add(i, -1)
	end
	stroke[1] = 1
	for i = 2, N do
		stroke[i], stroke[N + i] = i, N + i - 1
	end
	stroke[N + 1], stroke[2 * N + 1] = 1, 1
end
local HOPS = #stroke - 1
local BEFORE = V(66, -66, -20) -- where he comes from to the heart, so that the first hop goes straight on
local KICK = 6 -- the stop he lands on with both feet

-- the star he kicks off from lies between two hops that all but turn back: out = away from both, side = where the lens stands
local KICK_AT = stars[stroke[KICK]].home
local KICK_OUT = ((KICK_AT - stars[stroke[KICK - 1]].home).Unit - (stars[stroke[KICK + 1]].home - KICK_AT).Unit).Unit
local KICK_SIDE = KICK_OUT:Cross(UP).Unit
-- the long way out along the second wing: there he looks back at what he has drawn. LONG = where it goes, BACK = from its middle to the
-- wing that is done, BESIDE = the side it is not on
local FROM, TO = stars[stroke[17]].home, stars[stroke[18]].home
local LONG = (TO - FROM).Unit
local BACK = (V(-234, 100, 0) - FROM:Lerp(TO, 0.5)).Unit
local BESIDE = -(BACK - LONG * BACK:Dot(LONG)).Unit
-- the way the lens takes from him to VIEW
local BACKWARD = Sets.Curve({ TO + V(16, 3, 24), V(440, 300, -160), V(520, 150, 150), V(420, -30, 440), V(190, -50, 640), VIEW })
local OVER = Sets.Curve({ V(-10.4, 4.2, 5.4), V(-9.6, 3.4, 7.4), V(-6.5, 0.4, 15), V(-0.5, -0.4, 20.5), V(2.6, 0.8, 22) }) -- along one wing, then over him

-- key times, scene seconds. A = when he touches each stop of the stroke; 8 to 17 fall into the cut at `far`
local WHOLE = { boop = 1.28, grab = 1.86, hide = 2.5, peek = 3.0, seen = 3.28, dive = 3.55, ride = 4.15, kick = 6.35, push = 7.28, far = 7.6, out = 9.2, view = 11.4, sky = 12.62, one = 12.95, two = 13.22, up = 13.5, beat = 13.88, shut = 14.26, back = 14.8, lit = 15.55,
	lie = 16.05, stats = { 17.1, 17.55, 18.0 }, hero = 18.5, Length = 20.8,
	A = { 4.4, 4.95, 5.53, 6.4, 6.6, 7.0, 7.598, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 9.3, 9.7, 9.95, 10.13, 10.32, 10.5, 10.66, 10.8, 10.97, 11.1, 11.23, 11.5 } }
local SHORT = { boop = -9, grab = -9, hide = -9, peek = -9, seen = -9, dive = -9, ride = -9, kick = -9, push = -9, far = 0, out = 1.5, view = 2.8, sky = 3.45, one = 3.5, two = 3.5, up = 3.74, beat = 4.12, shut = 4.48, back = 5.0, lit = 5.2,
	lie = 5.0, stats = { 5.35, 5.75, 6.15 }, hero = 5.0, Length = 7.15,
	A = { 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1.6, 1.84, 1.98, 2.1, 2.21, 2.31, 2.41, 2.5, 2.59, 2.67, 2.75, 2.9 } }
for i = 1, 17 do
	SHORT.A[i] = -0.1 - 0.01 * (17 - i)
	WHOLE.A[i] = if i > 7 then 7.599 + 5e-5 * i else WHOLE.A[i]
end

-- the tip of the stroke, corner by corner
local function tip(K_, T)
	local A = K_.A
	local first = stars[1].home
	if T <= A[1] then
		return first + BEFORE * math.min((A[1] - T) / 0.5, 2)
	end
	for i = 2, #stroke do
		if T <= A[i] then
			local jump = i - 1 == KICK and K_.push > 0 -- off the star he starts from rest
			local from = if jump then K_.push else A[i - 1]
			local u = math.clamp((T - from) / (A[i] - from), 0, 1)
			return stars[stroke[i - 1]].home:Lerp(stars[stroke[i]].home, if jump then u ^ 1.7 else u)
		end
	end
	return first
end
-- the same with its corners cut: the mean of w seconds to both sides, never across the cut at `far`
local function mean(K_, T, w)
	local lo, hi = if T >= K_.far then K_.far else -1e9, if T >= K_.far then 1e9 else K_.A[KICK + 1]
	local s = ZERO
	for j = -3, 3 do
		s += tip(K_, math.clamp(T + w * j / 3, lo, hi))
	end
	return s / 7
end

------------------------------------------------------------------------------------------------------------ the set

local function clones(w, name, places) -- name, { place, size, turn }
	local out = {}
	for i, o in places do
		out[i] = w.Prop(name, CF(o[1]) * ANG(0, rad(o[3] or 0), rad(o[4] or 0)), o[2])
	end
	return out
end
local function join(...)
	local all = {}
	for _, l in { ... } do
		table.move(l, 1, #l, #all + 1, all)
	end
	return all
end
local function flat(x, y, k) -- a place that stands at (x, y) of the drawing for the lens at VIEW
	return VIEW + (V(x, y, 0) - VIEW) * k
end

function X.Build(w)
	local S = {}
	local function part(m)
		local p = m:FindFirstChildWhichIsA("BasePart", true)
		p.Parent = w.Folder
		m:Destroy()
		return p
	end
	-- every star twice: golden once he has touched it, before that a dull one
	S.star = {}
	local lit, dim = part(w.Prop("StarsStar", AWAY, 1)), part(w.Prop("StarsStarDim", AWAY, 1))
	for i = 1, #stars + 4 do -- and four more: the light in his hand, three that become the stats
		S.star[i] = { lit = if i == 1 then lit else lit:Clone(), dim = if i == 1 then dim elseif i <= #stars then dim:Clone() else nil }
		for _, p in S.star[i] do
			p.Parent = w.Folder
		end
	end
	S.size = lit.Size / 2 -- its size at a radius of 1
	S.wire = Instance.new("Part")
	S.wire.Anchored, S.wire.CanCollide, S.wire.CanTouch, S.wire.CanQuery, S.wire.CastShadow, S.wire.Transparency = true, false, false, false, false, 1
	S.wire.Size, S.wire.CFrame, S.wire.Name, S.wire.Parent = Vector3.one, w.Space, "Wire", w.Folder
	local function soft(tex, alpha, segments)
		local a, b, beam = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
		a.Parent, b.Parent = S.wire, S.wire
		beam.Attachment0, beam.Attachment1, beam.Texture, beam.TextureMode, beam.TextureLength, beam.TextureSpeed = a, b, tex, Enum.TextureMode.Stretch, 1, 0
		beam.LightEmission, beam.LightInfluence, beam.FaceCamera, beam.Segments, beam.Enabled = 1, 0, true, segments, false
		beam.Color, beam.Transparency, beam.Parent = ColorSequence.new(GOLD), NumberSequence.new(alpha), S.wire
		return { beam = beam, a = a, b = b }
	end
	-- a line = a round cord of light: a thin pale core in a soft golden glow. Every star he has touched glows too
	S.line, S.glow = {}, {}
	for i = 1, HOPS do
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow, p.Shape = true, false, false, false, false, Enum.PartType.Cylinder
		p.Material, p.Color, p.Size, p.CFrame, p.Name, p.Parent = Enum.Material.Neon, CORE, Vector3.one, AWAY, "Line", w.Folder
		S.line[i] = soft(TX.beamSoft, 0.1, 8)
		S.line[i].bar = p
	end
	for i = 1, #stars + 1 do
		S.glow[i] = soft(TX.glow, 0.35, 1)
	end
	-- coloured mist far behind the drawing: the painted sky is all but black there. Two halves each, from the middle out to nothing: no edge
	S.veil = {}
	for _, o in { { V(-1150, -400, -560), V(1150, 360, -560), 680, rgb(92, 48, 214), 0.2 }, { V(-1100, -520, -600), V(1000, -90, -600), 330, rgb(232, 74, 186), 0.4 }, { V(-760, 700, -620), V(820, -460, -620), 460, rgb(36, 84, 240), 0.4 } } do
		for i = 1, 2 do
			local mid = o[1]:Lerp(o[2], 0.5)
			local f = w.Flow({ From = mid, To = o[i], W0 = o[3], W1 = o[3] * 0.8, Speed = if w.Calm then 0 else 0.02, Tile = 1500, Alpha = o[5], Fade = 1, Tex = TX.beamSoft })
			f.Color = ColorSequence.new(o[4])
			table.insert(S.veil, { beam = f, mid = mid, to = o[i], wide = o[3] })
		end
	end
	S.guide = w.Prop("StarsGuide", AWAY, 1)
	S.face = {}
	for _, p in S.guide:GetDescendants() do
		if p:IsA("BasePart") then
			table.insert(S.face, { p = p, size = p.Size, rel = AWAY:Inverse() * w.Space:Inverse() * p.CFrame, only = if p.Name:find("Eyes") then "eyes" elseif p.Name:find("Shut") then "shut" else nil })
		end
	end
	S.tail = w.Emitter(CF(), V(1, 1, 1), { tex = TX.twinkle, book = "loop", rate = 46, life = NumberRange.new(0.5, 0.9), size = FXKit.seq({ 1.3, 0.9, 0 }, 0.4), alpha = FXKit.fade(0, 0.05, 0.6), speed = NumberRange.new(0.5, 3), color = FXKit.cs(WHITE, LIT, GOLD) })

	S.rock = clones(w, "StarsRockA", { { V(9.5, -5.2, 3), 0.86, 30 } })
	S.nap = join(clones(w, "StarsRockB", { { V(-34, -16, -46), 1.3, 40 }, { V(30, 17, -66), 1.5, 200 } }), clones(w, "StarsRockC", { { V(17, -13, -24), 0.8, 10 }, { V(-22, 15, -30), 0.7, 90 } }),
		clones(w, "StarsMistB", { { V(-110, -52, -170), 1, 20 } }), clones(w, "StarsMistA", { { V(120, -70, -210), 1.1, 160 } }))
	S.way = join(clones(w, "StarsRockB", { { V(-12, 16, 26), 1, 20 }, { V(-164, 172, -12), 1.3, 130 } }), clones(w, "StarsRockC", { { V(-104, 88, 40), 1.5, 0 }, { V(-158, 168, -112), 1.6, 60 } }),
		clones(w, "StarsRockA", { { V(-78, 94, -52), 1.1, 70 }, { V(-268, 234, 60), 1.4, 200 } }),
		clones(w, "StarsMistA", { { V(-220, 60, 130), 1, 30 }, { V(-250, 170, -300), 1.3, 120 } }), clones(w, "StarsMistB", { { V(-360, 270, 150), 1.2, 0 }, { V(-120, 260, -190), 1, 70 } }))
	local function near(side, out, up) -- round the star he kicks off from
		return KICK_AT + KICK_SIDE * side + KICK_OUT * out + UP * up
	end
	S.wall = join(clones(w, "StarsRockC", { { near(6, 7, -7.5), 0.6, 60 }, { near(-34, -17, 11), 1.1, 0 } }), clones(w, "StarsRockB", { { near(-30, 13, 8), 1, 200 } }), clones(w, "StarsMistA", { { near(-130, -60, -46), 1, 30 } }), clones(w, "StarsMistB", { { near(-150, 60, 34), 1, 110 } }))
	local function hop(f, side, up, back) -- beside the long way out
		return FROM:Lerp(TO, f) + BESIDE * side + UP * up + BACK * back
	end
	S.side = join(clones(w, "StarsRockB", { { hop(0.2, -15, -8, 0), 0.8, 60 }, { hop(0.62, -40, 16, 30), 1.6, 160 } }), clones(w, "StarsRockC", { { hop(0.42, -19, 10, 8), 0.8, 0 }, { hop(0.86, -17, -9, 0), 0.8, 200 } }), clones(w, "StarsRockA", { { hop(1.1, -46, -18, 40), 1.6, 90 } }),
		clones(w, "StarsMistA", { { hop(0.25, -30, -84, 150), 1.1, 0 }, { hop(1, -60, -90, 210), 1.4, 90 } }), clones(w, "StarsMistB", { { hop(0.7, -20, 110, 230), 1.3, 50 } }))
	S.frame = join(clones(w, "StarsMistA", { { flat(-440, -215, 1.25), 1.9, 10 }, { flat(420, -232, 1.1), 1.7, 170 }, { flat(-540, 60, 1.5), 1.9, 60 } }), clones(w, "StarsMistB", { { flat(40, -262, 1.45), 2, 0 }, { flat(520, 250, 1.45), 2, 90 }, { flat(-330, 300, 1.6), 1.8, 40 } }),
		clones(w, "StarsRockA", { { flat(-430, -120, 0.72), 1.3, 40 }, { flat(395, -80, 0.5), 0.9, 80 }, { flat(450, 110, 0.85), 1.6, 120 } }), clones(w, "StarsRockB", { { flat(-392, 175, 0.6), 1, 20 }, { flat(30, 246, 0.9), 1.3, 200 } }), clones(w, "StarsRockC", { { flat(170, -205, 0.45), 0.8, 0 } }))
	for i, o in { { "StarsRockB", 0.1, 15, -9, 0.8 }, { "StarsRockC", 0.22, -17, 8, 1 }, { "StarsRockA", 0.36, 26, 12, 1.1 }, { "StarsRockB", 0.52, -30, -20, 1.4 }, { "StarsRockC", 0.7, 38, -26, 1.6 } } do -- beside the lens's way: it passes them backwards
		local at, way = BACKWARD(o[2])
		table.insert(S.frame, w.Prop(o[1], CF(at + way:Cross(UP).Unit * o[3] + UP * o[4]) * ANG(0, i, 0), o[5]))
	end
	S.stage = join(clones(w, "StarsMistA", { { V(-120, -58, -120), 1.1, 20 }, { V(140, -66, -140), 1.2, 200 } }), clones(w, "StarsRockB", { { V(-34, -20, 4), 0.8, 30 } }), clones(w, "StarsRockC", { { V(27, -16, 16), 0.7, 100 } }))
	S.bed = join(clones(w, "StarsMistA", { { V(-70, -44, -120), 1, 20 }, { V(74, 40, -130), 1, 200 } }), clones(w, "StarsMistB", { { V(60, -52, -110), 1.1, 90 }, { V(-84, 48, -140), 1.1, 10 } }), clones(w, "StarsRockC", { { V(-17, 9, -14), 0.55, 40 }, { V(19, -9, -16), 0.6, 0 } }))
	S.globe = join(clones(w, "StarsPlanet", { { V(0, 0, 0), 1 } }), clones(w, "StarsMistA", { { V(-150, -30, -190), 1.3, 30 } }), clones(w, "StarsMistB", { { V(160, -10, -210), 1.4, 200 } }), clones(w, "StarsRockC", { { V(-15, 14, -20), 0.5, 30 } }), clones(w, "StarsRockB", { { V(19, 3, -14), 0.45, 100 } }))
	S.dust = {}
	for i, o in { { V(0, 40, 0), 1 }, { V(-330, 170, -160), 1 } } do
		local p = part(w.Prop("StarsDust", CF(o[1]), o[2]))
		p.Material, p.Color = Enum.Material.Neon, if i == 1 then rgb(206, 196, 255) else rgb(255, 224, 186)
		S.dust[i] = p
	end
	S.key, S.rim = w.Light(60), w.Light(40)
	return S
end

------------------------------------------------------------------------------------------------------------ the film

local CARD = { UDim2.fromScale(0.16, 0.45), UDim2.fromScale(0.84, 0.45), UDim2.fromScale(0.5, 0.2) } -- an arc over him
local TILT = { -5, 5, 0 }
local SKY = 4 -- navy with a road of block stars and a ringed planet; the drawing's own is full of painted gold lines

-- the spot of the painted sky the lens looks at: degrees round from -Z toward +X, degrees up, degrees the sky leans to the right
local function spot(az, el, lean)
	local a, e, q = rad(az), rad(el), rad(lean or 0)
	local f = V(math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e))
	local c = CFrame.lookAlong(ZERO, f)
	return CFrame.lookAlong(ZERO, f, c.UpVector * math.cos(q) + c.RightVector * math.sin(q))
end

function X.Film(w)
	local tier = w.Data.Tier or 6
	local def, old = WingsConfig.List[tier], WingsConfig.List[tier - 1]
	local K_, me, FX = if w.Short then SHORT else WHOLE, w.Me, w.FX
	w.K, w.def = K_, def
	w.old = Sets.Wings(old.Tier, w.Folder)
	w.pair = Sets.Wings(tier, w.Folder) -- the giant one behind the lines, and the one on his back until it has lit up
	w.pair:Show(false)
	w.piece = {}
	for _, rig in { w.old, w.pair } do
		for _, e in rig.all do
			e.tile = if e.p:IsA("MeshPart") then e.p.TextureID else nil
		end
	end
	for _, e in w.pair.all do
		w.piece[e.p.Name] = e
	end
	w.first = {} -- when each star is touched
	for i = #stroke, 1, -1 do
		w.first[stroke[i]] = K_.A[i]
	end
	-- the second the drawing stands at: with Reduced Motion he flies on the spot in shot 3 and nothing rushes past
	w.pin = function(T)
		return if w.Calm and T >= K_.ride and T < K_.kick then K_.ride + 0.5 else T
	end
	w.deck = w.St.cine.WingStats(w.St, tier)
	local shots, cues = {}, {}
	-- cam and look: a function of the scene second, set space. Spot = the place of the painted sky behind the middle of the picture at `Mid`
	-- of the shot; Turns = how much of the lens's own turning that sky shows (1 = all); roll(T) = its tilt in degrees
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
	sound(0, "BedStars")
	sound(0, "CueStars", { Land = K_.A[HOPS + 1] })

	if not w.Short then
		-- 1: asleep upside down; the small star circles him, bumps his nose, he wakes, grabs, misses
		shot({ At = 0, Mm = 40, Hand = 0.25, Soft = 0.2, Spot = { 34, 57 }, cam = function(T)
			return V(-7, 2.2, 27):Lerp(V(-4.4, 0.6, 20), smooth(span(T, 0.1, 1.2))):Lerp(V(-1.5, 1.6, 20), smooth(span(T, 1.6, 2.4)))
		end, look = function(T)
			return V(-0.6, -0.1, 0):Lerp(V(-1.2, -0.3, 0), smooth(span(T, 0.1, 1.15))):Lerp(V(0.2, 0.9, 0), smooth(span(T, 1.4, 2.1)))
		end })
		sound(0.2, "GlideShimmer", { Volume = 0.35 })
		cue(K_.boop, { Sfx = "StarPing", Opts = { Pitch = 1.5 }, Shake = { 0.25, 0.2 }, Do = function()
			FX.Burst("StarsBoop", function()
				return FXKit.layers(R.embers(10, 16), R.twinkles(6))
			end, CF(me.Head.Position + V(-1.1, 0, 0.5)), GOLD, 0.6)
		end })
		sound(K_.boop + 0.05, "WingUnfurl", { Volume = 0.6, Pitch = 1.2 })
		sound(K_.grab, "WhooshFast")
		-- 2: it hides behind a rock before the lens; he looks for it, sees it, and comes past the lens
		shot({ At = K_.hide, Mm = 30, Hand = 0.3, Soft = 0.16, Spot = { -8, 44 }, cam = function(T)
			return V(4.6, 1.2, 23):Lerp(V(2, 1.8, 19.5), span(T, K_.hide, K_.ride))
		end, look = function(T)
			return V(0.4, 1.2, 0):Lerp(V(-1.2, 2, 0), span(T, K_.hide, K_.ride))
		end })
		sound(K_.peek, "StarPing", { Pitch = 1.89, Volume = 0.4 })
		sound(K_.dive - 0.06, "StarPing", { Pitch = 2.24, Volume = 0.6 })
		sound(K_.dive + 0.05, "WhooshBy", { Land = 0.42 })
		-- 4: he comes flying at the lens, lands on a star with both feet and is gone again
		shot({ At = K_.kick, Mm = 28, Hand = 0.3, Spot = { -30, 55 }, cam = function(T)
			local u = span(T, K_.kick, K_.far)
			return KICK_AT + KICK_SIDE * 14 + KICK_OUT * (8 + 3 * u) + UP * (3 * u - 2.5)
		end, look = function(T)
			return (KICK_AT - KICK_OUT * 2.2):Lerp(mean(K_, T, 0.02), 0.1)
		end })
		cue(K_.A[KICK], { Shake = { 0.8, 0.3 }, Sfx = "HitGlass", Opts = { Volume = 0.35, Pitch = 1.3 } })
		sound(K_.push, "WhooshBig")
		-- 3: beside him from star to star, the small star just out of his reach, the cord in his other hand
		w.run = function(T, b, r) -- his way, smoothed, up to the last star of this shot
			local sum = ZERO
			for j = -3, 3 do
				sum += tip(K_, math.min(T + b + r * j / 3, K_.A[4] - 0.001))
			end
			return sum / 7
		end
		shot({ At = K_.ride, Mm = 24, Hand = 0.4, Spot = { 62, 36 }, Turns = 0.3, Still = 0.3, Follow = true, cam = function(T)
			return w.run(w.pin(T), 0, 0.2) + V(2.5, -1.5, 13)
		end, look = function(T)
			T = w.pin(T)
			return w.run(T, 0, 0.2) + (w.run(T, 0.12, 0.26) - w.run(T, -0.2, 0.26)).Unit * 3.2
		end })
		sound(K_.ride, "StarLine", { For = K_.kick - K_.ride })
	end
	-- 5: before him, flying backwards: his face in the light he pulls along, behind him all he has drawn. He looks round at it
	do
		w.five = function(T) -- where he is; he stays in the middle of the way when nothing may rush past
			return tip(K_, if w.Calm then (K_.far + K_.out) / 2 else T)
		end
		local function cam(T)
			local u = span(T, K_.far, K_.out)
			local a = rad(16 + 6 * u)
			return w.five(T) + (LONG * math.cos(a) - BESIDE * math.sin(a)) * (9 + 3 * u) + UP * 1.6
		end
		shot({ At = K_.far, Mm = 20, Hand = 0.3, Spot = { 124, 48 }, cam = cam, look = function(T)
			local at = w.five(T)
			return at + (at - cam(T)):Cross(UP).Unit * 4.2 + UP * 0.2
		end })
		sound(K_.far, "StarLine", { For = K_.out - K_.far })
		sound(K_.far + 0.4, "GlideShimmer", { Volume = 0.4 })
	end
	-- 6: away from him, farther and farther, until it is plain what it is
	do
		shot({ At = K_.out, Mm = 22, Hand = 0.1, Spot = { 0, 85, -25 }, Mid = 1, Turns = 0.4, Still = 1, cam = function(T)
			local u = 0.012 * span(T, K_.out, K_.out + 0.4) + 0.988 * (1 - (1 - span(T, K_.out + 0.1, K_.view) ^ 1.35) ^ 1.75)
			return (BACKWARD(u)):Lerp(MID, 0.09 * smooth(span(T, K_.view + 0.2, K_.sky)))
		end, look = function(T)
			return mean(K_, T, 0.2):Lerp(MID, smooth(span(T, K_.out + 0.15, K_.out + (K_.view - K_.out) * 0.62)))
		end, mm = function(T)
			return 22 + 9 * smooth(span(T, K_.out + 0.3, K_.view))
		end })
		sound(K_.out, "RiserLong", { Land = K_.A[HOPS + 1] - K_.out, Volume = 0.5 })
	end
	table.sort(shots, function(a, b)
		return a.At < b.At
	end)
	-- every star he touches: a note, one step higher
	local SCALE = { 0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19, 21, 23, 24 }
	local last = -1
	for i = 1, #stroke do
		local t = K_.A[i]
		if t - last > 0.08 then -- those that fall into the cut are silent
			last = t
			local step = SCALE[(i - 1) % N + 1] + (if i == #stroke then 26 elseif i > N then 2 else 0)
			local close = i <= KICK or i == 18
			cue(t, { Sfx = "StarPing", Opts = { Pitch = 2 ^ ((step - 12) / 12), Volume = if close then 0.8 else 0.5 }, Do = if close then function()
				FX.Burst("StarsTouch", function()
					return FXKit.layers(R.embers(16, 40), R.twinkles(9), Sets.Core(5))
				end, CF(w.Space * stars[stroke[i]].home), GOLD, 1.2)
			end else nil })
		end
	end
	cue(K_.A[HOPS + 1], { Sfx = "ChoirSwell", Opts = { Volume = 0.7 }, Shake = { 0.4, 0.5 }, Do = function()
		w.Flash(LIT, 0.1)
	end })

	-- 7: close to his face as his arms sink and the wings of the sky sink too. He lifts one arm, that wing lifts; the other; both. The sky beats
	-- once, throws the lens back, and shuts over him and the lens like a book
	shot({ At = K_.sky, Mm = 20, Hand = 0.15, Spot = { 0, 82, -25 }, cam = function(T)
		return V(-7, 1.2, 13):Lerp(V(0, -6, 31), smooth(span(T, K_.sky + 0.1, K_.up + 0.2))):Lerp(V(0, -9, 47), 1 - (1 - span(T, K_.beat, K_.beat + 0.35)) ^ 3):Lerp(V(0, 0.6, 15), span(T, K_.shut - 0.02, K_.back) ^ 2)
	end, look = function(T)
		return V(0.6, 1.6, 0):Lerp(V(0, 7.5, 0), smooth(span(T, K_.sky + 0.1, K_.up + 0.2))):Lerp(V(0, 1.1, 0), smooth(span(T, K_.beat, K_.beat + 0.3)))
	end })
	sound(K_.one, "WingCrystal", { Volume = 0.5, Pitch = 0.8 })
	if K_.two > K_.one then
		sound(K_.two, "WingCrystal", { Volume = 0.6, Pitch = 0.95 })
	end
	cue(K_.up, { Sfx = "Hush", Opts = { For = 0.86, To = 0.05 }, Real = true })
	cue(K_.beat, { Sfx = "WingFlapBig", Shake = { 2.2, 0.6 }, Do = function()
		w.Flash(LIT, 0.12)
		FX.Chunks({ At = w.P(0, 6, -40), N = 36, R = 34, Dir = V(0, 0.1, 1), Spread = 0.9, Speed = 190, Size = { 0.4, 1.4 }, Life = 1.1, G = 0, Drag = 0.3, Colors = { CORE, SOFT, rgb(150, 90, 220) }, Glow = true })
	end })
	sound(K_.beat, "HitSub")
	sound(K_.beat, "HitMagic", { Volume = 0.8 })
	sound(K_.shut, "WhooshBig", { Land = K_.back - K_.shut - 0.05 })
	cue(K_.back - 0.05, { Sfx = "WingSlam", Shake = { 1, 0.3 } })

	if not w.Short then
		-- 8: on his back the same stars light up, one by one, in the same pattern
		shot({ At = K_.back, Mm = 42, Hand = 0.15, Soft = 0.15, Spot = { 176, 62 }, cam = function(T)
			return V(-4.5, 3.2, 25):Lerp(V(-2, 2.4, 22), span(T, K_.back, K_.lie))
		end, look = function()
			return V(0, 1.5, 0)
		end })
		for j = 0, N - 1 do
			sound(K_.back + (K_.lit - K_.back) * (j + 0.6) / N, "StarPing", { Pitch = 2 ^ ((SCALE[j + 1] - 5) / 12), Volume = 0.45 })
		end
		cue(K_.lit, { Sfx = "WingUnfurl", Shake = { 0.6, 0.3 }, Do = function()
			w.Flash(def.Colors.Trail, 0.12)
			FX.Burst("StarsWear", function()
				return FXKit.layers(R.embers(26, 34), R.twinkles(18))
			end, CF(me.Torso.Position), GOLD, 1)
		end })
		-- 9: he lies on nothing. The lens low over one wing, which he looks along; then over him, turning, as he looks along the other and
		-- touches a star on it. Three stars leave the wings and are the stats
		local t0 = K_.lie
		shot({ At = t0, Mm = 26, Hand = 0.12, Spot = { -30, 85 }, cam = function(T)
			return (OVER(0.07 * span(T, t0, t0 + 0.6) + 0.78 * smooth(span(T, t0 + 0.45, t0 + 1.6)) + 0.15 * span(T, t0 + 0.6, K_.hero)))
		end, look = function(T)
			return V(-1.2, 1.9, -0.2):Lerp(V(0, 1, 0), smooth(span(T, t0 + 0.45, t0 + 1.3)))
		end, mm = function(T)
			return 26 + 8 * smooth(span(T, t0 + 0.45, t0 + 1.6))
		end, roll = function(T)
			return -78 + 42 * smooth(span(T, t0 + 0.4, t0 + 1.6)) + 14 * span(T, t0 + 1.2, K_.hero)
		end })
		sound(K_.lie, "SparkleRise", { Volume = 0.6 })
	end
	for i, t in K_.stats do
		cue(t, { Sfx = "RingChime", Opts = { Pitch = 0.9 + 0.12 * i }, Do = function()
			w.deck.cards[i].holder.Rotation = TILT[i]
			w.deck.show(i, CARD[i], 0.15)
			w.deck.count(i, 0.7)
		end })
	end

	-- 10: on a very small planet, the great drawing faint behind him
	shot({ At = K_.hero, Mm = 31, Hand = 0.1, Spot = { 0, 74, -25 }, cam = function(T)
		return V(-3, -1.2, 24):Lerp(V(0, -0.9, 28), 1 - (1 - span(T, K_.hero, K_.Length)) ^ 2)
	end, look = function(T)
		return V(-0.6, 2.8, 0):Lerp(V(0, 2.9, 0), smooth(span(T, K_.hero, K_.Length)))
	end })
	cue(K_.hero, { Keep = true, Sfx = "Fanfare", Opts = { Volume = 0.7 }, Do = function(film) -- a skip comes here, then film.T is past it
		w.St.cine.Title({ Line1 = string.upper(def.Name), Paint = "gold", At = UDim2.fromScale(0.5, 0.755), Size = UDim2.fromScale(0.8, 0.26) })
		if film.T > K_.hero + 0.3 then
			w.deck.final()
			for i, c in w.deck.cards do
				c.holder.Position, c.holder.Rotation = CARD[i], TILT[i]
			end
		end
	end })

	for i, s in shots do
		s.to = if shots[i + 1] then shots[i + 1].At else K_.Length
		local mid = s.At + (s.to - s.At) * (s.Still or 0.5)
		if w.Calm then -- one still view a shot; only the ride looks after him
			local at, aim = s.cam(mid), s.look(mid)
			s.cam = function()
				return at
			end
			s.look = if s.Follow then s.look else function()
				return aim
			end
			s.Cam = at
		else
			s.Cam = function()
				return w.Space * s.cam(w.Film.T)
			end
		end
		s.Look = function()
			return w.Space * s.look(w.Film.T)
		end
		mid = s.At + (s.to - s.At) * (s.Mid or 0.5)
		s.eye = CFrame.lookAt(s.cam(mid), s.look(mid)).Rotation
		s.sky = s.eye * spot(s.Spot[1], s.Spot[2], s.Spot[3]):Inverse()
	end
	w.shots = shots
	return {
		Length = K_.Length, Settle = K_.hero + 0.4, Shots = shots, Cues = cues, Pace = 1,
		Track = if w.Short then { { 0, "starsChase", 0.01 }, { K_.far + 0.35, "starsBack", 0.2 }, { K_.far + 1.2, "starsChase", 0.16 }, { K_.view, "starsHang", 0.3 }, { K_.hero, "starsHold", 0.3 } }
			else { { 0, "starsSleep", 0.01 }, { K_.boop + 0.02, "starsWake", 0.1 }, { K_.grab - 0.12, "starsSnatch", 0.14 }, { K_.grab + 0.34, "starsSearch", 0.3 }, { K_.seen + 0.02, "starsCoil", 0.16 }, { K_.dive, "starsChase", 0.16 },
				{ K_.A[KICK] - 0.14, "starsLand", 0.12 }, { K_.push, "starsChase", 0.12 }, { K_.far + 0.35, "starsBack", 0.2 }, { K_.far + 1.2, "starsChase", 0.16 }, { K_.view, "starsHang", 0.3 }, { K_.back, "starsShoulder", 0.3 }, { K_.lie, "starsLie", 0.2 },
				{ K_.hero, "starsHold", 0.4 } },
		Slow = { { At = K_.up + 0.13, Speed = 0.18, For = if w.Short then 0.4 else 0.6, In = 0.12, Out = 0.07 } },
		Look = { Sky = SKY, Turn = 0, Haze = rgb(120, 96, 200), Cloud = rgb(120, 104, 214), Light = { ClockTime = 14.6, Brightness = 2, ExposureCompensation = 0, FogEnd = 9000, Ambient = rgb(118, 104, 168),
			OutdoorAmbient = rgb(136, 120, 190), AtmosphereDensity = 0, AtmosphereColor = rgb(150, 130, 230), AtmosphereDecay = rgb(90, 70, 160) } },
		Start = function()
			w.hand = me.Model:FindFirstChild("LeftHand") or me.Model:FindFirstChild("Left Arm") or me.Torso
			me:Wear(tier)
			me:ShowWings(false)
			me:Mode("hover")
			me.Grounded = false
		end,
	}
end

------------------------------------------------------------------------------------------------------------ every frame

-- his body: its middle at p, looking along `way`, its head toward `up`
local function float(w, p, way, up)
	local me = w.Me
	me.Feet = CFrame.lookAlong(w.Space * p, way, up or UP) * CF(0, -me.StandY, 0)
end

local function guideAt(w, T, him) -- the small star: its place, what it looks at, its size, its eyes shut with laughing
	local k, me, S = w.K, w.Me, w.Space
	if T >= k.hero then
		local land = smooth(span(T, k.hero, k.hero + 0.75))
		local rest = S:PointToObjectSpace(w.hand.Position) + V(0, 0.95, 0.1)
		return rest + V(7, 6, 5) * (1 - land) + V(0, 0.1 * math.sin(T * 4), 0), rest + V(-1.4, 0.4, 5), 0.62, T > k.hero + 1.1 and T < k.hero + 1.7
	elseif T >= k.out then
		return nil
	elseif T >= k.far then -- beside his head, flying backwards; when he looks round it looks too
		local side = (him - w.eye):Cross(UP).Unit
		local p = him + LONG * (3.2 + 30 * span(T, k.out - 0.16, k.out) ^ 2) + side * (3.3 + 9 * span(T, k.out - 0.16, k.out) ^ 2) + UP * (2.4 + 0.25 * math.sin(T * 9))
		return p, him:Lerp(w.eye, 0.7), 0.75, T > k.far + 0.5 -- it knows what he is drawing, and laughs
	elseif T >= k.ride and T < k.kick then -- just out of his reach, its face to him and the lens
		local D = w.pin(T)
		local way = (w.run(D, 0.05, 0.1) - w.run(D, -0.05, 0.1)).Unit
		local p = w.run(D, 0, 0.1) + way * (5.6 + 0.7 * math.sin(T * 7)) + UP * (1.1 + 0.3 * math.sin(T * 11))
		return p, him:Lerp(w.eye, 0.55), 0.9, T > k.ride + 1
	elseif T < k.hide then
		local head, b, g = S:PointToObjectSpace(me.Head.Position), k.boop, k.grab
		local a = 2 * math.pi * T * 1.25 + 2.4
		local p = head + V(3.4 * math.cos(a) - 0.4, 0.6 + 0.9 * math.sin(a * 0.5), 3 * math.sin(a))
		p = p:Lerp(head + V(-3.7, 0.1, 1.3), smooth(span(T, 0.72, 0.98)))
		p = p:Lerp(head + V(-1.15, -0.05, 0.5), span(T, b - 0.1, b) - smooth(span(T, b, b + 0.22)))
		p = p:Lerp(V(-3, 1.6, 1.5), smooth(span(T, b + 0.1, b + 0.42)))
		p = p:Lerp(V(-1.4, 4.1, 1.8), smooth(span(T, g - 0.04, g + 0.14))):Lerp(V(2.5, 3.6, 1.8), smooth(span(T, g + 0.14, g + 0.4))) -- out from between his hands
		p += V(0, 0.16 * math.sin(T * 17), 0) * (if T > g + 0.3 then 1 else 0)
		p = p:Lerp(V(15, 5, 8), span(T, k.hide - 0.2, k.hide) ^ 2)
		return p, if T > g + 0.16 then p:Lerp(head, 0.35) + V(0, 0, 3) else head, 0.68, T > g + 0.2 and T < k.hide - 0.2
	elseif T < k.ride and not w.Short then
		local p = V(5.4, 0.7, 10.4):Lerp(V(2.5, 1.6, 9.4), smooth(span(T, k.peek, k.peek + 0.2)))
		p += V(0, 0.12 * math.sin(T * 22), 0) * (1 - span(T, k.peek - 0.1, k.peek))
		p += V(0, 0.9, 0) * math.sin(math.pi * span(T, k.seen + 0.06, k.seen + 0.26))
		p = p:Lerp(V(-1, 5.4, 26), span(T, k.dive - 0.1, k.dive + 0.16) ^ 2)
		return p, if T > k.peek + 0.02 and T < k.seen + 0.04 then V(-10, 3, -30) else V(p.X, p.Y, p.Z + 10), 1.25, T < k.peek - 0.06
	end
	-- ahead of him: it waits on the next star until he is all but there
	local A = k.A
	for i = 2, #stroke do
		if T < A[i] - 0.05 then
			local from, to = stars[stroke[i - 1]].home, stars[stroke[i]].home
			local a = A[i - 1] - 0.05
			local p = from:Lerp(to, smooth(span(T, a, a + (A[i] - a) * 0.52)))
			-- on the star he will land on it sits where his feet come down
			return p + (if i == KICK then KICK_OUT * -(4.6 + 0.4 * math.sin(T * 9)) else V(0, 4.4 + 0.6 * math.sin(T * 9), 0)), him, if i == KICK then 1.3 else 1.7, false
		end
	end
	return nil
end

function X.Step(w, film, dt)
	local T, k, me, S = film.T, w.K, w.Me, w.Set
	local n = film:Shot()
	local s = w.shots[n]
	if s.mm then
		s.Mm = if w.Calm then s.mm(s.to) else s.mm(T)
	end
	if s.roll then
		s.Roll = s.roll(T)
	end
	w.eye, w.aim = s.cam(T), s.look(T)
	me:ShowWings(T >= k.lie)
	me.Extra, me.Look, me.Flying, me.Roll = nil, nil, false, 0

	-- where he is
	local D = w.pin(T)
	local p = mean(k, D, if T >= k.kick and T < k.far then 0.03 else 0.1)
	if T < k.hide then -- asleep, his head down; the bump sets him turning over, then he grabs
		local wake = smooth(span(T, k.boop + 0.06, k.boop + 0.5))
		local turn = 180 * (1 - wake) + 6 * math.sin(T * 1.7) * (1 - wake) + 7 * math.sin(span(T, k.grab + 0.1, k.grab + 0.6) * 6)
		p = V(0, 0.3 * math.sin(T * 1.5), 0) + V(0.8, 0, -0.5) * math.sin(math.pi * span(T, k.boop, k.boop + 0.4))
		local yaw = rad(66 - 46 * smooth(span(T, k.grab + 0.12, k.grab + 0.45)))
		local way = V(-math.sin(yaw), 0, math.cos(yaw))
		float(w, p, way, CFrame.fromAxisAngle(way, rad(turn)) * UP)
		if T > k.boop + 0.1 then
			me.Look = w.star
		end
	elseif T < k.ride and not w.Short then -- he looks for it far behind the rock, then comes
		local from = V(-8.5, 3.6, -15):Lerp(V(-6.5, 3, -14), span(T, k.hide, k.dive))
		local u = span(T, k.dive, k.ride + 0.02)
		p = from:Lerp(V(-3, 2.4, 27), u * u * (1.6 - 0.6 * u))
		if T < k.dive then
			float(w, p, V(0.3, 0, 1).Unit)
			me.Look = if T < k.seen then w.P(p.X + 22 * math.sin((T - k.hide) * 7.5), 6, 6) else w.P(3, 1, 12)
		else
			me.Flying = true
			me:FlyAt(w.Space * p, (V(-2.4, 2, 27) - from).Unit, 0.4 * u, 78)
		end
	elseif T >= k.far and T < k.out then -- the long way out, looking round
		p = w.five(T)
		me.Flying = true
		me:FlyAt(w.Space * p, LONG, 0.14 * math.sin(T * 2.2), 46)
		me.Look = w.Space * (if T > k.far + 0.35 and T < k.far + 1.2 then p + BACK * 60 else p + LONG * 40 + UP * 8)
	elseif T < k.sky then -- the chase
		local ahead, behind = mean(k, D + 0.05, 0.1), mean(k, D - 0.05, 0.1)
		local way = ahead - behind
		way = if way.Magnitude > 0.5 then way.Unit else V(0, 0, 1)
		local before = (behind - mean(k, D - 0.15, 0.1))
		local bank = if before.Magnitude > 0.5 then math.clamp(way:Cross(before.Unit).Y * 1.6, -0.5, 0.5) else 0
		me.Flying, me.Roll = true, bank
		me:FlyAt(w.Space * p, way, bank, if T < k.kick then 72 else 80)
		local kick = if k.push > 0 then smooth(span(T, k.A[KICK] - 0.12, k.A[KICK] - 0.01)) * (1 - smooth(span(T, k.push, k.push + 0.1))) else 0
		w.dip = if k.push > 0 then math.sin(math.pi * span(T, k.A[KICK] - 0.02, k.push + 0.02)) else 0 -- how far his landing pushes the star
		if kick > 0 then -- feet first onto the star as onto a wall, his face to the lens, and off it
			local stand = CFrame.lookAlong(w.Space * (KICK_AT + KICK_OUT * (1.3 * w.dip - 2.2)), (KICK_SIDE + KICK_OUT:Cross(KICK_SIDE) * 0.5).Unit, -KICK_OUT)
			me.Flying = kick < 0.5
			me.Feet = me.Feet:Lerp(stand, kick)
		end
		local calm = smooth(span(T, k.A[HOPS + 1] - 0.1, k.A[HOPS + 1] + 0.3)) -- at the heart: he hangs still and looks at the lens
		if calm > 0 then
			me.Flying = calm < 0.5
			me.Feet = me.Feet:Lerp(CFrame.lookAlong(w.Space * p, V(0, 0, 1)) * CF(0, -me.StandY, 0), calm)
		end
	elseif T < k.back then -- his arms and the sky's wings are one thing: l and r, 0 = down, 1 = up
		local sink = 0.72 * (1 - smooth(span(T, k.sky + 0.04, k.sky + 0.3))) -- first they sink, and the wings with them
		local high, down = smooth(span(T, k.up, k.up + 0.26)) * 0.28, smooth(span(T, k.beat - 0.05, k.beat + 0.1))
		local l = (math.max(sink, 0.72 * smooth(span(T, k.one, k.one + 0.28))) + high) * (1 - down)
		local r = (math.max(sink, 0.72 * smooth(span(T, k.two, k.two + 0.28))) + high) * (1 - down)
		w.lift = { l, r, down }
		local clap = smooth(span(T, k.shut + 0.05, k.back - 0.08)) -- he claps his hands, the book shuts
		local open, a = 1 - clap, 128
		me.Extra = { LArm = V(rad(24 * down * open + 88 * clap), 0, -rad((a * l + 26 * down) * open - 10 * clap)), RArm = V(rad(24 * down * open + 88 * clap), 0, rad((a * r + 26 * down) * open - 10 * clap)),
			Waist = V(-rad(14 * down * open), rad(12 * (l - r)), 0), LLeg = V(rad(26 * down), 0, 0), RLeg = V(rad(-14 * down), 0, 0) }
		float(w, V(0, 0.4 * math.sin(T * 1.7) - 2.4 * high + 3.2 * math.sin(math.pi * span(T, k.beat, k.beat + 0.7)), 0), V(0, 0, 1))
		me.Look = if T < k.one and not w.Short then w.P(-30, 16, 12) elseif T < k.two then w.P(34, 24, 14) elseif T < k.up and k.two > k.one then w.P(-34, 24, 14) elseif T < k.beat then w.P(0, 50, 34) else w.P(0, 2, 40)
	elseif T < k.lie then -- his back to the lens
		float(w, V(0, 0.2 * math.sin(T * 1.8), 0), V(0.1, 0, -1).Unit)
		me.Look = if T > k.lit - 0.3 then w.P(-9, 4, 1) else nil
	elseif T < k.hero then -- he lies on nothing
		float(w, V(0, 0.25 * math.sin(T * 1.6), 0), V(0, 0, 1), CFrame.fromAxisAngle(V(0, 0, 1), rad(5 * math.sin(T * 1.1))) * UP)
		me.Look = if T < k.lie + 0.95 then w.P(-9, 3.4, 3) elseif T < k.stats[2] + 0.3 then w.P(9, 3, 1.6) else w.P(1, 8, 12)
		me.Extra = { LArm = V(rad(8), 0, -rad(16 * smooth(span(T, k.lie + 1.1, k.lie + 1.5)))) }
	else
		me.Feet = w.Space * ABOUT
		me.Look = if T < k.hero + 0.95 then w.star else w.P(-1, 5, 26)
	end
	me.Grounded = T >= k.hero

	-- what stands there
	local seen = if w.Short and T < k.out or T >= k.far and T < k.out then "side" elseif T < k.hide then "nap" elseif T < k.ride then "rock" elseif T < k.kick then "way" elseif T < k.far then "wall" elseif T < k.sky then "frame" elseif T < k.back then "stage" elseif T < k.hero then "bed" else "globe"
	for _, name in { "nap", "rock", "way", "wall", "side", "frame", "stage", "bed", "globe" } do
		w.Show(S[name], seen == name or name == "nap" and seen == "rock")
	end
	local veil = seen == "frame" or seen == "stage" or seen == "bed" or seen == "globe"
	if veil ~= w.veil then
		w.veil = veil
		for _, v in S.veil do
			v.beam.Enabled = veil
		end
	end
	-- the beat throws the small stars past the lens
	local rush = if T >= k.beat and T < k.back then 520 * (1 - (1 - span(T, k.beat, k.beat + 1.1)) ^ 2) else 0
	S.dust[1].CFrame = w.Space * CF(0, 40, rush)
	S.dust[2].CFrame = w.Space * CF(if T < k.far then V(-330, 170, -160) elseif T < k.sky then V(230, 220, -128) else V(60, 20, -260 + rush))

	-- the small star and its tail
	local at, aim, size, shut = guideAt(w, T, p)
	if at then
		local c = w.Space * CFrame.lookAt(at, if (aim - at).Magnitude > 0.05 then aim else at + V(0, 0, 1))
		for _, f in S.face do
			local on = f.only == nil or (f.only == "shut") == (shut == true)
			f.p.Size, f.p.CFrame = f.size * size, if on then c * (f.rel.Rotation + f.rel.Position * size) else AWAY
		end
		w.star, S.tail.Parent.CFrame = c.Position, c
	elseif w.guideOn ~= false then
		for _, f in S.face do
			f.p.CFrame = AWAY
		end
	end
	w.guideOn = at ~= nil
	S.tail.Enabled = at ~= nil and T > 0.1 and not w.Calm
end

-- the two wings of a loose pair, each its own way: { inner flap, inner sweep, outer flap, outer sweep }
local function apart(rig, cf, l, r, scale)
	rig:Pose(cf, l[1], l[2], l[3], l[4], scale)
	local parts, cfs = {}, {}
	for i, e in rig.all do
		if e.p.Name:find("L$") or e.p.Name:find("LGlow") then
			table.insert(parts, e.p)
			table.insert(cfs, rig.cfs[i])
		end
	end
	rig:Pose(cf, r[1], r[2], r[3], r[4], scale)
	workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
end

-- a pair with its colours out, all of it in this one; nil = as it is
local function dull(rig, color)
	if rig.dull ~= color then
		rig.dull = color
		for _, e in rig.all do
			if e.tile then -- the painted colours would hide the part's own
				e.p.TextureID = if color then "" else e.tile
			end
			e.p.Color = if color then (if e.glow then color:Lerp(e.color, 0.2) else color) else e.color
		end
	end
end

-- Weak graphics levels draw nothing beyond 500 studs. A thing drawn nearer along its own ray, and as much smaller, looks the same to the
-- lens: far = how far off it is, the result = the part of that at which it is drawn (what is within 240 studs stays where it is)
local function nearer(far)
	return if far > 240 then (240 + 230 * (far - 240) / (far + 160)) / far else 1
end

local moved, cfs, count = {}, {}, 0
local function put(p, cf)
	count += 1
	moved[count], cfs[count] = p, cf
end

function X.Late(w, film)
	local T, k, me, S = film.T, w.K, w.Me, w.Set
	local s = w.shots[film:Shot()]
	local space = w.Space

	-- the painted sky: turned so that the spot this shot was staged with stands behind it
	local eye, facing = w.eye, CFrame.lookAt(w.eye, w.aim)
	local fwd, right = facing.LookVector, facing.RightVector
	local turn = facing.Rotation * s.eye:Lerp(facing.Rotation, s.Turns or 1):Inverse() * s.sky
	local rx, ry, rz = turn:Inverse():ToOrientation()
	Lighting.FilmSky.SkyboxOrientation = -V(math.deg(rx), math.deg(ry), math.deg(rz))

	-- the pair he came in: folded along his back while he sleeps, its colours out; the bump throws it open
	local worn = T < k.back
	w.old:Show(worn)
	if worn then
		local back = me.Torso.CFrame * w.old.Attach
		if T < k.hide then
			local open = smooth(span(T, k.boop + 0.02, k.boop + 0.2))
			local b = 3 * math.sin(T * 2.1) * (1 - open) + 14 * math.sin(T * 15) * open * span(T, k.boop + 0.2, k.grab)
			dull(w.old, if open < 0.5 then ASLEEP else nil)
			w.old:Pose(back, -62 + 38 * open + b, 26 - 12 * open, -44 + 22 * open + b, 20 - 4 * open)
		else
			local long = T >= k.far and T < k.out
			local fast = if T < k.dive then 9 elseif T < k.sky then 15 else 4.5
			local amp = if T < k.dive then 10 elseif long then 9 elseif T < k.sky then 22 else 6
			w.old:Pose(back, (if long then -30 else -20) + amp * math.sin(T * fast), if long then 34 else 13, -21 + amp * 0.8 * math.sin(T * fast - 0.9), if long then 26 else 15)
		end
	end

	-- the great pair: behind the lines once it is plain what they are, near behind him for the beat, then his own size on his back
	local done = k.A[HOPS + 1]
	local shine = done + 0.12
	if w.veil then
		for _, v in S.veil do
			local n = math.min(1, 460 / (v.mid - eye).Magnitude)
			v.beam.Attachment0.Position, v.beam.Attachment1.Position = eye + (v.mid - eye) * n, eye + (v.to - eye) * n
			v.beam.Width0, v.beam.Width1, v.beam.TextureLength = v.wide * n, v.wide * 0.8 * n, 1500 * n
		end
	end
	local great = T >= shine and T < k.lie
	w.pair:Show(great)
	local scale, root = 36, space * ABOUT
	if great and T < k.sky then
		w.pair:Pose(space * CFrame.new(eye * 0.5) * ABOUT, 2 * math.sin(T * 1.6), 0, 3 * math.sin(T * 1.6 - 0.7), 0, 18) -- half as far, half as big
	elseif great and T < k.back then
		local shut, down = smooth(span(T, k.shut, k.back - 0.04)), w.lift[3]
		local chest = space:PointToObjectSpace(me.Torso.Position)
		scale, root = 12, space * CFrame.new(eye + (chest - eye) * ((eye.Z + 58) / (eye.Z - chest.Z))) * ABOUT -- right behind him, as the lens sees it
		local function side(up) -- 0 = they hang, 0.72 = as he has drawn them, 1 = high, but never across each other
			local f = if up < 0.72 then 42 * (up / 0.72 - 1) else 12 * (up - 0.72) / 0.28
			f = (f * (1 - down) - 46 * down) * (1 - shut)
			return { f, -70 * shut, f * 0.55, -26 * shut }
		end
		apart(w.pair, root, side(w.lift[1]), side(w.lift[2]), scale)
	elseif great then
		local open = smooth(span(T, k.lit - 0.04, k.lit + 0.3))
		scale, root = 1, me.Torso.CFrame * w.pair.Attach
		dull(w.pair, if T < k.lit then UNLIT else nil)
		w.pair:Pose(root, -20 + 10 * open, 4, -16 + 10 * open, 2, 1)
	end
	if great then
		for _, e in w.pair.all do -- they come out of the heart
			local a = if T < k.sky then 1 - smooth(span(T, shine + (if e.outer then 0.2 else 0), shine + (if e.outer then 0.62 else 0.4))) else 0
			a = math.floor(a * 20 + 0.5) / 20
			if a ~= e.a then
				e.a = a
				e.p.Transparency = e.trans + (1 - e.trans) * a
			end
		end
	end

	-- the stars and the cord between them: where each star is (set space) and how big. ink = how strong the lines are: as soon as the
	-- feathers are there they sink into their edges and go out
	count = 0
	local per = 24 / s.Mm -- how high the picture is a stud before the lens
	local where, size, ink = {}, {}, 1
	local last = T >= k.hero
	local again = T >= k.back and T < k.lie and not last -- on his back they light up once more, both wings from the heart
	if T < k.sky then
		local slide = smooth(span(T, done, done + 0.12))
		ink = 1 - smooth(span(T, shine + 0.55, shine + 0.95))
		for i, o in stars do
			local at = o.home:Lerp(o.flat, slide) + (if i == stroke[KICK] then KICK_OUT * (1.3 * (w.dip or 0)) else ZERO)
			local far = (at - eye).Magnitude
			local n = if great then 0.5 else nearer(far)
			where[i] = eye + (at - eye) * n
			size[i] = n * math.max(if o.small then 1.9 else 2.6, (if o.small then 0.009 else 0.013) * per * far) * (if o.small then ink else 0.6 + 0.4 * ink)
		end
	else
		local real = T >= k.lie and not last and me.Wings
		ink = if last then 1 elseif again then 1 - smooth(span(T, k.lit + 0.02, k.lit + 0.4)) else 0
		if last then
			scale, root = 6, space * CF(0, 9 + 0.3 * math.sin(T * 1.3), -62) * ABOUT
		elseif real then
			local r = real.PrimaryPart or real:FindFirstChild("Root")
			scale, root = 1, if r then r.CFrame else me.Torso.CFrame * w.pair.Attach
		end
		for i, o in stars do
			local at = (o.at + V(0, 0, if again then 0.7 else -0.6)) * scale -- before the feathers, on the side the lens is
			local e = o.piece and not last and w.piece[o.piece]
			local p = e and (if real then real:FindFirstChild(o.piece, true) else e.p)
			where[i] = space:PointToObjectSpace(if p then p.CFrame * (if real then e.rel0 else e.rel):PointToObjectSpace(at) else root * at)
			size[i] = scale * (if last then (if o.small then 0.13 else 0.2) elseif o.small then 0.22 * ink else 0.17 + 0.13 * ink)
		end
	end
	local D = w.pin(T)
	local function since(i)
		return if again then T - (k.back + (k.lit - k.back) * (stars[i].step + 0.6) / N) else D - w.first[i]
	end
	local function glow(i, at, wide)
		local g = S.glow[i]
		if wide > 0.05 then
			g.a.Position, g.b.Position = at - right * (wide / 2), at + right * (wide / 2)
			g.beam.Width0, g.beam.Width1 = wide, wide
		end
		g.beam.Enabled = wide > 0.05
	end
	local hidden = T < k.ride
	for i in stars do
		local two, t = S.star[i], since(i)
		local on = t >= 0
		local r = size[i] * (if not on then 0.7 elseif T < k.sky or again then 1 + 0.7 * math.exp(-6 * t) else 1)
		if i == N + 1 and T > k.lie + 1.4 and not last then -- the one he touches
			r *= 1 + 1.6 * math.exp(-5 * (T - k.lie - 1.4))
		end
		local gone = hidden or r < 0.03
		local show, rest = if on then two.lit else two.dim, if on then two.dim else two.lit
		if not gone and math.abs(show.Size.Y / S.size.Y - r) > 0.02 * r then
			show.Size = S.size * r
		end
		put(show, if gone then AWAY else space * CFrame.lookAt(where[i], eye) * ANG(0, 0, 0.25 * math.sin(T * 1.4 + i)))
		put(rest, AWAY)
		glow(i, where[i], if on and not gone then 3.4 * r else 0)
	end
	-- the end of the cord is a light in his hand; from afar he is that light himself
	local body = space:PointToObjectSpace(me.Root.Position)
	local off = (body - eye).Magnitude
	local hand = space:PointToObjectSpace(w.hand.CFrame * V(0, -0.6, 0)):Lerp(body, span(off, 60, 120))
	local n = if great and T < k.sky then 0.5 else nearer(off)
	hand = eye + (hand - eye) * n
	local bead = S.star[#stars + 1].lit
	if T < k.sky and not hidden then
		local r = n * math.max(0.48, 0.017 * per * off) * (if T > done then 1 + 1.1 * math.exp(-4 * (T - done)) else 1)
		bead.Size = S.size * r
		put(bead, space * CFrame.lookAt(hand, eye) * ANG(0, 0, T * 1.5))
		glow(#stars + 1, hand, 4 * r)
	else
		put(bead, AWAY)
		glow(#stars + 1, hand, 0)
	end
	local A = k.A
	for i = 1, HOPS do
		local l, a, b = S.line[i], stroke[i], stroke[i + 1]
		local from, to, on = where[a], where[b], ink > 0.02 and not hidden
		if again then
			on = on and since(a) >= 0 and since(b) >= 0
		elseif T < k.sky then
			on = on and D > (if i == KICK and k.push > 0 then k.push else A[i])
			if D < A[i + 1] then
				to = hand
			elseif A[i + 1] - A[i] > 0.05 and D < A[i + 1] + 0.08 then
				to = hand:Lerp(to, span(D, A[i + 1], A[i + 1] + 0.08))
			end
		end
		-- what lies behind the lens is cut off. Each end is as wide as its distance asks for: the cord looks the same near and far, never a
		-- board before the lens
		local da, db = (from - eye):Dot(fwd) + 3, (to - eye):Dot(fwd) + 3
		if da < 0 and db > 0 then
			from = from:Lerp(to, da / (da - db))
		elseif db < 0 and da > 0 then
			to = to:Lerp(from, db / (db - da))
		end
		local d = to - from
		local len = d.Magnitude
		on = on and len > 0.1 and (da > 0 or db > 0)
		if on then
			local near = (from + d * math.clamp((eye - from):Dot(d) / (len * len), 0, 1) - eye).Magnitude
			local thick = (0.03 + 0.0042 * per * near) * ink
			local want = V(len, thick, thick)
			if (l.bar.Size - want).Magnitude > 0.05 * math.max(thick, len * 0.02) then
				l.bar.Size = want
			end
			l.a.Position, l.b.Position = from, to
			l.beam.Width0, l.beam.Width1 = (0.2 + 0.03 * per * (from - eye).Magnitude) * ink, (0.2 + 0.03 * per * (to - eye).Magnitude) * ink
			put(l.bar, space * CFrame.lookAt((from + to) / 2, to) * ANG(0, math.pi / 2, 0))
		else
			put(l.bar, AWAY)
		end
		l.beam.Enabled = on
	end
	-- three stars leave the wings, swell, and are the stats
	local cam = workspace.CurrentCamera
	for i = 1, 3 do
		local p, t = S.star[#stars + 1 + i].lit, k.stats[i]
		local u = span(T, t - 0.5, t + 0.05)
		if u > 0 and u < 1 then
			local from = space * where[({ 6, N + 1, 4 })[i]]
			local ray = cam:ViewportPointToRay(CARD[i].X.Scale * cam.ViewportSize.X, CARD[i].Y.Scale * cam.ViewportSize.Y, 12)
			p.Size = S.size * (0.2 + 1.3 * u * u)
			local e = smooth(u)
			local at = from:Lerp(ray.Origin, e) + cam.CFrame.UpVector * (2.2 * math.sin(math.pi * e))
			put(p, CFrame.lookAt(at, cam.CFrame.Position) * ANG(0, 0, 5 * u))
		else
			put(p, AWAY)
		end
	end
	for i = count + 1, #moved do
		moved[i], cfs[i] = nil, nil
	end
	workspace:BulkMoveTo(moved, cfs, Enum.BulkMoveMode.FireCFrameChanged)

	-- light on him: a cool one from the lens's side; a golden one, first the small star's own, then what he pulls along; later the pink of
	-- the sky behind him
	local to = (eye - body).Unit
	S.key.Parent.Position, S.key.Color = space * (body + to * 13 + V(-6, 9, 0)), rgb(226, 214, 255)
	local face = T >= k.ride and T < k.kick or T >= k.far and T < k.out -- the small star is beside his face and lights it, but not his pale wings
	S.key.Brightness = if face then 1 elseif T < k.back then 2 elseif T < k.lie then 0.3 + 1.1 * smooth(span(T, k.lit - 0.05, k.lit + 0.15)) elseif T < k.hero then 1.3 else 0.8
	local gold = T < k.sky
	S.rim.Parent.Position = if hidden then w.star elseif face then w.star:Lerp(me.Head.Position, 0.45) + to * 1.2 elseif gold then space * (hand + to * 1.6 + UP * 0.6) else space * (body - to * 7 + V(5, 4, 0))
	S.rim.Color, S.rim.Range, S.rim.Brightness = if gold then GOLD else rgb(255, 150, 240), if face then 7.5 elseif gold then 16 else 40, if face then (if T < k.kick then 2.4 else 4) elseif gold then 2.6 elseif again then 0.5 else 1.4
end

------------------------------------------------------------------------------------------------------------ the doors

function X.Stand(w, char)
	local me, back = w.Me, char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso")
	if me.held then
		me:Vanish(me.held)
	end
	if back then
		w.old:Pose(back.CFrame * w.old.Attach, -20, 13, -21, 15)
	end
end
function X.Door(w)
	w.Me:ShowWings(false)
	w.old:Pose(w.Me.Torso.CFrame * w.old.Attach, -20, 13, -21, 15)
end

function X.Clean(w)
	w.old.Model:Destroy()
	w.pair.Model:Destroy()
	w.Set.tail.Enabled = false
	w.deck.hide()
end

return X
