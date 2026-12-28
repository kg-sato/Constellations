--!nocheck
-- Cine/SetsRavens (2026-12-23; anew 2026-12-27 on Cine/WingStage; docs/SET_FILMS.md "10 Void Raven", models: tools/art/wing_sets_ravens.py):
-- "The black sun". One place, a road between dead trees in pale mist, at its end a broken arch and a black sun as high as a tower. He steps out of
-- the mist; the ravens on the boughs turn after him. One with a tuft sits on a stump and holds a black feather out to him. He takes it, all ravens
-- fly up and circle the sun, and its ring begins to burn. The first of them fly into his back and become his wings; one beat, and he hangs before it.
-- Everything is worked out from the film's own second, so a skip and the short cut find every bird where it belongs.
local Lighting = game:GetService("Lighting")
local Flight = script.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))
local WingStage = require(script.Parent:WaitForChild("WingStage"))

local TX = FXKit.T
local V, CF, ANG, rad, sin, cos = Vector3.new, CFrame.new, CFrame.Angles, math.rad, math.sin, math.cos
local smooth, span = Sets.Smooth, Sets.Span
local rgb = Color3.fromRGB
local WHITE, UP, ZERO = Color3.new(1, 1, 1), Vector3.yAxis, Vector3.zero
local MIST, DUSK, INK, BLACK, MAGENTA, RING = rgb(228, 217, 230), rgb(196, 170, 214), rgb(30, 24, 46), rgb(6, 4, 12), rgb(240, 96, 255), rgb(255, 104, 226)

WingStage.Poses({
	ravStepA = { Waist = { -6, 6 }, Neck = { 6, -14 }, LArm = { 8, 0, -30 }, RArm = { 22, 0, 26 }, LElbow = { 44 }, RElbow = { 50 }, LLeg = { 30, 0, -4 }, RLeg = { -20, 0, 4 }, LKnee = { -20 }, RKnee = { -24 } },
	ravStepB = { Waist = { -6, -6 }, Neck = { 6, 16 }, LArm = { 22, 0, -26 }, RArm = { 8, 0, 30 }, LElbow = { 50 }, RElbow = { 44 }, LLeg = { -20, 0, -4 }, RLeg = { 30, 0, 4 }, LKnee = { -24 }, RKnee = { -20 } },
	ravStop = { RootDrop = 0.04, Waist = { 2, 10 }, Neck = { 4, 22 }, LArm = { 10, 0, -36 }, RArm = { 4, 0, 34 }, LElbow = { 46 }, RElbow = { 40 }, LLeg = { -12, 0, -7 }, RLeg = { 12, 0, 7 }, LKnee = { -10 }, RKnee = { -18 } },
	ravOut = { Waist = { 4, 16 }, Neck = { 2, -18 }, LArm = { -20, 0, -26 }, RArm = { 88, 0, 12 }, LElbow = { 30 }, RElbow = { 8 }, LLeg = { 14, 0, -8 }, RLeg = { -14, 0, 8 }, LKnee = { -16 }, RKnee = { -10 } },
	ravOwn = { Waist = { 2, -8 }, Neck = { 2, 12, 8 }, LArm = { 6, 0, -30 }, RArm = { 62, 0, 40 }, LElbow = { 34 }, RElbow = { 64 }, LLeg = { 4, 0, -9 }, RLeg = { -4, 0, 9 }, LKnee = { -8 }, RKnee = { -8 } },
	ravHang = { Waist = { 22 }, Neck = { 12 }, LArm = { -34, 0, -66 }, RArm = { -34, 0, 66 }, LElbow = { 10 }, RElbow = { 10 }, LLeg = { -10, 0, -5 }, RLeg = { 26, 0, 5 }, LKnee = { -22 }, RKnee = { -70 } },
})

------------------------------------------------------------------------------------------------------------ the ravens

local list, cfs, many = {}, {}, 0 -- all that moves in a frame goes there in one call
local function put(p, cf)
	many += 1
	list[many], cfs[many] = p, cf
end
local function flush()
	for i = many + 1, #list do
		list[i], cfs[i] = nil, nil
	end
	workspace:BulkMoveTo(list, cfs, Enum.BulkMoveMode.FireCFrameChanged)
	many = 0
end

