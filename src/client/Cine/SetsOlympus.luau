--!nocheck
-- Cine/SetsOlympus (2026-12-24; recut 2026-12-27 after the one template of the wing films, docs/WING_FILM_TEMPLATE.md; docs/SET_FILMS.md
-- "11 Olympian"): "The knighting". One place, the white and gold hall of the gods. He walks out of the light of the door and down the red carpet
-- between six kings of stone, kneels before the greatest of them and lays his hand on the point of the king's sword. Light runs up the blade, the
-- eyes of all kings light up, the bowls of fire flare, and the greatest bows to him. Light and gold leaf become his wings; one beat, and he hangs
-- before the king's face. What all wing films share is in Cine/WingStage.
local Flight = script.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))
local WingStage = require(script.Parent:WaitForChild("WingStage"))

local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, rad = Vector3.new, CFrame.new, CFrame.Angles, math.rad
local smooth, span = Sets.Smooth, Sets.Span
local rgb = Color3.fromRGB
local PI = math.pi
local Kit, put = WingStage.Kit, WingStage.PutAll
local AIR = Sets.Section(11, { ClockTime = 13.4, Brightness = 1.5, Ambient = rgb(126, 122, 142), OutdoorAmbient = rgb(166, 160, 182) }) -- the light of section 11 from high in front of the kings, in a hall: cooler, so that white marble does not glare
local GOLD, WARM, MARBLE = rgb(255, 206, 96), rgb(255, 236, 200), rgb(206, 192, 178)
local GLOW = rgb(200, 116, 46) -- neon shows much brighter: this is warm gold on the screen

WingStage.Poses({
	-- he walks as one walks before kings: upright, small steps, his hands close to him
	olyWalkA = { Waist = { 2, 5 }, Neck = { 12, -5 }, LArm = { -14, 0, -10 }, RArm = { 20, 0, 8 }, LElbow = { 16 }, RElbow = { 34 }, LLeg = { 28, 0, -3 }, RLeg = { -20, 0, 3 }, LKnee = { -10 }, RKnee = { -24 } },
	olyWalkB = { Waist = { 2, -5 }, Neck = { 12, 5 }, LArm = { 20, 0, -8 }, RArm = { -14, 0, 10 }, LElbow = { 34 }, RElbow = { 16 }, LLeg = { -20, 0, -3 }, RLeg = { 28, 0, 3 }, LKnee = { -24 }, RKnee = { -10 } },
	olyAwe = { Waist = { 10 }, Neck = { 28 }, LArm = { 6, 0, -26 }, RArm = { 6, 0, 26 }, LElbow = { 22 }, RElbow = { 22 }, LLeg = { 4, 0, -6 }, RLeg = { -6, 0, 6 }, LKnee = { -6 }, RKnee = { -4 } },
	-- on one knee, a hand on his heart; then that hand on the sword
	olyKneel = { Root = { -6 }, RootDrop = 0.55, Waist = { -10 }, Neck = { -10 }, LArm = { 16, 0, -20 }, RArm = { 40, 12, -29 }, LElbow = { 26 }, RElbow = { 61 }, LLeg = { -4, 0, -6 }, RLeg = { 82, 0, 6 }, LKnee = { -96 }, RKnee = { -95 } },
	olyLay = { Root = { -10 }, RootDrop = 0.55, Waist = { -8, 14 }, Neck = { 22, -12 }, LArm = { 10, 0, -30 }, RArm = { 88, 0, -2 }, LElbow = { 26 }, RElbow = { 6 }, LLeg = { -4, 0, -6 }, RLeg = { 82, 0, 6 }, LKnee = { -96 }, RKnee = { -95 } },
	olyGrow = { Waist = { 8 }, Neck = { 12 }, LArm = { 12, 0, -44 }, RArm = { 12, 0, 44 }, LElbow = { 24 }, RElbow = { 24 }, LLeg = { 2, 0, -8 }, RLeg = { -2, 0, 8 }, LKnee = { -4 }, RKnee = { -4 } },
	olyHang = { Waist = { 12 }, Neck = { 8 }, LArm = { 14, 0, -66 }, RArm = { 14, 0, 66 }, LElbow = { 24 }, RElbow = { 24 }, LLeg = { 4, 0, -5 }, RLeg = { 18, 0, 6 }, LKnee = { -8 }, RKnee = { -44 } },
})

