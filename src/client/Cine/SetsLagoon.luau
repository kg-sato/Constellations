--!nocheck
-- Cine/SetsLagoon (2026-12-25, docs/SET_FILMS.md "15 Starsea"): "The catch", a comedy. Still, wide pictures whose lens stands half in the water: he sits in
-- a round boat and nothing bites, while something large goes by behind his back. A tug; he bends over the edge, and two eyes as large as plates look back.
-- He nods politely. Then the boat shoots off without him and he goes after it on its rope: on his seat, on his belly, on his feet, round the palm, through
-- a shoal that looks at him. The line goes slack. He stands on the water, looks down, understands, and falls in. Below, a huge round old fish in his hat
-- gives him back his rod, and a pearl; it folds its veils round him like a curtain, and when they open they are his wings. Three strokes, each with a ring
-- of bubbles and a stat; out of the sea under a rainbow; and he sits in his boat again, soaked, and a small fish jumps into his lap.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local WingsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WingsConfig"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local X = { Slot = "Lagoon", Once = true }
local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, rad = Vector3.new, CFrame.new, CFrame.Angles, math.rad
local smooth, span = Sets.Smooth, Sets.Span
local rgb = Color3.fromRGB
local UP = Vector3.yAxis
local FOAM, AQUA, TEAL, CREAM, STAR = rgb(236, 255, 255), rgb(150, 244, 240), rgb(40, 176, 204), rgb(255, 238, 180), rgb(190, 236, 255)

do -- this film's own poses, in degrees
	local function D(x, y, z)
		return V(rad(x), rad(y or 0), rad(z or 0))
	end
	for name, p in {
		-- nothing bites: his cheek on his fist, the other hand on the rod
		lagBored = { RootDrop = V(1), Waist = D(-18, 6, 8), Neck = D(-2, -4, -20), LArm = D(70, 0, -8), RArm = D(58, 0, 12), LElbow = D(112), RElbow = D(20), LLeg = D(100, 0, -14), RLeg = D(94, 0, 14), LKnee = D(-84), RKnee = D(-70) },
		lagSigh = { RootDrop = V(1), Waist = D(-24, 6, 8), Neck = D(-14, -4, -20), LArm = D(74, 0, -8), RArm = D(62, 0, 12), LElbow = D(110), RElbow = D(18), LLeg = D(100, 0, -14), RLeg = D(94, 0, 14), LKnee = D(-84), RKnee = D(-70) },
		lagSitUp = { RootDrop = V(1), Waist = D(8, -6), Neck = D(8, 10), LArm = D(38, 0, -44), RArm = D(72, 0, 10), LElbow = D(20), RElbow = D(12), LLeg = D(96, 0, -12), RLeg = D(92, 0, 14), LKnee = D(-80), RKnee = D(-66) },
		-- on his knees, over the edge; the nod; and slowly back again
		lagLean = { RootDrop = V(0.5), Root = D(-34), Waist = D(-34, 0, 4), Neck = D(4), LArm = D(72, 0, -36), RArm = D(72, 0, 34), LElbow = D(16), RElbow = D(16), LLeg = D(38, 0, -10), RLeg = D(30, 0, 10), LKnee = D(-96), RKnee = D(-92) },
		lagNod = { RootDrop = V(0.5), Root = D(-34), Waist = D(-38, 0, 4), Neck = D(-34), LArm = D(72, 0, -36), RArm = D(72, 0, 34), LElbow = D(16), RElbow = D(16), LLeg = D(38, 0, -10), RLeg = D(30, 0, 10), LKnee = D(-96), RKnee = D(-92) },
		lagBack = { RootDrop = V(0.5), Root = D(2), Waist = D(8, 0, -4), Neck = D(6), LArm = D(38, 0, -34), RArm = D(38, 0, 34), LElbow = D(36), RElbow = D(36), LLeg = D(2, 0, -10), RLeg = D(-4, 0, 10), LKnee = D(-96), RKnee = D(-92) },
		-- on the rope: on his seat, on his belly, on his feet
		lagSeat = { RootDrop = V(1), Root = D(18), Waist = D(-14), Neck = D(8), LArm = D(94, 0, 10), RArm = D(94, 0, -10), LElbow = D(8), RElbow = D(8), LLeg = D(110, 0, -20), RLeg = D(98, 0, 22), LKnee = D(-12), RKnee = D(-18) },
		lagBelly = { RootDrop = V(1), Root = D(-78), Waist = D(16), Neck = D(48), LArm = D(166, 0, 8), RArm = D(166, 0, -8), LElbow = D(8), RElbow = D(8), LLeg = D(-6, 0, -16), RLeg = D(-14, 0, 18), LKnee = D(-34), RKnee = D(-58) },
		lagSkiA = { RootDrop = V(0.16), Root = D(20, 0, 6), Waist = D(-14, 0, -4), Neck = D(6, 8), LArm = D(90, 0, 10), RArm = D(90, 0, -10), LElbow = D(14), RElbow = D(14), LLeg = D(34, 0, -8), RLeg = D(14, 0, 14), LKnee = D(-40), RKnee = D(-30) },
		lagSkiB = { RootDrop = V(0.2), Root = D(22, 0, -7), Waist = D(-14, 0, 5), Neck = D(6, -8), LArm = D(94, 0, 10), RArm = D(86, 0, -10), LElbow = D(10), RElbow = D(20), LLeg = D(16, 0, -14), RLeg = D(34, 0, 8), LKnee = D(-30), RKnee = D(-44) },
		-- it is quiet: he stands on the water; he looks down; he understands
		lagStill = { Waist = D(3), Neck = D(4), LArm = D(10, 0, -14), RArm = D(34, 0, 12), LElbow = D(12), RElbow = D(40), LLeg = D(3, 0, -7), RLeg = D(-3, 0, 7), LKnee = D(-6), RKnee = D(-4) },
		lagDown = { Waist = D(-16), Neck = D(-30), LArm = D(16, 0, -26), RArm = D(16, 0, 26), LElbow = D(16), RElbow = D(16), LLeg = D(14, 0, -6), RLeg = D(8, 0, 6), LKnee = D(-8), RKnee = D(-4) },
		lagKnow = { Waist = D(4), Neck = D(6, 0, 7), LArm = D(12, 0, -50), RArm = D(12, 0, 50), LElbow = D(56), RElbow = D(56), LLeg = D(3, 0, -5), RLeg = D(-2, 0, 5), LKnee = D(-5), RKnee = D(-4) },
		lagPlop = { Waist = D(6), Neck = D(10), LArm = D(4, 0, -160), RArm = D(4, 0, 160), LElbow = D(6), RElbow = D(6), LLeg = D(6, 0, -5), RLeg = D(-4, 0, 5), LKnee = D(-8), RKnee = D(-6) },
		-- under water: everything floats
		lagDriftA = { Waist = D(6, 8), Neck = D(8, 10), LArm = D(34, 0, -72), RArm = D(52, 0, 62), LElbow = D(34), RElbow = D(26), LLeg = D(34, 0, -12), RLeg = D(-6, 0, 12), LKnee = D(-54), RKnee = D(-28) },
		lagDriftB = { Waist = D(2, -8), Neck = D(8, -10), LArm = D(56, 0, -58), RArm = D(28, 0, 76), LElbow = D(24), RElbow = D(36), LLeg = D(6, 0, -14), RLeg = D(30, 0, 12), LKnee = D(-34), RKnee = D(-52) },
		lagTake = { Waist = D(-4, -8), Neck = D(4, 0, 5), LArm = D(88, 0, -4), RArm = D(66, 0, 24), LElbow = D(10), RElbow = D(34), LLeg = D(26, 0, -10), RLeg = D(2, 0, 10), LKnee = D(-40), RKnee = D(-26) },
		lagPearl = { Waist = D(-4), Neck = D(-10, 0, 9), LArm = D(58, 0, 20), RArm = D(58, 0, -20), LElbow = D(56), RElbow = D(56), LLeg = D(24, 0, -8), RLeg = D(4, 0, 8), LKnee = D(-44), RKnee = D(-30) },
		lagWide = { Waist = D(12), Neck = D(12), LArm = D(18, 0, -78), RArm = D(18, 0, 78), LElbow = D(14), RElbow = D(14), LLeg = D(10, 0, -10), RLeg = D(-10, 0, 10), LKnee = D(-30), RKnee = D(-20) },
		-- the strokes: arms up and open; down to his sides, his face to the light
		lagReach = { Waist = D(8), Neck = D(26), LArm = D(20, 0, -138), RArm = D(20, 0, 138), LElbow = D(18), RElbow = D(18), LLeg = D(34, 0, -10), RLeg = D(26, 0, 10), LKnee = D(-66), RKnee = D(-58) },
		lagPull = { Waist = D(12), Neck = D(24), LArm = D(-14, 0, -18), RArm = D(-14, 0, 18), LElbow = D(6), RElbow = D(6), LLeg = D(-8, 0, -4), RLeg = D(-4, 0, 4), LKnee = D(-10), RKnee = D(-14) },
		lagBurst = { Waist = D(20), Neck = D(14), LArm = D(6, 0, -116), RArm = D(6, 0, 116), LElbow = D(6), RElbow = D(6), LLeg = D(6, 0, -8), RLeg = D(-18, 0, 8), LKnee = D(-24), RKnee = D(-58) },
		-- in the boat again: the small fish in his lap; well, what does one say
		lagHome = { RootDrop = V(1), Root = D(4), Waist = D(-2, 4), Neck = D(4, 6), LArm = D(66, 0, -30), RArm = D(40, 0, 20), LElbow = D(14), RElbow = D(34), LLeg = D(96, 0, -14), RLeg = D(92, 0, 14), LKnee = D(-80), RKnee = D(-70) },
		lagLap = { RootDrop = V(1), Root = D(4), Waist = D(-8, 4), Neck = D(-28, 6), LArm = D(66, 0, -30), RArm = D(24, 0, 58), LElbow = D(14), RElbow = D(56), LLeg = D(92, 0, -8), RLeg = D(90, 0, 8), LKnee = D(-80), RKnee = D(-70) },
		lagSo = { RootDrop = V(1), Root = D(5), Waist = D(2, 2), Neck = D(6, 2, 10), LArm = D(66, 0, -30), RArm = D(26, 0, 48), LElbow = D(14), RElbow = D(72), LLeg = D(92, 0, -8), RLeg = D(90, 0, 8), LKnee = D(-80), RKnee = D(-70) },
	} do
		BodyPose.POSES[name] = p
	end
