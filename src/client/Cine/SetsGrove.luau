--!nocheck
-- Cine/SetsGrove (2026-12-25; anew 2026-12-27 on Cine/WingStage; docs/SET_FILMS.md "14 World Tree", models: tools/art/wing_sets_grove.py):
-- "The blossom". One place, a clearing under roots at night, at its end the trunk of the tree with a closed blossom as high as a house. He drops
-- from a root onto a mushroom and bounces, and hops over the pond from cap to cap; each lights up under him. He touches a bud as small as his hand.
-- Gold runs up the veins of the tree, the great blossom opens, and lights rise out of the moss. Twigs and leaves grow on his back; one beat, and he
-- hangs before the open blossom.
local Lighting = game:GetService("Lighting")
local Flight = script.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))
local WingStage = require(script.Parent:WaitForChild("WingStage"))

local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, rad = Vector3.new, CFrame.new, CFrame.Angles, math.rad
local smooth, span = Sets.Smooth, Sets.Span
local rgb = Color3.fromRGB
local UP = Vector3.yAxis
local GOLD, LIME, LEAF, BARK, MOSS = rgb(255, 208, 96), rgb(206, 255, 130), rgb(96, 190, 86), rgb(140, 98, 58), rgb(196, 226, 170)

WingStage.Poses({
	mosFall = { Waist = { -10 }, Neck = { 12 }, LArm = { 150, 0, -44 }, RArm = { 130, 0, 50 }, LElbow = { 20 }, RElbow = { 26 }, LLeg = { 34, 0, -16 }, RLeg = { 8, 0, 18 }, LKnee = { -40 }, RKnee = { -58 } },
	mosPlop = { RootDrop = 0.34, Waist = { -16 }, Neck = { 14 }, LArm = { 20, 0, -80 }, RArm = { 20, 0, 80 }, LElbow = { 14 }, RElbow = { 14 }, LLeg = { 66, 0, -22 }, RLeg = { 58, 0, 22 }, LKnee = { -96 }, RKnee = { -92 } },
	mosHopA = { Waist = { 6, 12, 6 }, Neck = { 8 }, LArm = { 50, 0, -100 }, RArm = { 10, 0, 84 }, LElbow = { 24 }, RElbow = { 24 }, LLeg = { 80, 0, -12 }, RLeg = { -24, 0, 10 }, LKnee = { -92 }, RKnee = { -46 } },
	mosHopB = { RootDrop = 0.2, Waist = { -14, -10, -6 }, Neck = { 12 }, LArm = { 10, 0, -84 }, RArm = { 40, 0, 96 }, LElbow = { 24 }, RElbow = { 24 }, LLeg = { 40, 0, -14 }, RLeg = { 50, 0, 14 }, LKnee = { -70 }, RKnee = { -76 } },
	mosTouch = { RootDrop = 0.12, Waist = { -26, 14 }, Neck = { 24, -12 }, LArm = { 34, 0, -12 }, RArm = { 74, 0, -2 }, LElbow = { 24 }, RElbow = { 8 }, LLeg = { 36, 0, -8 }, RLeg = { 4, 0, 8 }, LKnee = { -52 }, RKnee = { -30 } },
	mosWonder = { Waist = { 6 }, Neck = { 8, 0, 8 }, LArm = { 40, 0, -34 }, RArm = { 48, 0, 34 }, LElbow = { 76 }, RElbow = { 70 }, LLeg = { 2, 0, -8 }, RLeg = { 6, 0, 8 }, LKnee = { -6 }, RKnee = { -14 } },
	mosHang = { Waist = { 14, 0, -5 }, Neck = { 10, 0, 6 }, LArm = { 16, 0, -122 }, RArm = { 16, 0, 116 }, LElbow = { 14 }, RElbow = { 18 }, LLeg = { 30, 0, -16 }, RLeg = { -12, 0, 12 }, LKnee = { -76 }, RKnee = { -26 } },
})

-- set space: he comes from +Z, the tree stands at -Z
local CAPS = { -- place, how high of 6.4. The first four are his way over the pond, the others light up with the tree
	{ V(2, 0, 32), 0.75 }, { V(-2.5, 0, 23.7), 0.55 }, { V(2.5, 0, 15.3), 0.85 }, { V(-2, 0, 7), 0.6 },
	{ V(-13, 0, -13), 0.74 }, { V(14, 0, -14), 0.9 }, { V(-28, 0, -9), 1.35 }, { V(23, 0, 2), 1.15 }, { V(-19, 0, 16), 0.7 }, { V(20, 0, 21), 0.8 }, { V(21, 0, -26), 1.5 },
}
local TOPS = {}
for i = 1, 4 do
	TOPS[i] = CAPS[i][1] + V(0, 6.4 * CAPS[i][2], 0)
