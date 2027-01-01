--!nocheck
-- Cine/EventFrost (2026-12-24, docs/FROSTFALL.md): the two films of Boreas' visit, for a player who stands in the hub. Boreas, the sky
-- and the wave are Flight/EventArrival's, on the film's own clock; here is what they do to him. Cine/EventFilm measures the place (c) and
-- takes turns: Play is its first film, EventWays.Frost its second; both go through EventWays, whose kit they use.
--   Snowman: one flake settles on his nose, and he squints at it while Boreas tumbles out of the sky behind his back. The flake is torn away,
--     he digs his heels in; it stops, he wipes his brow, and the wave comes from behind. A heap of snow with two wing tips. It shakes, he breaks
--     out as a snowman, shakes himself, forms a snowball and throws it: it bursts on Boreas' nose, who squints at it, giggles and kicks.
--   Sled: he is proud of the little cloud of his breath. Boreas fills his cheeks, so does he, and both blow at once. The wave knocks his feet
--     away, he lands on his folded wings and rides them in one great curve over the white lawn. He comes to rest and shivers; Boreas throws him
--     a scarf like his own, it whirls round his neck, and both snuggle down into their scarves.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local BodyPose = require(Flight:WaitForChild("BodyPose"))

local EventFrost = {}

local V, CF, ANG, RGB, rad = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB, math.rad
local U = Vector3.yAxis
local WHITE = Color3.new(1, 1, 1)
local WAVE = 0.75 -- seconds from the hit until the wave is over him (Flight/EventArrival)
local COLD = { Brightness = 2.3, OutdoorAmbient = RGB(150, 166, 198), Ambient = RGB(112, 124, 152) }
local SNOWY = { Brightness = 1.75, OutdoorAmbient = RGB(118, 138, 188), Ambient = RGB(88, 104, 148) } -- no brighter, or the white lawn burns out and cloud, snow and pale hair are lost in it

local POSES = { -- degrees; the kit makes each of them a "way..." pose
	Up = { Waist = V(7), Neck = V(20), LArm = V(12, 0, -16), LElbow = V(34), RArm = V(12, 0, 16), RElbow = V(34), LLeg = V(2, 0, -5), RLeg = V(-2, 0, 5) },
	Squint = { RootDrop = V(0.06), Waist = V(-7), Neck = V(-14), LArm = V(14, 0, -32), LElbow = V(58), RArm = V(14, 0, 32), RElbow = V(58), LLeg = V(14, 0, -8), LKnee = V(-22), RLeg = V(6, 0, 8), RKnee = V(-14) },
	Dig = { Root = V(24), Waist = V(-4), Neck = V(-10), LArm = V(98, 0, -18), LElbow = V(16), RArm = V(84, 0, 22), RElbow = V(26), LLeg = V(56, 0, -10), LKnee = V(-14), RLeg = V(28, 0, 10), RKnee = V(-30) },
	Phew = { Waist = V(-5, 0, 5), Neck = V(-6, 0, -9), LArm = V(-8, 0, -16), LElbow = V(22), RArm = V(136, 0, -28), RElbow = V(98), LLeg = V(3, 0, -6), RLeg = V(-3, 0, 6) },
	Peek = { Waist = V(3, -36, 0), Neck = V(4), LArm = V(22, 0, -26), LElbow = V(52), RArm = V(22, 0, 26), RElbow = V(52), LLeg = V(6, 0, -8), LKnee = V(-10), RLeg = V(4, 0, 8), RKnee = V(-8) },
	Star = { Waist = V(4), Neck = V(4), LArm = V(8, 0, -98), LElbow = V(14), RArm = V(8, 0, 98), RElbow = V(14), LLeg = V(2, 0, -20), RLeg = V(2, 0, 20) },
	Belly = { Waist = V(-10), Neck = V(-30), LArm = V(18, 0, -74), LElbow = V(32), RArm = V(18, 0, 74), RElbow = V(32), LLeg = V(0, 0, -14), RLeg = V(0, 0, 14) },
	Shake = { RootDrop = V(0.08), Waist = V(-16), Neck = V(-10), LArm = V(10, 0, -58), LElbow = V(36), RArm = V(10, 0, 58), RElbow = V(36), LLeg = V(20, 0, -14), LKnee = V(-30), RLeg = V(20, 0, 14), RKnee = V(-30) },
	Roll = { Waist = V(-14), Neck = V(-16), LArm = V(50, 0, 18), LElbow = V(62), RArm = V(58, 0, -18), RElbow = V(56), LLeg = V(6, 0, -6), LKnee = V(-8), RLeg = V(2, 0, 6), RKnee = V(-8) },
	Wind = { Waist = V(14, -30, 0), Neck = V(14), LArm = V(96, 0, -8), LElbow = V(6), RArm = V(198, 0, 30), RElbow = V(70), LLeg = V(54, 0, -6), LKnee = V(-42), RLeg = V(-16, 0, 8), RKnee = V(-14) },
	Throw = { Waist = V(-22, 28, 0), Neck = V(20), LArm = V(-30, 0, -30), LElbow = V(30), RArm = V(60, 0, -12), RElbow = V(8), LLeg = V(34, 0, -6), LKnee = V(-30), RLeg = V(-30, 0, 6), RKnee = V(-24) },
	Cold = { Waist = V(-8), Neck = V(-6), LArm = V(46, 0, 24), LElbow = V(96), RArm = V(46, 0, -24), RElbow = V(96), LLeg = V(6, 0, 2), LKnee = V(-8), RLeg = V(2, 0, -2), RKnee = V(-8) },
	Proud = { Waist = V(12), Neck = V(6), LArm = V(-18, 0, -34), LElbow = V(78), RArm = V(-18, 0, 34), RElbow = V(78), LLeg = V(4, 0, -9), RLeg = V(-2, 0, 9) },
	Hah = { Waist = V(-16), Neck = V(6), LArm = V(-34, 0, -30), LElbow = V(20), RArm = V(-34, 0, 30), RElbow = V(20), LLeg = V(16, 0, -5), LKnee = V(-20), RLeg = V(-12, 0, 5), RKnee = V(-6) },
	Full = { RootDrop = V(0.03), Waist = V(20), Neck = V(12), LArm = V(-28, 0, -62), LElbow = V(70), RArm = V(-28, 0, 62), RElbow = V(70), LLeg = V(12, 0, -12), LKnee = V(-8), RLeg = V(-8, 0, 12), RKnee = V(-4) },
	Blow = { Waist = V(-30), Neck = V(26), LArm = V(-58, 0, -30), LElbow = V(8), RArm = V(-58, 0, 30), RElbow = V(8), LLeg = V(44, 0, -6), LKnee = V(-46), RLeg = V(-26, 0, 6), RKnee = V(-8) },
	Thrown = { Root = V(38), RootDrop = V(0.3), Waist = V(8), Neck = V(-18), LArm = V(118, 0, -62), LElbow = V(20), RArm = V(118, 0, 62), RElbow = V(20), LLeg = V(84, 0, -16), LKnee = V(-30), RLeg = V(62, 0, 16), RKnee = V(-52) },
	Ride = { Root = V(54), RootDrop = V(0.94), Waist = V(-14), Neck = V(-20), LArm = V(152, 0, -34), LElbow = V(6), RArm = V(152, 0, 34), RElbow = V(6), LLeg = V(46, 0, -12), LKnee = V(-26), RLeg = V(60, 0, 12), RKnee = V(-46) },
	Sit = { Root = V(6), RootDrop = V(1), Waist = V(2), Neck = V(4), LArm = V(26, 0, -22), LElbow = V(20), RArm = V(26, 0, 22), RElbow = V(20), LLeg = V(90, 0, -20), LKnee = V(-10), RLeg = V(92, 0, 20), RKnee = V(-12) },
	Shiver = { Root = V(2), RootDrop = V(1), Waist = V(-10), Neck = V(-8), LArm = V(46, 0, 26), LElbow = V(98), RArm = V(46, 0, -26), RElbow = V(98), LLeg = V(92, 0, -8), LKnee = V(-34), RLeg = V(94, 0, 8), RKnee = V(-36) },
	Snug = { Root = V(6), RootDrop = V(1), Waist = V(-4), Neck = V(-12, 0, 8), LArm = V(58, 0, 22), LElbow = V(112), RArm = V(58, 0, -22), RElbow = V(112), LLeg = V(90, 0, -14), LKnee = V(-10), RLeg = V(92, 0, 14), RKnee = V(-12) },
}
local known = false