end

------------------------------------------------------------------------------------------------------------ times and places

-- scene seconds. The short cut begins with the eyes and goes from the shoal straight into the veils
local WHOLE = { by = 0.35, tug = 1.9, lean = 2.5, eyes = 2.8, nod = 3.4, up = 3.8, pull = 4.2, round = 5.15, flock = 6.15, slack = 7.1, know = 7.75, fall = 8.2, under = 8.65, gift = 9.65, pearl = 10.35, fold = 10.95, open = 11.65, strokes = { 12.3, 12.72, 13.14 }, out = 13.55, hero = 14.65, Length = 16.4 }
local SHORT = { by = -9, tug = -8, lean = -7, eyes = -0.15, nod = 0.5, up = 0.85, pull = 1.1, round = 1.75, flock = 1.75, slack = 2.55, know = 2.55, fall = 2.55, under = 2.55, gift = 2.55, pearl = 2.55, fold = 2.55, open = 3.1, strokes = { 3.5, 3.82, 4.14 }, out = 4.45, hero = 5.15, Length = 6.6 }

-- set space; the water lies at 0 and the lens looks toward -Z from +Z
local ISLE = V(-50, 0, -60)
local REEFS = { { -31, -7, -34, 0.3, 1 }, { 33, -9, -30, 1.7, 1.1 }, { 50, -15, 12, 4, 1.15 }, { 6, -20, -62, 5.1, 1.3 }, { 84, -8, -62, 0.8, 1.3 } }
local STAND, DEEP, SPOT = V(4, 0, 18), V(0, -26, 0), V(0, -27, 8) -- where he stands on the water; where he floats; before the veils
local HOME = V(-3, 0, 4)
local CARDS = { UDim2.fromScale(0.8, 0.41), UDim2.fromScale(0.785, 0.595), UDim2.fromScale(0.805, 0.775) }
local LEAN = { 5, -6, 4 }
local ROD, ROPE = { 2.4, 1.9, 1.7, 1.5, 1.3 }, 13.5
local FRIES = 12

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
-- a line from a to b (world)
local function draw(p, a, b)
	local d = (b - a).Magnitude
	p.Size = V(p.Size.X, p.Size.X, math.max(d, 0.05))
	p.CFrame = CFrame.lookAt((a + b) / 2, b, if math.abs((b - a).Unit.Y) > 0.98 then Vector3.xAxis else UP)
end
local function about(p, turn)
	return CF(p) * turn * CF(-p)
end

-- the old fish at cf (world): o.Veil = degrees its side veils are swung forward (90 = straight ahead, below 0 = they stream back), o.Curl = how far their outer
-- halves close in, o.Lid 0 open .. 1 shut, o.Brow = studs its brows are up, o.Eye = V(up, left) degrees it looks aside, o.Beat = the seconds its fins run on
local function elder(k, cf, o)
	local t = o.Beat
	put(k.Body, cf)
	for _, s in { 1, -1 } do
		local n = if s > 0 then "R" else "L"
		local e = V(4.7 * s, 2.6, -7.9)
		put(k["Look" .. n], cf * about(e, ANG(rad(o.Eye and o.Eye.X or 0), rad(o.Eye and o.Eye.Y or 0), 0)))
		put(k["Lid" .. n], cf * about(e, ANG(rad(22 - 112 * (o.Lid or 0)), 0, 0)))
		put(k["Brow" .. n], cf * CF(0, -0.8 + 0.6 * (o.Brow or 0), 0.3))
		local wh = cf * about(V(2 * s, -2.9, -10), ANG(0, s * rad(6 * math.sin(t * 2.3 + s)) + s * rad(o.Whisk or 0), rad(5 * math.sin(t * 1.9)) * s))
		put(k["Whisk1" .. n], wh)
		put(k["Whisk2" .. n], wh * about(V(8.4 * s, -4, -12.6), ANG(0, s * rad(12 * math.sin(t * 2.3 + s - 0.9)), 0)))
		k["tip" .. n] = wh * V(13 * s, -4.8, -14.6)
		local calm = 1 - 0.8 * span(o.Veil, 40, 80)
		local v = cf * about(V(7 * s, -1, -3), ANG(0, s * rad(o.Veil + 9 * calm * math.sin(t * 3)), s * rad(11 * calm * math.sin(t * 3 + 0.8))))
		put(k["In" .. n], v)
		put(k["Out" .. n], v * about(V(22 * s, -2, -3), ANG(0, s * rad((o.Curl or 0) + 15 * calm * math.sin(t * 3 - 1.1)), 0)))
	end
	local tail = cf * about(V(0, 0, 9), ANG(0, rad(14 * math.sin(t * 3.4)), 0))
	put(k.Tail1, tail)
	put(k.Tail2, tail * about(V(0, 0, 21), ANG(0, rad(20 * math.sin(t * 3.4 - 1)), 0)))
