--!nocheck
-- Cine/SetsMoon (2026-12-23; made anew 2026-12-28 on Cine/WingStage; docs/SET_FILMS.md "5 Lunar Crystal"): "The seed". One place, a crater of the
-- moon before a huge blue planet. He sinks down without weight, crosses the ground in two long slow leaps towards a closed crystal bud as high as a
-- house, and touches the point of a small crystal. Light runs from it through the cracks of the ground to the bud, crystals rise all round, and the bud
-- opens like a star. Eight of its crystals fly to his back and become his wings.
local Lighting = game:GetService("Lighting")
local FXKit = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))
local WingStage = require(script.Parent:WaitForChild("WingStage"))

local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, rad, rgb = Vector3.new, CFrame.new, CFrame.Angles, math.rad, Color3.fromRGB
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, UP = Color3.new(1, 1, 1), Vector3.yAxis
local GLOW = rgb(150, 205, 245) -- laid over the light in the cracks once its front has gone by
local PALE, ICE, VEIN, DUST, ASLEEP = rgb(226, 246, 255), rgb(150, 206, 255), rgb(96, 190, 255), rgb(196, 198, 240), rgb(126, 130, 206)

local AIR = Sets.Section(5, { ClockTime = 16, Brightness = 1.9 }) -- the light of section 5, the sun low from the left, so weaker: it stands square on the walls

WingStage.Poses({
	moonFloat = { Waist = { 8 }, Neck = { 2 }, LArm = { 18, 0, -78 }, RArm = { 6, 0, 70 }, LElbow = { 26 }, RElbow = { 32 }, LLeg = { 26, 0, -12 }, RLeg = { -8, 0, 11 }, LKnee = { -52 }, RKnee = { -24 } },
	moonLand = { RootDrop = 0.36, Waist = { -22 }, Neck = { 16 }, LArm = { -34, 0, -58 }, RArm = { -34, 0, 58 }, LElbow = { 20 }, RElbow = { 20 }, LLeg = { 66, 0, -10 }, RLeg = { 42, 0, 10 }, LKnee = { -96 }, RKnee = { -80 } },
	-- the slow leaps: one leg far ahead, the arms balance
	moonBound = { Waist = { 6 }, Neck = { 6 }, LArm = { 44, 0, -76 }, RArm = { -34, 0, 70 }, LElbow = { 18 }, RElbow = { 22 }, LLeg = { 66, 0, -6 }, RLeg = { -38, 0, 6 }, LKnee = { -56 }, RKnee = { -26 } },
	moonBoundB = { Waist = { 6 }, Neck = { 6 }, LArm = { -34, 0, -70 }, RArm = { 44, 0, 76 }, LElbow = { 22 }, RElbow = { 18 }, LLeg = { -38, 0, -6 }, RLeg = { 66, 0, 6 }, LKnee = { -26 }, RKnee = { -56 } },
	moonReach = { Root = { -6 }, RootDrop = 0.06, Waist = { -10, 18 }, Neck = { 10, -10, 8 }, LArm = { 16, 0, -46 }, RArm = { 84, 0, 2 }, LElbow = { 34 }, RElbow = { 6 }, LLeg = { 26, 0, -10 }, RLeg = { -8, 0, 8 }, LKnee = { -28 }, RKnee = { -12 } },
	moonWonder = { Waist = { 8, -6 }, Neck = { 6, 6, -8 }, LArm = { 26, 0, -66 }, RArm = { 34, 0, 62 }, LElbow = { 44 }, RElbow = { 40 }, LLeg = { 8, 0, -10 }, RLeg = { -6, 0, 9 }, LKnee = { -14 }, RKnee = { -8 } },
	moonHang = { Waist = { 12 }, Neck = { 14 }, LArm = { 16, 0, -96 }, RArm = { 16, 0, 96 }, LElbow = { 26 }, RElbow = { 26 }, LLeg = { -6, 0, -12 }, RLeg = { 24, 0, 12 }, LKnee = { -20 }, RKnee = { -56 } },
})