-- what both films need: Boreas, the models of the pack, chunks of snow that fly, the bursts
local function begin(c, k, w)
	if not known then
		known = true
		w.poses(POSES)
	end
	local h = k.H
	local b = { Boreas = require(Flight:FindFirstChild("EventArrival")).Boreas, Chunks = {} }
	local sets = ReplicatedStorage:FindFirstChild("Assets") and ReplicatedStorage.Assets:FindFirstChild("FilmSets")
	-- the parts of a model: { name = { P, At = its place round the model's 0, 0, 0, Size } }; they are there from the first frame, unseen
	function b.model(name)
		local out, src = {}, sets and sets:FindFirstChild(name)
		for _, p in if src then src:GetChildren() else {} do
			if p:IsA("BasePart") then
				local q = p:Clone()
				q.Anchored, q.CanCollide, q.CanQuery, q.CanTouch, q.CastShadow, q.Transparency = true, false, false, false, false, 1
				q.CFrame, q.Parent = CF(k.at(0, 0, -30)), k.Set
				out[(string.gsub(p.Name, "^" .. name .. "_?", ""))] = { P = q, At = p.Position, Size = p.Size }
			end
		end
		return if next(out) then out else nil
	end
	function b.show(q, on)
		local clear = if on then 0 else 1
		if q.P.Transparency ~= clear then
			q.P.Transparency = clear
		end
	end
	function b.put(q, cf, scale) -- a part of a model whose 0, 0, 0 is at cf
		q.P.Size = q.Size * scale
		k.move(q.P, cf * CF(q.At * scale))
	end
	function b.joint(...) -- the first of these of his limbs
		for _, name in { ... } do
			local p = c.Char:FindFirstChild(name)
			if p then
				return p.CFrame
			end
		end
		return FlightFilm.Root().CFrame
	end
	function b.from(p) -- the first picture moves in from the player's own camera to p; where that way leads through him it is a cut
		local eye = c.View.Position
		local way = p - eye
		local near = eye + way * math.clamp((c.P - eye):Dot(way) / math.max(way:Dot(way), 0.01), 0, 1)
		return if (near - c.P).Magnitude < 3.4 * h then nil else 0.45
	end
	function b.nose()
		return b.Boreas.At("Nose") or b.look(34, 0, 16)
	end
	-- where Boreas hovers: before the player, where nothing stands in between
	local seat = nil
	for _, q in { { 34, 14 }, { 27, 14 }, { 34, 22 }, { 27, 22 }, { 34, 14 } } do
		local from = k.at(0, 0, 8.5)
		seat = q
		if not workspace:Spherecast(from, 7, k.at(q[1], 0, q[2]) - from, c.Rays) then
			break
		end
	end
	function b.look(f, r, u) -- where the lens looks to have him in the picture, wherever he hovers
		return k.at(f, r, u + f * (seat[2] / seat[1] - 14 / 34))
	end
	function b.play(L, shots, slow, step, body)
		b.Boreas.Seat = k.at(seat[1], 0, seat[2])
		local film = k.play(L, shots, slow, step, body, function()
			b.Boreas.Speed, b.Boreas.Seat = 1, nil
		end)
		if not film then
			b.Boreas.Seat = nil
		end
		return film
	end

	local rnd = Random.new(5)
	for i = 1, if k.Few then 7 else 12 do
		local ball = b.model("FrostBall")
		if ball then
			local _, q = next(ball)
			table.insert(b.Chunks, { Q = q, From = nil, Way = V(rnd:NextNumber(-1, 1), rnd:NextNumber(0.35, 1.2), rnd:NextNumber(-1, 1)), Big = rnd:NextNumber(0.35, 0.8), Turn = rnd:NextNumber(-9, 9) })
		end
	end
	function b.fling(t, from, wide, fast) -- all the chunks at once, from round a place
		for _, g in b.Chunks do
			g.From, g.At, g.Fast = from + g.Way * wide, t, fast
		end
	end
	function b.chunks(t)
		for _, g in b.Chunks do
			local x = if g.From then t - g.At else 9
			local on = x >= 0 and x < 1.1
			b.show(g.Q, on)
			if on then
				local p = g.From + g.Way * (g.Fast * x) - U * (26 * x * x)
				local floor = c.Foot.Y + 0.2
				b.put(g.Q, CF(p.X, math.max(p.Y, floor), p.Z) * ANG(g.Turn * x, g.Turn, 0), g.Big * k.H * (1 - w.smooth((x - 0.7) / 0.4)))
			end
		end
	end

	local T = FXKit.T
	FlightFilm.Fx("FrostPuff", FXKit.layers(
		FlightFilm.Drum(T.smoke or T.dust, 10, NumberRange.new(8, 20), { 1.4, 3.2, 4.4 }, NumberRange.new(0.45, 0.85), FXKit.cs(RGB(240, 246, 255)), { book = if T.smoke then "once" else nil, light = 0.15, influence = 1, alpha = FXKit.fade(0.25, 0.05, 0.4) }),
		if T.snow then { n = 24, spec = { tex = T.snow, life = NumberRange.new(0.6, 1.3), size = FXKit.seq({ 0.4, 0.55, 0.25 }, 0.3), alpha = FXKit.fade(0, 0.05, 0.6), color = FXKit.cs(WHITE), speed = NumberRange.new(9, 24), drag = 1.4,
			spread = Vector2.new(180, 180), accel = V(0, -13, 0), light = 0.3, spin = NumberRange.new(-200, 200) } } else nil))
	FlightFilm.GroundRing("FrostRing", 4, true)
	b.Rim = k.light(RGB(176, 208, 255))
	k.go(0.05, function() FlightFilm.Light(COLD, 1.2) end)
	k.go(c.K, function() FlightFilm.Light(SNOWY, 0.3) end)
	-- what Boreas does in the film's own time
	function b.act(t, name)
		k.go(t, function() b.Boreas.Act(name) end)
	end
	return b
end

------------------------------------------------------------------------------------------------ the snowman

function EventFrost.Snowman(c, k, w)
	local b = begin(c, k, w)
	local at, h, K, F, track, smooth, out, bump = k.at, k.H, c.K, k.F, w.track, w.smooth, w.out, w.bump
	local flake, heap, man, ball = b.model("FrostFlake"), b.model("FrostHeap"), b.model("FrostMan"), b.model("FrostBall")
	if not (flake and heap and man and ball) then
		k.Set:Destroy()
		return nil
	end
	local _, crystal = next(flake)
	crystal.P.Color = RGB(140, 200, 255) -- or it could not be seen on a white face
	local _, shot = next(ball)
	local LANDS, PULL, TURN, PHEW, FRONT = 1, 2.05, 2.35, 3.6, K + WAVE
	local BURST, SHAKE, BALL, THROW, FAR, HITS = FRONT + 0.88, FRONT + 1.4, FRONT + 1.8, FRONT + 2.16, FRONT + 2.27, FRONT + 2.55
	local HOME = HITS + 1.5
	local L = HOME + 0.75

	-- him: with his back to the light until the flake is gone; then to it; then again not, as he thinks it is over
	local toLens, toLight = CFrame.lookAlong(Vector3.zero, -F), CFrame.lookAlong(Vector3.zero, F)
	local turns = { { 0.04, k.Was }, { 0.36, toLens }, { TURN - 0.18, toLens }, { TURN, toLens * ANG(0, rad(120), 0) }, { TURN + 0.01, toLight }, { PHEW - 0.01, toLight }, { PHEW, toLens }, { BALL - 0.01, toLens }, { BALL, toLight }, { HOME, toLight }, { HOME + 0.01, c.Home } }
	local function hero(t)
		local f = if t < PHEW then track(t, { { TURN + 0.1, 0 }, { PHEW - 0.2, 2.4 } }) elseif t < FRONT then 0.6 * smooth((t - PHEW) / 0.4) else 0
		local up = 0.9 * bump(t, BURST, BURST + 0.34)
		return CF(c.P + (F * f + U * up) * h) * track(t, turns)
	end
	local acts = { { 0, "wayUp", 0.3 }, { LANDS, "waySquint", 0.2 }, { PULL + 0.05, "recoil", 0.14 }, { TURN, "wayDig", 0.16 }, { PHEW - 0.2, "stand", 0.16 }, { PHEW + 0.05, "wayPhew", 0.24 }, { K + 0.12, "wayPeek", 0.18 }, { K + 0.46, "startled", 0.12 },
		{ FRONT, "stand", 0.01 }, { BURST - 0.04, "wayStar", 0.1 }, { BURST + 0.26, "wayBelly", 0.14 }, { SHAKE - 0.04, "wayShake", 0.1 }, { BALL, "wayRoll", 0.1 }, { THROW - 0.16, "wayWind", 0.13 }, { THROW - 0.02, "wayThrow", 0.09 },
		{ HITS + 0.05, "gasp", 0.16 }, { HITS + 0.8, "bellyFold", 0.2 }, { HOME + 0.1, "stand", 0.36 } }

	local shots = {
		{ At = 0, Cam = { k.seen(-5, -2.7, 3.7), k.seen(-4.4, -2.4, 3.5) }, Look = { b.look(8, 1, 6.2), b.look(8, 0.8, 6.5) }, Mm = { 24, 27 }, Hand = 0.25, Ease = "InOut", Blend = b.from(k.seen(-5, -2.7, 3.7)) },
		{ At = TURN, Cam = { k.seen(-7.2, -4.8, 1.3), k.seen(-6.2, -4.5, 1.2) }, Look = { b.look(8, -0.9, 6), b.look(8, -0.5, 6.3) }, Mm = { 19, 21 }, Hand = 0.6, Ease = "Linear" },
		{ At = PHEW, Cam = { k.seen(-9.2, -4.4, 3), k.seen(-8.2, -4, 3.1) }, Look = { b.look(10, 0.2, 7), b.look(10, 0.2, 6.7) }, Mm = { 27, 31 }, Hand = 0.3, Ease = "Linear" },
		{ At = FRONT, Cam = { k.seen(-9.8, 4.2, 2), k.seen(-8.8, 3.8, 2.2) }, Look = { at(0, 0, 3.6), at(0, 0, 3.9) }, Mm = { 21, 24 }, Hand = 0.5, Ease = "Out" },
		{ At = BURST - 0.02, Cam = { k.seen(-11, -3.6, 2.1), k.seen(-9.4, -3.1, 2.6) }, Look = { at(2, -1.5, 4.5), at(2, -1.3, 4.7) }, Mm = { 23, 27 }, Hand = 0.3, Ease = "Out" },
		{ At = BALL, Cam = { k.seen(5.2, 3.2, 2.6), k.seen(4.6, 2.7, 2.8) }, Look = { at(0, 0.1, 3.8), at(0, 0.2, 4) }, Mm = { 24, 27 }, Hand = 0.3, Ease = "Linear" },
		{ At = FAR, Cam = { k.seen(-13, 5.6, 1.5), k.seen(-12.4, 5.4, 1.5) }, Look = { b.look(25, 2.7, 12.8), b.look(25, 2.4, 13.2) }, Mm = { 36, 41 }, Hand = 0.15, Ease = "Linear" }, -- his wings would hide Boreas from any nearer to his back
		{ At = HOME, Cam = { c.Low, c.View.Position }, Look = k.homeLook(HOME + 0.3, L), Mm = { 26, c.Lens }, Ease = "InOut" },
	}

	k.sound(LANDS, "CrystalPing", { Volume = 0.6 })
	k.sound(PULL, "CrystalPing", { Volume = 0.4, Pitch = 1.4 })
	k.sound(TURN + 0.1, "HeelSkid", { For = 1, FadeOut = 0.2, Volume = 0.7 })
	k.go(TURN + 0.3, function() FlightFilm.Emit("FrostRing", CFrame.lookAlong(at(1, 0, 0.3), F), nil, 0.3) end)
	k.sound(PHEW + 0.15, "SighOut", { Volume = 0.9 })
	k.cue(FRONT, { Shake = { 1, 0.4 }, Do = function()
		FlightFilm.Emit("FrostPuff", CF(at(0, 0, 2)), nil, 2)
		b.fling(FRONT, at(0, 0, 3), 1.5 * h, 13 * h)
		c.State.PlaySfx("SnowBurst")
		c.State.PlaySfx("BodyThud", { Volume = 0.6 })
	end })
	local function stir(t, power)
		k.sound(t, "SnowStep", { Volume = 0.7 + 0.3 * power, Pitch = 1.1 - 0.15 * power })
	end
	stir(FRONT + 0.38, 0)
	stir(FRONT + 0.62, 1)
	k.cue(BURST, { Shake = { 0.7, 0.3 }, Do = function()
		FlightFilm.Emit("FrostPuff", CF(at(1.8, 0, 2.8)), nil, 1.2) -- behind him: his face is what counts
		b.fling(BURST, at(1.4, 0, 3.4), 1.6 * h, 15 * h)
		c.State.PlaySfx("SnowBurst")
		c.State.PlaySfx("WingUnfurl", { Volume = 0.6 })
	end })
	k.sound(SHAKE, "WetDogShake", { Volume = 0.9 })
	k.go(SHAKE + 0.16, function()
		FlightFilm.Emit("FrostPuff", CF(at(1.5, 0, 2)), nil, 0.8)
		b.fling(SHAKE + 0.16, at(0.8, 0, 2.6), 1.3 * h, 12 * h)
	end)
	stir(BALL + 0.05, 1)
	stir(BALL + 0.2, 0)
	k.sound(THROW - 0.04, "WhooshFast")
	b.act(HITS, "ouch")
	k.sound(HITS + 0.85, "BoyGiggle")
	k.go(HOME, function() FlightFilm.Day(0, L - HOME) end)
	k.go(HOME + 0.12, function() FlightFilm.Emit("FrostPuff", CF(b.joint("Head").Position), nil, 0.6) end)
	k.mode(0.3, "idle")
	k.mode(HOME + 0.3, nil)

	local up, nose = {}, CF(0, -0.1, -0.7)
	local thrown = nil
	return b.play(L, shots, { { At = BURST + 0.1, Speed = 0.35, For = 0.35, In = 0.05, Out = 0.25 } }, function(t, dt, f)
		b.Boreas.Speed = f.Speed
		c.Put(hero(t))
		b.chunks(t)
		b.Rim(at(if t > BALL and t < FAR then -3 else 3, 2, 6.4), 20, if t < HOME then 1.3 else 0) -- behind him, seen from the lens

		-- the flake: down onto his nose, and off to Boreas
		local face = b.joint("Head")
		local sits = face * CF(nose.Position * h) * ANG(rad(-20), 0, 0)
		b.show(crystal, t < PULL + 0.55)
		if t < LANDS then
			local u = t / LANDS
			local fall = (at(-1.2, 0.5, 9.5)):Lerp(sits.Position, smooth(u)) + F * (0.5 * math.sin(5 * t) * (1 - u)) + k.R * (0.7 * math.cos(4 * t) * (1 - u))
			b.put(crystal, CF(fall) * sits.Rotation * ANG(0.5 * math.sin(3 * t), 0.6 * math.cos(2.6 * t), 1.4 * (1 - u)), (0.6 - 0.24 * u) * h)
		elseif t < PULL then
			b.put(crystal, sits, 0.36 * h)
		elseif t < PULL + 0.55 then
			local x = t - PULL
			b.put(crystal, CF(sits.Position + (F * (3 * x + 60 * x * x) + U * (4 * x + 14 * x * x)) * h) * ANG(9 * x, 0, 12 * x), 0.36 * h)
		end

		-- the heap: thrown up round him, two shakes, apart
		local x, y = t - FRONT, t - BURST
		local stand = CF(at(0, 0, 0)) * toLens * ANG(0, rad(45), 0)
		for name, q in heap do
			local on = x >= 0 and (y < 0 or y < 0.8 and name ~= "Core")
			b.show(q, on)
			if on and y < 0 then
				local grow = 0.35 + 0.65 * out(x / 0.16) + 0.1 * bump(x, 0.06, 0.3)
				local power = bump(x, 0.36, 0.54) + 1.8 * bump(x, 0.6, 0.9)
				b.put(q, stand * CF(0.12 * power * math.sin(61 * t) * h, 0.1 * power * math.abs(math.sin(47 * t)) * h, 0) * ANG(0, 0, rad(1.6 * power * math.sin(53 * t + #name))), grow * h)
			elseif on then
				-- to both sides like a curtain, never at the lens: he stands between them
				local way = stand:VectorToWorldSpace(q.At * V(1, 0, 1))
				way = if name == "Top" then F * 0.6 + k.R * 0.15 + U * 0.9 else F * math.max(way:Dot(F) / way.Magnitude, 0.15) + k.R * math.sign(way:Dot(k.R)) + U * 0.12
				local p = stand * (q.At * h) + (way * (11 * out(y / 0.8)) + U * (6 * y - 17 * y * y)) * h
				local size = h * (1 - 0.95 * smooth((y - 0.25) / 0.5))
				b.put(q, CF(p) * stand.Rotation * ANG(-3 * y * way.Z, 0, 3 * y * way.X) * CF(q.At * -size), size)
			end
		end

		-- what of it sticks to him; the cap and the mittens to the end
		local worn = { Belly = { "LowerTorso", "Torso" }, Chest = { "UpperTorso", "Torso" }, Cap = { "Head" }, HandL = { "LeftHand", "Left Arm" }, HandR = { "RightHand", "Right Arm" } }
		for name, limbs in worn do
			local on = y > -0.05 and t < (if name == "Belly" or name == "Chest" then SHAKE + 0.16 else HOME + 0.12)
			b.show(man[name], on)
			if on then
				b.put(man[name], b.joint(table.unpack(limbs)), h)
			end
		end

		-- the snowball: formed between his hands, thrown at Boreas' nose; it grows, or nobody could see it arrive
		local on = t > BALL + 0.06 and t < HITS
		b.show(shot, on)
		if on then
			local hand = b.joint("RightHand", "Right Arm").Position
			if t < THROW then
				local between = hand:Lerp(b.joint("LeftHand", "Left Arm").Position, 0.5 * (1 - smooth((t - THROW + 0.18) / 0.08)))
				b.put(shot, CF(between) * ANG(9 * t, 4 * t, 0), h * 0.85 * out((t - BALL - 0.06) / 0.2))
			else
				thrown = thrown or hand
				local u = (t - THROW) / (HITS - THROW)
				local way = b.nose() - thrown
				b.put(shot, CF(thrown + way * u ^ 1.7 + U * (0.12 * way.Magnitude * u * (1 - u))) * ANG(12 * t, 0, 0), 0.85 * h + 0.03 * way.Magnitude * u ^ 1.7)
			end
		end
	end, function(t, dt, rig, f)
		table.clear(up)
		if t > LANDS and t < PULL then -- he looks at it from this side and from that
			up.Neck = V(0, 0, rad(11) * math.sin(7.5 * (t - LANDS)))
			up.Waist = V(0, 0, rad(4) * math.sin(7.5 * (t - LANDS)))
		elseif t > TURN and t < PHEW - 0.2 then
			up.Waist = V(0, 0, rad(3) * math.sin(31 * t))
		elseif t > SHAKE and t < BALL then
			up.Root = V(0, rad(38) * math.sin(27 * (t - SHAKE)) * (1 - smooth((t - SHAKE - 0.25) / 0.16)), 0)
		elseif t > BALL and t < THROW - 0.16 then
			up.LArm, up.RArm = V(rad(10) * math.sin(26 * t)), V(-rad(10) * math.sin(26 * t))
		elseif t > HITS + 0.9 and t < HOME + 0.2 then
			up.Waist = V(rad(5) * math.sin(17 * t))
		end
		w.act(rig, t, acts, up)
		BodyPose.Ground(rig)
		local me = FlightFilm.Root().CFrame
		local eye = if t < LANDS then crystal.P.Position elseif t < PULL + 0.04 then me * V(0, 1.05 * h, -2 * h) elseif t < TURN then crystal.P.Position elseif t < PHEW then b.nose() elseif t < K + 0.12 then f.view.Position elseif t < FRONT then at(7, -5, 6)
			elseif t < BURST + 0.24 then f.view.Position elseif t < BURST + 0.45 then me * V(0, 0.2 * h, -1.6 * h) elseif t < BALL then f.view.Position elseif t < THROW - 0.18 then me * V(0, 0.9 * h, -2 * h) elseif t < HOME then b.nose() else c.View.Position
		c.Watch(rig, eye, dt * (if t < LANDS then 9 else 14), 44, 40, up.Neck)
		-- his wings: drawn to Boreas with everything else; two tips out of the heap; wide as he breaks out; folded for the snowman's figure
		local pulled = smooth((t - TURN) / 0.15) * (1 - smooth((t - PHEW + 0.25) / 0.2))
		local buried = if t > FRONT and t < BURST + 0.5 then 1 - smooth((t - BURST - 0.1) / 0.3) else 0
		-- folded while Boreas is to be seen behind him, and for the snowman's figure
		local folded = if t < TURN then smooth((t - 0.1) / 0.3) elseif t < PHEW then 0 elseif t < FRONT then 1 else smooth((t - BURST - 0.1) / 0.3) * (1 - smooth((t - HOME) / 0.4))
		k.wings(math.max(pulled, buried, folded), function(j)
			if buried > 0.5 then
				local tick = 9 * bump(t, FRONT + 0.36, FRONT + 0.54) * math.sin(50 * t) + 14 * bump(t, FRONT + 0.6, BURST) * math.sin(44 * t)
				return if j.Outer then { 0, 6, 14 + tick } else { 0, 14, 58 + 0.5 * tick }
			elseif pulled > 0.05 then
				return if j.Outer then { 0, -34 + 6 * math.sin(38 * t), 4 } else { 0, -30, 12 + 5 * math.sin(33 * t) }
			end
			return if j.Outer then { 0, 20, -10 } else { 0, 72, if j.Top then 0 else -20 }
		end)
	end)
end

------------------------------------------------------------------------------------------------ the sled

function EventFrost.Sled(c, k, w)
	local b = begin(c, k, w)
	local at, h, K, F, track, smooth, out, bump = k.at, k.H, c.K, k.F, w.track, w.smooth, w.out, w.bump
	local FRONT, BLOW = K + WAVE, K - 0.45
	local LAND, REST = FRONT + 0.36, FRONT + 2.35
	local SIT, HOME = REST + 0.02, REST + 1.65
	local GIVEN, WORN = SIT + 0.38, SIT + 0.72 -- the scarf leaves Boreas' hand, and is round his neck
	local L = HOME + 0.75

	-- the curve: a circle through where he stands, wherever the lawn is even and free. It begins with the wind, away from Boreas
	local e, side, turn, round = nil, nil, 1, 0
	for _, far in { 9.5, 8, 6.6, 5.4 } do
		for _, a in { 90, -90, 65, -65, 115, -115, 140, -140, 40, -40 } do
			local x, y = math.cos(rad(a)), math.sin(rad(a))
			local s = if y > 0 then 1 else -1
			local free, last = true, at(0, 0, 1.3)
			for n = 1, 16 do
				local v = n / 16 * 2 * math.pi
				local f, r = far * (x * (1 - math.cos(v)) - s * y * math.sin(v)), far * (y * (1 - math.cos(v)) + s * x * math.sin(v))
				local d = k.lawn(f, r)
				local here = at(f, r, 1.3)
				if not d or math.abs(d) > 0.3 or workspace:Raycast(last, here - last, c.Rays) then
					free = false
					break
				end
				last = here
			end
			if free then
				e, side, turn, round = V(x, y, 0), V(-s * y, s * x, 0), s, far
				break
			end
		end
		if e then
			break
		end
	end
	local scarves = b.model("FrostScarf")
	if not (e and scarves) then
		k.Set:Destroy()
		return nil
	end
	local _, scarf = next(scarves)
	local function ring(v, wide) -- the place at angle v of the curve, `wide` studs outside it
		local d = e * (round - (round + (wide or 0)) * math.cos(v)) + side * ((round + (wide or 0)) * math.sin(v))
		return d.X, d.Y
	end
	local function ahead(v)
		local d = e * math.sin(v) + side * math.cos(v)
		return (F * d.X + k.R * d.Y).Unit
	end
	local SLIP = 0.55 -- radians, in the air
	local function gone(t) -- how far round he is
		if t < LAND then
			return SLIP * math.clamp((t - FRONT) / (LAND - FRONT), 0, 1) ^ 1.3
		end
		return SLIP + (2 * math.pi - SLIP) * math.sin(math.pi / 2 * math.clamp((t - LAND) / (REST - LAND), 0, 1)) ^ 1.1
	end

	local toLight = CFrame.lookAlong(Vector3.zero, F)
	local rest = CFrame.lookAlong(Vector3.zero, ahead(2 * math.pi))
	local function hero(t)
		if t < FRONT then
			return CF(c.P) * track(t, { { 0.04, k.Was }, { 0.36, toLight }, { FRONT, toLight } })
		elseif t > HOME then
			return CF(c.P) * c.Home
		end
		local v = gone(t)
		local f, r = ring(v)
		local slide = smooth((t - LAND + 0.1) / 0.15) * (1 - smooth((t - REST + 0.25) / 0.25))
		local up = 2.1 * bump(t, FRONT, LAND) + 0.35 * slide + 0.3 * bump(t, LAND, LAND + 0.28)
		-- thrown on his back he still looks at Boreas; then he turns with the ride, feet first
		local way = CFrame.lookAlong(Vector3.zero, ahead(v))
		return CF(c.P + (F * f + k.R * r + U * up) * h) * toLight:Lerp(way, smooth((t - LAND) / 0.24)) * ANG(0, 0, -turn * rad(13) * slide)
	end
	local acts = { { 0, "wayCold", 0.3 }, { 0.42, "wayHah", 0.14 }, { 0.72, "wayProud", 0.18 }, { 1, "wayFull", 0.24 }, { 1.36, "wayHah", 0.1 }, { 1.78, "wayUp", 0.2 }, { 2.5, "wayFull", 0.9 }, { BLOW - 0.02, "wayBlow", 0.1 }, { FRONT - 0.06, "wayThrown", 0.16 },
		{ LAND - 0.06, "wayRide", 0.16 }, { SIT - 0.16, "waySit", 0.2 }, { SIT + 0.08, "wayShiver", 0.16 }, { WORN + 0.04, "waySnug", 0.22 }, { HOME + 0.01, "stand", 0.3 } }

	------------------------------------------------------------------------------------------------ his breath, the track, the spray

	local wads = {} -- { from, seconds, how big, how far }
	for i, q in { { 0.48, 0.5, 1.5 }, { 0.53, 0.36, 1.2 }, { 1.4, 1, 2.6 }, { 1.44, 0.8, 2 }, { 1.5, 0.62, 1.5 }, { BLOW + 0.02, 1.2, 4.6 }, { BLOW + 0.07, 1, 3.6 }, { BLOW + 0.14, 0.8, 2.8 } } do
		local p = FlightFilm.Cloud(if i % 2 == 0 then "Wad1" else "Wad2", 1, CF(at(0, 0, -30)), RGB(244, 249, 255))
		if p then
			p.Parent, p.Transparency = k.Set, 1
			table.insert(wads, { P = p, Size = p.Size / math.max(p.Size.X, p.Size.Y, p.Size.Z), From = q[1], Big = q[2], Far = q[3], I = i })
		end
	end
	local function breath(t)
		for _, q in wads do
			local x = t - q.From
			local life = if q.From < BLOW then 1 else FRONT - q.From
			local on = x > 0 and x < life
			q.P.Transparency = if on then 0.75 * smooth((x / life - 0.55) / 0.45) else 1
			if on then
				local face = b.joint("Head")
				q.Mouth = q.Mouth or CFrame.lookAlong(face * V(0, -0.3 * h, -0.75 * h), F)
				-- the second one is drawn off by Boreas, over the lens
				local off = if q.From > 1 and q.From < BLOW then 26 * math.max(t - 1.85, 0) ^ 2 else 0
				local p = q.Mouth * V((0.3 * (q.I % 3 - 1)) * h * out(2 * x), (0.35 * x + 0.5 * off) * h, -(q.Far * out(1.2 * x) + off) * h)
				q.P.Size = q.Size * (q.Big * h * (0.3 + 0.7 * out(3 * x)))
				k.move(q.P, CF(p) * ANG(1.6 * x + q.I, q.I, 0))
			end
		end
	end
	-- a groove in the snow: its floor in blue shade, deeper blue along its middle, snow thrown up in lumps on both sides and round its beginning, crumbs beyond
	local track1, STEPS, dice = {}, if k.Few then 20 else 32, Random.new(9)
	local function groove(v, size, color, cf)
		local p = FlightFilm.Cloud("Bit", 1, cf, color)
		if p then
			p.Size, p.Transparency, p.Parent = size * h, 1, k.Set
			table.insert(track1, { V = v, P = p })
		end
	end
	local function heaped(v, spot, wide)
		groove(v, V(0.5, 0.4, 0.9) * V(dice:NextNumber(0.8, 1.3), dice:NextNumber(0.7, 1.4), wide), RGB(222, 232, 250), spot * ANG(rad(dice:NextNumber(-8, 8)), rad(dice:NextNumber(-14, 14)), rad(dice:NextNumber(-16, 16))))
	end
	for i = 1, STEPS do
		local v = SLIP + (2 * math.pi - SLIP) * (i - 0.5) / STEPS
		local f, r = ring(v)
		local long = (2 * math.pi - SLIP) / STEPS * round
		local mid = CFrame.lookAlong(at(f, r, 0.03 + 0.012 * (i % 2)), ahead(v)) -- (0.012: each lies over the next one's end, not in one plane with it)
		local first = i == 1
		table.insert(track1, { V = v, P = k.part(V(if first then 1.5 else 2.1, 0.05, long * 1.12), RGB(118, 144, 200), mid, 1) })
		table.insert(track1, { V = v, P = k.part(V(if first then 0.7 else 1.1, 0.05, long * 1.1), RGB(92, 120, 186), mid * CF(0, 0.03 * h, 0), 1) })
		for _, s in { 1, -1 } do
			heaped(v, mid * CF((if first then 0.95 else 1.22) * s * h, 0.08 * h, 0), long * 1.25)
			if i % 3 == (s + 1) / 2 then
				local a = dice:NextNumber(0.2, 0.42)
				groove(v, V(a, a, a), RGB(232, 240, 252), mid * CF(dice:NextNumber(1.7, 2.5) * s * h, 0.1 * h, dice:NextNumber(-0.5, 0.5) * long * h) * ANG(0, i, 0))
			end
		end
		if first then
			for _, a in { -50, 0, 50 } do
				heaped(v, mid * ANG(0, rad(a), 0) * CF(0, 0.08 * h, (0.5 * long + 0.55) * h) * ANG(0, rad(90), 0), 0.9)
			end
		end
	end
	local T = FXKit.T
	local sledge = k.part(V(3, 0.4, 1.4), WHITE, CF(c.Foot), 1)
	local spray = if T.snow then FXKit.emitter(sledge, { tex = T.smoke or T.snow, book = if T.smoke then "once" else nil, life = NumberRange.new(0.4, 0.8), size = FXKit.seq({ 0.8, 2, 2.8 }, 0.3), alpha = FXKit.fade(0.35, 0.05, 0.4), color = FXKit.cs(RGB(240, 246, 255)), speed = NumberRange.new(5, 11),
		spread = Vector2.new(40, 40), accel = V(0, -8, 0), light = 0.15, influence = 1, shape = Enum.ParticleEmitterShape.Box, rate = 42 * FXKit.DeviceScale }) else nil
	local flakes = if T.snow then FXKit.emitter(sledge, { tex = T.snow, life = NumberRange.new(0.5, 1), size = FXKit.seq({ 0.4, 0.5, 0.2 }, 0.3), alpha = FXKit.fade(0, 0.05, 0.5), color = FXKit.cs(WHITE), speed = NumberRange.new(8, 17), spread = Vector2.new(50, 50),
		accel = V(0, -20, 0), light = 0.3, shape = Enum.ParticleEmitterShape.Box, rate = 46 * FXKit.DeviceScale }) else nil

	------------------------------------------------------------------------------------------------ the lens

	local function body() -- his middle
		return FlightFilm.Root().Position - U * (0.9 * h)
	end
	local PASS = 3 -- where on the curve he comes by the first lens of the ride
	local pf, pr = ring(PASS, 2.6)
	local by = k.seen(pf, pr, 1.5)
	local hf, hr = ring(math.pi * 1.32, 6)
	local high = k.seen(hf, hr, 9)
	local cut = LAND + 0.1
	while gone(cut) < PASS + 0.05 and cut < REST - 0.8 do
		cut += 0.02
	end
	local middle = at(e.X * round, e.Y * round, 0)
	local shots = {
		{ At = 0, Cam = { k.seen(5, 2.4, 4.4), k.seen(4.3, 2, 4.2) }, Look = { at(0, 0, 3.9), at(0.3, 0.1, 4.2) }, Mm = { 27, 32 }, Hand = 0.25, Ease = "InOut", Blend = b.from(k.seen(5, 2.4, 4.4)) },
		{ At = 1.95, Cam = { k.seen(-15, 1, 8.4), k.seen(-13, 0.8, 7.6) }, Look = { b.look(20, -0.4, 10.4), b.look(20, -0.4, 10.6) }, Mm = { 20, 22 }, Hand = 0.4, Ease = "Linear" },
		{ At = BLOW - 0.3, Cam = { k.seen(-4.6, 3.6, 3.9), k.seen(-5.2, 4, 3.6) }, Look = { b.look(9, 0.5, 6.3), b.look(9, 0.3, 6.6) }, Mm = { 25, 22 }, Hand = 0.5, Ease = "Linear" },
		{ At = FRONT, Cam = function() return by end, Look = body, Mm = { 26, 19 }, Hand = 0.4, Ease = "Linear" },
		{ At = cut, Cam = function() return high end, Look = function() return middle:Lerp(body(), 0.62) end, Mm = { 19, 23 }, Roll = { -5 * turn, 0 }, Hand = 0.3, Ease = "InOut" },
		{ At = SIT, Cam = { k.seen(-6.6, -3.2, 1.5), k.seen(-5.6, -2.9, 1.5) }, Look = { b.look(9, 0.3, 5.1), b.look(9, 0.4, 5.4) }, Mm = { 26, 30 }, Hand = 0.2, Ease = "Linear" },
		{ At = HOME, Cam = { c.Low, c.View.Position }, Look = k.homeLook(HOME + 0.3, L), Mm = { 26, c.Lens }, Ease = "InOut" },
	}

	k.sound(0.44, "BreathPuff", { Volume = 0.9 })
	k.sound(1, "BreathIn", { Volume = 0.8, Pitch = 1.15 })
	k.sound(1.38, "BreathPuff")
	k.sound(2.75, "BreathIn")
	k.sound(BLOW, "Pfff", { Volume = 0.9 })
	k.cue(FRONT, { Shake = { 1, 0.4 }, Do = function()
		FlightFilm.Emit("FrostPuff", CF(at(1, 0, 1.6)), nil, 1.5)
		b.fling(FRONT, at(0.5, 0, 1.4), 1.2 * h, 12 * h)
		c.State.PlaySfx("SnowBurst")
	end })
	k.cue(LAND, { Shake = { 0.6, 0.25 }, Do = function()
		c.State.PlaySfx("HueSplat")
		c.State.PlaySfx("IceSkate", { For = REST - LAND, FadeOut = 0.4 })
		for _, q in { spray, flakes } do
			q.Enabled = true
		end
	end })
	k.sound(LAND + 0.4, "BoyGiggle")
	k.sound(REST - 0.3, "HeelSkid", { For = 0.4, FadeOut = 0.15, Volume = 0.8 })
	k.go(REST - 0.05, function()
		for _, q in { spray, flakes } do
			q.Enabled = false
		end
		FlightFilm.Emit("FrostPuff", CF(at(-0.6, 0, 1.2)), nil, 1.6)
		c.State.PlaySfx("SnowBurst", { Volume = 0.7 })
	end)
	b.act(SIT + 0.12, "give")
	k.sound(GIVEN, "WhooshFast", { Land = WORN - GIVEN, Volume = 0.6, Pitch = 1.2 })
	k.sound(WORN, "SnowStep", { Volume = 0.5, Pitch = 1.4 })
	b.act(WORN + 0.1, "tuck")
	k.go(HOME, function() FlightFilm.Day(0, L - HOME) end)
	k.go(HOME + 0.1, function() FlightFilm.Emit("FrostPuff", CF(b.joint("Head").Position), nil, 0.5) end)
	k.mode(0.3, "idle")
	k.mode(HOME + 0.3, nil)

	local up, hand = {}, nil
	return b.play(L, shots, { { At = LAND + 0.3, Speed = 0.6, For = 0.3, In = 0.1, Out = 0.25 } }, function(t, dt, f)
		b.Boreas.Speed = f.Speed
		c.Put(hero(t))
		b.chunks(t)
		breath(t)
		local riding = t > LAND and t < HOME + 0.3
		b.Rim(if riding and t < SIT then f.view.Position:Lerp(body(), 0.55) else at(3, 2, 6), if riding then 14 else 20, if t >= HOME then 0 elseif riding then 0.6 else 1.2)
		local v = gone(t)
		for _, q in track1 do
			local clear = if t > LAND and v > q.V then smooth((t - HOME) / 0.6) else 1
			if q.Clear ~= clear then
				q.Clear = clear
				q.P.Transparency = clear
			end
		end
		if riding then
			k.move(sledge, CFrame.lookAlong(FlightFilm.Root().Position * V(1, 0, 1) + U * (c.Foot.Y + 0.3), -ahead(v)) * CF(-turn * h, 0, 0) * ANG(rad(50), 0, 0))
		end
		local on = t > GIVEN and t < HOME + 0.1
		b.show(scarf, on)
		if on then -- whirling over from his hand, down round the neck, one more turn and it sits
			local chest = c.Char:FindFirstChild("UpperTorso") or c.Char:FindFirstChild("Torso")
			local neck = chest.CFrame * CF(0, chest.Size.Y / 2, 0)
			local size = math.clamp(c.Char.Head.Size.X / 1.2, 0.8, 1.4)
			local u = math.clamp((t - GIVEN) / (WORN - GIVEN), 0, 1)
			hand = hand or b.nose() + U * (2 * h)
			local spot = hand:Lerp(neck.Position + U * (1.9 * h * (1 - u ^ 3)), u) + U * (4 * h * math.sin(math.pi * u))
			b.put(scarf, CF(spot) * neck.Rotation * ANG(0, 14 * (1 - out((t - GIVEN) / (WORN - GIVEN + 0.25))), 0), size * (1 + 1.2 * (1 - u) + 0.22 * bump(t, WORN, WORN + 0.2)))
		end
	end, function(t, dt, rig, f)
		table.clear(up)
		if t < 0.42 then
			up.LArm, up.RArm = V(rad(7) * math.sin(30 * t)), V(-rad(7) * math.sin(30 * t))
		elseif t > BLOW - 0.6 and t < BLOW then -- full to the brim
			up.Waist = V(0, 0, rad(2) * math.sin(44 * t))
		elseif t > LAND and t < SIT then
			up.LArm, up.RArm = V(rad(9) * math.sin(13 * t)), V(rad(9) * math.cos(11 * t))
		elseif t > SIT + 0.08 and t < WORN then
			up.Waist, up.Neck = V(0, 0, rad(3) * math.sin(46 * t)), V(0, 0, rad(4) * math.sin(41 * t))
		elseif t > WORN and t < HOME then -- down into it, from side to side
			up.Neck = V(0, 0, rad(9) * math.sin(9 * (t - WORN)) * (1 - smooth((t - WORN - 0.3) / 0.5)))
		end
		w.act(rig, t, acts, up)
		if t < FRONT or t > HOME then
			BodyPose.Ground(rig)
		end
		local eye = if t < 1.8 then f.view.Position elseif t < FRONT then b.nose() elseif t < LAND then f.view.Position elseif t < REST - 0.1 then FlightFilm.Root().Position + ahead(gone(t)) * 12 + U * 2 elseif t < WORN then FlightFilm.Root().CFrame * V(0, 0, -1.6 * h) elseif t < HOME then f.view.Position else c.View.Position
		c.Watch(rig, eye, dt * 13, 44, 40)
		-- his wings: out of the way of his breath, then the sled: hanging down and forward under his back and his legs
		local sled = smooth((t - FRONT) / 0.2) * (1 - smooth((t - REST + 0.1) / 0.3))
		local behind = if t > HOME then 1 - smooth((t - HOME) / 0.4) else smooth((t - 0.1) / 0.4)
		k.wings(math.max(sled, behind), function(j)
			local a = if j.Outer then { 0, 20, -10 } else { 0, 66, if j.Top then 0 else -20 }
			local s = if j.Outer then { 0, 4, -8 } else { -44, 4, if j.Top then -80 else -86 }
			for n = 1, 3 do
				a[n] += (s[n] - a[n]) * sled
			end
			return a
		end)
	end)
end

-- the first film; nil = no room for it, or not all of its models are there: then Boreas comes without one
function EventFrost.Play(c)
	local ok, film = pcall(function()
		return require(script.Parent:FindFirstChild("EventWays")).Frost(c, true)
	end)
	if ok then
		return film
	end
	warn("[EventFilm] EventFrost: " .. tostring(film))
	require(Flight:FindFirstChild("EventArrival")).Boreas.Seat = nil
	local left = FlightFilm.Room():FindFirstChild("EventWays")
	if left then
		left:Destroy()
	end
	return nil
end

return EventFrost