end

------------------------------------------------------------------------------------------------------------ the set

function X.Build(w)
	local S = {}
	w.Prop("LagoonDeep", CF())
	w.Prop("LagoonIsle", CF(ISLE) * ANG(0, 0.5, 0))
	w.Prop("LagoonRim", CF())
	for _, r in REEFS do
		w.Prop("LagoonReef", CF(r[1], r[2], r[3]) * ANG(0, r[4], 0), r[5])
	end
	S.water, S.ripples = kit(w, "LagoonWater"), kit(w, "LagoonRipples")
	S.water.TintWater.p.Color, S.water.TintWater.p.Transparency = rgb(70, 206, 230), 0.76
	S.ripples[""].p.Transparency = 0.35
	S.boat, S.rod, S.hat, S.float, S.pearl, S.elder = kit(w, "LagoonBoat"), kit(w, "LagoonRod"), kit(w, "LagoonHat"), kit(w, "LagoonFloat"), kit(w, "LagoonPearl"), kit(w, "LagoonElder")
	S.crown, S.wake, S.wake2 = kit(w, "LagoonCrown"), kit(w, "LagoonWake"), kit(w, "LagoonWake")
	S.rings, S.fry = {}, { box = {} }
	for i = 1, 3 do
		S.rings[i] = kit(w, "LagoonRing")
	end
	for i = 1, FRIES do
		local k = kit(w, "LagoonFry")
		S.fry[i], S.fry.box[i] = k, k.box[1]
	end
	S.bow = { w.Prop("LagoonBow", CF(28, -12, -92), 1.7) }
	for _, p in Sets.Parts(S.bow[1]) do
		p.Transparency = 0.25
	end
	local function part(size, color, alpha)
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.Material, p.Color, p.Size, p.Transparency, p.Parent = Enum.Material.SmoothPlastic, color, size, alpha or 0, w.Folder
		return p
	end
	S.line, S.rope = part(V(0.09, 0.09, 1), rgb(255, 252, 236)), part(V(0.3, 0.3, 1), rgb(255, 226, 168))
	-- a lens that stands half in the water: the edge of the water right before it, and what lies below seen through it
	S.pane, S.lip = part(V(60, 24, 0.1), rgb(20, 116, 190), 0.6), kit(w, "LagoonLip")
	S.edge = { S.pane, S.lip.box[1] }
	-- towers of cloud round about
	for _, c in { { 104, -14, -250, 1.1 }, { 40, -20, -330, 1.5 }, { -44, -20, -290, 1.05 }, { -150, -16, -240, 1.5 }, { 196, -18, -200, 1.3 }, { -240, -18, -90, 1.4 }, { 250, -20, -40, 1.2 } } do
		w.Prop("LagoonTower", CF(c[1], c[2], c[3]) * ANG(0, c[1] * 0.05, 0), c[4])
	end
	-- light from the stars below, bubbles, what drips off him
	local ray = TX.godray or TX.beamSoft
	S.rays = {}
	for i, c in { { -22, -30, 18 }, { 16, -38, 14 }, { 34, -14, 12 }, { -8, -12, 12 } } do
		local b = w.Flow({ From = V(c[1], -74, c[2]), To = V(c[1] * 1.5, -2, c[2]), W0 = c[3], W1 = c[3] * 1.8, Tex = ray, Speed = 0.02 * (if i % 2 == 0 then 1 else -1), Tile = 80, Alpha = 0.72, Fade = 0.96 })
		b.Color = ColorSequence.new(STAR)
		S.rays[i] = b
	end
	S.bubbles = w.Emitter(CF(0, -34, -4), V(60, 20, 40), { tex = TX.bubble or TX.glow, rate = 16, life = NumberRange.new(3, 5), size = FXKit.seq({ 0.4 }, 0.2), alpha = FXKit.fade(0.1, 0.25, 0.85), color = ColorSequence.new(FOAM), light = 0.6,
		speed = NumberRange.new(2, 5), accel = V(0, 1, 0), dir = Enum.NormalId.Top, spread = Vector2.new(14, 14) })
	S.drip = w.Emitter(CF(), V(3, 1, 1.4), { tex = TX.dust or TX.glow, rate = 18, life = NumberRange.new(0.5, 0.7), size = FXKit.seq({ 0.2 }, 0.05), alpha = FXKit.fade(0.05, 0.1, 0.9), color = ColorSequence.new(FOAM), light = 0.4, influence = 0,
		speed = NumberRange.new(0.1, 0.4), accel = V(0, -26, 0), dir = Enum.NormalId.Bottom, spread = Vector2.new(6, 6) })
	S.glow, S.below = w.Light(12), w.Light(44)
	S.glow.Color, S.below.Color = CREAM, rgb(130, 214, 255)
	return S
end

------------------------------------------------------------------------------------------------------------ where everything is

-- the boat's frame while it lies still: its rod points toward its own +X
local function rest(T, x, z, turn)
	return CF(x, 0.25 + 0.14 * math.sin(T * 1.9), z) * ANG(0, rad(turn), 0) * ANG(rad(1.6 * math.sin(T * 1.6)), 0, rad(2 * math.sin(T * 1.3 + 1)))
end
-- him on the seat; facing: he looks along the boat's +X
local SEAT, KNEEL, ALONG = V(-1.4, 2.3, 0), V(2.5, 0.45, -0.4), ANG(0, rad(-90), 0)