local function piece(m, key)
	local p = m:FindFirstChild(if key then m.Name .. "_" .. key else m.Name, true)
	p.CastShadow = false
	return { p = p, size = p.Size, rel = m:GetPivot():ToObjectSpace(p.CFrame) }
end

local SPREAD, SHUT = V(1, 1, 1), V(0.8, 1, 0.55) -- a wing against the flank is a fan that has closed
local FOLD = { L = CFrame.fromMatrix(V(-0.36, 0.2, -0.15), V(0, 0.12, -0.993), V(-1, 0, 0), V(0, 0.993, 0.12)), R = CFrame.fromMatrix(V(0.36, 0.2, -0.15), V(0, -0.12, 0.993), V(1, 0, 0), V(0, 0.993, 0.12)) }

local function raven(m, joint, neck)
	local b = { body = piece(m), eye = piece(m, "GlowEye"), L = piece(m, "WingL"), R = piece(m, "WingR"), neck = neck }
	b.L.joint, b.R.joint = V(-joint.X, joint.Y, joint.Z), joint
	if neck then
		b.head, b.legs = piece(m, "Head"), piece(m, "Legs")
	end
	b.eye.p.Color = MAGENTA
	return b
end

local GLARE = 1.9 -- how much larger than life the eyes shine: far ravens need it
-- cf = its middle (world), k = its size, flap and sweep = its wings in radians, shut = how far they lie against it, eye = how far its eyes are open (0..1),
-- head = how the head of the one that has one is turned
local function pose(b, cf, k, flap, sweep, shut, eye, head)
	local tight = shut > 0.5
	k, eye = math.max(math.floor(k * 10 + 0.5) / 10, 0.1), math.floor(eye * 4 + 0.5) / 4
	if k ~= b.k or tight ~= b.tight or eye ~= b.open then
		b.k, b.tight, b.open = k, tight, eye
		b.body.p.Size, b.body.at = b.body.size * k, b.body.rel.Rotation + b.body.rel.Position * k
		local f = if tight then SHUT else SPREAD
		for _, g in { b.L, b.R } do
			g.p.Size, g.at = g.size * f * k, g.rel.Rotation + (g.rel.Position - g.joint) * f * k
		end
		local hinge = b.neck or ZERO
		b.eye.p.Size, b.eye.p.Transparency = b.eye.size * V(k, k * math.max(eye, 0.05), k) * (if b.head then 1 else GLARE), if eye > 0 then 0 else 1
		b.eye.at = b.eye.rel.Rotation + (b.eye.rel.Position - hinge) * k
		if b.head then
			b.head.p.Size, b.head.at = b.head.size * k, b.head.rel.Rotation + (b.head.rel.Position - hinge) * k
			b.legs.p.Size, b.legs.at, b.legs.p.Transparency = b.legs.size * k, b.legs.rel.Rotation + b.legs.rel.Position * k, 0
		end
	end
	put(b.body.p, cf * b.body.at)
	for key, s in { L = -1, R = 1 } do
		local g = b[key]
		local turn = CF(g.joint) * ANG(0, -s * sweep, 0) * ANG(0, 0, s * flap)
		if shut > 0 then
			turn = turn:Lerp(FOLD[key], shut)
		end
		put(g.p, cf * (turn.Rotation + turn.Position * k) * g.at)
	end
	if b.head then
		local at = cf * CF(b.neck * k) * (head or CFrame.identity)
		put(b.head.p, at * b.head.at)
		put(b.eye.p, at * b.eye.at)
		put(b.legs.p, cf * b.legs.at)
		b.beak = at * V(0, 0.02 * k, -1.62 * k)
	else
		put(b.eye.p, cf * b.eye.at)
	end
end

-- a curve through four points: where, and which way it goes
local function curve(a, b, c, d, u)
	local v = 1 - u
	return a * (v * v * v) + b * (3 * v * v * u) + c * (3 * v * u * u) + d * (u * u * u), (b - a) * (v * v) + (c - b) * (2 * v * u) + (d - c) * (u * u)
end

local function along(at, dir, up)
	dir = if dir.Magnitude > 1e-3 then dir.Unit else -Vector3.zAxis
	return CFrame.lookAlong(at, dir, if math.abs(dir:Dot(up or UP)) > 0.98 then Vector3.zAxis else up or UP)
end

------------------------------------------------------------------------------------------------------------ the place

