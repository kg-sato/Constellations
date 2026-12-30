--!nocheck
-- Cine/SetsForge (2026-12-21; recut 2026-12-28 after the Sandglass film, docs/WING_FILM_TEMPLATE.md): "The one blow". One place, a hall over a lake of lava.
-- He rides down on the hook of a chain onto an anvil as long as a street, walks along its edge like on a rope, and touches a piece of ore that
-- glows. The stone smith behind the anvil wakes: his eyes light up, the furnace in his chest burns, and he lifts his hammer and strikes once. The sparks
-- and the lava come onto his back and cool to black wings. It is also the film of a pair without one of its own (Scenes).
local Flight = script.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local Shine = require(Flight:WaitForChild("Shine"))
local Sets = require(script.Parent:WaitForChild("Sets"))
local WingStage = require(script.Parent:WaitForChild("WingStage"))

local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, rad = Vector3.new, CFrame.new, CFrame.Angles, math.rad
local smooth, span = Sets.Smooth, Sets.Span
local rgb = Color3.fromRGB
local UP, WHITE = Vector3.yAxis, Color3.new(1, 1, 1)
local LAVA, YELLOW, COAL, ASH, OUT = rgb(255, 106, 20), rgb(255, 176, 52), rgb(58, 42, 54), rgb(170, 150, 156), rgb(60, 32, 44)
local EMBER, BRIGHT = rgb(255, 58, 10), rgb(255, 104, 20) -- the same two for what glows: Neon makes them much yellower
local EMBERS = rgb(255, 204, 186) -- laid over what glows while it is not yet at its hottest
local BED, FLAME, HEART = rgb(100, 52, 26), rgb(166, 91, 46), rgb(170, 136, 96) -- the smith's fire, from its bed to the heart of a flame: Neon shows a deep red, orange and yellow

WingStage.Poses({
	-- one foot in the hook, one hand on the chain, the rest of him in the air
	forgeRide = { Waist = { 4, 0, -7 }, Neck = { -10, 12 }, LArm = { 12, 0, -74 }, RArm = { 158, 0, 34 }, LElbow = { 14 }, RElbow = { 12 }, LLeg = { 34, 0, -20 }, RLeg = { 0, 0, 5 }, LKnee = { -52 }, RKnee = { -4 } },
	-- along the edge, his arms out like on a rope
	forgeEdgeA = { Waist = { -3, 5, 7 }, Neck = { 4, -4, -6 }, LArm = { 4, 0, -100 }, RArm = { 4, 0, 70 }, LElbow = { 10 }, RElbow = { 10 }, LLeg = { 36, 0, 2 }, RLeg = { -18, 0, -2 }, LKnee = { -20 }, RKnee = { -18 } },
	forgeEdgeB = { Waist = { -3, -5, -7 }, Neck = { 4, 4, 6 }, LArm = { 4, 0, -70 }, RArm = { 4, 0, 100 }, LElbow = { 10 }, RElbow = { 10 }, LLeg = { -18, 0, 2 }, RLeg = { 36, 0, -2 }, LKnee = { -18 }, RKnee = { -20 } },
	-- on one knee before the ore, one finger out; hot! his hand is back and he looks up
	forgeReach = { RootDrop = 0.5, Root = { -14 }, Waist = { -18, 12 }, Neck = { 32, -10 }, LArm = { 24, 0, -36 }, RArm = { 72, 0, 4 }, LElbow = { 30 }, RElbow = { 6 }, LLeg = { 84, 0, -10 }, RLeg = { 12, 0, 10 }, LKnee = { -100 }, RKnee = { -92 } },
	forgeHot = { Root = { 6 }, Waist = { 8, -8 }, Neck = { 12, 8 }, LArm = { 24, 0, -40 }, RArm = { 34, 0, 52 }, LElbow = { 40 }, RElbow = { 62 }, LLeg = { 10, 0, -10 }, RLeg = { -14, 0, 10 }, LKnee = { -22 }, RKnee = { -8 } },
	-- the hammer comes down behind him: low, both hands on his head
	forgeDuck = { RootDrop = 0.42, Root = { -8 }, Waist = { -20 }, Neck = { 22 }, LArm = { 132, 0, -44 }, RArm = { 132, 0, 44 }, LElbow = { 104 }, RElbow = { 104 }, LLeg = { 72, 0, -14 }, RLeg = { 62, 0, 14 }, LKnee = { -104 }, RKnee = { -98 } },
})