-- fills w.now = what this frame shows: boat, rod's bend, where the line ends, the rope, the wakes, the old fish
local function stage(w, T)
	local K, me, n = w.K, w.Me, w.now
	table.clear(n)
	local at -- his feet, set space
	if T < K.pull then
		n.boat = rest(T, 0, 0, -30) * ANG(0, 0, rad(-7 * swing(T - K.tug, 16, 3) - 4 * smooth(span(T, K.lean, K.lean + 0.3)) * (1 - smooth(span(T, K.up, K.up + 0.3)))))
		local over = smooth(span(T, K.lean, K.lean + 0.26))
		at = n.boat * CF(SEAT:Lerp(KNEEL, over)) * ALONG
		n.bend = 5 + 16 * math.max(0, swing(T - K.tug, 13, 2.4))
		n.float = V(11.6, 0.1 - 1.2 * math.max(0, swing(T - K.tug, 13, 2.4)) + 0.12 * math.sin(T * 2.4), 6)
		n.hat = "boat"
		if T < K.eyes - 0.1 then -- it goes by under water behind his back
			local u = span(T, K.by, K.eyes - 0.1)
			n.elder = CFrame.lookAlong(V(-54 + 96 * u, -15 - 2 * math.sin(u * 6), -21), V(1, 0.06, 0.05))
			n.fish = { Beat = T * 0.8, Veil = -48, Curl = -14, Lid = 0.35, Whisk = -45 }
		else
			local u = smooth(span(T, K.eyes - 0.1, K.eyes + 0.3))
			n.elder = CFrame.lookAlong(V(10.6, -26 + 16.4 * u, -3.4), V(-0.22, 0.36, 0.9))
			local blink = math.max(1 - math.abs(T - K.eyes - 0.42) / 0.09, 1 - math.abs(T - K.nod - 0.22) / 0.13, 0)
			n.fish = { Beat = T * 0.7, Veil = -14, Curl = -10, Lid = blink, Eye = V(15, -13), Brow = 0.9 * smooth(span(T, K.eyes + 0.25, K.eyes + 0.4)) }
		end
	elseif T < K.round then -- the boat shoots off without him
		local u = T - K.pull
		local x = 62 * math.max(0, u - 0.1) ^ 1.5
		n.boat = CF(x, 0.35, 0) * ANG(0, 0, rad(9 * smooth(span(u, 0.08, 0.3))))
		local hx = math.max(-1.4, x - ROPE)
		at = CF(hx, 2.5 - 2.45 * math.clamp((x - ROPE) / 6, 0, 1), 0) * ALONG
		n.rope = u > 0.2
		n.bend, n.float = 26, V(x + 17, -1.5, 0)
		n.wake, n.wake2 = 0.4 + 0.9 * span(u, 0.1, 0.5), if x > ROPE then 0.8 else nil
		n.elder = CFrame.lookAlong(V(x + 42, -21, 0), V(1, 0, 0))
		n.fish = { Beat = T * 2.4, Veil = -74, Curl = -10, Lid = 0.1, Whisk = -60 }
		n.hat = if u < 0.3 then "boat" else V(x * 0.4, 4 + 9 * (u - 0.3), -5 * (u - 0.3) * 4)
	elseif T < K.flock then -- round the palm
		local u = (T - K.round) / 1.0
		local a = rad(-104 + 146 * u)
		local function round(b, r, y)
			return CF(ISLE + V(r * math.sin(b), y, r * math.cos(b))) * ANG(0, b, 0)
		end
		n.boat = round(a, 31, 0.4) * ANG(rad(-12), 0, rad(8))
		at = round(a - ROPE / 34, 34.5, 0.05 + 0.5 * math.abs(math.sin(T * 13))) * ANG(0, 0, 0) * ALONG * ANG(0, 0, rad(10))
		n.rope, n.bend, n.wake, n.wake2 = true, 26, 1.3, 0.8
		n.elder = round(a + 0.95, 34, -25) * ALONG
		n.fish = { Beat = T * 2.4, Veil = -74, Curl = -10, Lid = 0.1, Whisk = -60 }
		n.floatAt = round(a + 0.5, 33, -1.5).Position
	elseif T < K.slack then -- through the shoal, toward the lens
		local u = T - K.flock
		local turn = -74
		local go = ANG(0, rad(turn), 0)
		local him = V(-20, 0, -46) + go * V(58 * u, 0, 0)
		at = CF(him + V(0, 0.05 + 0.35 * math.abs(math.sin(T * 12)), 0)) * go * ALONG * ANG(0, 0, rad(7 * math.sin(T * 7)))
		n.boat = CF(him) * go * CF(ROPE + 1, 0.4, 0) * ANG(0, 0, rad(8))
		n.rope, n.bend, n.wake2 = true, 26, 1
		n.elder = CF(him) * go * CF(46, -17, 0) * ALONG
		n.fish = { Beat = T * 2.4, Veil = -74, Curl = -10, Lid = 0.1, Whisk = -60 }
		n.floatAt = (CF(him) * go * CF(32, -1.5, 0)).Position
		n.shoal = { him = him, go = go, u = u }
	elseif T < K.under then -- quiet
		local u = T - K.slack
		local drift = 1 - math.exp(-2.4 * u)
		n.boat = rest(T, STAND.X - 15 - 9 * drift, STAND.Z - 22 - 5 * drift, 200 + 26 * drift)
		n.wake = 0.7 * (1 - drift)
		local f = math.max(0, T - K.fall)
		at = CF(STAND + V(0, 0.05 - 70 * f * f, 0)) * ANG(0, rad(180 - 10), 0)
		n.elder = CFrame.lookAlong(STAND + V(-2.6, -27 + 15 * smooth(span(T, K.slack + 0.25, K.know - 0.05)), -14), V(-0.12, 0.36, 0.9))
		n.fish = { Beat = T * 0.6, Veil = -10, Curl = -8, Lid = math.max(0, 1 - math.abs(T - K.know - 0.2) / 0.09), Brow = 0.8, Eye = V(12, -4) }
		n.crown = { STAND, T - K.fall - 0.06, 0.55, 0.9 }
		n.rodless = true
	elseif T < K.gift then -- under water it swims round him, and has his hat on
		local u = (T - K.under) / (K.gift - K.under)
		at = CF(DEEP + V(-1, 1.5 * (1 - u), 0)) * ANG(0, rad(180), rad(6 * math.sin(T * 1.7)))
		local a = rad(-78 + 128 * u)
		n.elder = CFrame.lookAlong(DEEP + V(33 * math.sin(a), 3, -26 * math.cos(a)), V(math.cos(a), 0, 0.8 * math.sin(a)))
		n.fish = { Beat = T, Veil = -40, Curl = -16, Lid = 0.15, Whisk = -40, Eye = V(-4, 24) }
		n.rodless, n.hat = true, "elder"
	elseif T < K.fold then -- his rod, and the pearl
		local u = T - K.gift
		at = CF(DEEP + V(-5, 0.25 * math.sin(T * 2), 1)) * ANG(0, rad(-136), 0)
		n.elder = CFrame.lookAlong(DEEP + V(15.4 - 1.6 * smooth(u * 3), 5 + 0.3 * math.sin(T * 1.6), -9), V(-0.84, -0.08, 0.54))
		n.fish = { Beat = T * 0.8, Veil = -34, Curl = -10, Lid = 0.1 + 0.9 * math.max(0, 1 - math.abs(T - K.pearl - 0.2) / 0.1), Brow = 0.8 * smooth(span(T, K.pearl - 0.1, K.pearl + 0.1)), Whisk = 46, Eye = V(-10, 0) }
		n.rodless, n.hat = true, "elder"
	elseif T < K.strokes[1] - 0.2 then -- its veils close round him like a curtain, and open again
		local shut, open = smooth(span(T, K.fold, K.fold + 0.36)), 1 - (1 - span(T, K.open, K.open + 0.45)) ^ 3
		at = CF(SPOT + V(0, 0.2 * math.sin(T * 2), 0)) * ANG(0, math.pi, 0)
		n.elder = CF(SPOT + V(0, 7.6 + 0.3 * math.sin(T * 1.6), -15.4)) * ANG(0, math.pi, 0)
		n.fish = { Beat = T * 0.8, Veil = -16 + 98 * shut - 90 * open, Curl = 92 * shut - 100 * open, Lid = shut * (1 - open), Brow = 1.1 * open, Whisk = -24 }
		n.fade = open
		n.rodless, n.hat = true, "elder"
	elseif T < K.out then -- three strokes, up
		local y = -44
		for i, t in K.strokes do
			y += 10.5 * (1 - math.exp(-5 * math.max(0, T - t))) + 2 * math.clamp(T - t, 0, 0.4)
		end
		at = CF(0, y, 0) * ANG(0, rad(180 - 24), 0)
		n.elder = CFrame.lookAlong(V(13, -58, -15), V(-0.3, 0.75, 0.55))
		n.fish = { Beat = T, Veil = -6, Curl = -10, Lid = 0, Brow = 1, Whisk = -24 }
		n.fade = 1
		n.rodless, n.hat = true, "elder"
	elseif T < K.hero then
		local u = T - K.out
		at = CF(0, -9 + 22 * (1 - (1 - math.clamp(u / 0.5, 0, 1)) ^ 2.6) + 0.6 * math.sin(u * 3), 0) * ANG(0, rad(180 + 40 * (1 - span(u, 0, 0.4)) ^ 2), 0)
		n.crown = { V(0, 0, 0), u - 0.05, 1.35, 1.1 }
		n.boat = rest(T, -46, -34, 20)
		n.rodless = true
	else
		n.boat = rest(T, HOME.X, HOME.Z, -80)
		at = n.boat * CF(SEAT) * ALONG
		n.bend, n.float, n.right = 6, V(HOME.X + 11, 0.1 + 0.12 * math.sin(T * 2.4), HOME.Z + 6.5), true
		n.hat = "boat"
		n.lap = T - K.hero - 0.5
	end
	me.Feet = w.Space * at