-- the kings (set space): three pairs that look at each other over the carpet, and the greatest at its end
local ROWS = { { -14, "A" }, { 17, "B" }, { 48, "A" } }
local ROW = { waist = 21, neck = 16, arm = V(9.8, 13.2, 0), long = 9.6, high = 1.6, low = -2 }
local GREAT = { waist = 0, neck = 39, arm = V(18.4, 33, 0), long = 18, high = 0.8, low = -5.9 } -- his hands one over the other: each takes six studs of the grip, a little of it shows between them
local KING = CF(0, 29.6, -44) * ANG(0, PI, 0)
local TIP, LONG = V(0, 0.9, -22), 36.4 -- the point of his sword before his feet, and how far above it the grip is

-- his sword stands on its point and leans with him
local function blade(lean)
	return CF(TIP) * ANG(rad(lean), 0, 0) * CF(0, LONG, 0) * ANG(PI, 0, 0)
end
local function clear(list, a)
	for _, p in list do
		p.Transparency = a
	end
end

------------------------------------------------------------------------------------------------------------ kings of many pieces

local function king(w, cfg, at, pre, kind, size)
	local function get(name)
		return Kit(w, "Olympus" .. name)
	end
	local g = { cfg = cfg, at = at, size = size, robe = pre == "" and get("Robe" .. kind), torso = get(pre .. "Torso" .. kind), head = get(pre .. "Head" .. kind), sword = get(pre .. "Sword"), up = {}, fore = {} }
	for s = -1, 1, 2 do
		g.up[s], g.fore[s] = get(pre .. "Upper"), get(pre .. "Fore")
	end
	if pre == "King" then
		g.fist = { [1] = get("KingFist"), [-1] = get("KingFistL") }
	end
	g.eyes, g.lids = Sets.Parts(g.head.box[1], "Eyes"), Sets.Parts(g.head.box[1], "Lids")
	for _, p in g.eyes do
		p.Material, p.Color, p.Transparency = Enum.Material.Neon, rgb(255, 214, 90), 1
	end
	return g
end
local function head(w, g, body, nod)
	put(g.head, w.Space * body * CF(0, g.cfg.neck, 0) * ANG(-rad(nod), 0, 0))
end
-- how far he sinks (studs), leans and nods (degrees); both his hands go to the grip of the sword (set space)
local function pose(w, g, sink, lean, nod, sword)
	local c, space = g.cfg, w.Space
	local body = g.at * CF(0, c.waist - sink, 0) * ANG(-rad(lean), 0, 0)
	if g.robe then
		put(g.robe, space * g.at)
	end
	put(g.torso, space * body)
	head(w, g, body, nod)
	put(g.sword, space * sword, g.size)
	for s = -1, 1, 2 do
		local from, to = body * (c.arm * V(s, 1, 1)), sword * V(0, if s > 0 then c.high else c.low, 0)
		local way = to - from
		local n, u = math.min(way.Magnitude, 2 * c.long - 0.02), way.Unit
		local out = body:VectorToWorldSpace(V(s, -0.55, 0.35))
		out = (out - u * out:Dot(u)).Unit
		local elbow = from + u * (n / 2) + out * math.sqrt(c.long * c.long - n * n / 4)
		to = from + u * n
		local up = (from - elbow).Unit
		local x = up:Cross(-out).Unit
		put(g.up[s], space * CFrame.fromMatrix(from, x, up, x:Cross(up)))
		up, x = (elbow - to).Unit, sword.UpVector
		x = (x - up * up:Dot(x)).Unit
		put(g.fore[s], space * CFrame.fromMatrix(elbow, x, up, x:Cross(up)))
		if g.fist then -- a hand closes square round the grip, however its arm comes to it, and shows its fingers to the hall
			x = sword.UpVector
			up = (up - x * up:Dot(x)).Unit
			local z = x:Cross(up)
			put(g.fist[if z.Z < 0 then 1 else -1], space * CFrame.fromMatrix(to, x, up, z) * (if z.Z < 0 then CFrame.identity else ANG(0, PI, 0)))
		end
	end
end

------------------------------------------------------------------------------------------------------------ the set