-- set space: the anvil's face is y 0. The smith stands behind it and looks at us
local SMITH, SHOULDER = CF(0, 0, -74) * ANG(0, math.pi, 0), V(-21, 27, -74)
local UPPER, FORE = 18, 19 -- how long the two pieces of his arm are (tools/art/wing_sets_forge.py)
local ORE, LAND, EDGE = V(2, 0, -30), V(12.6, 0, 24), V(12.6, 0, 8)
-- his fist, the way the handle points from it to the head, the way the hammer's face looks
local REST = { V(-12, 31, -44), -UP, V(0, 0, -1) }
local HIGH = { V(-28, 58, -60), V(0.15, 0.75, -0.65), V(0, 0.6, 0.8) }
local DOWN = { V(-3.7, 15.5, -52), V(0.25, -0.12, 0.96), -UP }
local CARRY = { V(-29, 20, -56), V(0.12, 0.9, -0.35), V(0, 0.3, 1) } -- on his shoulder

-- the cliffs round the forge are section 7's own: degrees from the smith, distance, size (their feet are deep in the lava). The last three stand behind him
local CLIFFS = { { 0, 156, 0.66 }, { 57, 134, 0.62 }, { -57, 134, 0.62 }, { 121, 130, 0.62 }, { -121, 130, 0.62 }, { 180, 146, 0.64 } }
local AIR = Sets.Section(7, { ClockTime = 14.5, Brightness = 1.9, Ambient = rgb(104, 92, 172), OutdoorAmbient = rgb(112, 98, 182), ColorShift_Top = rgb(16, 6, 0), AtmosphereDensity = 0.2, AtmosphereColor = rgb(214, 120, 150), AtmosphereDecay = rgb(110, 50, 110) }) -- its light, more violet in the shade: the lava lights from below

