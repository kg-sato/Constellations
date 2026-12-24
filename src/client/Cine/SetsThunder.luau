--!nocheck
-- Cine/SetsThunder (2026-12-23, docs/SET_FILMS.md, "3 Thunderbolt: the duel"): lightning hunts him on a crooked spire over a storm sea. It
-- strikes the rod beside him, then the stone under his feet. He stops running, holds out an open hand and catches the third bolt; he drives
-- it into the rock, and for a moment the lightning of the whole sky has the shape of his new wings. Then he is lightning himself, from rod
-- to rod, one stat struck in at each, and comes down on the spire again. The short cut begins with the second bolt and has one dash, all
-- three stats at its stop. Every bolt, place and light follows from the scene second and a table of key times, so both share all of it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local WingsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WingsConfig"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local X = { Slot = "Thunder", Once = true }

local R, TX = FXKit.recipe, FXKit.T
local V, CF, rad, rgb = Vector3.new, CFrame.new, math.rad, Color3.fromRGB
local smooth, span = Sets.Smooth, Sets.Span
local UP, ZERO = Vector3.yAxis, Vector3.zero
local WHITE, ICE, ZAP, DEEP, DEAD = Color3.new(1, 1, 1), rgb(206, 238, 255), rgb(64, 164, 255), rgb(60, 92, 236), rgb(26, 30, 62)
local SLATES = { rgb(88, 98, 150), rgb(120, 132, 186), rgb(66, 74, 122) }
-- the storm's light: a blue night one can see into; the held breath before the third bolt; and when the storm is his
local EXPOSE = 0
local NIGHT = { ClockTime = 14, Brightness = 1.15, ExposureCompensation = EXPOSE, FogEnd = 9000, Ambient = rgb(106, 110, 150), OutdoorAmbient = rgb(120, 126, 172), AtmosphereDensity = 0.14, AtmosphereColor = rgb(112, 122, 200), AtmosphereDecay = rgb(52, 56, 128) }
local HUSH = { Brightness = 0.7, Ambient = rgb(74, 78, 122), OutdoorAmbient = rgb(84, 90, 140) }
local HIS = { Brightness = 1.35, ExposureCompensation = EXPOSE, Ambient = rgb(120, 126, 166), OutdoorAmbient = rgb(136, 144, 188), AtmosphereColor = rgb(150, 170, 240) }

local SEA = -300
local LEDGE, PIKE = V(1, 0, -17.6), V(-9.5, 0, -5) -- the root of the stone that breaks away, the foot of the short rod
local START, BRINK, BACK = V(-2, 0, -9), V(2, 0, -25), V(0, 0, -3) -- where he stands at first, where the first bolt throws him, where he leaps from the second
local ROCK = V(2.4, 0, -5.8) -- where he drives the bolt in

local function around(a, r, y) -- a place round the spire: 0 degrees lies before it (-Z), 90 at its right (+X)
	return V(math.sin(rad(a)) * r, y, -math.cos(rad(a)) * r)
end
-- the iron rods: where their heads are (degrees, distance, height), how far they lean in, how they are turned
local RODS = {}
for i, r in { { 40, 190, 62, 9, 20 }, { 100, 230, 96, 8, 30 }, { 160, 200, 40, 9, 0 }, { 215, 240, 84, 8, 50 }, { 275, 185, 54, 10, 0 }, { 325, 220, 106, 8, 60 } } do
	RODS[i] = CF(around(r[1], r[2], r[3])) * CFrame.Angles(0, -rad(r[1]), 0) * CFrame.Angles(rad(r[4]), 0, 0) * CFrame.Angles(0, rad(r[5]), 0)
end
local PERCH, BAR, TOWER = RODS[2].Position, RODS[3] * V(-9.6, -14.4, 0), RODS[4].Position -- where he stops: on a head, under a bar, on a head
local ZENITH = V(0, 200, 4)
local DASH = { V(0, 0, 0), V(-9, 5, -24), V(7, -4, -33), V(-7, 6, -62), V(8, -3, -71), V(0, 0, -100) } -- the corners of ThunderDash (tools/art/wing_sets_thunder.py)

-- key times, scene seconds: hit1 the rod, hit2 the ledge, still he stops, grab the bolt is in his fist, clap it is in the rock, D the dashes
-- (-9 and 99: not in the short cut)
local WHOLE = { flash = { 0.86, 1.52, 2.7 }, hit1 = 3.62, hit2 = 4.98, turn = 5.95, still = 7.35, ask = 7.85, grab = 8.68, drive = 9.05, clap = 9.55, D = { 10.75, 12.15, 13.55 }, plunge = 14.95, land = 15.27, hero = 16.05, Length = 19.45 }
local SHORT = { flash = { -9, -9, -9 }, hit1 = -9, hit2 = 0.92, turn = 1.45, still = 1.5, ask = 1.5, grab = 1.86, drive = 2.14, clap = 2.44, D = { 3.2, 99, 99 }, plunge = 5.1, land = 5.26, hero = 5.3, Length = 7.4 }
local GO = 0.2 -- seconds a dash takes
local PILE = { { UDim2.fromScale(0.185, 0.37), -9 }, { UDim2.fromScale(0.2, 0.555), -3 }, { UDim2.fromScale(0.175, 0.74), -8 } } -- the cards in the last picture