local function build(w)
	local S = { kings = {}, suns = {}, bowls = {} }
	-- the floor twice, end to end; the second a hair lower, so that no two faces lie in one plane
	for _, cf in { CF(), CF(0, -0.03, 52.4) * ANG(0, PI, 0) } do
		for _, p in Sets.Parts(w.Prop("OlympusFloor", cf), "GlowSun") do
			p.Color, p.Transparency = GLOW, 1
			table.insert(S.suns, p)
		end
	end
	for _, z in { 90.3, 75.3, -23.1 } do -- the red carpet goes on from the door to the first sun, and from the second one to the king
		w.Prop("OlympusCarpet", CF(0, 0, z))
	end
	w.Prop("OlympusCarpetEnd", CF(0, 0, -15.6))
	w.Prop("OlympusCarpetEnd", CF(0, 0, 67.8) * ANG(0, PI, 0))
	w.Sea(-29, 5, Color3.new(1, 1, 1), 1)
	w.Prop("OlympusPlinth", CF(0, 3, -44), 1.5)
	S.king = king(w, GREAT, KING, "King", "", 0.7)
	for s = -1, 1, 2 do
		local turn = ANG(0, if s < 0 then 0 else PI, 0)
		for _, z in { -39, -1, 37, 75 } do
			w.Prop("OlympusColumn", CF(47 * s, 60, z))
		end
		for _, z in { -26, 21, 68 } do
			w.Prop("OlympusBeam", CF(47 * s, 60, z) * turn)
		end
		w.Prop("OlympusCliff", CFrame.lookAt(V(120 * s, 78, -4), V(0, 78, -4)), 0.8) -- the mountain of section 11 stands behind the columns
		w.Prop("OlympusDoor", CF(44 * s, -16, -125) * ANG(0, -rad(14) * s, 0)) -- the golden gate far behind the king
		w.Prop("OlympusDoor", CF(30.3 * s, -0.2, 91) * ANG(0, rad(30) * s, 0) * CF(-12.4 * s, 0, 0), 0.62) -- the door he comes through stands open
		w.Cloud("Puff2", CF(26 * s, -15, -84) * turn, 2.6)
		w.Cloud("Puff2", CF(58 * s, -28, 150) * turn, 2)
		for i, z in { -26, -5 } do
			local at = V(11.5 * s, 0.24, z)
			local coal = Sets.Parts(w.Prop("OlympusBowl", CF(at)), "GlowCoal")[1]
			coal.Color, coal.Transparency = rgb(130, 59, 20), 1
			local lamp = w.Light(30)
			lamp.Parent.Position, lamp.Color = w.Space * (at + V(-1.5 * s, 7, 2)), rgb(255, 178, 92)
			table.insert(S.bowls, { at = at, coal = coal, lamp = lamp, row = i, fire = w.Emitter(CF(at + V(0, 4.6, 0)), V(3, 0.4, 3), { tex = TX.flame, book = "loop", rate = 22, life = NumberRange.new(0.4, 0.75), size = FXKit.seqT({ 0, 2, 0.3, 4.4, 1, 0.8 }), alpha = FXKit.fade(0, 0.1, 0.6), rot = NumberRange.new(-10, 10),
				color = FXKit.cs(rgb(255, 206, 104), rgb(250, 134, 40), rgb(206, 60, 28)), light = 0.3, influence = 0, speed = NumberRange.new(6, 11), spread = Vector2.new(9, 9), orient = Enum.ParticleOrientation.FacingCameraWorldUp }) })
		end
		for _, q in { { 9, 86, -80, 46, 6, 8 }, { 9, 86, -80, 26, 2, 44 }, { 3, 44, 97, 8, 0.4, 58 } } do -- the sun over the king's shoulders, and the light that falls in with him
			w.Flow({ From = V(q[1] * s, q[2], q[3]), To = V(q[4] * s, q[5], q[6]), W0 = 9, W1 = 24, Speed = 0.04, Tile = 120, Alpha = 0.76, Fade = 1, Tex = TX.godray }).Color = ColorSequence.new(rgb(255, 224, 164))
		end
		for _, q in ROWS do
			local at = CF(25 * s, 5, q[1]) * ANG(0, PI / 2 * s, 0)
			w.Prop("OlympusPlinth", at)
			local g = king(w, ROW, at, "", q[2])
			pose(w, g, 0, 0, 0, at * CF(0, 29.5, -9.5) * ANG(PI, 0, 0))
			table.insert(S.kings, g)
		end
	end
	w.Flow({ From = V(-17, 13, 95), To = V(17, 13, 95), W0 = 34, Speed = 0, Tile = 34, Alpha = 0.3, Tex = TX.glow }).Color = ColorSequence.new(WARM) -- the light in the door
	S.vein = w.Flow({ From = TIP, To = TIP + Vector3.yAxis, Side = Vector3.xAxis, W0 = 3, Speed = 0, Tile = 60, Tex = TX.beamSoft }) -- the glow of the groove on the blade
	S.vein.Color = ColorSequence.new(rgb(255, 172, 48), rgb(255, 146, 30))
	S.vein.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.12, 0.5), NumberSequenceKeypoint.new(0.75, 0.56), NumberSequenceKeypoint.new(1, 1) })
	S.runes = {}
	for i = 1, 8 do -- the groove itself, piece after piece from the point up
		S.runes[i] = S.king.sword["GlowL" .. i].p
		S.runes[i].Color, S.runes[i].Transparency = rgb(255, 222, 158), 1 -- a core near white; its gold is in the glow round it
	end
	S.shine = w.Light(13)
	S.shine.Color = rgb(255, 206, 110)
	S.face = w.Light(44)
	S.face.Parent.Position, S.face.Color = w.P(0, 62, -4), rgb(255, 210, 130)
	return S