local function build(w)
	local S = { hall = w.Prop("ForgeHall", CF()), flows = {}, behind = {} }
	for i, c in CLIFFS do
		local at = V(c[2] * math.sin(rad(c[1])), 152.5 * c[3] - 44, -10 - c[2] * math.cos(rad(c[1])))
		local cliff = w.Prop("MagmaCliff", CFrame.lookAt(at, V(0, at.Y, -10)), c[3])
		if i > 3 then
			table.insert(S.behind, cliff)
		end
	end
	w.Prop("ForgeAnvil", CF())
	S.lava = Sets.Parts(S.hall, "Lava")
	S.falls = Sets.Parts(S.hall, "GlowFall")
	S.smith, S.arm, S.hammer, S.chain, S.ore = WingStage.Kit(w, "ForgeSmith"), WingStage.Kit(w, "ForgeArm"), WingStage.Kit(w, "ForgeHammer"), WingStage.Kit(w, "ForgeChain"), WingStage.Kit(w, "ForgeOre")
	WingStage.PutAll(S.smith, w.Space * SMITH)
	-- streaks of light run down over the lava at the feet of the arches (ForgeHall's own); behind the smith it stands as fire
	local function run(from, to, side, wide, tile, alpha)
		local b = w.Flow({ From = from, To = to, Side = side, W0 = wide, Speed = 0.35, Tile = tile, Alpha = alpha, Fade = alpha + 0.1 })
		b.Color = ColorSequence.new(LAVA, EMBER)
		table.insert(S.flows, b)
	end
	for _, s in { -1, 1 } do
		for _, z in { 45, -15, -45 } do
			run(V(s * 44.8, 43, z), V(s * 44.8, 20, z), V(0, 0, 1), 3.6, 26, 0.5)
			run(V(s * 43.5, 18, z), V(s * 43.5, -3, z), V(0, 0, 1), 5.6, 26, 0.5)
		end
	end
	run(V(0, -26, -109.4), V(0, 58, -109.4), V(1, 0, 0), 62, 84, 0.3)
	S.embers = w.Emitter(CF(0, -20, -10), V(84, 4, 130), { tex = TX.ember, rate = 26, life = NumberRange.new(4, 7), size = FXKit.seq({ 0.3, 0.45, 0 }, 0.3), alpha = FXKit.fade(0, 0.15, 0.7), color = FXKit.hot(LAVA), light = 1,
		speed = NumberRange.new(4, 9), accel = V(0, 1.5, 0), dir = Enum.NormalId.Top, spread = Vector2.new(20, 20) })
	S.fire, S.warm, S.heart = w.Light(60), w.Light(18), w.Light(26)
	S.fire.Color, S.warm.Color, S.heart.Color = LAVA, rgb(255, 146, 50), rgb(255, 128, 40)
	S.fire.Parent.CFrame = w.Space * CF(0, 22, -44)
	-- the furnace in his chest: flames between its bed and its bars, embers that fly out, a light under his beard
	S.heart.Parent.CFrame = w.Space * CF(0, 19, -54.5)
	S.heartGlow = Shine.Halo(S.heart.Parent, { Color = LAVA, Size = 27, Alpha = 0.6 })
	S.burns = {
		w.Emitter(CF(0, 17, -58.7), V(10, 2, 0.4), { tex = TX.flame, book = "loop", rate = 10, life = NumberRange.new(0.45, 0.8), size = FXKit.seq({ 3, 4.4, 1.2 }, 0.25), alpha = FXKit.fade(0.2, 0.2, 0.55), color = FXKit.hot(LAVA), light = 0.6,
			speed = NumberRange.new(4, 8), dir = Enum.NormalId.Top, spread = Vector2.new(6, 6) }),
		w.Emitter(CF(0, 20, -56), V(10, 8, 1), { tex = TX.ember, rate = 9, life = NumberRange.new(0.8, 1.6), size = FXKit.seq({ 0.5, 0.35, 0 }, 0.3), alpha = FXKit.fade(0, 0.1, 0.6), color = FXKit.hot(LAVA), light = 1,
			speed = NumberRange.new(5, 12), accel = V(0, 7, 0), drag = 1, dir = Enum.NormalId.Back, spread = Vector2.new(50, 50) }),
	}
	S.oreGlow = Shine.Halo(S.ore.GlowOre.p, { Color = LAVA, Size = 9, Alpha = 0.6 })
	S.oreSparks = w.Emitter(CF(ORE + V(0, 1.6, 0)), V(2.2, 1, 2.2), { tex = TX.ember, rate = 16, life = NumberRange.new(0.5, 1.1), size = FXKit.seq({ 0.2, 0.14, 0 }, 0.3), alpha = FXKit.fade(0, 0.1, 0.6), color = FXKit.hot(LAVA), light = 1,
		speed = NumberRange.new(1.5, 4), accel = V(0, 3, 0), dir = Enum.NormalId.Top, spread = Vector2.new(35, 35) })
	return S
end

-- one bone from a to b, its model hangs along -Y
local function bone(a, b)
	local y = (a - b).Unit
	local x = y:Cross(Vector3.zAxis).Unit
	return CFrame.fromMatrix(a, x, y, x:Cross(y))
end
-- his arm and the hammer: the elbow lies out at his side and a little down
local function strike(w, T)
	local K, S = w.K, w.Set
	local a, b, u = REST, HIGH, smooth(span(T, K.answer + 0.1, w.hit - 0.24))
	if T >= w.hit + 0.45 then
		a, b, u = DOWN, CARRY, smooth(span(T, w.hit + 0.45, w.hit + 1.25))
	elseif T >= w.hit - 0.16 then
		a, b, u = HIGH, DOWN, span(T, w.hit - 0.16, w.hit) ^ 2.4
	end
	local hand, way, face = a[1]:Lerp(b[1], u), a[2]:Lerp(b[2], u), a[3]:Lerp(b[3], u)
	if a == REST then -- out over the anvil's edge on the way up, not through his chest
		hand += V(-5, 0, 10) * math.sin(math.pi * u)
		way += V(0, 0, 1.2) * math.sin(math.pi * u)
		face -= UP * (1.2 * math.sin(math.pi * u))
	elseif a == DOWN then -- and out at the side again, clear of his face
		hand += V(-9, 0, 6) * math.sin(math.pi * u)
		way -= V(0.7, 0, 0) * math.sin(math.pi * u)
	end
	local d = hand - SHOULDER
	local far = math.min(d.Magnitude, UPPER + FORE - 0.1)
	d = d.Unit
	local k = (UPPER ^ 2 - FORE ^ 2 + far ^ 2) / (2 * far)
	local pole = V(-1, -0.5, -0.1)
	local elbow = SHOULDER + d * k + (pole - d * pole:Dot(d)).Unit * math.sqrt(math.max(UPPER ^ 2 - k * k, 0))
	WingStage.Put(S.arm.Upper, w.Space * bone(SHOULDER, elbow))
	WingStage.Put(S.arm.Fore, w.Space * bone(elbow, hand))
	local y = way.Unit
	local x = y:Cross(-face).Unit
	WingStage.PutAll(S.hammer, w.Space * CFrame.fromMatrix(hand, x, y, x:Cross(y)))
end

return WingStage.New({
	Slot = "Forge", Tier = 7, Build = build,
	Light = AIR.Light, Haze = AIR.Haze, Cloud = AIR.Haze, Grade = AIR.Grade,
	Bed = "BedForge", Cue = "CueForge", Dust = ASH,
	Arrive = function(u)
		return CF(LAND + UP * (32 * (1 - u) ^ 1.25)) * ANG(0, 0.5 * (1 - u), 0)
	end,
	Walk = { LAND, EDGE }, Touch = CF(ORE + V(0, 0, 3.7)), Floor = V(-5, 0, -7), Hang = V(4.5, 30, -1),
	Pose = { arrive = "forgeRide", walkA = "forgeEdgeA", walkB = "forgeEdgeB", reach = "forgeReach", mine = "forgeHot" },
	Sound = { answer = "StoneRise" },
	Grow = { From = { ORE + V(0, 2, 0), V(-15, -4, -14), ORE + V(-2, 3, 0), V(15, -4, -12) }, Colors = { LAVA, YELLOW, COAL }, Tint = LAVA,
		Swell = function(u)
			return 0.25 + 0.75 * smooth(u * 1.15)
		end,
		Each = function(e, u) -- it glows until it has cooled
			e.p.Material = if u < 0.24 then Enum.Material.Neon else e.mat
		end },
	Shots = function(w, K, chest)
		return {
			arrive = { Cam = { V(5, 2.2, 9), V(6.4, 2.8, 13) }, Look = chest, Mm = { 21, 27 }, Soft = 0.12, Hand = 0.2 },
			cross = { Cam = { V(7.6, 10, 45), V(6.6, 8, 39) }, Look = { V(3, 17, -50), V(3, 15.5, -50) }, Mm = { 19, 21 }, Hand = 0.1 }, -- the hall, and he is small in it
			touch = { Cam = { V(-2.4, 4.5, -37.2), V(-1.4, 4.4, -36.2) }, Look = { V(1.4, 2.3, -26.6), V(1.8, 3.1, -26) }, Mm = { 20.5, 22 }, Hand = 0.12 }, -- over the ore at his face
			answer = { Cam = { V(-15, 3, 16), V(-12, 4, 21) }, Look = { V(-1, 24, -50), V(-1, 20.5, -48) }, Mm = { 18.5, 20 }, Hand = 0.3 }, -- the hammer goes up and comes down
			grow = { Cam = { V(-14, 2.6, 6), V(-9.5, 3.4, 9.5) }, Look = { V(-4.8, 6, -7), V(-4.8, 8, -8) }, Mm = { 24, 20 }, Hand = 0.12 },
			hero = { Cam = { V(-8, 21, 23), V(-8.8, 24, 26) }, Look = WingStage.Up(w, K, V(-4, 13, -6), V(-2.6, 32.6, -4)), Mm = { 24, 26 }, Hand = 0.1, Ease = "Out" },
		}
	end,
	Cues = function(w, K, cue, sound, pose)
		local FX, at = w.FX, w.P(ORE.X, 1, ORE.Z)
		w.hit = K.grow - 0.38
		pose(math.max(w.hit - 0.2, K.answer + 0.71), "forgeDuck", 0.1)
		if not w.Short then
			sound(0.02, "ChainRattle", { Volume = 0.35 })
		end
		cue(K.grab, { Do = function()
			FX.Burst("ForgeGrab", function()
				return FXKit.layers(R.embers(12, 14), Sets.Core(3, 0.4))
			end, at, LAVA, 1)
		end })
		sound(w.hit - 0.3, "WhooshLow", { Land = 0.3, Volume = 0.7 })
		cue(w.hit, { Sfx = "HitMetal", Opts = { Volume = 1.4 }, Shake = { 1.3, 0.5 }, Do = function()
			FX.Chunks({ At = at, N = 44, R = 4, Dir = V(0, 1, 0.25), Spread = 0.9, Speed = 74, Size = { 0.5, 1.8 }, Life = 1.3, G = 80, Near = 12, Colors = { EMBER, BRIGHT, COAL }, Glow = true, Cool = COAL, Clear = w.Me.Feet.Position + UP * 5 })
			FX.Ring({ At = w.P(ORE.X, 0.3, ORE.Z), R0 = 6, R1 = 44, Sec = 0.6, H = 7, Color = LAVA })
			w.Flash(LAVA, 0.12)
		end })
		sound(w.hit + 0.35, "MoltenPour", { Volume = 0.45 })
	end,
	Step = function(w, T, K)
		local S = w.Set
		local awake = smooth(span(T, K.answer - 0.04, K.answer + 0.2))
		local heat = 0.62 + 0.38 * smooth(span(T, K.answer, K.answer + 0.7))
		Sets.Paint(S.lava, WHITE:Lerp(OUT, 1 - heat))
		Sets.Paint(S.falls, EMBERS:Lerp(WHITE, 2 * heat - 1)) -- cooler lava is redder, not greyer
		for _, b in S.flows do
			b.Brightness = heat
		end
		S.smith.GlowEye.p.Color = OUT:Lerp(BRIGHT, awake)
		local burn = 1 - 0.1 * (math.sin(T * 13) * math.sin(T * 7.3) + 1) -- the fire is never quite still
		S.smith.GlowBed.p.Color = OUT:Lerp(BED, 0.2 + 0.8 * awake * burn)
		S.smith.GlowFire.p.Color = OUT:Lerp(FLAME, 0.15 + 0.85 * awake * burn)
		S.smith.GlowCore.p.Color = OUT:Lerp(HEART, 0.12 + 0.88 * awake * (2 * burn - 1))
		S.heart.Brightness = 2.4 * awake * burn
		S.heartGlow.Show(0.8 * awake * burn)
		for _, e in S.burns do
			e.Enabled = awake > 0.5
		end
		S.hammer.GlowGem.p.Color = OUT:Lerp(EMBER, 0.4 + 0.6 * awake)
		S.fire.Brightness = 0.2 + 0.25 * awake
		strike(w, T)
		-- the chain goes up again without him
		local up = if T < K.land then w.Me.Feet.Position.Y - w.Space.Y else 30 * math.max(0, T - K.land - 0.1) ^ 1.6
		w.Show(S.chain.box, T < K.touch)
		w.Show(S.behind, T < K.cross or T >= K.touch and T < K.answer)
		WingStage.PutAll(S.chain, w.Space * CF(LAND.X, up, LAND.Z) * (if T < K.land then w.Me.Feet.Rotation else CFrame.identity))
		-- the ore: it glows brighter where he touches it, and the hammer makes sparks of it
		local hot = math.max(0, 1 - math.abs(T - K.grab - 0.1) / 0.4)
		w.Show(S.ore.box, T < w.hit)
		local ember = 0.78 + 0.06 * math.sin(T * 5)
		S.ore.GlowOre.p.Color = EMBERS:Lerp(WHITE, math.max(ember - 0.3, hot))
		S.oreGlow.Show(0.7 * ember + 0.45 * hot)
		S.oreSparks.Enabled = T < w.hit
		WingStage.PutAll(S.ore, w.Space * CF(ORE) * ANG(0, 0.3, 0), 0.95)
		S.warm.Parent.CFrame = w.Space * CF(ORE + V(0, 3.4, 1.2))
		S.warm.Brightness = if T < w.hit then ember + 1.1 * hot else 0
		WingStage.Settle()
	end,
})