end

------------------------------------------------------------------------------------------------------------ the film

function X.Film(w)
	local tier = w.Data.Tier or 15
	local def, old = WingsConfig.List[tier], WingsConfig.List[tier - 1]
	local K, me, FX, S = if w.Short then SHORT else WHOLE, w.Me, w.FX, w.Set
	w.K, w.def, w.now = K, def, {}
	w.old = Sets.Wings(old.Tier, w.Folder) -- the pair he comes in
	w.deck = w.St.cine.WingStats(w.St, tier)
	local shots, cues, track = {}, {}, {}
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
	local function pose(t, name, sec)
		table.insert(track, { t, name, sec })
	end

	-- light: noon over the water, the blue below
	local NOON = { ClockTime = 13.4, Brightness = 1.95, ExposureCompensation = 0, FogEnd = 9000, Ambient = rgb(126, 140, 170), OutdoorAmbient = rgb(130, 146, 174), AtmosphereDensity = 0.22, AtmosphereColor = rgb(190, 236, 255), AtmosphereDecay = rgb(110, 180, 220) }
	local BLUE = { ClockTime = 13.4, Brightness = 1.5, ExposureCompensation = 0.05, FogEnd = 9000, Ambient = rgb(118, 146, 198), OutdoorAmbient = rgb(122, 152, 204), AtmosphereDensity = 0.42, AtmosphereColor = rgb(86, 190, 226), AtmosphereDecay = rgb(24, 70, 160) }
	local function light(t, l)
		cue(t, { Do = function()
			Sets.Look({ Light = l }, 0)
		end })
	end
	light(K.under, BLUE)
	light(K.out, NOON)
	local DRY, WET = { Tint = rgb(255, 253, 246), Contrast = 0.08, Saturation = 0.12, In = 0.03 }, { Tint = rgb(208, 236, 255), Contrast = 0.1, Saturation = 0.16, In = 0.03 }

	---------------------------------------------------------------- what he does
	local short = w.Short
	if short then
		pose(0, "lagLean", 0.01)
	else
		pose(0, "lagBored", 0.01)
		pose(0.7, "lagSigh", 0.4)
		pose(1.25, "lagBored", 0.4)
		pose(K.tug + 0.06, "lagSitUp", 0.1)
		pose(K.lean, "lagLean", 0.26)
	end
	pose(K.nod, "lagNod", 0.16)
	pose(K.nod + 0.2, "lagLean", 0.14)
	pose(K.up, "lagBack", 0.36)
	pose(K.pull, "lagSeat", 0.1)
	if not short then
		pose(K.round - 0.3, "lagBelly", 0.12)
		pose(K.round + 0.42, "lagSkiB", 0.16)
	end
	for i = 0, 3 do
		pose(K.flock + 0.24 * i, if i % 2 == 0 then "lagSkiA" else "lagSkiB", if i == 0 then 0.05 else 0.2)
	end
	if not short then
		pose(K.slack, "lagStill", 0.01)
		pose(K.slack + 0.36, "lagDown", 0.14)
		pose(K.know, "lagKnow", 0.12)
		pose(K.fall, "lagPlop", 0.08)
		pose(K.under, "lagDriftA", 0.01)
		pose(K.under + 0.35, "lagDriftB", 0.5)
		pose(K.gift, "lagDriftA", 0.01)
		pose(K.gift + 0.12, "lagTake", 0.26)
		pose(K.pearl + 0.12, "lagPearl", 0.2)
	end
	pose(K.fold, "lagPearl", 0.01)
	pose(K.open - 0.02, "lagWide", 0.24)
	for _, t in K.strokes do
		pose(t - 0.17, "lagReach", 0.13)
		pose(t, "lagPull", 0.1)
	end
	pose(K.out, "lagBurst", 0.16)
	pose(K.hero, "lagHome", 0.01)
	pose(K.hero + 0.78, "lagLap", 0.12)
	pose(K.hero + 1.12, "lagSo", 0.2)

	---------------------------------------------------------------- what is heard, and what flies
	local function splash(at, n, speed, size)
		FX.Chunks({ At = at, N = n, R = 1.4, Dir = UP, Spread = 0.7, Speed = speed, Size = size or { 0.2, 0.8 }, Life = 0.9, G = 60, Near = 16, Colors = { FOAM, AQUA } })
	end
	local function bubbles(at, n, r, size)
		FX.Chunks({ At = at, N = n, R = r, Dir = UP, Spread = 1.2, Speed = 7, Size = size or { 0.2, 0.7 }, Life = 1.1, G = -14, Drag = 1.4, Near = 8, Colors = { FOAM, AQUA } })
	end
	sound(0, "BedLagoon")
	sound(0, "CueLagoon", { Land = K.out })
	cue(K.tug, { Sfx = "RodCreak", Do = function()
		splash(w.P(11.6, 0.2, 6), 5, 9, { 0.12, 0.35 })
	end })
	sound(math.max(K.eyes, 0) + 0.1, "BubbleRise", { Volume = 0.5 })
	cue(math.max(K.eyes, 0) + 0.12, { Do = function()
		bubbles(w.P(9.5, -5, 4), 9, 1.6, { 0.15, 0.5 })
	end })
	sound(K.eyes + 0.38, "FishCall", { Pitch = 1.1 })
	-- off
	cue(K.pull, { Sfx = "LineRun" })
	cue(K.pull + 0.1, { Sfx = "WaterSplash", Shake = { 0.7, 0.4 }, Do = function()
		splash(w.P(-3, 0.3, 0), 22, 26, { 0.3, 1.2 })
	end })
	cue(K.pull + 0.42, { Sfx = "WaterSplash", Opts = { Pitch = 1.3, Volume = 0.7 }, Shake = { 0.4, 0.2 }, Do = function()
		splash(me.Feet.Position, 14, 18)
	end })
	if not short then
		sound(K.round, "WhooshFast")
		sound(K.round + 0.4, "WaterSplash", { Pitch = 1.4, Volume = 0.5 })
	end
	for t = K.pull + 0.5, K.slack - 0.05, 0.11 do -- the spray at his heels
		cue(t, { Do = function()
			FX.Chunks({ At = me.Feet.Position + V(0, 0.3, 0), N = 4, R = 0.7, Dir = -me.Feet.LookVector + UP * 0.9, Spread = 0.4, Speed = 17, Size = { 0.2, 0.75 }, Life = 0.6, G = 50, Near = 7, Colors = { FOAM, AQUA } })
		end })
	end
	sound(K.flock, "WhooshBy")
	for i = 0, 2 do
		sound(K.flock + 0.12 + 0.2 * i, "WaterSplash", { Pitch = 1.6 + 0.1 * i, Volume = 0.35 })
	end
	if not short then
		sound(K.slack, "Hush", { For = K.fall - K.slack, To = 0.08 })
		cue(K.fall + 0.06, { Sfx = "WaterSplash", Opts = { Pitch = 1.15 }, Shake = { 0.25, 0.2 }, Do = function()
			splash(w.Space * STAND, 14, 20, { 0.2, 0.7 })
		end })
		cue(K.under, { Sfx = "BubbleRise", Do = function()
			bubbles(w.Space * (DEEP + V(-1, 3, 1)), 34, 4, { 0.25, 1.1 })
		end })
		sound(K.under + 0.25, "FishCall", { Pitch = 0.8 })
		sound(K.gift + 0.12, "BubbleRise", { Pitch = 1.2, Volume = 0.5 })
		cue(K.pearl, { Sfx = "PickupChime", Do = function()
			FX.Burst("LagoonPearl", function()
				return FXKit.layers(R.twinkles(10), Sets.Core(2.4, 0.4))
			end, CF(S.pearlAt or w.Space * DEEP), CREAM, 1)
		end })
	end
	-- the curtain
	cue(K.fold, { Sfx = "ClothRush", Opts = { Pitch = 0.8 }, Do = function()
		bubbles(w.Space * (SPOT + V(0, 0, 5)), 18, 9)
	end })
	sound(K.fold + 0.34, "Hush", { For = K.open - K.fold - 0.36, To = 0.1 })
	cue(K.open, { Sfx = "WingUnfurl", Shake = { 0.6, 0.35 }, Do = function()
		me:Mode("flare")
		FX.Burst("LagoonOpen", function()
			return FXKit.layers(R.twinkles(18), R.embers(18, 34), Sets.Core(9, 2))
		end, me.Torso.CFrame, def.Colors.Primary, 1)
		bubbles(me.Torso.Position, 26, 8, { 0.3, 1.2 })
	end })
	-- each stroke pushes a ring of bubbles down, and a stat floats up out of it
	for i, t in K.strokes do
		cue(t, { Sfx = "LaunchWhoosh", Opts = { Pitch = 0.75 + 0.1 * i, Volume = 0.7 }, Shake = { 0.4, 0.2 }, Do = function()
			S.rings[i].at, S.rings[i].since = me.Feet.Position + V(0, 1, 0), t
			bubbles(me.Feet.Position, 12, 4)
			w.deck.enter(i, CARDS[i], "Float", 0.55, LEAN[i])
			w.deck.count(i, 0.45)
		end })
		sound(t + 0.05, "BubbleRise", { Pitch = 0.9 + 0.12 * i, Volume = 0.6 })
		sound(t + 0.1, "RingChime", { Pitch = 0.85 + 0.12 * i })
	end
	cue(K.out - 0.02, { Do = function() -- the stats go down with the water; in the last picture they swim on it
		for i, c in w.deck.cards do
			c.free = true
			TweenService:Create(c.holder, TweenInfo.new(0.22, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = CARDS[i] + UDim2.fromScale(0, 1.1) }):Play()
		end
	end })
	cue(K.out + 0.06, { Sfx = "WaterSplash", Opts = { Pitch = 0.8 }, Shake = { 1.2, 0.5 }, Do = function()
		splash(w.P(0, 0.5, 0), 48, 52, { 0.3, 1.5 })
		FX.Ring({ At = w.P(0, 0.4, 0), R0 = 3, R1 = 20, Sec = 0.6, H = 2, Color = FOAM })
	end })
	cue(K.out + 0.16, { Sfx = "HitMagic", Do = function()
		FX.Burst("LagoonOut", function()
			return FXKit.layers(R.embers(24, 44), R.twinkles(16))
		end, me.Torso.CFrame, def.Colors.Secondary, 1)
	end })
	sound(K.out + 0.24, "HarpGliss")
	cue(K.hero + 0.5, { Sfx = "WaterSplash", Opts = { Pitch = 1.7, Volume = 0.45 }, Do = function()
		splash(w.P(HOME.X + 7.6, 0.2, HOME.Z + 8), 6, 11, { 0.12, 0.4 })
	end })
	sound(K.hero + 0.86, "LandingChime", { Pitch = 1.4, Volume = 0.5 })
	cue(K.hero, { Keep = true, Sfx = "Fanfare", Do = function(film)
		local skipped = film.T > K.hero + 0.3
		me:Mode("idle")
		w.St.cine.Title({ Line1 = string.upper(def.Name), Paint = "gold", At = UDim2.fromScale(0.43, 0.2), Size = UDim2.fromScale(0.56, 0.16) })
		if skipped then
			Sets.Look({ Light = NOON }, 0)
			w.deck.final()
		end
		for i = 1, 3 do
			w.deck.enter(i, CARDS[i], "Float", 0.6 + 0.14 * i, LEAN[i])
		end
	end })

	---------------------------------------------------------------- how it is seen
	local function him(x, y, z)
		return function()
			return me.Feet.Position + V(x, y, z)
		end
	end
	if not short then
		shot({ At = 0, Cam = { V(4, 0.45, 25), V(3.6, 0.45, 23.4) }, Look = { V(2.4, 1, 0), V(2.8, 1, 0) }, Mm = { 21, 22 }, Split = true, Grade = DRY })
	end
	shot({ At = if short then 0 else K.lean, Cam = { V(12.6, 0.4, 22.6), V(12, 0.4, 21) }, Look = { V(7.4, -0.9, 1), V(7.4, -0.8, 1) }, Mm = { 21, 22 }, Split = true, Grade = DRY })
	shot({ At = K.pull, Cam = { V(15, 1.7, 17), V(27, 3.6, 19) }, Look = function()
		return me.Feet.Position:Lerp((w.Space * w.now.boat).Position, 0.36) + V(0, 2, 0)
	end, Mm = { 23, 20 }, Hand = 0.3 })
	if not short then
		shot({ At = K.round, Cam = { ISLE + V(16, 11, 58), ISLE + V(22, 7, 55) }, Look = { ISLE + V(-7, 6, 0), ISLE + V(7, 6, 8) }, Mm = { 21, 24 }, Hand = 0.3 })
	end
	shot({ At = K.flock, Cam = { him(2.3, 4.7, 12.4), him(1.7, 5.4, 12.6) }, Look = him(0, 2.9, 0), Mm = { 21, 24 }, Hand = 0.4 })
	if not short then
		shot({ At = K.slack, Cam = { STAND + V(2, 0.4, 21), STAND + V(1.8, 0.4, 20) }, Look = { STAND + V(-2, 0.7, 0), STAND + V(-2, 0.7, 0) }, Mm = 24, Split = true })
		shot({ At = K.under, Cam = { DEEP + V(5, 1, 25), DEEP + V(1, 2.6, 22) }, Look = { DEEP + V(0, 4, -6), DEEP + V(0, 4, -6) }, Mm = { 22, 23 }, Hand = 0.15, Grade = WET })
		shot({ At = K.gift, Cam = { DEEP + V(4, 3, 26), DEEP + V(1.6, 3.2, 22) }, Look = { DEEP + V(4.6, 4.6, -2), DEEP + V(2.4, 4, 0) }, Mm = { 22, 25 }, Hand = 0.1, Grade = WET })
	end
	shot({ At = K.fold, Cam = { SPOT + V(5, 2.4, 27), SPOT + V(0, 3.4, 26), SPOT + V(-2, 3, 21) }, Look = { SPOT + V(0, 4.6, 0), SPOT + V(0, 4.4, 0) }, Mm = { 23, 25 }, Hand = 0.12, Grade = WET })
	shot({ At = K.strokes[1] - 0.2, Cam = { him(9, 10.5, 15), him(6.6, 7.4, 17.5) }, Look = { him(4, 1.6, 0), him(4.4, 2.4, 0) }, Mm = { 21, 20 }, Hand = 0.15, Grade = WET })
	shot({ At = K.out, Cam = { V(-6, 0.8, 25), V(-7, 3.4, 20.5) }, Look = { V(0, 6, 0), V(0, 14.8, 0), V(0, 15.6, 0) }, Mm = { 20, 24 }, Hand = 0.25, Ease = "Out", Grade = DRY })
	shot({ At = K.hero, Cam = { HOME + V(5, 4, 20), HOME + V(5.6, 4.6, 22) }, Look = { HOME + V(5.4, 4.9, 0), HOME + V(5.6, 5.1, 0) }, Mm = 24, Hand = 0.08, Ease = "Out", Grade = DRY })

	return {
		Length = K.Length, Settle = K.hero + 0.4, Shots = shots, Cues = cues, Pace = 1, Track = track,
		Slow = { { At = K.out + 0.34, Speed = 0.2, For = if short then 0.4 else 0.6, In = 0.08, Out = 0.06 } },
		Look = { Sky = tier, Turn = 0, Haze = rgb(235, 250, 255), Cloud = rgb(255, 255, 255), Light = NOON },
		Start = function() -- behind the cloud, just before the film
			me:Wear(tier) -- only a test needs it: after a purchase he has them already
			me:ShowWings(false)
			me:Mode("idle")
		end,
	}