do -- this film's own poses, in degrees
	local function D(x, y, z)
		return V(rad(x), rad(y or 0), rad(z or 0))
	end
	local P = BodyPose.POSES
	-- he stands against the wind, his arms blown back, and looks up into the storm
	P.thunderWind = { Root = D(-14), Waist = D(-6, 12), Neck = D(24, -14), LArm = D(-38, 0, -34), RArm = D(-30, 0, 30), LElbow = D(26), RElbow = D(34), LLeg = D(40, 0, -8), RLeg = D(-14, 0, 10), LKnee = D(-38), RKnee = D(-12) }
	P.thunderSpot = { Waist = D(6, -8), Neck = D(20, -8, 5), LArm = D(26, 0, -30), RArm = D(-16, 0, 26), LElbow = D(58), RElbow = D(46), LLeg = D(24, 0, -10), RLeg = D(-20, 0, 10), LKnee = D(-26), RKnee = D(-16) }
	-- blown off his feet, and what the brink does to him: one knee down, his arms rowing over the drop
	P.thunderBlown = { Waist = D(-34, 0, 10), Neck = D(-22), LArm = D(96, 0, -64), RArm = D(120, 0, 52), LElbow = D(60), RElbow = D(38), LLeg = D(92, 0, -14), RLeg = D(58, 0, 16), LKnee = D(-96), RKnee = D(-70) }
	P.thunderBrink = { Root = D(-20), RootDrop = V(0.52, 0, 0), Waist = D(-20, 6), Neck = D(26), LArm = D(-40, 0, -70), RArm = D(-30, 0, 80), LElbow = D(18), RElbow = D(14), LLeg = D(82, 0, -8), RLeg = D(-6, 0, 8), LKnee = D(-92), RKnee = D(-98) }
	P.thunderLeap = { Root = D(20), Waist = D(-24), Neck = D(-14), LArm = D(104, 0, -56), RArm = D(88, 0, 74), LElbow = D(24), RElbow = D(30), LLeg = D(96, 0, -14), RLeg = D(66, 0, 18), LKnee = D(-62), RKnee = D(-84) }
	P.thunderSkid = { Root = D(-10), RootDrop = V(0.34, 0, 0), Waist = D(-22, 14), Neck = D(26, -10), LArm = D(-30, 0, -58), RArm = D(56, 0, 12), LElbow = D(20), RElbow = D(12), LLeg = D(-24, 0, -20), RLeg = D(72, 0, 18), LKnee = D(-58), RKnee = D(-92) }
	-- round and round, ducking, then he stops
	P.thunderHunted = { Root = D(-6), RootDrop = V(0.16, 0, 0), Waist = D(-14, -16), Neck = D(34, -18), LArm = D(34, 0, -48), RArm = D(12, 0, 46), LElbow = D(52), RElbow = D(66), LLeg = D(34, 0, -14), RLeg = D(8, 0, 16), LKnee = D(-52), RKnee = D(-36) }
	P.thunderPant = { Root = D(-20), RootDrop = V(0.14, 0, 0), Waist = D(-28), Neck = D(30), LArm = D(48, 0, -12), RArm = D(48, 0, 12), LElbow = D(12), RElbow = D(12), LLeg = D(42, 0, -16), RLeg = D(38, 0, 16), LKnee = D(-40), RKnee = D(-36) }
	P.thunderStill = { Waist = D(6), Neck = D(20), LArm = D(-6, 0, -14), RArm = D(-6, 0, 14), LElbow = D(8), RElbow = D(8), LLeg = D(2, 0, -11), RLeg = D(-2, 0, 11), LKnee = D(-3), RKnee = D(-3) }
	P.thunderAsk = { Waist = D(9, 14), Neck = D(16, -8), LArm = D(-16, 0, -22), RArm = D(128, 0, 34), LElbow = D(16), RElbow = D(8), LLeg = D(10, 0, -13), RLeg = D(-10, 0, 12), LKnee = D(-8), RKnee = D(-4) }
	-- it is in his fist: his other hand comes to help, and it presses him onto one knee
	P.thunderCaught = { Waist = D(4, 10), Neck = D(8, 8), LArm = D(-30, 0, -46), RArm = D(142, 0, 30), LElbow = D(34), RElbow = D(16), LLeg = D(26, 0, -14), RLeg = D(-8, 0, 14), LKnee = D(-30), RKnee = D(-14) }
	P.thunderPress = { Root = D(-4), RootDrop = V(0.56, 0, 0), Waist = D(4, -10, -6), Neck = D(8, 6, -4), LArm = D(-38, 0, -52), RArm = D(142, 0, 44), LElbow = D(40), RElbow = D(26), LLeg = D(80, 0, -18), RLeg = D(-6, 0, 12), LKnee = D(-92), RKnee = D(-98) }
	P.thunderHeave = { Root = D(8), Waist = D(18), Neck = D(6), LArm = D(168, 0, 14), RArm = D(172, 0, -8), LElbow = D(30), RElbow = D(30), LLeg = D(24, 0, -12), RLeg = D(-22, 0, 12), LKnee = D(-20), RKnee = D(-18) }
	P.thunderDrive = { Root = D(-26), RootDrop = V(0.42, 0, 0), Waist = D(-34), Neck = D(30), LArm = D(74, 0, 22), RArm = D(74, 0, -18), LElbow = D(10), RElbow = D(10), LLeg = D(86, 0, -16), RLeg = D(-22, 0, 14), LKnee = D(-80), RKnee = D(-62) }
	P.thunderOpen = { Root = D(4), RootDrop = V(0.1, 0, 0), Waist = D(14), Neck = D(10), LArm = D(-34, 0, -52), RArm = D(-34, 0, 52), LElbow = D(38), RElbow = D(38), LLeg = D(20, 0, -24), RLeg = D(6, 0, 24), LKnee = D(-28), RKnee = D(-18) }
	-- lightning himself: an arrow; crouched on a head; hanging by one hand; upright, his arms folded
	P.thunderBolt = { Waist = D(8), Neck = D(46), LArm = D(-22, 0, -8), RArm = D(-22, 0, 8), LElbow = D(4), RElbow = D(4), LLeg = D(-6, 0, -2), RLeg = D(-6, 0, 2), LKnee = D(-4), RKnee = D(-4) }
	P.thunderPerch = { RootDrop = V(0.66, 0, 0), Waist = D(-30, 10), Neck = D(26, 30), LArm = D(-46, 0, -56), RArm = D(52, 0, -4), LElbow = D(22), RElbow = D(4), LLeg = D(104, 0, -34), RLeg = D(108, 0, 30), LKnee = D(-134), RKnee = D(-138) }
	P.thunderHang = { Root = D(0, 0, 10), Waist = D(8, -12, 8), Neck = D(16, -20, -8), LArm = D(-22, 0, -46), RArm = D(174, 0, 6), LElbow = D(40), RElbow = D(3), LLeg = D(52, 0, -10), RLeg = D(-10, 0, 8), LKnee = D(-88), RKnee = D(-26) }
	P.thunderFold = { Waist = D(6), Neck = D(4, 40), LArm = D(52, -6, 44), RArm = D(46, 6, -46), LElbow = D(92), RElbow = D(96), LLeg = D(4, 0, -8), RLeg = D(16, 0, 16), LKnee = D(-2), RKnee = D(-26) }
	-- down again: one flat hand on the rock, the other thrown up behind him; then easy, and the little spark
	P.thunderLand = { Root = D(-26), RootDrop = V(0.58, 0, 0), Waist = D(-22, -22), Neck = D(38, 14), LArm = D(-62, 0, -66), RArm = D(70, 0, 22), LElbow = D(8), RElbow = D(4), LLeg = D(84, 0, -26), RLeg = D(-10, 0, 16), LKnee = D(-96), RKnee = D(-92) }
	P.thunderEasy = { Waist = D(7, 6), Neck = D(6, 12), LArm = D(10, 0, -16), RArm = D(-48, 20, 34), LElbow = D(24), RElbow = D(84), LLeg = D(2, 0, -8), RLeg = D(12, 0, 15), LKnee = D(-2), RKnee = D(-20) }
	P.thunderOffer = { Waist = D(4, 14), Neck = D(-4, 28, 6), LArm = D(66, 0, -42), RArm = D(-40, 20, 30), LElbow = D(34), RElbow = D(78), LLeg = D(4, 0, -8), RLeg = D(12, 0, 14), LKnee = D(-4), RKnee = D(-20) }
	P.thunderPoke = { Waist = D(-8, 24), Neck = D(-8, 20, 8), LArm = D(62, 0, -34), RArm = D(74, 0, -30), LElbow = D(44), RElbow = D(24), LLeg = D(10, 0, -8), RLeg = D(4, 0, 12), LKnee = D(-14), RKnee = D(-12) }
	P.thunderShock = { Root = D(12), Waist = D(12, -14), Neck = D(-4, -10, -10), LArm = D(72, 0, -94), RArm = D(66, 0, 92), LElbow = D(6), RElbow = D(6), LLeg = D(30, 0, -26), RLeg = D(-18, 0, 28), LKnee = D(-8), RKnee = D(-10) }
end

-- the new wings' bends on top of rest { inner flap, inner sweep, outer flap, outer sweep }: + is up and back
local BENDS = { rest = { 2, 8, -4, 8 }, open = { 10, -12, 8, -8 }, high = { 26, -2, 14, 4 }, fold = { -8, 26, -16, 26 }, dart = { -6, 34, -10, 24 }, hang = { 12, -6, 12, 0 }, flat = { -16, -6, -8, -4 }, half = { 12, -4, 8, -4 } }

------------------------------------------------------------------------------------------------------------ the set

local function plain(model) -- its painted parts: all that do not glow
	local out = {}
	for _, p in Sets.Parts(model) do
		if not p.Name:find("_Glow", 1, true) then
			table.insert(out, p)
		end
	end
	return out
end

