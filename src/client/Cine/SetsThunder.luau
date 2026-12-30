--!nocheck
-- Cine/SetsThunder (2026-12-23; new on 2026-12-28 after the template, docs/WING_FILM_TEMPLATE.md; docs/SET_FILMS.md "3 Thunderbolt"): "The tower". One
-- place: a cliff over a black sea at night, in the look of section 3, and at its end a crown of pillars with iron heads, the middle of the storm. A gust throws him onto
-- the rock, he goes against the wind, one arm before his face, and touches a small bolt that sticks in the stone and still glows. It leaps to
-- the tower, from rod to rod and out of its top, and stays there: the tower burns like a tree made of lightning. Then lightning draws his wings on
-- his back, stroke by stroke, and hardens; one beat, and he hangs before the burning tower. Nothing blinks: every light goes on once and stays. The
-- short cut begins at the small bolt.
local Cine = script.Parent
local FXKit = require(Cine.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local Shine = require(Cine.Parent:WaitForChild("Flight"):WaitForChild("Shine"))
local Sets = require(Cine:WaitForChild("Sets"))
local WingStage = require(Cine:WaitForChild("WingStage"))
local RevealBolt = require(Cine.Parent:WaitForChild("Pets"):WaitForChild("RevealBolt"))

local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, rad, rgb = Vector3.new, CFrame.new, CFrame.Angles, math.rad, Color3.fromRGB
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, UP = Color3.new(1, 1, 1), Vector3.yAxis
local ICE, ZAP, DEAD = rgb(206, 238, 255), rgb(64, 164, 255), rgb(50, 42, 74)
local HOT, RING, EDGE = rgb(196, 224, 244), rgb(28, 92, 222), rgb(24, 74, 206) -- the light in the stone: white-hot deep in the cracks, blue on the ledges and at the edges (neon shows half as bright again)
local AIR = Sets.Section(3, { Brightness = 2, Ambient = rgb(142, 122, 152), OutdoorAmbient = rgb(160, 138, 172) }) -- the light of Thunder Spire, mauve also where the sun does not come; before the tower burns there is less of it
local NIGHT = Sets.Section(3, { Brightness = 1.7, Ambient = rgb(108, 96, 126), OutdoorAmbient = rgb(122, 108, 144), AtmosphereColor = rgb(118, 140, 200) }).Light

WingStage.Poses({
	-- thrown through the air; then one knee and one hand on the rock, an arm before his face
	thunderThrown = { Waist = { -30, 0, 10 }, Neck = { -18 }, LArm = { 96, 0, -64 }, RArm = { 120, 0, 52 }, LElbow = { 60 }, RElbow = { 38 }, LLeg = { 88, 0, -14 }, RLeg = { 54, 0, 16 }, LKnee = { -96 }, RKnee = { -70 } },
	thunderKneel = { RootDrop = 0.54, Root = { -18 }, Waist = { -18, -8 }, Neck = { 14, 6 }, LArm = { 104, 0, 34 }, RArm = { 34, 0, 34 }, LElbow = { 78 }, RElbow = { 8 }, LLeg = { 84, 0, -12 }, RLeg = { -6, 0, 12 }, LKnee = { -94 }, RKnee = { -96 } },
	-- against the wind
	thunderLeanA = { Root = { -24 }, Waist = { -10, 8 }, Neck = { 26, -6 }, LArm = { 88, 0, 24 }, RArm = { -36, 0, 16 }, LElbow = { 66 }, RElbow = { 26 }, LLeg = { 58, 0, -4 }, RLeg = { -14, 0, 4 }, LKnee = { -48 }, RKnee = { -18 } },
	thunderLeanB = { Root = { -24 }, Waist = { -10, -8 }, Neck = { 26, 6 }, LArm = { 80, 0, 26 }, RArm = { -24, 0, 20 }, LElbow = { 72 }, RElbow = { 34 }, LLeg = { -14, 0, -4 }, RLeg = { 58, 0, 4 }, LKnee = { -18 }, RKnee = { -48 } },
	-- bent down to the bolt, his head away from it; then his hand jumps back
	thunderTouch = { RootDrop = 0.2, Root = { -10 }, Waist = { -12, 20 }, Neck = { 22, -10, -8 }, LArm = { -10, 0, -44 }, RArm = { 88, 0, 4 }, LElbow = { 50 }, RElbow = { 8 }, LLeg = { 48, 0, -12 }, RLeg = { 4, 0, 10 }, LKnee = { -64 }, RKnee = { -36 } },
	thunderNip = { Root = { 8 }, Waist = { 10, -12 }, Neck = { 6, 10 }, LArm = { 46, 0, -70 }, RArm = { 128, 0, 38 }, LElbow = { 30 }, RElbow = { 56 }, LLeg = { 22, 0, -14 }, RLeg = { -20, 0, 14 }, LKnee = { -20 }, RKnee = { -14 } },
	thunderHang = { Waist = { 16 }, Neck = { 16 }, LArm = { -18, 0, -62 }, RArm = { 150, 0, 30 }, LElbow = { 20 }, RElbow = { 10 }, LLeg = { 40, 0, -8 }, RLeg = { -14, 0, 9 }, LKnee = { -80 }, RKnee = { -24 } },
})

------------------------------------------------------------------------------------------------------------ the place, in set space

local MID, SEA, THICK = V(0, 0, -74), -320, 1.35 -- the tower's axis; the sea; how much thicker its rods are than they were made
local FROM, TOUCH, SPEAR = V(2, 0, 31), V(0, 0, -16), V(1.5, 0, -19.6) -- where he lands; where he stands before the small bolt, and it
-- the crown: six rods round a higher one, each with its head at another height: x, z round the axis come from the degrees (0 = the lens' side). Each leans out a
-- little, and on its head stands a copper spike, where the lightning sits (TIPS)
local HEADS, LEANS, TIPS = {}, {}, {}
for i, h in { 46, 62, 50, 67, 54, 60, 86 } do
	local a = rad(({ 30, 90, 150, 210, 270, 330, 0 })[i])
	local out = if i < 7 then V(math.sin(a), 0, math.cos(a)) else Vector3.zero
	HEADS[i], LEANS[i] = MID + out * 22 + UP * h, (UP + out * 0.06).Unit
	TIPS[i] = HEADS[i] + LEANS[i] * 4.6 * THICK
end
local STRIKES = { { 1, 2 }, { 2, 3 }, { 3, 4 }, { 4, 5 }, { 5, 6 }, { 6, 7 } } -- from rod to rod, up to the middle one
local BRANCHES = { { 7, -26, 50 }, { 7, 30, 44 }, { 7, 4, 62 }, { 2, 20, 42 }, { 5, -36, 24 }, { 4, -14, 40 } } -- out of a head: how far aside, how far up
-- the soft light over the cracks: the columns of ThunderSpire that have one (x, z, height)
local COLUMNS = { { -23.75, 7.5, 20 }, { -26.25, 13.75, 12.5 }, { 25, 3.75, 13.75 } }
-- the great strokes over the rock behind (StormWall's own axes): from the tip of a needle down to the top of the step before it, nothing stands in their way
local STROKES = { { { V(26, 56, -5), V(26, -53, -20) }, { V(64, 146, -16), V(64, -23, -34) }, { V(109, 71, -5), V(108, -55, -20) } }, { { V(-113, 37, 5), V(-113, -67, -14) }, { V(-74, 91, -4), V(-70, -43, -24) }, { V(-29, 126, -20), V(-28, -20, -40) } } }
local CLOUDS = { { 48, 112, 34, 5.4 }, { -50, 106, 20, 6 }, { 8, 134, -30, 6.8 }, { -40, 126, -44, 5.8 }, { 66, 100, -26, 5.4 }, { -74, 92, -30, 5 } } -- round its top
local WALLS = { { 66, 205, 0.85 }, { -40, 200, 0.9 }, { 118, 190, 0.8 }, { -101, 190, 0.8 }, { 156, 200, 0.8 }, { -160, 200, 0.8 } } -- section 3's own: degrees round the cliff (0 = behind the tower), how far, scale

local function rain()
	return { tex = TX.line or TX.streak, Box = V(110, 64, 90), rate = 150, life = NumberRange.new(0.42, 0.6), size = FXKit.seq({ 4, 6 }, 0.3), alpha = FXKit.fade(0.5, 0.12, 0.8), speed = NumberRange.new(0.5, 1), accel = V(-70, -540, 210),
		orient = Enum.ParticleOrientation.VelocityParallel, light = 0.4, color = ColorSequence.new(rgb(196, 216, 255)) }
end
local function sparks(n, size)
	return { n = n, tint = "hot", spec = { tex = TX.lightning or TX.flare, book = if TX.lightning then "random" else nil, fps = NumberRange.new(24, 30), life = NumberRange.new(0.16, 0.3), size = FXKit.seq({ size, size * 1.3 }, 0.3), alpha = FXKit.seq({ 0, 0.3, 1 }), speed = NumberRange.new(2, 8) } }
end

-- lightning that one could hold (ThunderSpear, 17.6 long): laid between two points, k times as thick, its flat side to the lens
local function bolt(w)
	local m = w.Prop("ThunderSpear", CF())
	local b = { m = m, parts = {} }
	for _, p in Sets.Parts(m) do
		local core = p.Name:find("GlowCore")
		p.Material, p.Color, p.Transparency = Enum.Material.Neon, if core then WHITE else rgb(120, 160, 220), if core then 0 else 0.5 -- a white-hot heart in a sheath of light
		table.insert(b.parts, { p = p, size = p.Size, off = w.Space:ToObjectSpace(p.CFrame) })
	end
	m.Parent = nil
	return b
end
local function lay(w, b, from, to, k)
	b.m.Parent = w.Folder
	local d, mid = from - to, (from + to) / 2
	local side = d:Cross(w.Space:PointToObjectSpace(workspace.CurrentCamera.CFrame.Position) - mid)
	local cf = w.Space * CFrame.fromMatrix(mid, if side.Magnitude > 0.01 then side.Unit else Vector3.xAxis, d.Unit)
	local size = V(k, d.Magnitude / 17.6, k)
	for _, q in b.parts do
		q.p.Size, q.p.CFrame = q.size * size, cf * CF(q.off.Position * size) * q.off.Rotation
	end
end

local function build(w)
	local S = { stone = {}, clouds = {}, rings = {}, seams = {}, edges = {}, cores = {}, glows = {}, bolts = {}, strokes = {}, halos = {}, wing = {}, ahead = {}, behind = {} } -- (the last two: walls that only some pictures see)
	local few = FXKit.DeviceScale < 1
	local function cracks(m) -- the light in a model's stone
		for name, list in { GlowSeam = S.seams, GlowEdge = S.edges, GlowCore = S.cores } do
			table.move(Sets.Parts(m, name), 1, 99, #list + 1, list)
		end
	end
	local function glow(from, to, wide) -- what a crack throws on the stone beside it
		local b = w.Flow({ From = from, To = to, W0 = wide, Speed = 0.12, Tile = 70, Tex = TX.beamSoft })
		b.Color, b.Enabled = ColorSequence.new(ZAP), false
		table.insert(S.glows, b)
	end
	local function stone(m) -- all that does not glow is as dark as the night, until the tower burns
		for _, p in Sets.Parts(m) do
			if not p.Name:find("Glow", 1, true) then
				table.insert(S.stone, p)
			end
		end
		return m
	end
	-- the cliff: two spires that stand against each other
	for i, cf in { CF(0, 0, 20), CF(0, 0, -16.6) * ANG(0, math.pi, 0) } do
		cracks(stone(w.Prop("ThunderSpire", cf)))
		for _, q in COLUMNS do
			local at = cf * V(q[1], 0, q[2]) + V(0, 0, 3.8)
			glow(at + UP, at + UP * (q[3] - 2), 8)
		end
	end
	for i, h in HEADS do
		local out, up = (h - MID) * V(1, 0, 1), LEANS[i]
		out = if out.Magnitude > 1 then out.Unit else Vector3.xAxis
		local rod = stone(w.Prop("ThunderRod", CFrame.fromMatrix(h, (out - up * out:Dot(up)).Unit, up), THICK))
		S.rings[i] = { ring = Sets.Parts(rod, "GlowRing"), edge = Sets.Parts(rod, "GlowEdge"), core = Sets.Parts(rod, "GlowCore") }
		glow(h - up * 16 + V(0, 0, 9), h - up * (h.Y + 12) + V(0, 0, 9), 17)
		local tip = w.Light(0).Parent
		tip.Position = w.Space * TIPS[i]
		S.halos[i] = Shine.Halo(tip, { Color = ZAP, Size = 13, Alpha = 0.85 })
	end
	for i = 0, 3 do
		stone(w.Prop("ThunderSea", CF((i % 2 - 0.5) * 1184, SEA, (i // 2 - 0.5) * 1184), 1.9))
	end
	-- the storm: the spires of section 3 all round, with the light in their seams, and a wreath of clouds round the tower's top that goes round
	local hold = w.Light(0).Parent
	hold.CFrame = w.Space
	for i, q in WALLS do
		local a = rad(q[1])
		local at = V(math.sin(a) * q[2], 36, -20 - math.cos(a) * q[2])
		local cf = CFrame.lookAt(at, V(0, 36, -20))
		local wall = stone(w.Prop("StormWall", cf, q[3]))
		if i < 3 or i > 4 then
			table.insert(if i < 3 then S.ahead else S.behind, wall)
		end
		for _, p in Sets.Parts(wall) do
			if p.Name:find("Glow", 1, true) then
				p:Destroy() -- its own lightning is a flat strip: made for a flight past it
			end
		end
		for _, z in STROKES[i] or {} do
			local top, foot = cf * (z[1] * q[3]), cf * (z[2] * q[3])
			local s = { a = top, z = foot, b = RevealBolt.New(hold, { Links = if few then 6 else 8, Forks = if few then 0 else 2, Sheath = not few }) }
			s.b.Color(ZAP)
			for _, at in { top, foot } do -- where it hits
				local spot = Instance.new("Attachment")
				spot.Position, spot.Parent = at, hold
				table.insert(s, Shine.Halo(spot, { Color = ZAP, Size = 26, Alpha = 0.8 }))
			end
			table.insert(S.strokes, s)
		end
	end
	local at = V(118, 46, -196) -- pale behind him at the end, so that his blue wings stand out
	S.ahead[3] = w.Cloud("Tower1", CFrame.lookAt(at, V(-15, 46, 16)), 0.95)
	table.insert(S.clouds, S.ahead[3])
	S.wreath = {}
	for i, q in CLOUDS do
		S.wreath[i] = w.Cloud("Wad" .. (i % 2 + 1), CF(), V(q[4], q[4] * 0.8, q[4]))
		table.insert(S.clouds, S.wreath[i])
	end
	-- the lightning: from tip to tip up the crown, and out of it into the clouds, where it splits; and behind it the sky is bright
	local long = FXKit.tex("vfx_bolt_long")
	local function kinks(from, to, share, o) -- a stroke that shows only a share of its picture: seen from here all of its small kinks would be a scribble
		local box = Instance.new("Folder")
		box.Name, box.Parent = "Strike", w.Folder
		local b = Shine.Bolt(box, w.Space * from, w.Space * to, o)
		for _, x in box:GetDescendants() do
			if x:IsA("Beam") and x.Texture == long then
				x.TextureLength = share
			end
		end
		return b
	end
	local function strike(from, to, late, o)
		table.insert(S.bolts, { b = kinks(from, to, (to - from).Magnitude / 170, o), late = late })
	end
	strike(SPEAR, TIPS[1], -0.12, { Color = ZAP, Width = 13, Forks = 2, Bow = 3, Glow = 0.8 })
	for i, q in STRIKES do
		strike(TIPS[q[1]], TIPS[q[2]], 0.06 * i, { Color = ZAP, Width = 10, Forks = if few then 0 else 1, Glow = 0.9 })
	end
	for i, q in BRANCHES do
		strike(TIPS[q[1]], HEADS[q[1]] + V(q[2], q[3], 0), 0.4 + 0.05 * i, { Color = ZAP, Width = 17, Forks = if few then 1 else 3, Glow = 0.7 })
	end
	S.storm, S.foot = w.Light(60), w.Light(60) -- in the clouds over the crown; before the feet of the rods
	S.storm.Color, S.foot.Color = ZAP, ZAP
	S.storm.Parent.Position, S.foot.Parent.Position = w.P(0, 112, -66), w.P(0, 16, -36)
	local sky = w.Light(0).Parent
	sky.Position = w.P(0, 104, -112)
	S.sky = Shine.Halo(sky, { Color = ZAP, Size = 150, Alpha = 0.6 })
	S.sparks = w.Emitter(CF(0, 24, -50), V(56, 50, 8), { tex = TX.spark, rate = 26, life = NumberRange.new(0.2, 0.5), size = FXKit.seq({ 1.5, 0.9, 0 }, 0.4), alpha = FXKit.fade(0, 0.05, 0.6), speed = NumberRange.new(5, 16), accel = V(0, -34, 0), color = FXKit.cs(WHITE, ICE, ZAP) })
	-- the small one in the rock: a thing to be touched, with arcs round it, a glow, and its light on the stone
	S.small = bolt(w)
	S.arcs = kinks(SPEAR, SPEAR + UP, 0.3, { Color = ZAP, Width = 2.4, Forks = 3, Glow = 1.2 })
	S.zap = w.Light(60)
	S.near = Shine.Halo(S.zap.Parent, { Color = ZAP, Size = 9, Alpha = 0.7 })
	S.pool = w.Flow({ From = SPEAR + V(-5, 0.12, 0), To = SPEAR + V(5, 0.12, 0), Side = Vector3.zAxis, W0 = 10, Speed = 0, Tile = 10, Tex = TX.glow, Alpha = 0.15 })
	S.pool.Color = ColorSequence.new(ZAP)
	for i, side in { 1, -1 } do -- his wings, drawn by lightning: three strokes a side (ThunderSkyWing, 35 times too large as it was made)
		local m = w.Prop("ThunderSkyWing", CF(), 1 / 35)
		local g = { m = m, turn = ANG(0, if side == 1 then 0 else math.pi, 0), strokes = {} }
		for n = 1, 3 do
			local a, b = Sets.Parts(m, "Bolt" .. n)[1], Sets.Parts(m, "GlowCore" .. n)[1]
			a.Material, a.Color, b.Color = Enum.Material.Neon, rgb(120, 170, 220), WHITE
			g.strokes[n] = { a, b }
		end
		m.Parent = nil
		S.wing[i] = g
	end
	S.rim, S.key = w.Light(34), w.Light(34)
	S.rim.Color, S.key.Color, S.zap.Color = ICE, rgb(222, 228, 255), ICE
	return S
end

return WingStage.New({
	Slot = "Thunder", Tier = 3, Build = build,
	Light = NIGHT, Haze = AIR.Haze, Cloud = rgb(150, 144, 184), Grade = AIR.Grade,
	Bed = "BedStorm", Cue = "CueThunder", Dust = rgb(176, 166, 200),
	Sound = { grab = "CloudCrackle", answer = "HitThunder1" },
	Pose = { arrive = "thunderThrown", land = "thunderKneel", walkA = "thunderLeanA", walkB = "thunderLeanB", reach = "thunderTouch", mine = "thunderNip", hang = "thunderHang" },
	Walk = { FROM, V(0, 0, 6) }, WalkStep = 0.26, Touch = CF(TOUCH), Floor = V(0, 0, -6), Hang = V(0, 22, -10),
	Grow = { From = { HEADS[1], HEADS[6], HEADS[2], HEADS[5] }, Colors = { ICE, ZAP }, Tint = ICE, Swell = function(u)
		return if u < 0.62 then 0.02 else 1
	end },

	Bits = { rgb(125, 108, 128), rgb(166, 154, 184), ZAP }, -- basalt, and the light in it

	Arrive = function(u)
		local v = 1 - (1 - u) ^ 1.3
		return CF(V(20, 30, 62):Lerp(FROM, v) + UP * (3 + 10 * v * (1 - v))) * ANG(-2 * math.pi * (1 - v), 0.8 * (1 - v), 0) * CF(0, -3, 0)
	end,

	Shots = function(w, _, chest)
		return {
			arrive = { Cam = { V(13, 2.2, 7), V(9.5, 3, 14) }, Look = chest, Mm = { 21, 29 }, Soft = 0.1, Hand = 0.35 },
			cross = { Cam = { V(10, 9, 58), V(7.5, 7.4, 50) }, Look = { V(-1, 25, -74), V(-1, 24, -74) }, Mm = { 19, 20 }, Hand = 0.2 }, -- the tower, and he is small before it
			touch = { Cam = { V(-3.8, 6.4, -27.4), V(-3, 5.8, -26.2) }, Look = { V(0.4, 3.6, -17.4), V(0.2, 3.8, -16.6) }, Mm = { 21, 24 }, Hand = 0.15 },
			answer = { Cam = { V(-13, 3, 21), V(-9, 4.2, 29) }, Look = { V(0, 42, -74), V(0, 39, -74) }, Mm = { 19, 20 }, Hand = 0.3 },
			grow = { Cam = { V(-6, 2.6, 9), V(-1.6, 3.6, 13) }, Look = { V(0, 5.4, -6), V(0, 6.8, -6) }, Mm = { 25, 20 }, Hand = 0.12 },
			hero = { Cam = { V(-15, 6, 12), V(-15, 13, 16) }, Look = WingStage.Beat(w, V(-4.5, 7, -8), V(-5.9, 24.6, -13)), Mm = { 24, 26 }, Hand = 0.1, Ease = "Out" },
		}
	end,

	Cues = function(w, K, cue, sound)
		local FX, S = w.FX, w.Set
		cue(0, { Do = function()
			FX.Air(rain())
		end })
		if not w.Short then
			sound(0.1, "StormGust", { Volume = 0.6 })
			sound(0.3, "ClothRush", { Volume = 0.5 })
		end
		cue(K.grab, { Do = function()
			FX.Burst("ThunderNip", function()
				return FXKit.layers(sparks(4, 2.6), R.embers(12, 22))
			end, CF(w.P(SPEAR.X, 4.2, SPEAR.Z)), ZAP, 1)
		end })
		sound(K.answer - 0.12, "BoltStrike", { Volume = 0.7 })
		sound(K.answer + 0.2, "BoltStrike", { Volume = 0.45, Pitch = 1.15 })
		sound(K.answer + 0.45, "BoltStrike", { Volume = 0.45, Pitch = 0.9 })
		cue(K.answer, { Do = function() -- where it stood
			FX.Burst("ThunderHit", function()
				return FXKit.layers(sparks(6, 5), R.embers(18, 50))
			end, CF(w.P(SPEAR.X, 0.6, SPEAR.Z)), ZAP, 1)
			FX.Chunks({ At = w.P(SPEAR.X, 0.6, SPEAR.Z), N = 12, R = 1, Dir = UP, Spread = 1, Speed = 40, Size = { 0.3, 0.9 }, Life = 1, G = 80, Colors = { rgb(125, 108, 128), rgb(166, 154, 184) } })
		end })
		cue(K.answer + 0.1, { Keep = true, Do = function()
			Sets.Look({ Light = AIR.Light }, 0.8)
		end })
		for n, at in { 0.06, 0.26, 0.46 } do -- three strokes draw the wings
			cue(K.grow + at * (K.up - K.grow), { Sfx = "CloudCrackle", Opts = { Volume = 0.4, Pitch = 1 + 0.2 * n }, Do = function()
				FX.Burst("ThunderStroke", function()
					return FXKit.layers(sparks(4, 3), R.embers(8, 26))
				end, w.Me.Torso.CFrame * CF(0, 1, 1.6), ZAP, 1)
			end })
		end
	end,

	Step = function(w, T, K)
		local S, me = w.Set, w.Me
		me.Look = if T >= K.touch and T < K.grab then w.P(SPEAR.X, 3, SPEAR.Z) else nil
		if T >= K.up then -- the lens of the last picture stands far aside: he turns to it, so that both his wings are open to us
			me.Feet *= ANG(0, -rad(30) * smooth(span(T, K.up, K.hero)), 0)
		end
		local back = T < K.cross or T >= K.touch and T < K.answer - 0.14 -- the lens looks at him from the tower
		w.Show(S.ahead, not back)
		w.Show(S.behind, back)
		-- the small bolt sticks in the rock and trembles; touched it swells, and is gone
		local nip = math.max(0, 1 - math.abs(T - K.grab - 0.06) / 0.14)
		local there = T < K.answer - 0.12
		if there then
			local top, foot = SPEAR + V(0.4, 4.9 + 1.2 * nip, 0.2), SPEAR + V(0, -0.9, 0)
			lay(w, S.small, top, foot, 0.36 + 0.24 * nip + 0.03 * math.sin(T * 9))
			if math.abs(T - (S.again or -9)) > (if w.Calm then 99 else 0.11) then
				S.again = T
				S.arcs.At(w.Space * (top + UP * 0.4), w.Space * foot)
				S.arcs.Again()
			end
			S.near.Size(9 + 5 * nip)
		else
			S.small.m.Parent = nil
		end
		S.arcs.Show(if there then 1 else 0)
		S.near.Show(if there then 0.8 + 0.2 * nip else 0)
		S.pool.Enabled = there
		-- it leaps to the first rod, and from there on up; each bolt stays where it struck and only changes its shape
		for i, q in S.bolts do
			local on = T >= K.answer + q.late and (i > 1 or T < K.answer + 0.5)
			q.b.Show(if on then 1 else 0)
			if on and not w.Calm and math.abs(T - (q.last or -9)) > 0.24 then
				q.last = T + 0.03 * (i % 4)
				q.b.Again()
			end
		end
		for i, q in S.strokes do -- the same on the rock all round
			local u = smooth((T - K.answer - 0.1 - 0.07 * i) / 0.1)
			if u > 0 and math.abs(T - (q.last or -9)) > (if w.Calm then 99 else 0.5) then
				q.last = T + 0.05 * i
				q.b.At(q.a, q.z, 1.5, V(-4, 6, 16) - (q.a + q.z) / 2)
			end
			q.b.Show(u)
			q[1].Show(u)
			q[2].Show(u)
		end
		for i, r in S.rings do
			local u = smooth((T - K.answer - 0.06 * (i - 1)) / 0.12)
			Sets.Paint(r.ring, DEAD:Lerp(RING, u))
			Sets.Paint(r.edge, DEAD:Lerp(EDGE, u))
			Sets.Paint(r.core, DEAD:Lerp(HOT, u))
			S.halos[i].Show(u)
		end
		-- all of the place grows bright with it, once
		local lit = smooth((T - K.answer) / 0.8)
		if lit ~= w.lit then
			w.lit = lit
			local v = 0.72 + 0.24 * lit
			Sets.Paint(S.stone, Color3.new(v * 0.95, v * 0.98, math.min(v * 1.08, 1)))
			Sets.Paint(S.clouds, rgb(128, 118, 148):Lerp(rgb(232, 218, 240), lit))
			Sets.Paint(S.seams, DEAD:Lerp(RING, 0.9 * lit))
			Sets.Paint(S.edges, DEAD:Lerp(EDGE, lit))
			Sets.Paint(S.cores, DEAD:Lerp(HOT, lit))
			for _, b in S.glows do
				b.Enabled, b.Transparency = lit > 0, NumberSequence.new(1 - 0.42 * lit)
			end
			S.sky.Show(lit)
			S.storm.Brightness, S.foot.Brightness = 1.4 * lit, 0.5 * lit
			S.sparks.Enabled = lit > 0.5 and not w.Calm
		end
		for i, p in S.wreath do
			local q = CLOUDS[i]
			p.CFrame = w.Space * CF(MID) * ANG(0, 0.16 * T, 0) * CF(q[1], q[2], q[3]) * ANG(0, i * 1.9, 0)
		end
		-- his own light: a cold rim from behind, a soft one on his face from the lens' side; and what the lightning gives
		local c, eye = me.Torso.Position, workspace.CurrentCamera.CFrame
		local off = if (c - eye.Position).Magnitude > 0.1 then (c - eye.Position).Unit else -Vector3.zAxis
		S.rim.Parent.Position, S.rim.Brightness = c + off * 5 + UP * 5 + eye.RightVector * 3, 0.35
		S.key.Parent.Position, S.key.Brightness = c - off * 9 + UP * 4 - eye.RightVector * 5, 0.2
		S.zap.Parent.Position = if T < K.answer then w.P(SPEAR.X + 1.5, 2.2, SPEAR.Z - 1.5) else c + V(0, 8, -12)
		S.zap.Brightness, S.zap.Range = if T < K.answer then 0.5 + 0.6 * nip else 0, if T < K.answer then 15 else 60
	end,

	Clean = function(w)
		w.Set.sparks.Enabled = false
	end,

	Late = function(w, T, K)
		local S, me = w.Set, w.Me
		local back = me.Torso.CFrame
		if T < K.touch then -- the wind tears at the pair he came in
			local a, b = math.sin(T * 19) + 0.6 * math.sin(T * 31 + 1), math.sin(T * 23 + 2) + 0.5 * math.sin(T * 37)
			w.old:Pose(back * w.old.Attach, -14 + 7 * a, 34 + 5 * b, -8 + 9 * b, 22 + 7 * a, 0.76)
		end
		local u = span(T, K.grow, K.up)
		for _, g in S.wing do
			g.m.Parent = if u > 0 and u < 1 then w.Folder else nil
			if g.m.Parent then
				g.m:PivotTo(back * w.new.Attach * CF(0, 0, 0.35) * g.turn)
				for n, s in g.strokes do
					local a = if u < ({ 0.06, 0.26, 0.46 })[n] then 1 else smooth((u - 0.7) / 0.26)
					s[1].Transparency, s[2].Transparency = a, a
				end
			end
		end
	end,
})