end
local BUD, BLOSSOM = V(1.2, 3.3, -19.7), V(0, 27.5, -37) -- the small one on its stalk; the great one on the trunk
-- the walls of section 14 round the clearing: which way (0 = -Z), how far, size. The first carries the blossom and the veins, the last two only stand behind him
local WALLS = { { 0, 68, 0.62 }, { 64, 78, 0.62 }, { -64, 78, 0.62 }, { 138, 84, 0.6 }, { -138, 84, 0.6 } }
local FOOT = -5 -- how deep they stand in the moss

local AIR = Sets.Section(14, { ClockTime = 16, Brightness = 1.4, Ambient = rgb(108, 124, 122), OutdoorAmbient = rgb(118, 138, 134) }) -- the light of section 14, less green in its shade: his face; the sun low from the left
local GLOW = { Brightness = 1.6, Ambient = rgb(162, 150, 108), OutdoorAmbient = rgb(172, 160, 116), AtmosphereColor = rgb(244, 224, 130) }

-- something struck at 0 swings and comes to rest
local function swing(t)
	return if t < 0 or t > 1.4 then 0 else math.cos(t * 17) * math.exp(-5 * t)
end

-- a flower: six petals round a heart (GroveFlower, whose petal is 14 long); `long` = a petal's length. Set(at, open, lit): at = its foot, +Y the way it
-- looks; open = 0, a bud whose tips meet, to 1, a star
local function flower(w, long)
	local k, first, out = long / 14, WingStage.Kit(w, "GroveFlower"), {}
	for i = 1, 6 do
		out[i] = if i == 1 then first else WingStage.Kit(w, "GroveFlower")
		if i > 1 then
			for _, key in { "TintFoot", "Heart", "GlowGrain" } do
				out[i][key].p:Destroy()
			end
		end
	end
	function out.Set(at, open, lit)
		for i, petal in ipairs(out) do
			WingStage.Put(petal.Petal, at * ANG(0, i * (math.pi / 3 + 0.02), 0) * CF(0, 0.03 * long * (i % 2) + 0.007 * long * i, 0.28 * long) * ANG(rad(-17 + 97 * open), 0, 0), k)
			petal.Petal.p.Color = rgb(196, 226, 176):Lerp(if i % 2 == 0 then rgb(255, 250, 240) else rgb(244, 222, 206), lit) -- its tones are painted; every second one lies a little deeper
		end
		for _, key in { "TintFoot", "Heart", "GlowGrain" } do
			WingStage.Put(first[key], at, k)
		end
		first.TintFoot.p.Color, first.Heart.p.Color, first.GlowGrain.p.Color = LEAF, rgb(150, 170, 130):Lerp(Color3.new(1, 1, 1), lit), rgb(120, 130, 60):Lerp(rgb(255, 190, 70), lit)
	end
	return out
end