end

------------------------------------------------------------------------------------------------------------ once a frame

function X.Step(w, film, dt)
	local T, K, S, me, n = film.T, w.K, w.Set, w.Me, w.now
	stage(w, T)
	local space = w.Space
	local wet = T >= K.under and T < K.out
	-- the boat, its rod and what hangs on it
	w.Show(S.boat.box, n.boat ~= nil)
	if n.boat then
		putAll(S.boat, space * n.boat)
	end
	local held = n.boat and not n.rodless
	w.Show(S.rod.box, held or T >= K.gift and T < K.fold)
	S.line.Transparency = if held then 0 else 1
	if held then
		local cf = space * n.boat * (if n.right then CF(2.6, 2.3, -2.6) * ANG(0, rad(58), 0) else CF(3.4, 2.3, 1.9)) * ANG(0, 0, rad(44))
		for i, len in ROD do
			put(S.rod["Seg" .. i], cf, 1.35)
			cf *= CF(len * 1.35, 0, 0) * ANG(0, 0, rad(-(n.bend or 0) * (0.4 + 0.2 * i) * 0.6))
		end
		draw(S.line, cf.Position, space * (n.float or n.floatAt))
	end
	w.Show(S.float.box, n.float ~= nil)
	if n.float then
		putAll(S.float, space * CF(n.float) * ANG(0.15 * math.sin(T * 2), 0, 0.2 * math.sin(T * 2.6)))
	end
	for i, k in { S.wake, S.wake2 } do
		local s = if i == 1 then n.wake else n.wake2
		w.Show(k.box, s ~= nil)
		if s then
			local cf = if i == 1 then space * n.boat * ALONG else me.Feet
			local look = cf.LookVector * V(1, 0, 1)
			putAll(k, CFrame.lookAlong(V(cf.X, space.Y + 0.05, cf.Z), look), s)
		end
	end
	-- the crown of water where something goes in or comes out
	local c = n.crown
	local up = c and c[2] > 0 and c[2] < c[4]
	w.Show(S.crown.box, up == true)
	if up then
		local u = c[2] / c[4]
		putAll(S.crown, space * CF(c[1] + V(0, -7 * c[3] * (1 - math.sin(math.pi * u ^ 0.6)), 0)), c[3] * (0.75 + 0.6 * u))
	end
	for i, k in S.rings do
		local on = k.at and T >= k.since and T < k.since + 0.9
		w.Show(k.box, on == true)
		if on then
			local u = (T - k.since) / 0.9
			putAll(k, CF(k.at - V(0, 9 * (1 - (1 - u) ^ 2), 0)) * ANG(0.08, u, 0.05), 0.5 + 1.0 * (1 - (1 - u) ^ 2))
		end
	end
	-- the old fish
	w.Show(S.elder.box, n.elder ~= nil)
	if n.elder then
		elder(S.elder, space * n.elder, n.fish)
		for _, name in { "InL", "InR", "OutL", "OutR" } do -- its veils are his wings now
			S.elder[name].p.Transparency = n.fade or 0
		end
	end
	w.Show(S.hat.box, n.hat ~= nil)
	if n.hat == "boat" then
		putAll(S.hat, space * n.boat * CF(-4, 5.1, -1.9) * ANG(0.12, 0, 0.2))
	elseif n.hat == "elder" then
		putAll(S.hat, space * n.elder * CF(1.6, 8.2, -4.2) * ANG(-0.28, 0, -0.2), 1.25)
	elseif n.hat then
		putAll(S.hat, space * CF(n.hat) * ANG(T * 7, 0, T * 9))
	end
	-- the shoal; the one that jumps into his lap
	local sh = n.shoal
	w.Show(S.fry.box, sh ~= nil or n.lap ~= nil and n.lap > 0)
	if sh then
		local face = me.Head.Position
		for i = 1, FRIES do
			local side = if i % 2 == 0 then 1 else -1
			local hop = (sh.u * 1.5 + i * 0.37) % 1
			local at = space * (sh.him + sh.go * V(-8 + (i * 2.3) % 11 + 3 * hop, -1.4 + 5.6 * math.sin(math.pi * hop) + (i % 3) * 0.7, side * (4 + (i * 1.7) % 7)))
			putAll(S.fry[i], CFrame.lookAt(at, face) * ANG(0, 0, 0.2 * math.sin(T * 30 + i)), 0.62 + 0.1 * (i % 3))
		end
	elseif n.lap and n.lap > 0 then
		local u = math.clamp(n.lap / 0.36, 0, 1)
		local lap = space * n.boat * V(0.7, 2.75, 0)
		local from = space * V(HOME.X + 7.6, -1, HOME.Z + 8)
		local at = from:Lerp(lap, u) + UP * (3.4 * math.sin(math.pi * u) * (1 - 0.3 * u))
		local d = if u < 1 then (lap - from) * V(1, 0, 1) + UP * (8 * math.cos(math.pi * u)) else space:VectorToWorldSpace(V(1, 0, 0.35))
		local flop = if u < 1 then 0 else 0.5 * math.sin((n.lap - 0.36) * 22) * math.exp(-1.6 * (n.lap - 0.36))
		putAll(S.fry[1], CFrame.lookAlong(at + UP * math.abs(flop) * 0.8, d.Unit) * ANG(flop, 0, if u < 1 then 0 else 0.5), 0.9)
		for i = 2, FRIES do
			putAll(S.fry[i], space * CF(0, -90, 0))
		end
	end
	-- the water, and its edge before a lens that stands in it
	putAll(S.ripples, space * CF(0, 0.02, 0) * ANG(0, 0.02 * math.sin(T * 0.7), 0))
	w.Show(S.bow, T >= K.out and T < K.hero)
	for _, b in S.rays do
		b.Enabled = wet
	end
	S.bubbles.Enabled = wet
	S.below.Parent.CFrame, S.below.Brightness = space * CF(if wet then DEEP + V(0, -12, 10) else V(0, -40, 0)), if wet then 0.9 else 0
	settle()

	me:ShowWings(T >= K.open)
	me.Look = if T >= K.eyes and T < K.pull then space * (n.elder * V(0, 3, -9)) elseif T >= K.know and T < K.fall and not w.Short then w.P(STAND.X + 1.8, 4, STAND.Z + 20) elseif T >= K.gift and T < K.fold then space * (DEEP + V(7, 4, 9)) elseif T >= K.under and T < K.fold then space * (n.elder * V(0, 2.4, -8)) elseif T >= K.hero + 1.1 then w.P(HOME.X + 7, 5, HOME.Z + 26) else nil
	if T >= K.open then
		local breath = 3 * math.sin(T * 2.2)
		local a, b, c2, d
		if T < K.strokes[1] - 0.2 then -- they lie round him as the veils did, and open
			local o = 1 - (1 - span(T, K.open, K.open + 0.4)) ^ 3
			a, b, c2, d = 4 - 24 * o, -74 * (1 - o), 4 - 18 * o, -60 * (1 - o)
		elseif T < K.out then -- up, and hard down
			local since, till = 9, 9
			for _, t in K.strokes do
				if T >= t then
					since = T - t
				else
					till = math.min(till, t - T)
				end
			end
			local lift = if till < 0.2 then smooth(1 - till / 0.2) else 0
			local down = math.exp(-5 * since) * math.min(1, since / 0.07)
			a, b, c2, d = 46 * lift - 52 * down, 14 * down, 24 * lift - 40 * down, 22 * down
		elseif T < K.hero then
			local o = smooth(span(T, K.out + 0.06, K.out + 0.28))
			a, b, c2, d = -40 + 24 * o + breath, 40 * (1 - o), -24 + 16 * o, 30 * (1 - o)
		else -- over both sides of the boat into the water
			a, b, c2, d = -36 + breath * 0.4, -34, -26 + breath * 0.5, -22
		end
		me:Bend({ a, b, c2, d }, { a, b, c2, d })
	end
	-- the stats bob like floats
	if T > K.hero + 1.05 and not w.Calm then
		for i, card in w.deck.cards do
			card.holder.Position = CARDS[i] + UDim2.fromScale(0, 0.008 * math.sin((T - K.hero - 1.05) * 3))
			card.holder.Rotation = LEAN[i] + 1.6 * math.sin((T - K.hero - 1.05) * 2.4)
		end
	end