function X.Build(w)
	local S = { stone = {}, clouds = {}, rods = {}, sea = {}, waves = {}, bolts = {}, dash = {}, sky = {}, all = {} }
	-- what the flashes light: the rock's darkness is its Color, 1 = as it was painted
	local function stone(model, at)
		for _, p in plain(model) do
			table.insert(S.stone, { p = p, at = w.P(at.X, at.Y, at.Z), was = -1 })
		end
		return model
	end
	S.spire = stone(w.Prop("ThunderSpire", CF()), ZERO)
	S.ledge = stone(w.Prop("ThunderLedge", CF(LEDGE)), LEDGE)
	S.pike = stone(w.Prop("ThunderPike", CF(PIKE), 0.8), PIKE)
	S.seam, S.seam2, S.tip = Sets.Parts(S.spire, "GlowSeam"), Sets.Parts(S.ledge, "GlowSeam"), Sets.Parts(S.pike, "GlowTip")
	S.hearts = {}
	for i = 1, 4 do
		S.hearts[i] = Sets.Parts(S.spire, "GlowHeart" .. i)
	end
	for i, cf in RODS do
		S.rods[i] = Sets.Parts(stone(w.Prop("ThunderRod", cf), cf.Position), "GlowRing")
	end
	-- the sea: four pieces 1216 wide, a quarter higher than they were made; half of the waves rise while the others fall
	local k = V(1.9, 1.25, 1.9)
	for i = 0, 3 do
		local at = V((i % 2 - 0.5) * 1216, SEA, (i // 2 - 0.5) * 1216)
		local m = w.Prop("ThunderSea", CF(at) * CFrame.Angles(0, if i == 1 or i == 2 then math.pi else 0, 0))
		local pivot = m:GetPivot()
		for _, p in Sets.Parts(m) do
			local off = pivot:ToObjectSpace(p.CFrame)
			p.Size *= k
			local cf = pivot * CF(off.Position * k) * off.Rotation
			p.CFrame = cf
			table.insert(S.waves, { p = p, cf = cf, up = if p.Name:find("Swell") then 1 else -1, phase = i * 1.3 })
		end
		stone(m, at)
		table.insert(S.sea, m)
	end
	-- two thunderheads, nearer than the painted ones and paler, for he and the dark blue wings need something light behind them: the first behind the
	-- spire as the front sees it, the second to its left
	for i, c in { { 180, 420, 100, 1.35 }, { 238, 400, 70, 1.3 } } do
		local at = around(c[1], c[2], c[3])
		local p = w.Cloud("Tower" .. i, CFrame.lookAt(at, V(0, c[3], 0)), c[4])
		S.clouds[i] = { p = p, at = p.Position, was = -1, seed = i * 7.31 }
	end
	-- the lightning
	local function lightning(name)
		local m = w.Prop(name, CF(0, -900, 0))
		m.Parent = nil
		local b, pivot = { m = m, core = Sets.Parts(m, "GlowCore"), body = plain(m), parts = {} }, m:GetPivot()
		for _, p in Sets.Parts(m) do
			table.insert(b.parts, { p = p, size = p.Size, off = pivot:ToObjectSpace(p.CFrame) })
		end
		table.insert(S.all, b)
		return b
	end
	local function strokes(b, n) -- its strokes one by one: the stones and the heart of each
		b.strokes = {}
		for i = 1, n do
			b.strokes[i] = { Sets.Parts(b.m, "Bolt" .. i)[1], Sets.Parts(b.m, "GlowCore" .. i)[1] }
		end
		return b
	end
	for i = 1, 6 do
		S.bolts[i] = lightning("ThunderBolt" .. (i - 1) % 2 + 1)
	end
	for i = 1, 4 do
		S.dash[i] = strokes(lightning("ThunderDash"), 5)
	end
	for i, side in { 1, -1 } do
		S.sky[i] = strokes(lightning("ThunderSkyWing"), 3)
		S.sky[i].sky = true
		S.sky[i].m:ScaleTo(0.9)
		S.sky[i].m:PivotTo(w.Space * CF(side * 6, 58, 310) * CFrame.Angles(0, if side == 1 then 0 else math.pi, 0))
	end
	S.spear, S.spark = lightning("ThunderSpear"), lightning("ThunderSpark")
	S.rim, S.key, S.zap = w.Light(34), w.Light(34), w.Light(60)
	return S
end

------------------------------------------------------------------------------------------------------------ the film

local function rain()
	return { tex = TX.line or TX.streak, Box = V(110, 64, 90), rate = 170, life = NumberRange.new(0.42, 0.6), size = FXKit.seq({ 4, 6 }, 0.3), alpha = FXKit.fade(0.45, 0.12, 0.8), speed = NumberRange.new(0.5, 1),
		accel = V(-120, -560, 70), orient = Enum.ParticleOrientation.VelocityParallel, light = 0.4, color = ColorSequence.new(rgb(196, 216, 255)) }
end

local function sparks(n, size)
	return if TX.lightning then { n = n, tint = "hot", spec = { tex = TX.lightning, book = "random", fps = NumberRange.new(24, 30), life = NumberRange.new(0.16, 0.3), size = FXKit.seq({ size, size * 1.3 }, 0.3), alpha = FXKit.seq({ 0, 0.3, 1 }), speed = NumberRange.new(2, 8) } } else nil
end

-- where he is on dash i when u of it is over: along the corners of its zigzag; also the way he goes and how many strokes lie behind him
local function along(leg, u)
	local want = u * leg.long
	for n = 2, #leg.p do
		local h = leg.len[n]
		if want <= h or n == #leg.p then
			local d = leg.p[n] - leg.p[n - 1]
			return leg.p[n - 1] + d * math.clamp(want / h, 0, 1), d.Unit, n - 2
		end
		want -= h
	end
	return leg.p[#leg.p], UP, 5
end

local function brighter(t) -- shortcut: the engine shows a lamp only seconds after the lens has jumped far; the short film gets more light from all sides instead
	local out = table.clone(t)
	out.Brightness += 0.3
	for _, k in { "Ambient", "OutdoorAmbient" } do
		out[k] = t[k]:Lerp(WHITE, 0.16)
	end
	return out
end

function X.Film(w)
	local night, his = if w.Short then brighter(NIGHT) else NIGHT, if w.Short then brighter(HIS) else HIS
	local tier = w.Data.Tier or 3
	local def, old = WingsConfig.List[tier], WingsConfig.List[tier - 1]
	local K, me, FX, S = if w.Short then SHORT else WHOLE, w.Me, w.FX, w.Set
	w.K = K
	w.old = Sets.Wings(old.Tier, w.Folder) -- the pair he comes in; his own are the new ones
	w.deck = w.St.cine.WingStats(w.St, tier)
	for _, b in S.all do -- lightning shines by itself, but it keeps its shading
		for _, p in b.body do
			p.Material, p.Color = Enum.Material.Neon, if b.sky then WHITE else rgb(165, 165, 165)
		end
		for _, p in b.core do
			p.Color = if b.sky then WHITE else rgb(196, 226, 240)
		end
	end
	local cards = w.deck.cards
	local shots, cues, strikes = {}, {}, {}
	w.strikes = strikes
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
	local function light(t, o, seconds)
		cue(t, { Do = function()
			Sets.Look({ Light = o }, seconds)
		end })
	end
	local function chest()
		return me.Torso.Position
	end

	-- a bolt: from, foot (set space); Power = how much light it gives, Far = how far that reaches, Fat = how thick; Blink = the night goes black just
	-- before it; Hit = what it does where it goes in (1 = as big as he is)
	local function strike(t, from, foot, o)
		if t < 0 then
			return
		end
		from = foot + (from - foot).Unit * 300 * (o.Fat or 1) -- it keeps its shape however thick it is: its head is out of the picture anyway
		table.insert(strikes, { at = t, from = w.P(from.X, from.Y, from.Z), foot = w.P(foot.X, foot.Y, foot.Z), power = o.Power or 1, far = o.Far or 260, fat = o.Fat or 1, bolt = S.bolts[#strikes % 4 + 1] })
		if o.Blink and not w.Calm then
			light(math.max(t - 0.14, 0), { ExposureCompensation = -1.6 }, 0.04)
			light(t, { ExposureCompensation = EXPOSE + 0.2 }, 0)
			light(t + 0.05, { ExposureCompensation = EXPOSE }, 0.35)
		end
		cue(t, { Sfx = "BoltStrike", Opts = { Volume = o.Loud or 0.7, Pitch = o.Pitch } })
		cue(t, { Sfx = if #strikes % 2 == 0 then "HitThunder2" else "HitThunder1", Opts = { Volume = (o.Loud or 0.7) * 0.8 }, Shake = { (o.Loud or 0.7) * 1.1, 0.35 }, Do = o.Hit and function()
			local at, k = w.P(foot.X, foot.Y, foot.Z), o.Hit
			FX.Burst("ThunderHit", function()
				return FXKit.layers(sparks(8, 6), R.embers(20, 64))
			end, CF(at), ZAP, k)
			FX.Chunks({ At = at, N = 9, R = 0.6 * k, Dir = UP, Spread = 1.1, Speed = 40 * k, Size = { 0.25 * k, 0.6 * k }, Life = 0.9, Colors = { ICE, ZAP }, Glow = true, Cool = DEEP })
		end or nil })
	end

	-- the dashes: from where to where, each a zigzag of five strokes that begins and ends a little way off him
	w.legs = {}
	local mid = V(0, 3, 0)
	for i, l in { { V(0, 3, -3), PERCH + mid }, { PERCH + mid, BAR - mid }, { BAR - mid, TOWER + mid }, { (if w.Short then PERCH else TOWER) + mid, ZENITH } } do
		local a, b = w.P(l[1].X, l[1].Y, l[1].Z), w.P(l[2].X, l[2].Y, l[2].Z)
		local d = (b - a).Unit
		local k = ((b - a).Magnitude - 17) / 100
		local cf = CFrame.lookAt(a + d * 7, b) * CFrame.Angles(0, 0, rad(-30 + 75 * i))
		local leg = { p = { a }, len = { 0 }, long = 0, at = K.D[i] or K.plunge, go = if i == 4 then 0.12 else GO }
		for _, c in DASH do
			table.insert(leg.p, cf * (c * k))
		end
		table.insert(leg.p, b)
		for n = 2, #leg.p do
			leg.len[n] = (leg.p[n] - leg.p[n - 1]).Magnitude
			leg.long += leg.len[n]
		end
		S.dash[i].m:ScaleTo(k)
		S.dash[i].m:PivotTo(cf)
		w.legs[i] = leg
	end

	------------------------------------------------ sound and what happens
	sound(0, "BedStorm")
	sound(0, "RainLoop", { Volume = 0.35 })
	sound(0, "CueThunder", { Land = K.clap })
	strike(K.flash[1], RODS[4].Position + V(-70, 330, 60), RODS[4].Position, { Power = 1.2, Far = 600, Fat = 2.2, Loud = 0.55, Pitch = 0.8, Blink = true })
	strike(K.flash[2], RODS[2].Position + V(60, 300, -30), RODS[2].Position, { Power = 1, Far = 420, Fat = 1.5, Loud = 0.7 })
	strike(K.flash[3], RODS[1].Position + V(50, 330, -10), RODS[1].Position, { Power = 1, Far = 420, Loud = 0.6 })
	sound(K.flash[2] + 0.1, "StormGust")
	sound(K.flash[2] + 0.35, "ClothRush", { Volume = 0.6 })
	sound(K.flash[3] + 0.1, "BreathIn")
	-- the first one: the rod beside him
	strike(K.hit1, PIKE + V(-24, 330, 40), PIKE + V(0, 12.6, 0), { Power = 1.2, Loud = 1, Hit = 1.5, Blink = true })
	cue(K.hit1, { Do = function()
		w.Flash(ICE, 0.12)
		FX.Dust({ At = w.P(PIKE.X, 0.5, PIKE.Z), N = 8, R = 2, Out = 34, S0 = 1.5, S1 = 5, Life = 0.7, Color = SLATES[2], Alpha = 0.4 })
	end })
	sound(K.hit1 + 0.04, "WhooshFast")
	sound(K.hit1 + 0.3, "BodyThud", { Volume = 0.6 })
	sound(K.hit1 + 0.62, "ClothRush")
	-- the second: the stone under his feet
	strike(K.hit2, V(-60, 330, -34), V(3, 0, -29), { Power = 1.2, Loud = 1, Pitch = 0.92, Hit = 1.7, Blink = true })
	cue(K.hit2, { Sfx = "RockDebris", Do = function()
		w.Flash(ICE, 0.12)
		FX.Chunks({ At = w.P(2, 0.5, -26), N = 16, R = 4, Dir = V(0, 1, -0.2), Spread = 0.9, Speed = 44, Size = { 0.6, 1.9 }, Life = 1.5, G = 80, Colors = SLATES })
	end })
	cue(K.hit2 + 0.12, { Sfx = "HitCrater", Opts = { Volume = 0.7 }, Do = function()
		FX.Chunks({ At = w.P(1, -2, -17), N = 14, R = 5, Dir = V(0, 0.4, -0.5), Spread = 1, Speed = 24, Size = { 0.6, 1.6 }, Life = 1.7, G = 80, Colors = SLATES })
		FX.Dust({ At = w.P(1, -2, -19), N = 6, R = 3, Out = 16, S0 = 2, S1 = 5, Life = 0.8, Color = SLATES[2], Alpha = 0.35 })
	end })
	sound(K.hit2 + 0.05, "WhooshFast", { Pitch = 1.1 })
	cue(K.hit2 + 0.56, { Sfx = "BodyThud", Do = function()
		FX.Dust({ At = w.P(0, 0.4, -6), N = 7, R = 1.5, Out = 16, S0 = 1.2, S1 = 3.5, Life = 0.7, Color = SLATES[2], Alpha = 0.4 })
	end })
	if not w.Short then
		strike(K.turn + 0.1, RODS[4].Position + V(40, 300, 20), RODS[4].Position, { Power = 0.8, Far = 420, Fat = 1.5, Loud = 0.6, Pitch = 1.1 })
		strike(K.turn + 0.64, RODS[3].Position + V(-30, 320, 0), RODS[3].Position, { Power = 0.8, Far = 420, Fat = 1.5, Loud = 0.6 })
		-- he stops, and so does everything else
		sound(K.still - 0.1, "Hush", { For = K.grab - K.still + 0.05, To = 0.08 })
		sound(K.still + 0.15, "Heartbeat", { Volume = 0.8 })
		sound(K.ask, "BreathIn", { Volume = 0.7 })
		light(K.still - 0.05, HUSH, 0.3)
		light(K.grab, night, 0.05)
		cue(K.still - 0.05, { Do = function()
			FX.Air(nil)
		end })
		cue(K.clap, { Do = function()
			FX.Air(rain())
		end })
	end
	-- the third: into his hand
	cue(K.grab - 0.12, { Sfx = "BoltStrike", Opts = { Land = 0.12, Volume = 1 } })
	cue(K.grab, { Sfx = "HitMagic", Shake = { 1.2, 0.5 }, Do = function()
		w.Flash(ICE, 0.12)
		FX.Burst("ThunderCatch", function()
			return FXKit.layers(sparks(4, 3.6), R.embers(16, 40))
		end, CF(me.Hand.Position), ZAP, 1)
		-- what lies on the rock rises round him
		FX.Chunks({ At = w.P(0, 0.4, 0), N = 22, R = 9, Dir = UP, Spread = 0.25, Speed = 9, Size = { 0.25, 0.9 }, Life = 1.1, G = -16, Drag = 0.1, Colors = SLATES })
	end })
	sound(K.grab, "TimeStop", { Volume = 0.5 })
	cue(K.grab + 0.02, { Sfx = "BoltHold", Opts = { For = K.clap - K.grab } })
	sound(K.drive - 0.05, "RiserShort", { Land = K.clap - K.drive + 0.05 })
	cue(K.drive + 0.06, { Sfx = "WhooshBig" })
	-- thunderclap
	light(K.clap, his, 0.04)
	cue(K.clap, { Sfx = "HitThunder1", Shake = { 2, 0.8 }, Do = function()
		w.Flash(ICE, 0.24)
		local at = w.P(ROCK.X, ROCK.Y, ROCK.Z)
		FX.Burst("ThunderClap", function()
			local c1, c2, c3 = old.Colors.Primary, old.Colors.Secondary, old.Colors.Trail
			return FXKit.layers(sparks(10, 9), R.embers(26, 90), Sets.Flutter(TX.feather, 9, 1.5, 70, c1, 1), Sets.Flutter(TX.feather, 9, 1.4, 60, c2, 1), Sets.Flutter(TX.feather, 9, 1.6, 80, c3, 1))
		end, CF(chest()), ZAP, 1)
		FX.Ring({ At = w.P(ROCK.X, 0.2, ROCK.Z), R0 = 3, R1 = 95, Sec = 0.6, H = 5, Color = ZAP })
		FX.Chunks({ At = at, N = 16, R = 2, Dir = UP, Spread = 1.4, Speed = 58, Size = { 0.4, 1.2 }, Life = 1.5, G = 80, Colors = SLATES })
	end })
	sound(K.clap, "HitSub")
	sound(K.clap, "HitCrater", { Volume = 0.8 })
	sound(K.clap + 0.02, "WingSlam")
	sound(K.clap + 0.25, "HitThunder2", { Volume = 0.6, Pitch = 0.8 })
	-- lightning himself
	local places = if w.Short
		then { UDim2.fromScale(0.82, 0.32), UDim2.fromScale(0.19, 0.56), UDim2.fromScale(0.81, 0.72) }
		else { UDim2.fromScale(0.82, 0.66), UDim2.fromScale(0.2, 0.62), UDim2.fromScale(0.8, 0.7) }
	local function fling(i) -- the whip pan throws the card out of the picture
		local h = cards[i].holder
		if not w.Calm then
			TweenService:Create(h, TweenInfo.new(0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = h.Position + UDim2.fromScale(if i == 2 then -0.9 else 0.9, 0.1) }):Play()
		else
			h.Visible = false
		end
	end
	for i, t in K.D do
		if t < K.plunge then
			cue(t, { Sfx = "ZapDash", Do = function()
				if i > 1 then
					fling(i - 1)
				end
				FX.Burst("ThunderGo", function()
					return FXKit.layers(sparks(5, 5), R.embers(12, 46))
				end, CF(chest()), ZAP, 1)
			end })
			sound(t, "WhipPan", { Volume = 0.7 })
			cue(t + GO, { Sfx = "HitMetal", Opts = { Volume = 0.55, Pitch = 0.9 + 0.1 * i }, Shake = { 0.8, 0.25 }, Do = function()
				local at = if i == 1 then PERCH elseif i == 2 then BAR else TOWER
				FX.Burst("ThunderStop", function()
					return FXKit.layers(sparks(7, 5), R.embers(18, 44))
				end, CF(w.P(at.X, at.Y, at.Z)), ZAP, 1)
			end })
		end
		cue(if w.Short then K.D[1] + GO + 0.42 * i - 0.32 else t + GO + 0.3, { Sfx = "BoltStrike", Opts = { Volume = 0.45, Pitch = 1.3 + 0.12 * i }, Do = function()
			w.deck.slam(i, places[i])
			w.deck.count(i, if w.Short then 0.3 else 0.55)
		end })
	end
	cue(K.plunge, { Sfx = "ZapDash", Opts = { Pitch = 0.85 }, Do = function()
		for i = if w.Short then 1 else 3, 3 do
			fling(i)
		end
	end })
	-- down again
	cue(K.land, { Sfx = "LandingBoom", Shake = { 1.6, 0.6 }, Do = function()
		FX.Burst("ThunderLand", function()
			return FXKit.layers(sparks(9, 7), R.embers(26, 70))
		end, CF(w.P(0, 0.5, -2)), ZAP, 1)
		FX.Ring({ At = w.P(0, 0.2, -2), R0 = 2, R1 = 48, Sec = 0.5, H = 4, Color = ZAP })
		FX.Chunks({ At = w.P(0, 0.4, -2), N = 24, R = 2.4, Dir = UP, Spread = 1.2, Speed = 46, Size = { 0.4, 1.5 }, Life = 1.4, G = 80, Colors = SLATES })
	end })
	sound(K.land, "HitThunder2", { Pitch = 0.86 })
	sound(K.land, "RockDebris", { Volume = 0.7 })
	-- the last picture: the three cards struck into a pile, the name, and the spark
	local H = K.hero
	for i, c in PILE do
		cue(H + 0.4 + 0.13 * i, { Sfx = "BoltStrike", Opts = { Volume = 0.35, Pitch = 1.5 + 0.1 * i }, Shake = { 0.25, 0.12 }, Do = function()
			local card = cards[i]
			w.deck.slam(i, c[1])
			card.value.Text = if card.info.Solo then card.info.Text(card.info.To) else card.info.Text(card.info.From) .. " > " .. card.info.Text(card.info.To)
			TweenService:Create(card.holder, TweenInfo.new(0.16, Enum.EasingStyle.Quad), { Rotation = c[2] }):Play()
		end })
	end
	cue(H + 0.35, { Keep = true, Do = function(film)
		w.St.cine.Title({ Line1 = string.upper(def.Name), Paint = "sky" })
		w.Sfx("Fanfare", { Volume = 0.7 })
		if film.T > H + 0.6 then -- a skip: everything stands at once
			Sets.Look({ Light = his }, 0)
			w.deck.final()
			for i, c in PILE do
				cards[i].holder.Position, cards[i].holder.Rotation = c[1], c[2]
			end
		end
	end })
	w.spark = { from = H + 0.75, to = H + 1.5, poke = H + 1.95, zap = H + 2.08 }
	if w.Short then
		w.spark = { from = H + 0.5, to = H + 0.95, poke = H + 1.15, zap = H + 1.25 }
	end
	local Z = w.spark
	for n = 0, 4 do
		sound(Z.from + (Z.to - Z.from) * n / 5, "CloudCrackle", { Volume = 0.25, Pitch = 1.5 + 0.12 * n })
	end
	cue(Z.zap, { Sfx = "ZapDash", Opts = { Volume = 0.6, Pitch = 1.5 }, Shake = { 0.35, 0.2 }, Do = function()
		FX.Burst("ThunderNip", function()
			return FXKit.layers(sparks(5, 3.4), R.embers(10, 24))
		end, CF(me.Hand.Position), ZAP, 1)
	end })

	------------------------------------------------ the lens
	local function by(p, x, y, z) -- a place beside a set point
		return p + V(x, y, z)
	end
	-- Key, Rim = how strong the soft light on his face and the cold one from behind are: where the lens looks away from the moon he needs more
	local cool, clear = { Tint = rgb(224, 228, 255), Contrast = 0.07, Saturation = -0.16, In = 0.05 }, { Tint = WHITE, Contrast = 0.05, Saturation = 0.02, In = 0.05 }
	if not w.Short then
		-- low over the sea, past an iron rod; the storm lights up behind the spire: that speck on its brink is he
		shot({ At = 0, Ease = "Linear", Cam = { V(206, -36, -199), V(150, -14, -158) }, Look = { V(-16, 20, 0), V(-14, 8, -6) }, Mm = 25, Hand = 0.5, Roll = { -3, 1 }, Grade = cool, Key = 1, Rim = 1.5 })
		-- beside him: the wind tears at his rainbow wings, a rod is struck behind the lens
		shot({ At = K.flash[2], Cam = { by(START, 12.8, 1.6, -7), by(START, 11.4, 1.3, -7.6) }, Look = { by(START, -0.2, 4.7, 0.9), by(START, -0.2, 4.5, 0.6) }, Mm = { 27, 30 }, Hand = 0.8, Key = 1.8, Rim = 1.5 })
		-- his face, from above: he has seen it
		shot({ At = K.flash[3], Cam = { by(START, 1.9, 8.8, -6.2), by(START, 1.3, 7.9, -4.9) }, Look = { by(START, 0, 4.5, -0.4), by(START, 0, 4.8, -0.4) }, Mm = 40, Hand = 0.7, Key = 1.3, Rim = 1.2 })
		shot({ At = K.hit1 - 0.1, Cam = { V(9, 1.9, -33), V(8, 2.6, -34) }, Look = { V(-4.4, 5.6, -8), V(-1.6, 3.4, -16), function()
			return chest()
		end }, Mm = { 26, 24 }, Hand = 0.9, Ease = "Out", Key = 1, Rim = 1.5 })
		shot({ At = K.hit2 - 0.24, Cam = { V(29, 1.4, -31), V(25, -2, -28) }, Look = { V(1.5, 3.2, -22.5), V(0, 1.6, -15) }, Mm = 26, Hand = 0.8, Roll = { 3, -3 }, Key = 0.7, Rim = 1 })
		shot({ At = K.turn, Ease = "Linear", Cam = function()
			local u = span(w.Film.T, K.turn, K.still)
			local a = rad(40 - 72 * u)
			return w.P(math.sin(a) * 11, 2 + 1.4 * u, -3 - math.cos(a) * 11)
		end, Look = function()
			return chest() + UP * 1.3
		end, Mm = 23, Hand = 1, Roll = { -5, 4 }, Key = 0.45, Rim = 0.9 })
		-- what the storm sees: small, alone, one open hand
		shot({ At = K.still, Cam = { V(1.8, 23, -12.5), V(1.2, 14.6, -10) }, Look = { V(0, 2.4, -3), V(0.3, 4.6, -3.6) }, Mm = 30, Ease = "InOut", Grade = { Tint = rgb(212, 220, 255), Contrast = 0.1, Saturation = -0.3, In = 0.25 }, Key = 0.6, Rim = 0.5 })
		shot({ At = K.grab - 0.14, Cam = { V(-9.4, 2.4, -15), V(-7.4, 1.7, -13.6) }, Look = { V(0.7, 4.6, -2.8), V(0.7, 3.8, -3) }, Mm = { 25, 28 }, Grade = clear, Key = 0.6, Rim = 0.8 })
		shot({ At = K.drive - 0.02, Cam = { V(3.6, 0.9, -13.4), V(2.6, 1.1, -12.4) }, Look = { V(0.2, 6.2, -2.6), V(0.4, 3.4, -4) }, Mm = 22, Hand = 0.5, Roll = { -6, 6 }, Ease = "In", Key = 0.5, Rim = 1 })
		shot({ At = K.clap, Cam = { V(1.6, 1.3, -15), V(0.8, 2, -21) }, Look = { V(0, 6.4, 0), V(0, 8.6, 0) }, Mm = 22, Hand = 0.35, Ease = "Out", Key = 0.45, Rim = 0.7 })
		-- the dashes. He looks at the right wing, whose front one sees; at the left one from under it; back along the left one, close behind him
		shot({ At = K.D[1], Blend = 0.2, Cam = { by(PERCH, 13.9, 0.6, -5.6), by(PERCH, 9.6, 0.5, -11.4) }, Look = { by(PERCH, 0, 3, 0), by(PERCH, 0, 3.2, 0) }, Mm = 24, Hand = 0.5, Key = 1.6, Rim = 1.4 })
		shot({ At = K.D[2], Blend = 0.2, Cam = { by(BAR, 4.8, -8.4, 9.3), by(BAR, 2.6, -7.8, 9.6) }, Look = { by(BAR, -0.4, -3.2, 0), by(BAR, -0.3, -3, 0) }, Mm = 25, Hand = 0.5, Roll = { 5, 1 }, Key = 2.1, Rim = 1.4 })
		shot({ At = K.D[3], Blend = 0.2, Cam = { by(TOWER, -2.1, 5, 9.7), by(TOWER, -1.2, 5.4, 8.9) }, Look = { by(TOWER, 0, 4.6, 0), by(TOWER, 0.2, 5, 0) }, Mm = 22, Hand = 0.4, Key = 0.7, Rim = 0.5 })
		shot({ At = K.plunge, Ease = "Out", Cam = { V(4.6, 86, -8), V(1.8, 15.5, -9.4) }, Look = { V(0, 0, -2), V(0, 1.6, -2) }, Mm = 25, Hand = 0.5, Roll = { -14, 4 }, Key = 0.4, Rim = 0.5 })
	else
		shot({ At = 0, Cam = { V(28, 3.6, -33), V(23, 1, -28) }, Look = { V(1.5, 3.6, -21), V(0, 2.6, -13) }, Mm = 26, Hand = 0.8, Roll = { 3, -3 }, Grade = cool, Key = 0.8, Rim = 1 })
		shot({ At = K.still, Cam = { V(-9.4, 2.4, -15), V(-7.4, 1.7, -13.6) }, Look = { V(0.7, 4.6, -2.8), V(0.7, 3.8, -3) }, Mm = { 25, 28 }, Grade = clear, Key = 0.6, Rim = 0.8 })
		shot({ At = K.clap - 0.02, Cam = { V(1.6, 1.3, -15), V(0.8, 2, -21) }, Look = { V(0, 6.4, 0), V(0, 8.6, 0) }, Mm = 22, Hand = 0.35, Ease = "Out", Key = 0.45, Rim = 0.7 })
		-- round his front from one wing to the other, and his eyes go with it; then the lens is thrown up after him
		shot({ At = K.D[1], Blend = 0.14, Cam = function()
			local a = rad(12 + 88 * (if w.Calm then 0.3 else span(w.Film.T, K.D[1] + GO, K.plunge)))
			return w.P(PERCH.X + math.cos(a) * 15, PERCH.Y + 0.6, PERCH.Z - math.sin(a) * 15)
		end, Look = function()
			return if w.Film.T < K.plunge then w.P(PERCH.X, PERCH.Y + 3.1, PERCH.Z) else chest()
		end, Mm = 24, Hand = 0.4, Key = 1.4, Rim = 1.2 })
	end
	-- the last picture: low and close, he stands right of the middle
	shot({ At = H, Ease = "Out", Cam = { V(3.2, 1.4, -11.4), V(4, 1.9, -14.4) }, Look = { V(2.4, 4.3, -2), V(3.1, 4.9, -2) }, Mm = 26, Hand = 0.25, Key = 0.4, Rim = 0.7 })

	local track = { { 0, "thunderWind", 0.01 } }
	local function pose(t, name, blend)
		if t >= 0 then
			table.insert(track, { t, name, blend })
		end
	end
	pose(K.flash[3], "thunderSpot", 0.16)
	pose(K.hit1 + 0.02, "thunderBlown", 0.07)
	pose(K.hit1 + 0.58, "thunderBrink", 0.12)
	if w.Short then
		track[1][2] = "thunderBrink"
	end
	pose(K.hit2 + 0.03, "thunderLeap", 0.09)
	pose(K.hit2 + 0.52, "thunderSkid", 0.09)
	if not w.Short then
		pose(K.turn - 0.02, "thunderHunted", 0.2)
		pose(K.turn + 1.02, "thunderPant", 0.22)
		pose(K.still + 0.08, "thunderStill", 0.35)
	end
	pose(K.ask + 0.02, "thunderAsk", if w.Short then 0.2 else 0.45)
	pose(K.grab, "thunderCaught", 0.02)
	pose(K.grab + 0.04, "thunderPress", 0.045) -- in slow motion: a third of a second
	pose(K.drive - 0.03, "thunderHeave", 0.16)
	pose(K.clap - 0.12, "thunderDrive", 0.11)
	pose(K.clap + 0.14, "thunderOpen", 0.24)
	for i, name in { "thunderPerch", "thunderHang", "thunderFold" } do
		pose(K.D[i] - 0.1, "thunderHunted", 0.1)
		pose(K.D[i], "thunderBolt", 0.04)
		pose(K.D[i] + GO - 0.03, name, 0.07)
	end
	pose(K.plunge, "thunderBolt", 0.05)
	pose(K.land - 0.02, "thunderLand", 0.05)
	pose(H + 0.12, "thunderEasy", 0.5)
	pose(Z.from + 0.1, "thunderOffer", 0.35)
	pose(Z.poke - 0.3, "thunderPoke", 0.28)
	pose(Z.zap, "thunderShock", 0.05)
	pose(Z.zap + 0.3, "bellyLaugh", 0.2)

	w.shots = shots
	return {
		Length = K.Length, Settle = H + 0.7, Shots = shots, Cues = cues, Track = track,
		Slow = { { At = K.grab + 0.02, Speed = 0.13, For = if w.Short then 0.55 else 1.3, In = 0.06, Out = 0.1 } },
		Look = { Sky = 3, Turn = 35, Haze = rgb(84, 88, 160), Cloud = rgb(120, 126, 196), Light = night },
		Start = function()
			me:Wear(tier)
			me:ShowWings(false)
			me:Mode("lie")
			FX.Air(rain())
		end,
	}
end

------------------------------------------------------------------------------------------------------------ every frame

-- how bright a strike of this age is: at once, once more a little weaker, gone
local function blaze(age)
	if age < 0 then
		return 0
	end
	return math.max(math.exp(-age * 9), if age > 0.13 then 0.6 * math.exp(-(age - 0.13) * 6) else 0)
end

local function mix(a, b, u)
	local out = {}
	for i = 1, 4 do
		out[i] = a[i] + (b[i] - a[i]) * u
	end
	return out
end

local function show(m, on, home)
	local want = if on then home else nil
	if m.Parent ~= want then
		m.Parent = want
	end
end

-- a bolt that is `long` studs as it was made, laid between two points and k times as thick, its flat side to the lens
local function lay(b, from, to, k, long)
	local d, mid = from - to, (from + to) / 2
	local up = d.Unit
	local side = up:Cross(workspace.CurrentCamera.CFrame.Position - mid)
	local cf = CFrame.fromMatrix(mid, if side.Magnitude > 0.01 then side.Unit else Vector3.xAxis, up)
	local size = V(k, d.Magnitude / long, k)
	for _, q in b.parts do
		if q.k ~= size then
			q.k, q.p.Size = size, q.size * size
		end
		q.p.CFrame = cf * CF(q.off.Position * size) * q.off.Rotation
	end
end

local function paint(list, color)
	for _, p in list do
		p.Color = color
	end
end
local function veil(list, a)
	for _, p in list do
		p.Transparency = a
	end
end

function X.Step(w, film, dt)
	local T, K, S, me = film.T, w.K, w.Set, w.Me
	local function P(p)
		return w.Space * p
	end

	-- where he is
	local at, yaw, body, ground, look = START, 0, nil, true, nil
	local extra = {}
	if T < K.hit1 or T < K.hit2 and K.hit1 < 0 then
		at = if w.Short then BRINK else START
		look = P(if T < K.flash[3] then RODS[2].Position else V(-12, 46, -46))
		local g = math.sin(T * 23) * 0.05 -- the wind shakes him
		extra.Waist, extra.LArm, extra.RArm = V(g, 0, g), V(g * 3, 0, g), V(-g * 2, 0, g)
	elseif T < K.hit2 then -- blown off his feet, once over, and on one knee at the brink
		local u = span(T, K.hit1, K.hit1 + 0.6)
		local go = 1 - (1 - u) ^ 1.7
		local d = (BRINK - START).Unit
		at = START:Lerp(BRINK, go)
		if u < 1 then
			local high = 1.5 + 1.5 * math.abs(1 - 2 * u) + 2.4 * math.sin(math.pi * math.min(u * 1.5, 1))
			body = w.Space * CF(at + UP * high) * CFrame.fromAxisAngle(UP:Cross(d), 2 * math.pi * smooth(u)) * CFrame.Angles(0, -0.2, 0) * CF(0, -3, 0)
			ground = false
		else -- rowing over the drop
			local s = math.sin((T - K.hit1) * 21) * (1 - 0.5 * span(T, K.hit1 + 0.6, K.hit2))
			extra.LArm, extra.RArm, extra.Waist = V(0.9 * s, 0, 0), V(-0.9 * s, 0, 0), V(0.16 * math.sin((T - K.hit1) * 9), 0, 0.1 * s)
			look = P(V(8, -3, -42)):Lerp(P(V(6, 60, -50)), smooth(span(T, K.hit1 + 0.85, K.hit2 - 0.12)))
		end
		yaw = -0.2
	elseif T < K.turn then -- the leap back
		local u = span(T, K.hit2 + 0.02, K.hit2 + 0.56)
		at = BRINK:Lerp(V(0, 0, -7), u) + UP * (22 * u * (1 - u)) + V(0, 0, 4 * smooth(span(T, K.hit2 + 0.56, K.hit2 + 0.95)))
		ground = u >= 1
		look = P(V(2, -8, -28))
	elseif T < K.still then -- once round in three jerks, each time to where it struck; then he has no breath left
		at = BACK
		local t = T - K.turn
		yaw = -rad(215 * smooth(span(t, 0.12, 0.34)) - 55 * smooth(span(t, 0.68, 0.82)) + 200 * smooth(span(t, 0.92, 1.14)))
		local s = math.sin(t * 24) * (1 - span(t, 0.9, 1.1))
		extra.LLeg, extra.RLeg, extra.Waist = V(0.3 * s, 0, 0), V(-0.3 * s, 0, 0), V(0.09 * math.sin(t * 15), 0, 0)
	elseif T < K.D[1] then -- he stands and waits for it
		at = BACK
		if T < K.grab then
			look = P(V(1.4, 40, -14))
			extra.Waist = V(0.05 * math.sin((T - K.still) * 9) * (1 - span(T, K.still, K.ask)), 0, 0) -- still out of breath
			extra.RArm = V(0, 0, 0.02 * math.sin(T * 31) * span(T, K.ask + 0.3, K.grab)) -- his hand trembles
		elseif T < K.drive then
			local s = math.sin(film.Real * 47) * 0.03
			extra.RArm, extra.LArm, extra.Waist, extra.LKnee = V(s, 0, s), V(-s, 0, s), V(s, 0, 0), V(s, 0, 0)
			look = P(V(-6, 8, -13)) -- his face to the lens
		end
	else -- lightning
		local n = if T >= K.plunge then 4 elseif T >= K.D[3] then 3 elseif T >= K.D[2] then 2 else 1
		local leg = w.legs[n]
		local u = (T - leg.at) / leg.go
		if u < 1 then
			local p, d = along(leg, math.max(u, 0))
			me:FlyAt(p + UP * (me.StandY - 3), d, 0, 84)
			body, ground = me.Feet, false
		elseif n == 1 then
			at, yaw = PERCH, rad(-32)
		elseif n == 2 then -- his right hand holds the bar: he hangs from where it was in the last frame
			local grip, swing = P(BAR), 0.22 * math.exp(-(T - K.D[2]) * 2.2) * math.sin((T - K.D[2]) * 7)
			local cf = CFrame.Angles(0, rad(-195), 0) * CFrame.Angles(swing, 0, swing * 0.5)
			local off = me.Feet:PointToObjectSpace(me.Hand.Position)
			if off.Magnitude > 12 or u < 1.3 then
				off = V(1.2, 7.4, 0)
			end
			body, ground = CF(grip) * cf * CF(-off - V(0, 0.35, 0)), false
		elseif n == 3 then
			at, yaw = TOWER, rad(16 - 36 * smooth(span(T, K.D[3] + 0.55, K.D[3] + 0.8))) -- over his shoulder first, then his back square to the lens as they flick open
		elseif T < K.land then
			me:FlyAt(P(ZENITH:Lerp(V(0, 3, -2), span(T, K.plunge + leg.go, K.land) ^ 1.3)), -UP, 0, 84)
			body, ground = me.Feet, false
		else
			at = V(0, 0, -2)
		end
	end
	me.Feet = body or w.Space * CF(at) * CFrame.Angles(0, yaw, 0)
	me.Grounded = ground
	me.Breath = if T > K.turn and T < K.grab then 3 else 1

	-- his new wings, and what he sees of them
	local new = T >= K.clap
	me:ShowWings(new)
	if new then
		local B = BENDS
		local l, r = B.rest, B.rest
		local n = if T >= K.plunge then 4 elseif T >= K.D[3] then 3 elseif T >= K.D[2] then 2 elseif T >= K.D[1] then 1 else 0
		local since = T - (if n == 0 then K.clap else w.legs[n].at)
		if n == 0 then
			local s = math.exp(-since * 5) * math.cos(since * 26) -- they spring open and tremble
			l = mix(B.open, B.high, 0.35 * s)
			r = l
		elseif since < w.legs[n].go then
			l, r = B.dart, B.dart
		elseif n == 1 then
			local u = smooth(span(since, 0.18, 0.34))
			l, r = mix(B.dart, B.open, u), mix(B.dart, B.open, u)
		elseif n == 2 then
			local u = smooth(span(since, 0.18, 0.36))
			l, r = mix(B.dart, B.hang, u), mix(B.dart, B.hang, u)
		elseif n == 3 then -- folded; then they flick open
			local u = smooth(span(since, 0.66, 0.78))
			l, r = mix(B.fold, B.open, u), mix(B.fold, B.open, u)
		elseif T < K.hero then
			l, r = B.flat, B.flat
		else
			local u = smooth(span(T, K.hero, K.hero + 0.6))
			l, r = mix(B.flat, B.half, u), mix(B.flat, B.half, u)
			local Z = w.spark
			local j = math.exp(-math.max(T - Z.zap, 0) * 7) * (if T > Z.zap then 1 else 0)
			l, r = mix(l, B.open, j), mix(r, B.open, j)
		end
		me:Bend(l, r)
		-- his eyes go along them: both when they are new, then the right one, the left one from below, the left one over his shoulder
		if n == 0 and since > 0.4 then
			look = me.Head.Position:Lerp(me:Tip(since < 0.8), 0.9)
		elseif n >= 1 and n <= 3 and since > w.legs[n].go then
			look = me.Head.Position:Lerp(me:Tip(if w.Short then since > 0.95 else n > 1), 0.45 + 0.55 * smooth(span(since, 0.3, 0.85)))
		end
	else
		me:Bend(nil, nil)
	end
	me.Look, me.Extra = look, extra

	-- the stone that breaks away
	if T >= K.hit2 then
		local t = T - K.hit2
		local f = math.max(t - 0.12, 0)
		show(S.ledge, t < 2.4, w.Folder)
		S.ledge:PivotTo(w.Space * CF(LEDGE + V(0, -0.5 * math.min(t / 0.1, 1) - 38 * f * f, -5 * f)) * CFrame.Angles(-1.15 * f ^ 1.4, 0.1 * f, 0.35 * f))
	else
		show(S.ledge, true, w.Folder)
		S.ledge:PivotTo(w.Space * CF(LEDGE))
	end

	-- and the short rod, which the thunderclap blows away
	local gone = math.max(T - K.clap, 0)
	show(S.pike, gone < 1.2, w.Folder)
	S.pike:PivotTo(w.Space * CF(PIKE + V(-24, 16 - 34 * gone, 40) * gone) * CFrame.Angles(2.4 * gone, 0, 3 * gone))

	-- the lightning, and the light it gives
	local lights = {}
	for _, s in w.strikes do
		local age = T - s.at
		local on = age > -0.08 and age < 0.42
		if on then
			lay(s.bolt, s.from, s.foot, s.fat, 300)
			veil(s.bolt.core, if age >= 0 and age < 0.22 then 0 else 1)
			veil(s.bolt.body, if age < 0 then 0.6 else span(age, 0.2, 0.42))
		end
		if on ~= (s.on or false) then
			s.on = on
			show(s.bolt.m, on, w.Folder)
		end
		if age >= 0 and age < 1.2 then
			table.insert(lights, { at = s.foot, power = s.power * blaze(age), far = s.far })
		end
	end
	local held = if T >= K.grab and T < K.clap then 1 else 0
	local after = if T >= K.clap then math.exp(-(T - K.clap) * 1.6) else 0
	if held + after > 0.02 then
		table.insert(lights, { at = P(V(0, 4, -3)), power = held * 0.7 + after, far = if held > 0 then 70 else 520 })
	end
	local function lit(p)
		local sum = 0
		for _, l in lights do
			sum += l.power / (1 + ((p - l.at).Magnitude / l.far) ^ 2 * 2)
		end
		return sum
	end
	local hush = if K.still < K.grab - 0.4 then span(T, K.still - 0.1, K.still + 0.25) * (1 - span(T, K.grab, K.grab + 0.03)) else 0
	-- rock and iron: darker than they were painted until a bolt lights them
	local own = if T >= K.clap then 0.14 else 0 -- after the thunderclap the storm is his: it stays lit
	for _, s in S.stone do
		local v = math.floor(math.min((0.7 + own) * (1 - 0.3 * hush) + lit(s.at) * 0.4, 1) * 40 + 0.5) / 40
		if v ~= s.was then
			s.was = v
			s.p.Color = Color3.new(v * 0.95, v * 0.98, math.min(v * 1.06, 1))
		end
	end
	-- the clouds flicker from inside, so that he always stands before light
	for _, c in S.clouds do
		local v = (0.5 + own * 2 + 0.25 * math.noise(T * 2.1, c.seed) + 0.5 * math.max(0, math.noise(T * 7, c.seed, 4))) * (1 - 0.6 * hush) + math.min(lit(c.at) * 0.9, 0.6)
		v = math.floor(math.clamp(v, 0, 1) * 40 + 0.5) / 40
		if v ~= c.was then
			c.was = v
			c.p.Color = rgb(158, 160, 196):Lerp(WHITE, v)
		end
	end
	-- what runs through the rock
	local run = if new then 0.55 + 0.45 * after elseif held > 0 then 1 else 0
	local hit2 = if T >= K.hit2 then math.exp(-(T - K.hit2) * 5) else 0
	local seam = math.max(run * span(T, K.grab, K.grab + 0.03), hit2)
	paint(S.seam, DEAD:Lerp(ZAP, seam))
	paint(S.seam2, DEAD:Lerp(ZAP, if T >= K.hit2 then 1 else 0))
	for i, h in S.hearts do
		paint(h, DEAD:Lerp(ZAP, run * span(T, K.grab + 0.03 * i, K.grab + 0.03 * i + 0.03)))
	end
	paint(S.tip, DEAD:Lerp(ICE, if T >= K.hit1 and K.hit1 > 0 then math.max(0.35, math.exp(-(T - K.hit1) * 1.5)) else run * 0.6))
	for i, ring in S.rods do
		local v = 0.12
		for _, s in w.strikes do -- a rod that was struck glows on
			if T >= s.at and (s.foot - P(RODS[i].Position)).Magnitude < 1 then
				v = math.max(v, 0.3 + 0.7 * math.exp(-(T - s.at) * 2))
			end
		end
		if i >= 2 and i <= 4 and T >= K.D[i - 1] + GO then
			v = 1
		end
		paint(ring, DEAD:Lerp(ZAP, v))
	end

	-- the way he went burns on; the stroke that led away from the spire is gone when he comes back
	for i, d in S.dash do
		local leg = w.legs[i]
		local u = (T - leg.at) / leg.go
		local on = u > 0 and (i > 1 or T < K.plunge)
		show(d.m, on, w.Folder)
		if on then
			local _, _, n = along(leg, math.min(u, 1))
			for k, s in d.strokes do
				local a = if k <= n then 0 else 1
				s[1].Transparency, s[2].Transparency = a, a
			end
		end
	end
	-- the whole sky in the shape of his wings: arm, great blades, small ones, and gone
	local t = T - K.clap
	for _, b in S.sky do
		show(b.m, t >= 0 and t < 1.15, w.Folder)
		if t >= 0 and t < 1.15 then
			for n, s in b.strokes do
				local a = if t < 0.035 * (n - 1) then 1 else span(t, 0.45 + 0.08 * n, 0.95 + 0.06 * n)
				s[1].Transparency, s[2].Transparency = a, if t > 0.4 + 0.06 * n then 1 else a
			end
		end
	end

	-- the sea heaves; out of the picture it is not drawn
	w.Show(S.sea, T < K.turn or T >= K.D[1] and T < K.hero or w.Short)
	if S.sea.on and not w.Calm then
		for _, s in S.waves do
			s.p.CFrame = s.cf + UP * (s.up * 11 * math.sin(T * 1.7 + s.phase))
		end
	end

	-- his own light: a cold rim from behind, a soft one on his face from the lens' side, and the bolt's
	local c, eye = me.Torso.Position, workspace.CurrentCamera.CFrame
	local off = c - eye.Position
	off = if off.Magnitude > 0.1 then off.Unit else -Vector3.zAxis
	S.rim.Parent.Position = c + off * 5 + UP * 5 + eye.RightVector * 3
	local now
	for _, q in w.shots do
		now = if T >= q.At then q else now
	end
	S.rim.Color, S.rim.Brightness = ICE, now.Rim
	S.key.Parent.Position = c - off * 9 + UP * 4 - eye.RightVector * 5
	S.key.Color, S.key.Brightness = rgb(222, 228, 255), now.Key
	local best, bright = nil, 0
	for _, l in lights do
		local v = l.power / (1 + ((c - l.at).Magnitude / 40) ^ 2)
		if v > bright then
			best, bright = l, v
		end
	end
	if best then
		S.zap.Parent.Position = c + (best.at + UP * 4 - c).Unit * math.min((best.at - c).Magnitude, 12)
	end
	S.zap.Color, S.zap.Brightness = ICE, 1.2 * math.min(bright, 1)
end

function X.Late(w, film)
	local T, K, S, me = film.T, w.K, w.Set, w.Me
	-- the pair he came in: the wind tears at it
	w.old:Show(T < K.clap)
	if T < K.clap then
		local calm = if T > K.still then 0.25 else 1
		local a, b = math.sin(T * 19) + 0.6 * math.sin(T * 31 + 1), math.sin(T * 23 + 2) + 0.5 * math.sin(T * 37)
		w.old:Pose(me.Torso.CFrame * w.old.Attach, 6 + 7 * a * calm, 14 + 5 * b * calm, 4 + 11 * b * calm, 8 + 7 * a * calm)
	end
	-- the bolt he caught
	local b = S.spear
	local on = T >= K.grab and T < K.clap + 0.3
	show(b.m, on, w.Folder)
	local hand, up = me.Hand.Position, V(0.3, 1, 0.12)
	if on then
		if T > K.clap - 0.05 then
			hand, up = w.P(ROCK.X, 7.4, ROCK.Z), V(-0.06, 1, 0.24)
		elseif T > K.drive then
			up = up:Lerp(V(0, 1, 0.55), smooth(span(T, K.drive, K.drive + 0.18)))
		end
		lay(b, hand + up.Unit * 8.8, hand - up.Unit * 8.8, 1, 17.6)
		local gone = span(T, K.clap + 0.06, K.clap + 0.3)
		veil(b.core, if gone > 0.4 then 1 else 0)
		veil(b.body, gone)
	end
	-- and the sky's end of it, as long as time stands still: it comes down behind him, into the spear's head
	local sky = T >= K.grab - 0.07 and T < K.grab + 0.2
	local pick = if w.Calm then 1 else math.floor(film.Real * 9) % 2 + 1
	for i = 1, 2 do
		local s = S.bolts[4 + i]
		local mine = sky and i == pick
		if mine then
			lay(s, hand + V(70, 400, 130), hand + up.Unit * 7, 1, 300)
			veil(s.core, if T < K.grab then 1 else 0)
			veil(s.body, if T < K.grab then 0.6 else span(T, K.grab + 0.14, K.grab + 0.2))
		end
		if sky or w.skyOn then
			show(s.m, mine, w.Folder)
		end
	end
	w.skyOn = sky
	-- the spark that walks along his left wing to his hand
	local Z, k = w.spark, S.spark
	local alive = T >= Z.from and T < Z.zap
	show(k.m, alive, w.Folder)
	if alive then
		local tip, root = me:Tip(true), me.Torso.Position + me.Root.CFrame.RightVector * -1.2 + UP * 1.6
		local palm = (me.Model:FindFirstChild("LeftHand") or me.Model:FindFirstChild("Left Arm") or me.Hand).Position + UP * 1.1
		local n = span(T, Z.from, Z.to) * 5
		local i, u = math.floor(n), n % 1
		local function step(j)
			return if j >= 5 then palm else tip:Lerp(root, j / 5) + UP * (0.7 + 0.5 * math.sin(j * 2.1))
		end
		local p = step(math.min(i, 5)):Lerp(step(math.min(i + 1, 5)), smooth(math.min(u * 1.6, 1))) + UP * (1.1 * math.sin(math.pi * math.min(u * 1.6, 1)))
		k.m:ScaleTo(1.05 + 0.2 * math.sin(T * 40))
		k.m:PivotTo(CFrame.lookAt(p, workspace.CurrentCamera.CFrame.Position) * CFrame.Angles(0, 0, T * 5))
		me.Look = p
	end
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