local function Build(w)
	local S = { caps = {}, veins = {} }
	w.Prop("GroveGround", CF())
	w.Prop("GroveBough", CF(0, 25, 34))
	local water = Sets.Parts(w.Prop("GroveWater", CF()), "TintWater")[1]
	water.Material, water.Color, water.Transparency = Enum.Material.SmoothPlastic, rgb(120, 216, 206), 0.35
	S.behind, S.walls, S.gills = {}, {}, {}
	for i, q in WALLS do
		local at = CF(0, FOOT + 150 * q[3], 0) * ANG(0, -rad(q[1]), 0) * CF(0, 0, -q[2]) * ANG(0, math.pi, 0)
		local m = w.Prop("TrunkWall", at, q[3])
		S.walls[i] = m:FindFirstChild("TrunkWallGlow", true) -- its lanterns and what glows under its mushrooms
		local under = w.Prop("GroveGills", at, q[3]) -- plates under its large mushrooms, whose own light is one flat square
		S.gills[i] = Sets.Parts(under, "GlowGills")[1]
		if i > 3 then
			table.insert(S.behind, m)
			table.insert(S.behind, under)
		end
		if i == 1 then
			local v = w.Prop("GroveVeins", at, q[3])
			for n = 1, 12 do
				S.veins[n] = Sets.Parts(v, "GlowV" .. n)[1]
			end
		end
	end
	for i, c in CAPS do
		local m = w.Prop("GroveShroom", CF(c[1]) * ANG(0, rad(47 * i), 0), c[2])
		local cap = Sets.Parts(m, "TintCap")[1]
		S.caps[i] = { cap = cap, glow = Sets.Parts(m, "Glow"), size = cap.Size, at = cap.CFrame }
	end
	S.bud, S.great = flower(w, 1.5), flower(w, 21)
	local function block(size, at, color)
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery = true, false, false, false
		p.Material, p.Color, p.Size, p.CFrame, p.Parent = Enum.Material.SmoothPlastic, color, size, w.Space * CF(at), w.Folder
	end
	block(V(7, 7, 26), BLOSSOM - V(0, 2, 13), rgb(120, 150, 84)) -- holds the great one to the trunk
	w.Prop("GroveStalk", CF(BUD * V(1, 0, 1)) * ANG(0, math.pi, 0)) -- and the stalk of the bud, with two leaves
	for i, q in { { V(-22, 66, -28), V(-7, 0, -9), 7 }, { V(30, 60, -10), V(17, 0, -4), 6 } } do -- moonlight through the leaves
		w.Flow({ From = q[1], To = q[2], W0 = q[3], W1 = q[3] * 2.4, Tex = TX.godray or TX.beamSoft, Tile = 90, Speed = 0.02 * i, Alpha = 0.78, Fade = 0.95 }).Color = ColorSequence.new(rgb(170, 230, 200))
	end
	S.rise = w.Emitter(CF(0, 0.5, -14), V(64, 1, 54), { tex = TX.glow, rate = 44, life = NumberRange.new(3, 5), size = FXKit.seq({ 0.7 }, 0.3), alpha = FXKit.fade(0.05, 0.1, 0.7), color = ColorSequence.new(GOLD, LIME), light = 1,
		speed = NumberRange.new(3, 8), dir = Enum.NormalId.Top, spread = Vector2.new(14, 14), accel = V(0, 0.6, 0) })
	S.key, S.sun = w.Light(20), w.Light(34) -- the second hangs before the blossom and hardly reaches the moss, which is bright enough
	S.key.Color, S.sun.Color = rgb(255, 232, 176), GOLD
	S.sun.Parent.Position = w.P(0, 26, -26)
	return S
end