-- set space: he comes from +Z, the sun stands at -Z
local STAND = V(0, 0, -14) -- here he takes the feather, and here it finds him
local STUMP = V(3.4, 0, -18.4) -- the raven with the tuft sits on it
local ARCH, SUN, BIG = V(-16.5, 0, -40), V(0, 38, -98), 3.2 -- its half arch hangs over the road; the sun, and how many times its model's 10 studs
local TREES = { -- x, z, kind, size, turned. The first four stand by the road, and ravens sit in them
	{ -20, 26, "A", 1, 40 }, { 25, 8, "A", 1, 200 }, { -25, -8, "A", 1.1, 100 }, { 30, -28, "A", 1.1, 250 }, { 22, 38, "B", 1.1, 120 }, { -25, 6, "B", 1.2, 0 }, { 34, -4, "B", 1.3, 200 }, { -38, -24, "A", 1.2, 300 }, { 44, -46, "A", 1.3, 80 },
	{ -58, -58, "B", 1.4, 90 }, { 62, -70, "B", 1.4, 330 }, { -22, 62, "A", 1.2, 160 }, { 24, 66, "B", 1.3, 10 }, { 4, 88, "A", 1.4, 250 }, { -48, 40, "B", 1.3, 200 }, { 50, 34, "A", 1.2, 30 },
}
local CROWNS = { { 11.8, 17.8, 0.3 }, { -4.8, 21.1, 6.2 }, { 8.2, 26.9, 5.2 }, { -3.8, 29.5, -1.4 }, { 7, 32.9, -0.9 }, { -0.4, 35.2, 3.7 } } -- the boughs of the tall tree, in its own space
local WALL = { { 12.2, 17.6 }, { -1.5, 17.6 }, { 5.5, 28.4 }, { -7.4, 17.6 }, { 1.9, 25.2 }, { 9.1, 25.2 }, { -13.4, 17.6 }, { 0.75, 22.6 }, { -19.4, 17.6 }, { 10.25, 22.6 }, { -25.4, 17.6 }, { -31, 17.6 } } -- and those on the wall, in the wall's

local PALE = { ClockTime = 12.6, Brightness = 1.5, ExposureCompensation = 0, FogEnd = 9000, Ambient = rgb(126, 117, 146), OutdoorAmbient = rgb(172, 164, 194), AtmosphereDensity = 0.22, AtmosphereColor = rgb(226, 214, 231), AtmosphereDecay = rgb(158, 142, 178) }
local BURN = { Brightness = 1.3, AtmosphereDensity = 0.16, Ambient = rgb(126, 100, 148), OutdoorAmbient = rgb(166, 138, 192) }