end

function X.Late(w, film)
	local T, K, S, me, n = film.T, w.K, w.Set, w.Me, w.now
	local back, space = me.Torso.CFrame, w.Space
	-- the pair he came in, folded; the curtain takes it
	local on = T < K.fold + 0.4
	w.old:Show(on)
	if on then
		local beat = if T >= K.pull and T < K.slack then 6 * math.sin(T * 19) else 2 * math.sin(T * 2)
		w.old:Pose(back * w.old.Attach, -14 + beat, 46, -10 + beat, 30, 0.76)
	end
	local hand = me.Hand.CFrame * V(0, if me.Hand.Name == "Right Arm" then -1 else -0.2, 0)
	S.rope.Transparency = if n.rope then 0 else 1
	if n.rope then
		draw(S.rope, space * n.boat * V(-4.6, 1.75, 0), hand)
	end
	-- his rod from one whisker, the pearl from the other
	local giving = T >= K.gift and T < K.fold
	if giving then
		local u = smooth(span(T, K.gift + 0.2, K.gift + 0.42))
		local from = CF(S.elder.tipR) * space.Rotation * ANG(0, 0.3, 1.2) * CF(-3.4, 0, 0)
		local to = CF(hand) * space.Rotation * ANG(0, 0.5, 1.35) * CF(-0.4, 0, 0)
		local cf = from:Lerp(to, u)
		for i, len in ROD do
			put(S.rod["Seg" .. i], cf, 1.1)
			cf *= CF(len * 1.1, 0, 0) * ANG(0, 0, rad(-3))
		end
	end
	local pearl = T >= K.gift and T < K.open + 0.2 and not (w.Short and T < K.fold)
	w.Show(S.pearl.box, pearl)
	S.glow.Brightness = 0
	if pearl then
		local mine = me.Torso.CFrame * V(0, 0.35, -1.9)
		local at = if giving then (S.elder.tipL + UP * 0.7):Lerp(mine, smooth(span(T, K.pearl - 0.05, K.pearl + 0.2))) else mine
		S.pearlAt = at
		putAll(S.pearl, CF(at) * space.Rotation * ANG(0, T, 0), if T > K.open then 1 - smooth(span(T, K.open, K.open + 0.18)) + 0.01 else 1)
		S.glow.Parent.CFrame = CF(at + V(0, 0.5, 1.6))
		S.glow.Brightness = if giving then 1.1 else 1.1 + 2.4 * smooth(span(T, K.fold + 0.3, K.open))
	end
	S.drip.Enabled = T >= K.hero
	S.drip.Parent.CFrame = back * CF(0, -0.6, 0)
	-- a lens that stands half in the water: the edge of the water right before it. The camera moves after this step, so its place is read from the shot
	local i, u = film:Shot()
	local sh = film.shots[i]
	w.Show(S.edge, sh.Split == true)
	if sh.Split then
		local e = if w.Calm then 0.5 else smooth(u)
		local cam, look = sh.Cam[1]:Lerp(sh.Cam[2], e), sh.Look[1]:Lerp(sh.Look[2], e)
		local d = ((look - cam) * V(1, 0, 1)).Unit
		local cf = space * CFrame.lookAlong(V(cam.X, 0, cam.Z) + d * 2.4, d)
		S.pane.CFrame = cf * CF(0, -12, 0)
		putAll(S.lip, cf, 0.24)
	end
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
	w.deck.hide()
end

return X