-- the great bud: rows of scales from the foot to the tip (the same list as BUD in tools/art/wing_sets_moon.py, B times as large): how many, foot
-- (distance from the middle, height), tip, size, turn; then how many degrees each falls open, how far its foot moves in it, and when
local B, BUD = 1.8, V(0, 0, -42)
local SCALES = {}
for _, q in { { 8, 4.6, -2.6, 10.6, 13, 1.12, 0, 40, V(0, 2, 0), 0 }, { 8, 7.6, 4, 4, 20.6, 1.12, 0.5, 50, V(-2.6, 0, 0), 0.12 }, { 5, 4.6, 12, 0.9, 27, 1.03, 0.2, 27, V(-2.2, -5, 0), 0.24 } } do
	for i = 0, q[1] - 1 do
		local a = 2 * math.pi * (i + q[7]) / q[1]
		local out = V(math.sin(a), 0, math.cos(a))
		local foot, tip = out * q[2] + UP * q[3], out * q[4] + UP * q[5]
		local y = (tip - foot).Unit
		local z = (out - y * out:Dot(y)).Unit
		table.insert(SCALES, { foot = BUD + foot * B, rot = CFrame.fromMatrix(Vector3.zero, y:Cross(z), y, z), axis = UP:Cross(out), size = q[6] * B, fall = rad(q[8]), move = (out * q[9].X + UP * q[9].Y) * B, wait = q[10] })
	end
end
-- crystals in the crater's floor: which, degrees from -Z toward +X, distance, size, turn; true = it stands there from the beginning
local FIELD = { { "A", -66, 50, 1.35, 30, true }, { "A", 64, 52, 1.3, 330, true }, { "B", -78, 34, 1.1, 80 }, { "B", 80, 36, 1.15, 220 }, { "C", -66, 21, 1.1, 0 }, { "C", 72, 23, 1.2, 40 }, { "C", -106, 26, 1.1, 10 }, { "C", 100, 24, 1.2, 60 },
	{ "A", -28, 84, 1.5, 120 }, { "A", 30, 86, 1.6, 260 }, { "B", -118, 46, 1.3, 170 }, { "B", 112, 46, 1.2, 100 } }
-- the crater's wall is section 5's own: degrees, distance, size, height of its middle (its foot is deep in the ground)
local WALLS = { { 0, 132, 0.7, -34 }, { 62, 130, 0.72, -6 }, { -62, 130, 0.72, -10 }, { 122, 128, 0.7, -4 }, { -122, 128, 0.7, -8 }, { 180, 130, 0.72, -12 } }
local TALL = { A = 21, B = 13.5, C = 6.6 }
local AWAY = CF(0, -200, 0)
local PIECES, NOTES = { "Arm", "P1_1", "P4_1", "P7_1" }, { 1, 1.122, 1.26, 1.335, 1.498, 1.682, 1.888, 2 } -- the bones of a wing at which its four crystals arrive, and their notes

local function polar(a, r, y) -- a = degrees from -Z toward +X
	return V(r * math.sin(rad(a)), y, -r * math.cos(rad(a)))
end
local function over(u) -- there fast, a little too far, and back
	u = math.clamp(u, 0, 1) - 1
	return 1 + 2.2 * u * u * u + 1.2 * u * u
end
local function lands(K, n) -- when crystal n of the eight is on his back
	return K.grow + (K.up - K.grow) * (0.14 + 0.07 * n)