local function Build(w)
	local S = { birds = {}, perch = {}, r = {}, q = {} }
	local rng = Random.new(10)
	S.sky = piece(w.Prop("RavensSky", CF()), "GlowSky").p
	S.sky.Material, S.sky.Color = Enum.Material.SmoothPlastic, MIST
	w.Prop("RavensGround", CF())
	for i, t in TREES do
		local at = CF(t[1], if i > 4 then -1 else 0, t[2]) * ANG(0, rad(t[5]), 0)
		Sets.Paint(Sets.Parts(w.Prop("RavensTree" .. t[3], at, t[4]), "Tint"), rgb(50, 42, 68):Lerp(MIST, 1 - math.exp(-(V(t[1], 0, t[2]).Magnitude / 78) ^ 1.4))) -- the farther away, the paler
		for _, p in if i <= 4 then CROWNS else {} do
			table.insert(S.perch, at * (V(p[1], p[2], p[3]) * t[4]))
		end
	end
	w.Prop("RavensArcade", CF(ARCH))
	w.Prop("RavensPillar", CF(STUMP) * ANG(0, rad(30), 0), 0.34)
	for i, p in WALL do -- between those in the trees: a phone has every second one
		table.insert(S.perch, 2 * i, ARCH + V(p[1], p[2], 0))
	end
	for i, z in { 60, -66 } do -- block clouds that crawl over the ground: he comes out of the first
		local e = w.Emitter(CF(0, if i == 1 then 6 else 2, z), V(if i == 1 then 60 else 130, if i == 1 then 12 else 3, 8), { tex = TX.dust, life = NumberRange.new(6, 9), size = FXKit.seq({ 8, 13 }), alpha = FXKit.fade(0.4, 0.15, 0.7), color = ColorSequence.new(MIST:Lerp(WHITE, 0.3)), rate = 4,
			speed = NumberRange.new(0.3, 1), accel = V(0.3, 0, 0), spin = NumberRange.new(-4, 4), rot = NumberRange.new(-12, 12), light = 0 })
		e.Enabled = true
		e:Emit(20)
	end
	for _, b in { { 6, 112, 34, 6, 0.5 }, { 12, 128, 70, 9, 0.8 } } do
		w.Band({ At = V(0, b[1], 0), R = b[2], H = b[3], Tex = TX.beamSoft, Speed = b[4], Glow = 0 }).Set(MIST:Lerp(WHITE, 0.25), b[5])
	end

	local shape = w.Prop("RavensRaven", CF(0, -400, 0))
	for i = 1, if FXKit.DeviceScale < 1 then #S.perch // 2 else #S.perch do
		S.birds[i] = raven(if i == 1 then shape else w.Prop("RavensRaven", CF(0, -400, 0)), V(0.28, 0.16, -0.05))
		S.r[i], S.q[i] = rng:NextNumber(), rng:NextNumber()
	end
	S.thief = raven(w.Prop("RavensThief", CF(0, -400, 0)), V(0.34, 0.2, -0.05), V(0, 0.1, -0.62))

	local sun = w.Prop("RavensSun", CF(SUN), BIG)
	Sets.Parts(sun, "Disc")[1]:Destroy() -- quite black: a black suit was lost before it
	local disc = Instance.new("Part")
	disc.Anchored, disc.CanCollide, disc.CanTouch, disc.CanQuery, disc.CastShadow = true, false, false, false, false
	disc.Shape, disc.Material, disc.Color = Enum.PartType.Cylinder, Enum.Material.Neon, rgb(46, 28, 76)
	disc.Size, disc.CFrame, disc.Parent = V(1.6, 19.8 * BIG, 19.8 * BIG), w.Space * CF(SUN) * ANG(0, rad(90), 0), w.Folder
	S.ring = Sets.Parts(sun, "GlowRing")[1]
	S.ringAt = S.ring.CFrame
	S.halo = w.Flow({ From = SUN - V(64, 0, 2), To = SUN + V(64, 0, -2), Side = UP, W0 = 128, Speed = 0, Tile = 128, Alpha = 1, Tex = TX.glow })
	S.halo.Color = ColorSequence.new(rgb(255, 150, 240))

	S.feather = { box = {} } -- a quill that shines, and five pairs of black barbs
	local function part(size, cf, color)
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.Material, p.Color, p.Size, p.Parent = if color == MAGENTA then Enum.Material.Neon else Enum.Material.SmoothPlastic, color, size, w.Folder
		table.insert(S.feather.box, p)
		table.insert(S.feather, { p, cf })
	end
	part(V(0.13, 2.9, 0.13), CF(0, 1.45, 0), MAGENTA)
	for i = 0, 4 do
		for s = -1, 1, 2 do
			part(V(0.4, 0.95 - 0.11 * i, 0.1), CF(0.26 * s, 1.05 + 0.4 * i, 0) * ANG(0, 0, rad(-26 * s)), if i % 2 == 0 then INK else rgb(58, 42, 92))
		end
	end
	S.key = w.Light(16)
	S.key.Color = MAGENTA
	return S
end

-- one of them: on its bough until all fly up, then round the sun; the first ten go on into his back. seat = how it sits, dive = its turn to do that
local function fly(w, K, T, P, i, r, q, dive)
	local off = K.answer + 0.4 * r
	local beat = 0.75 * sin(T * (15 + 4 * r) + i * 2.4)
	local function round(t)
		local a, wide = i * 2.39996 + 0.7 * (t - K.answer), 10 * BIG * (1.05 + 0.42 * q)
		return SUN + V(cos(a) * wide, sin(a) * wide, 10 + 12 * r), V(-sin(a), cos(a), 0)
	end
	if dive and T > dive then
		local s = (T - dive) / 0.62
		if s >= 1 then
			return nil
		end
		local from, way = round(dive)
		local back = w.Space:PointToObjectSpace(w.Me.Torso.CFrame * V(if i % 2 == 0 then 2 else -2, 0.6, 1.2))
		local at, dir = curve(from, from + way * 14 + V(0, 0, 12), back + V(if i % 2 == 0 then 16 else -16, 10, -26), back, s)
		return along(at, dir), 2.2 - 1.5 * s, beat, 0.3 + 0.5 * s, 0, 1
	end
	local at, way = round(T)
	local s = span(T, off, off + 1.15)
	if s < 1 then
		local dir
		at, dir = curve(P, P + V(0, 12, 5), at * V(0.6, 0.8, 0.5) + V(0, 6, 0), at, s ^ 1.3)
		way = dir.Unit:Lerp(way, smooth(span(s, 0.7, 1)))
	end
	return along(at, way), 1.35 + 0.95 * smooth(s), beat, 0.15, 1 - smooth(span(s, 0, 0.12)), 1