return WingStage.New({
	Slot = "Grove", Tier = 14, Build = Build,
	Light = AIR.Light, Haze = AIR.Haze, Cloud = rgb(140, 196, 170), Grade = AIR.Grade,
	Bed = "BedGrove", Dust = MOSS,
	Arrive = function(u)
		return CF(TOPS[1] + UP * (15 * (1 - u * u)))
	end,
	Walk = { TOPS[1], TOPS[4] }, WalkStep = 0.3,
	Touch = CF(0, 0, -17), Floor = V(0, 0, -11), Hang = V(0, 25, -12), Leap = 9,
	Pose = { arrive = "mosFall", land = "mosPlop", walkA = "mosHopA", walkB = "mosHopB", reach = "mosTouch", mine = "mosWonder", hang = "mosHang" },
	Sound = { land = "MushroomDrum", grab = "LightChirp", answer = "LeafRush" },
	Shots = function(w)
		return {
			arrive = { Cam = { V(12, 5.4, 11), V(9.6, 6, 15) }, Look = { V(1.6, 12, 32), V(1.8, 7.6, 32) }, Mm = { 21, 26 }, Hand = 0.2 },
			cross = { Cam = { V(8, 12.5, 46), V(6, 10.5, 41) }, Look = { V(0, 15, -34), V(0, 14.5, -34) }, Mm = { 19, 21 }, Hand = 0.1 },
			touch = { Cam = { V(-3.4, 3.4, -30.6), V(-2.8, 3.7, -29.4) }, Look = { V(0.5, 4.2, -17), V(0.5, 4.4, -17) }, Mm = { 22, 26 }, Hand = 0.12 },
			answer = { Cam = { V(-8.8, 2.4, 6), V(-8, 3.4, 8) }, Look = { V(0, 23, -46), V(0, 22, -46) }, Mm = { 17, 18.5 }, Hand = 0.3 },
			grow = { Cam = { V(-6.4, 2.6, 3), V(-3.6, 3.4, 4) }, Look = { V(0, 5.4, -11), V(0, 6.8, -11) }, Mm = { 25, 20 }, Hand = 0.12 },
			hero = { Cam = { V(0.4, 21, 13), V(0, 24.5, 16) }, Look = WingStage.Beat(w, V(-5.6, 11, -14), V(-6.9, 27.5, -12)), Mm = { 24, 26 }, Hand = 0.1, Ease = "Out" },
		}
	end,
	Grow = {
		From = { V(-14, 14, -44), V(14, 14, -44), V(-10, 1, -20), V(10, 1, -20) }, Colors = { LEAF, LIME, BARK, GOLD }, Tint = LEAF,
		Swell = function(u) -- like a shoot: quick at first, a little too far, and home
			local v = u - 1
			return 0.2 + 0.8 * (1 + 2.3 * v * v * v + 1.3 * v * v)
		end,
	},
	Cues = function(w, K, cue, sound)
		for i = 2, 4 do -- a drum under every hop, each a little higher
			cue(K.cross + 0.6 * (i - 1) - 0.12, { Sfx = "MushroomDrum", Opts = { Pitch = ({ 0.75, 0.89, 1, 1.19 })[i], Volume = 0.8 }, Do = function()
				w.FX.Burst("GroveCap", function()
					return FXKit.layers(R.twinkles(8), R.embers(6, 12))
				end, CF(w.P(TOPS[i].X, TOPS[i].Y, TOPS[i].Z)), GOLD, 1)
			end })
		end
		sound(K.cross - 0.08, "MushroomDrum", { Pitch = 0.75, Volume = 0.5 }) -- he comes down once more on the first
		cue(K.answer, { Do = function()
			Sets.Look({ Light = GLOW }, 1.2)
			w.Set.rise.Enabled = true
			w.Set.rise:Emit(24)
		end })
		sound(K.answer + 0.1, "SparkleRise", { Volume = 0.5, Pitch = 0.8 })
	end,
	Step = function(w, T, K)
		local S, me = w.Set, w.Me
		if not w.lat then -- the sun of the section behind the lens that looks at the trunk
			w.lat, Lighting.GeographicLatitude = Lighting.GeographicLatitude, 36
		end
		w.Show(S.behind, T < K.cross or T >= K.touch and T < K.answer) -- only two shots look that way
		local hits = { K.land, K.cross + 0.48, K.cross + 1.08, K.cross + 1.68 }
		if T >= K.land and T < K.cross then -- he bounces once
			local u = span(T, K.land + 0.06, K.cross - 0.06)
			me.Feet = w.Space * CF(TOPS[1] + UP * (11 * u * (1 - u)))
		elseif T >= K.cross and T < K.touch then
			local q = 3 * span(T, K.cross, K.touch)
			local i = math.min(math.floor(q), 2)
			local u = math.min(1, (q - i) / 0.8)
			me.Feet = w.Space * CF(TOPS[i + 1]:Lerp(TOPS[i + 2], u) + UP * (16 * u * (1 - u)))
		end
		local wake = T - K.answer
		for i, c in S.caps do
			local t = if i <= 4 then T - hits[i] else wake - 0.05 * i
			local lit, s = smooth(t / 0.14), if i <= 4 then swing(t) else 0
			c.cap.Color = rgb(176, 214, 226):Lerp(rgb(255, 212, 128), lit)
			Sets.Paint(c.glow, rgb(110, 150, 160):Lerp(rgb(255, 236, 150), lit))
			c.cap.Size = c.size * V(1 + 0.1 * s, 1 - 0.22 * s, 1 + 0.1 * s)
			c.cap.CFrame = c.at - UP * (0.11 * s * c.size.Y)
		end
		for n, v in S.veins do
			v.Color = rgb(112, 84, 52):Lerp(GOLD, smooth((wake - 0.09 * n + 0.1) / 0.2))
		end
		for _, v in S.walls do
			v.Color = rgb(126, 150, 96):Lerp(rgb(236, 236, 130), smooth(wake / 0.8))
		end
		Sets.Paint(S.gills, rgb(150, 178, 104):Lerp(rgb(255, 240, 140), smooth(wake / 0.8)))
		-- the bud nods under his finger and opens; then the great one does the same
		local tip = smooth(span(T, K.grab, K.grab + 0.35))
		S.bud.Set(w.Space * CF(BUD) * ANG(0.14 * swing(T - K.grab), 0, 0), 0.7 * tip, tip)
		local open = smooth(span(wake, 0.2, 1.4)) -- it looked up; now it turns to him
		S.great.Set(w.Space * CF(BLOSSOM) * ANG(rad(28 + 58 * open), 0, 0), open + 0.05 * swing(wake - 1.4), smooth(span(wake, 0.1, 1.1)))
		S.key.Parent.Position, S.key.Brightness = w.P(BUD.X - 1.6, BUD.Y + 2.4, BUD.Z - 3), 0.5 + 0.2 * tip
		S.sun.Brightness = 0.9 * open
		WingStage.Settle()
	end,
	Clean = function(w)
		Lighting.GeographicLatitude = w.lat or Lighting.GeographicLatitude
	end,
})