end
local function spot(w, n)
	return Sets.OnBone(w.new.Model, (if n % 2 == 1 then "WingL_" else "WingR_") .. PIECES[(n + 1) // 2], Vector3.zero, 1) or w.Me.Torso.Position
end

local function build(w)
	local S = { scales = {}, field = {}, veins = {}, fly = {} }
	w.Prop("MoonFloor", CF())
	S.behind = {} -- the walls behind him: only the close picture looks that way
	for i, q in WALLS do
		local wall = w.Prop("CraterRim", CFrame.lookAt(polar(q[1], q[2], q[4]), V(0, q[4], 0)), q[3])
		if q[1] > 0 and i <= 5 then -- the sun stands on the right ones
			Sets.Paint(Sets.Parts(wall), rgb(180, 182, 214))
		end
		if i > 5 then
			table.insert(S.behind, wall)
		end
	end
	w.Prop("MoonPlanet", CF(0, 92, -340))
	w.Flow({ From = V(-200, 92, -352), To = V(200, 92, -352), W0 = 400, Speed = 0, Tile = 400, Alpha = 0.35, Tex = TX.glow }).Color = ColorSequence.new(rgb(110, 170, 255))
	local veins = w.Prop("MoonVeins", CF())
	for i = 1, 9 do
		S.veins[i] = Sets.Parts(veins, "GlowV" .. i)[1]
		S.veins[i].Transparency = 1
	end
	S.sparks = w.Emitter(CF(0, 0.2, -4), V(84, 0.4, 76), { tex = TX.star4, rate = 16, life = NumberRange.new(1.4, 2.6), size = FXKit.seq({ 0.1, 0.55, 0 }, 0.35), alpha = FXKit.fade(0, 0.2, 0.6), color = ColorSequence.new(PALE, VEIN), light = 1,
		speed = NumberRange.new(1.5, 4), accel = V(0, 0.8, 0), dir = Enum.NormalId.Top, spread = Vector2.new(12, 12) }) -- what rises out of the cracks with the light
	S.low = {}
	for i, at in { V(-9, 1.2, 14), V(9, 1.2, 12), V(0, 1.2, -14) } do -- and what it throws on the stones beside them
		S.low[i] = w.Light(17)
		S.low[i].Color, S.low[i].Parent.Position = VEIN, w.P(at.X, at.Y, at.Z)
	end
	for i, s in SCALES do
		local m = w.Prop("MoonShard", CF(s.foot) * s.rot, s.size)
		S.scales[i] = { m = m, edge = Sets.Parts(m, "GlowEdge")[1], all = Sets.Parts(m) }
	end
	for i, q in FIELD do
		S.field[i] = w.Prop("MoonSpire" .. q[1], AWAY, q[4])
	end
	for n = 1, 8 do
		S.fly[n] = w.Prop("MoonShard", AWAY, 0.2)
	end
	S.small = w.Prop("MoonShard", CF(0, -0.6, 0), 0.28)
	S.smallEdge = Sets.Parts(S.small, "GlowEdge")[1]
	S.heart = w.Flow({ From = BUD + V(-29, 20, 0), To = BUD + V(29, 20, 0), W0 = 58, Speed = 0, Tile = 58, Alpha = 1, Tex = TX.glow })
	S.heart.Color = ColorSequence.new(ICE)
	S.core, S.key = w.Light(60), w.Light(30) -- the crystals' light; what falls on him from the lens
	S.core.Color, S.key.Color = rgb(150, 214, 255), rgb(236, 240, 255)
	return S
end

return WingStage.New({
	Slot = "Moon", Tier = 5, Build = build,
	Sky = 4, Haze = AIR.Haze, Light = AIR.Light, Grade = AIR.Grade, Cloud = DUST, Dust = DUST, -- the road of violet block stars, which stands over section 5 in the game too
	Bed = "BedMoon", Cue = "CueMoon", Sound = { land = "MoonStep", grab = "CrystalRing", answer = false },
	Pose = { arrive = "moonFloat", land = "moonLand", walkA = "moonBound", walkB = "moonBoundB", reach = "moonReach", mine = "moonWonder", leap = "moonFloat", hang = "moonHang" },
	WalkStep = 0.9,
	Arrive = function(u) -- he turns once as he sinks, and has seen it when he is down
		return CF(0, 22 * (1 - u) ^ 1.3, 46) * ANG(0, rad(170 * (1 - smooth(u))), 0)
	end,
	Walk = { V(0, 0, 46), V(0, 0, 16) }, Touch = CF(0, 0, 2.9), Floor = V(0, 0, 15), Hang = V(0, 30, 23),
	Bits = { rgb(226, 220, 212), rgb(176, 172, 196), ICE }, -- the moon's own stone, and crystal
	Grow = { From = { V(-11, 18, -32), V(11, 20, -32), V(-18, 11, -28), V(18, 12, -28) }, Colors = { PALE, ICE, VEIN }, Tint = PALE,
		Swell = function(u) -- crystals: the pair grows with every one that arrives
			return 0.15 + 0.85 * smooth(span(u, 0.18, 0.82))
		end,
		Each = function(e, u)
			e.p.Transparency = 1 - (1 - (e.trans or 0)) * smooth(span(u, 0.16, 0.34))
		end },
	Shots = function(w, K, chest)
		local function rise() -- the lens looks after him on his way up
			local y = w.Me.Feet.Position.Y - w.Space.Y
			return w.P(-4.6 - 0.033 * y, 15 + 0.57 * y, 20)
		end
		return {
			arrive = { Cam = { V(10, 3, 62), V(8, 3.8, 59) }, Look = if w.Calm then V(0, 7, 46) else chest, Mm = { 21, 26 }, Soft = 0.1, Hand = 0.1 },
			cross = { Cam = { V(10, 11, 70), V(7, 8.6, 62) }, Look = { V(-1, 17, -30), V(-1, 15.5, -30) }, Mm = { 20, 22 }, Hand = 0.06 },
			touch = { Cam = { V(-3.8, 5, -5.6), V(-3.1, 4.6, -4.9) }, Look = { V(0.5, 3.5, 1.4), V(0.3, 3.6, 1.9) }, Mm = { 20, 23 }, Hand = 0.1 },
			answer = { Cam = { V(-13, 3, 35), V(-9.5, 4.2, 42) }, Look = { V(0, 20, -38), V(0, 19, -38) }, Mm = { 20, 21 }, Hand = 0.25 },
			grow = { Cam = { V(-6, 2.6, 30), V(-1.6, 3.6, 34) }, Look = { V(0, 5.6, 15), V(0, 7.2, 15) }, Mm = { 25, 20 }, Hand = 0.1 },
			hero = { Cam = { V(-8, 21, 46), V(-8.8, 24, 49) }, Look = rise, Mm = { 24, 26 }, Hand = 0.08, Ease = "Out" },
		}
	end,
	Cues = function(w, K, cue, sound)
		local FX = w.FX
		cue(K.cross + 0.9, { Sfx = "MoonStep", Opts = { Volume = 0.4 }, Do = function() -- between the two leaps
			FX.Dust({ At = w.P(0, 0.3, 31), N = 14, R = 1, Out = 12, S0 = 0.9, S1 = 3, Life = 1.6, Color = DUST, Alpha = 0.45, Rise = 0, Drag = 1.1 })
		end })
		cue(K.grab, { Do = function()
			FX.Burst("MoonTap", function()
				return FXKit.layers(R.twinkles(8))
			end, CF(w.Space * w.tip), PALE, 0.7)
		end })
		cue(K.answer, { Sfx = "CrystalGrow", Opts = { For = 1.9 } })
		for n = 1, 8 do
			cue(lands(K, n), { Sfx = "CrystalPing", Opts = { Pitch = NOTES[n], Volume = 0.6 }, Do = function()
				FX.Burst("MoonPing", function()
					return FXKit.layers(R.twinkles(5))
				end, CF(spot(w, n)), PALE, 0.7)
			end })
		end
	end,
	Step = function(w, T, K)
		local S, me = w.Set, w.Me
		if not w.lat then -- with this the light comes low from the left, a little from the front
			w.lat, Lighting.GeographicLatitude = Lighting.GeographicLatitude, 36
			w.tip = V(0.9, 3.7, 0.4)
		end
		local crossing = T >= K.cross and T < K.touch
		if crossing then
			local u = 2 * span(T, K.cross, K.touch) % 1
			me.Feet *= CF(0, 24 * u * (1 - u), 0)
		end
		me.Grounded = not crossing and T >= K.land
		w.lift = 18 * (1 - smooth(span(T, K.touch + 0.2, K.grab))) -- his hand comes down onto the crystal
		me.Extra = if T >= K.touch and T < K.grab then { RArm = V(rad(w.lift), 0, 0) } else nil

		-- the light: in the small crystal at his touch, out through the cracks, into the bud
		local lit = smooth(span(T, K.grab, K.grab + 0.12))
		S.smallEdge.Color = VEIN:Lerp(WHITE, lit)
		local front = 130 * span(T, K.answer - 0.15, K.answer + 0.9) ^ 0.8 - 20
		for i, p in S.veins do
			local hot = math.max(0, 1 - math.abs(front - 13 * i + 7) / 24)
			local a = 1 - math.floor(span(front, 13 * i - 17, 13 * i) * math.min(1, 0.6 + 0.4 * hot) * 20 + 0.5) / 20
			if a ~= p.Transparency then
				p.Transparency, p.Color = a, GLOW:Lerp(WHITE, hot)
			end
		end
		local run = smooth(span(T, K.answer, K.answer + 0.5))
		S.sparks.Enabled = run > 0.2
		for _, l in S.low do
			l.Brightness = 0.5 * run
		end
		if not w.woken and (T >= K.answer or not w.placed) then
			w.placed, w.woken = true, T > K.answer + 1.7
			for i, s in SCALES do
				local t, q = K.answer + 0.28 + s.wait, S.scales[i]
				local g, on = over(span(T, t, t + 0.8)), smooth(span(T, t - 0.2, t + 0.25))
				q.m:PivotTo(w.Space * CF(s.foot + s.move * g) * CFrame.fromAxisAngle(s.axis, s.fall * g) * s.rot)
				for _, p in q.all do -- asleep a stone, awake a light of its own, whatever the engine does with the lamps
					p.Material = if on > 0 then Enum.Material.Neon else p.Material
					p.Color = if on > 0 then rgb(84, 90, 150):Lerp(rgb(140, 164, 202), on) else ASLEEP
				end
				q.edge.Color = rgb(96, 104, 190):Lerp(PALE, on)
			end
			for i, q in FIELD do
				local t = K.answer + 0.1 + q[3] / 100
				local g = if q[6] then 1 else over(span(T, t, t + 0.45))
				S.field[i]:PivotTo(w.Space * CF(polar(q[2], q[3], -(1 - g) * (TALL[q[1]] * q[4] + 5))) * ANG(0, rad(q[5]) + (1 - g) * 1.6, 0))
			end
		end
		local open = smooth(span(T, K.answer + 0.35, K.answer + 1))
		S.heart.Transparency = NumberSequence.new(1 - math.floor(open * 14 + 0.5) / 20)
		local early = T < K.answer + 0.2
		local bright = math.floor((if early then 0.2 + 1.4 * lit else 1.4 * open) * 10 + 0.5) / 10
		if early ~= w.early or bright ~= w.bright or early and T < K.grab then -- a light that is written in every frame goes out now and then
			w.early, w.bright = early, bright
			S.core.Parent.Position, S.core.Range, S.core.Brightness = w.Space * (if early then w.tip + V(-0.4, 0.5, -0.6) else BUD + V(0, 14, 14)), if early then 12 else 60, bright
		end
		local close = T >= K.touch and T < K.answer - 0.14
		S.key.Parent.CFrame = me.Feet * (if close then CF(-4, 6, -7) elseif T < K.touch then CF(4, 6, 9) else CF(3, 6, -9))
		S.key.Brightness = if close then 0.9 else 0.4
		w.Show(S.behind, close)
	end,
	Late = function(w, T, K)
		local S, me = w.Set, w.Me
		Lighting.FilmSky.SkyboxOrientation = if T < K.cross then V(-45.8, 66, 29.8) elseif T >= K.touch and T < K.answer - 0.14 then V(42.2, -75.8, -73.4) elseif T < K.touch then V(-78.3, 130.4, -67) else V(-74.1, 144.4, -51.1) -- the road low over the walls; in the wide pictures it climbs behind the planet; its own planets never in the picture
		if T >= K.touch and T < math.max(K.touch, 0) + 0.15 then -- the crystal stands where his hand will come down, however tall he is
			local torso = me.Torso
			local shoulder = torso.CFrame * V(torso.Size.X / 2 + 0.4, torso.Size.Y * 0.3, 0)
			local hand = me.Hand.CFrame * V(0, if me.Hand.Name == "Right Arm" then -1 else -0.2, 0)
			w.tip = w.Space:PointToObjectSpace(shoulder + CFrame.fromAxisAngle(torso.CFrame.RightVector, -rad(w.lift)) * (hand - shoulder)) - V(0, 0.2, 0)
			local k, turn = (w.tip.Y + 0.7) / 15, ANG(0, 0.5, rad(-6))
			S.small:ScaleTo(k)
			S.small:PivotTo(w.Space * CF(w.tip) * turn * CF(V(-0.5, -15, 0) * k))
		end
		for n, m in S.fly do -- out of the open bud to his back
			local u = span(T, lands(K, n) - 0.45, lands(K, n))
			if u > 0 and u < 1 then
				local side = if n % 2 == 1 then 1 else -1 -- he faces the lens: his left is at +X
				local from = w.Space * (BUD + V(side * (6 + 1.8 * n), 18 + n, 11))
				m:PivotTo(CF(from:Lerp(spot(w, n), u * u) + UP * 6 * math.sin(math.pi * u)) * ANG(3 * u, 4 * u, side * (1 + u)))
			elseif m:GetPivot().Y > w.Space.Y - 100 then
				m:PivotTo(w.Space * AWAY)
			end
		end
	end,
	Clean = function(w)
		Lighting.GeographicLatitude = w.lat or Lighting.GeographicLatitude
	end,
})