end

------------------------------------------------------------------------------------------------------------ the film

return WingStage.New({
	Slot = "Olympus", Tier = 11, Build = build,
	Light = AIR.Light, Haze = AIR.Haze, Grade = AIR.Grade, Cloud = rgb(255, 240, 216),
	Bed = "BedOlympus", Cue = "CueOlympus", Dust = false,
	Sound = { land = false, grab = "SwordTouch", answer = "StoneTurn" },
	Arrive = function(u)
		return CF(V(0, 0.3, 88):Lerp(V(0, 0.3, 58), u))
	end,
	Walk = { V(0, 0.3, 58), V(0, 0.3, 34) },
	Touch = CF(-2.2, 0.3, -19.7), Floor = V(0, 0.36, 0), Hang = V(0, 36, 4),
	Pose = { arrive = "olyWalkA", land = "olyAwe", walkA = "olyWalkA", walkB = "olyWalkB", reach = "olyKneel", mine = "olyAwe", grow = "olyGrow", hang = "olyHang" },
	Grow = { From = { V(-11.5, 6, -5), V(11.5, 6, -5), V(0, 20, -20), V(0, 34, -20), V(-11.5, 6, -26), V(11.5, 6, -26) }, Colors = { GOLD, WARM, rgb(255, 224, 140) }, Tint = rgb(214, 180, 122), Size = { 0.3, 0.9 },
		Swell = function(u) -- out of his shoulders
			return 0.25 + 0.75 * smooth(u)
		end,
		Each = function(e, u) -- light first, then feathers
			e.p.Material = if u < 0.25 then Enum.Material.Neon else e.mat
		end },
	Bits = { rgb(206, 200, 214), rgb(222, 164, 58), rgb(168, 34, 54) }, -- marble, gold, the carpet
	Shots = function(w, K, chest)
		local function after() -- the lens comes after him as he shoots up, a little later than he
			local u = 1 - (1 - span(w.Me.T or 0, K.up, K.up + 0.9)) ^ 2.2
			return w.P(-5 - 0.6 * u, 12 + 33 * u, -5)
		end
		return {
			arrive = { Cam = { V(2.4, 2.4, 37), V(3.2, 3, 42) }, Look = chest, Mm = { 24, 30 }, Hand = 0.15 },
			cross = { Cam = { V(9.5, 13, 85), V(7, 10.5, 77) }, Look = V(-1, 22, -40), Mm = 18.5, Hand = 0.1 },
			touch = { Cam = { V(-8, 3.8, -27.8), V(-7.4, 3.6, -27.2) }, Look = { V(-1, 2.8, -19.4), V(-1.2, 2.8, -19.2) }, Mm = { 22, 25 }, Hand = 0.1 },
			answer = { Cam = { V(-10, 2.6, 36), V(-7, 3.4, 46) }, Look = V(0, 34, -40), Mm = { 17.5, 18.5 }, Hand = 0.25 },
			grow = { Cam = { V(-5.5, 2.4, 28), V(-1.8, 3, 19) }, Look = { V(0, 15, 0), V(0, 9.6, 0) }, Mm = { 16.5, 18.5 }, Hand = 0.12 },
			hero = { Cam = { V(-7, 25, 24), V(-6.5, 35, 25) }, Look = after, Mm = { 22, 21.5 }, Hand = 0.1, Ease = "Out" },
		}
	end,
	Cues = function(w, K, cue, sound, act)
		local FX, S = w.FX, w.Set
		if not w.Short then
			for i = 0, 5 do
				act(0.17 * i, if i % 2 == 0 then "olyWalkA" else "olyWalkB", 0.15)
			end
		end
		act(K.grab - 0.3, "olyLay", 0.28)
		act(K.grab + 0.01, "olyLay", 0.1)
		cue(K.grab, { Do = function()
			FX.Burst("OlyTouch", function()
				return FXKit.layers(R.twinkles(12), Sets.Core(3, 0.4))
			end, CF(w.P(0, 3.6, TIP.Z + 1.4)), GOLD, 1)
		end })
		sound(K.answer - 0.1, "TrumpetCall", { Volume = 0.7 })
		cue(K.answer + 0.15, { Sfx = "FireBowl", Do = function()
			for _, b in S.bowls do
				FX.Burst("OlyFire", function()
					return FXKit.layers(R.embers(16, 30), R.twinkles(5))
				end, CF(w.Space * (b.at + V(0, 5, 0))), rgb(255, 170, 70), 1)
			end
			for _, g in S.kings do -- a little dust from their necks
				FX.Dust({ At = w.Space * (g.at * V(0, 37, -3)), N = 4, R = 3, Out = 3, S0 = 1.2, S1 = 4, Life = 1, Color = MARBLE, Alpha = 0.55, Rise = -5 })
			end
		end })
		cue(K.up, { Keep = true, Do = function() -- leaves of gold in the air
			FX.Air({ tex = TX.petal, rate = 20, life = NumberRange.new(3.6, 5.4), size = FXKit.seq({ 0.9 }, 0.3), alpha = FXKit.fade(0, 0.12, 0.75), color = FXKit.cs(rgb(255, 222, 120), rgb(240, 176, 60)), light = 0.15, influence = 0,
				speed = NumberRange.new(0.5, 2), spread = Vector2.new(180, 180), accel = V(0, -1.6, 0), spin = NumberRange.new(-90, 90), Box = V(80, 46, 70) })
		end })
	end,
	Step = function(w, T, K)
		local S, me = w.Set, w.Me
		local wake = K.answer - 0.1
		local bow = smooth(span(T, K.answer + 0.05, K.answer + 1.35))
		local near = T < K.answer - 0.14 -- close to its point he sees it from the side: there the blade turns its face to the lens
		local sword = blade(-8 + 14 * bow) * ANG(0, if near then -rad(42) else 0, 0)
		if bow ~= S.bow or near ~= S.near then
			S.bow, S.near = bow, near
			pose(w, S.king, 12 * bow, 3 + 9 * bow, 2 + 16 * bow, sword)
			for _, g in S.kings do
				head(w, g, g.at * CF(0, ROW.waist, 0), 20 * bow)
			end
			WingStage.Settle()
		end
		for i = 0, #S.kings do -- the greatest first, then pair after pair towards the door
			local g = if i == 0 then S.king else S.kings[i]
			local awake = T >= wake + (if i == 0 then 0 else 0.12 * ((i - 1) % #ROWS + 1))
			if g.awake ~= awake then
				g.awake = awake
				clear(g.eyes, if awake then 0 else 1)
				clear(g.lids, if awake then 1 else 0)
			end
		end
		-- the light in the blade: it climbs in the groove, and its glow lies on the side the lens sees
		local side, run = if near then 1.08 else -1.08, smooth(span(T, K.grab, wake))
		S.vein.Enabled = T >= K.grab
		for i, k in { 1.6, 4 + (LONG - 7) * run } do
			S.vein["Attachment" .. (i - 1)].CFrame = sword * CFrame.fromMatrix(V(0, LONG - k, side), V(0, -1, 0), V(1, 0, 0))
		end
		for i, p in S.runes do
			p.Transparency = if T >= K.grab then 1 - span(8 * run, i - 1.2, i - 0.4) else 1
		end
		S.shine.Parent.Position = w.Space * sword * V(-1, LONG - 3 - 8 * run, 4 * side)
		S.shine.Brightness = if T >= K.grab and T < K.answer then 0.4 * smooth((T - K.grab) / 0.15) else 0
		for _, b in S.bowls do
			local t = T - K.answer - 0.12 * b.row
			b.fire.Enabled, b.coal.Transparency = t >= 0, if t >= 0 then 0 else 1
			b.lamp.Brightness = if t >= 0 then 0.25 + 0.05 * math.sin(T * 13 + b.at.X) + 0.4 * (1 - math.min(t / 0.4, 1)) else 0
		end
		clear(S.suns, if T >= K.answer + 0.3 then 0 else 1)
		S.face.Brightness = 0.6 * smooth(span(T, wake, wake + 0.3))
		-- on his way up he turns to the king, so that the lens sees the feathers, the gold and the rubies on the back of his wings; then he looks back at it
		local round = smooth(span(T, K.up + 0.1, K.hero + 0.25))
		me.Feet *= ANG(0, rad(164) * round, 0)
		me.Look = if T >= K.cross and T < K.touch then w.P(40 * math.sin((T - K.cross) * 3.6), 44, 0) elseif T >= K.grab and T < K.answer then w.P(0, 60, -30) elseif T >= K.hero + 0.2 then w.P(16, 42, 14) else nil
	end,
})