end

return WingStage.New({
	Slot = "Ravens", Tier = 10, Build = Build,
	Sky = 1, -- never seen, the mist hides it; it gives far things their tint, and the violet one of this section made the mist purple
	Light = PALE, Haze = MIST, Cloud = MIST:Lerp(WHITE, 0.3), Grade = { Tint = rgb(250, 246, 255), Contrast = 0.1, Saturation = -0.05, In = 0 },
	Bed = "BedRavens", Cue = "CueRavens", Dust = MIST,
	Arrive = function(u)
		return CF(0, 0, 54 - 26 * (1 - (1 - u) ^ 1.6))
	end,
	Walk = { V(0, 0, 28), V(0, 0, 11) }, WalkStep = 0.26,
	Touch = CF(STAND), Floor = STAND, Hang = V(0, 25, -12), Leap = 0,
	Pose = { arrive = "ravStepA", land = "ravStop", walkA = "ravStepA", walkB = "ravStepB", reach = "ravOut", mine = "ravOwn", hang = "ravHang" },
	Sound = { land = "ShadowStep", grab = "EyeOpen", answer = "RavenFlock", grow = "FeatherFlutter" },
	Shots = function(w)
		return {
			arrive = { Cam = { V(7.5, 3, 11), V(5.6, 3.5, 14) }, Look = { V(0, 4.8, 44), V(0, 4.2, 30) }, Mm = { 26, 30 }, Hand = 0.2 },
			cross = { Cam = { V(6.4, 9, 51), V(4.8, 7.4, 44) }, Look = { V(0, 14.5, -34), V(0, 14.5, -34) }, Mm = { 19, 21 }, Hand = 0.1 },
			touch = { Cam = { V(-4.8, 4.4, -28), V(-4.2, 4.7, -26.8) }, Look = { V(1, 4.9, -14), V(1, 5.1, -14) }, Mm = { 22, 25 }, Hand = 0.12 },
			answer = { Cam = { V(-9, 2.4, 6), V(-7, 3.4, 12) }, Look = { V(0, 24, -58), V(0, 23, -58) }, Mm = { 18, 20 }, Hand = 0.3 },
			grow = { Cam = { V(-6, 2.6, 1), V(-1.6, 3.6, 5) }, Look = { V(0, 5.4, -14), V(0, 6.8, -14) }, Mm = { 25, 20 }, Hand = 0.12 },
			hero = { Cam = { V(0.4, 21, 13), V(0, 24.5, 16) }, Look = WingStage.Beat(w, V(-5.6, 14.5, -14), V(-6.9, 27.5, -12)), Mm = { 24, 26 }, Hand = 0.1, Ease = "Out" },
		}
	end,
	Grow = {
		From = { V(-20, 30, -60), V(20, 32, -60), V(-13, 14, -40), V(13, 16, -40) }, Colors = { INK, BLACK, MAGENTA }, Tint = BLACK,
		Swell = function(u) -- feather upon feather, never quite at rest
			return 0.22 + 0.78 * smooth(u) + 0.04 * sin(u * 40) * (1 - u)
		end,
	},
	Cues = function(w, K, cue, sound, pose)
		for i = 0, 3 do
			pose(0.1 + 0.25 * i, if i % 2 == 0 then "ravStepB" else "ravStepA", 0.22)
		end
		cue(0, { Do = function() -- without the light a sky throws on things: black stays black
			w.env = { Lighting.EnvironmentDiffuseScale, Lighting.EnvironmentSpecularScale }
			Lighting.EnvironmentDiffuseScale, Lighting.EnvironmentSpecularScale = 0, 0
		end })
		sound(K.cross + 0.35, "RavenCaw", { Volume = 0.6, Pitch = 0.9 })
		sound(K.touch + 0.2, "RavenCaw", { Volume = 0.5, Pitch = 1.2 })
		cue(K.answer, { Do = function()
			Sets.Look({ Light = BURN }, 1.2)
			w.FX.Burst("RavensUp", function()
				return FXKit.layers(Sets.Flutter(TX.feather, 14, 0.8, 26, INK))
			end, CF(w.P(0, 6, -16)), INK, 1)
		end })
		sound(K.answer + 0.15, "FireWings", { Volume = 0.4, Pitch = 0.8 })
	end,
	Step = function(w, T, K)
		local S, me = w.Set, w.Me
		local he = w.Space:PointToObjectSpace(me.Feet.Position)
		me.Look = if T >= K.cross and T < K.touch then w.P(24 * sin((T - K.cross) * 5), 22, -20) else nil
		-- those on the boughs: one after another turns after him
		for i, b in S.birds do
			local P, r, q = S.perch[i], S.r[i], S.q[i]
			if T < K.answer + 0.4 * r then
				local seen = smooth(span(T, K.cross + 0.1 + 0.9 * q, K.cross + 0.4 + 0.9 * q))
				pose(b, w.Space * along(P + UP * 0.6, (he - P) * V(1, 0, 1)) * ANG(0, (1 - seen) * (0.9 + 1.4 * r) * (if i % 2 == 0 then 1 else -1), 0) * ANG(0.28, 0, 0), 1.35, 0, 0, 1, seen)
			else
				local cf, k, flap, sweep, shut, eye = fly(w, K, T, P, i, r, q, if i <= 10 then K.grow - 0.35 + 0.12 * i else nil)
				pose(b, w.Space * (cf or CF(0, -400, 0)), k or 1, flap or 0, sweep or 0, shut or 0, eye or 0)
			end
		end
		-- the one with the feather: it bows and holds it out; when he has it, it goes with the others
		local seat = STUMP + V(0, 15 * 0.34 + 1.15, 0)
		if T < K.answer then
			local bow = smooth(span(T, K.touch + 0.05, K.touch + 0.45)) * (1 - smooth(span(T, K.grab + 0.1, K.grab + 0.35)))
			pose(S.thief, w.Space * along(seat, (STAND - seat) * V(1, 0, 1)) * ANG(0.55 - 0.55 * bow, 0, 0), 1.4, 0, 0, 1, 1, ANG(-0.45 + 0.2 * bow, 0.2 * sin(T * 2.4) * (1 - bow), 0))
		else
			local cf, k, flap, sweep, shut, eye = fly(w, K, T, seat, 0, 0, 0.3, nil)
			pose(S.thief, w.Space * cf, k * 1.1, flap, sweep, shut, eye)
		end
		flush()
		-- the sun
		local on = smooth(span(T, K.answer, K.answer + 1.1))
		S.ring.Color = INK:Lerp(RING, on)
		S.ring.CFrame = S.ringAt * ANG(0, 0, 0.12 * T)
		S.halo.Transparency = NumberSequence.new(1 - 0.6 * on)
		S.sky.Color = MIST:Lerp(DUSK, on)
	end,
	Late = function(w, T, K) -- the feather: in the beak; in his hand; it goes into his wings
		local S, me = w.Set, w.Me
		local cf = CF(S.thief.beak - UP * 2.5) * w.Space.Rotation * ANG(0, rad(-30), rad(8))
		if T >= K.grab then
			local u = smooth(span(T, K.grab, K.grab + 0.12))
			cf = cf:Lerp(CF(me.Hand.CFrame * V(0, if me.Hand.Name == "Right Arm" then -1 else -0.2, 0)) * me.Torso.CFrame.Rotation * ANG(0, 0, rad(-10)) * CF(0, -0.35, 0), u)
		end
		w.Show(S.feather.box, T < K.grow + 0.3)
		for _, e in ipairs(S.feather) do
			e[1].CFrame = cf * e[2]
		end
		S.key.Parent.CFrame, S.key.Brightness = cf * CF(0, 1.5, -1), if T >= K.touch and T < K.grow + 0.3 then 0.8 else 0
	end,
	Clean = function(w)
		if w.env then
			Lighting.EnvironmentDiffuseScale, Lighting.EnvironmentSpecularScale = w.env[1], w.env[2]
		end
	end,
})
