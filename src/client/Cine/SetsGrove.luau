--!nocheck
-- Cine/SetsGrove (2026-12-25, docs/SET_FILMS.md "14 World Tree"): "The dance", a music film. He comes home tired under the roots of the tree and drops
-- on a mushroom, and it sounds. He finds a beat, one light after another comes out of the leaves, roots carry him from cap to cap. The lights turn round
-- him in three rings, the rings draw a moth, everything holds its breath, and on the beat they land on his back: the long green wings. He dances with
-- them, a stat at the end of each figure, and takes a bow.
-- Everything lies on a grid of half seconds (120 beats a minute): every cut, every drum, every figure.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local WingsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WingsConfig"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local X = { Slot = "Grove", Once = true }
local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, rad = Vector3.new, CFrame.new, CFrame.Angles, math.rad
local smooth, span = Sets.Smooth, Sets.Span
local rgb = Color3.fromRGB
local WHITE, UP = Color3.new(1, 1, 1), Vector3.yAxis
local MOON, GOLD, LIME, ROSE, SAND = rgb(196, 214, 255), rgb(255, 214, 110), rgb(214, 255, 140), rgb(255, 150, 200), rgb(255, 206, 130)
local BEAT = 0.5

do -- this film's own poses, in degrees
	local function D(x, y, z)
		return V(rad(x), rad(y or 0), rad(z or 0))
	end
	for name, p in {
		-- tired: he drags himself home
		grvDragA = { RootDrop = V(0.05), Waist = D(-24, 6), Neck = D(-14), LArm = D(20, 0, -3), RArm = D(34, 0, 3), LElbow = D(6), RElbow = D(8), LLeg = D(30, 0, -4), RLeg = D(-18, 0, 4), LKnee = D(-24), RKnee = D(-20) },
		grvDragB = { RootDrop = V(0.05), Waist = D(-24, -6), Neck = D(-20), LArm = D(34, 0, -3), RArm = D(20, 0, 3), LElbow = D(8), RElbow = D(6), LLeg = D(-18, 0, -4), RLeg = D(30, 0, 4), LKnee = D(-20), RKnee = D(-24) },
		-- plumped down on the cap, both hands on it; then off it again, one leg in the air
		grvPlop = { Waist = D(-14, 0, 5), Neck = D(-14, 0, 8), LArm = D(-6, 0, -34), RArm = D(-6, 0, 34), LElbow = D(6), RElbow = D(6), LLeg = D(82, 0, -12), RLeg = D(74, 0, 12), LKnee = D(-66), RKnee = D(-48) },
		grvStart = { Root = D(8), Waist = D(10, -14), Neck = D(-16, -10), LArm = D(40, 0, -78), RArm = D(20, 0, 84), LElbow = D(40), RElbow = D(46), LLeg = D(66, 0, -14), RLeg = D(-6, 0, 10), LKnee = D(-82), RKnee = D(-12) },
		grvAim = { RootDrop = V(0.08), Waist = D(-26, 6), Neck = D(6, 0, 10), LArm = D(-20, 0, -16), RArm = D(58, 0, -4), LElbow = D(50), RElbow = D(60), LLeg = D(24, 0, -8), RLeg = D(-14, 0, 8), LKnee = D(-40), RKnee = D(-26) },
		grvPoke = { RootDrop = V(0.08), Waist = D(-32, 14), Neck = D(8, -6, 6), LArm = D(-32, 0, -20), RArm = D(66, 0, -2), LElbow = D(56), RElbow = D(4), LLeg = D(28, 0, -8), RLeg = D(-20, 0, 8), LKnee = D(-44), RKnee = D(-24) },
		-- he finds the beat: a slap on the next cap, a stamp, a clap, both hands on both caps
		grvSlapUp = { Waist = D(4, -14, -8), Neck = D(2, 26, 6), LArm = D(24, 0, -118), RArm = D(12, 0, 24), LElbow = D(50), RElbow = D(66), LLeg = D(8, 0, -8), RLeg = D(-8, 0, 8), LKnee = D(-14), RKnee = D(-10) },
		grvSlapDown = { RootDrop = V(0.06), Waist = D(-8, 12, 16), Neck = D(-6, 34, 8), LArm = D(16, 0, -62), RArm = D(-20, 0, 46), LElbow = D(4), RElbow = D(50), LLeg = D(18, 0, -14), RLeg = D(4, 0, 12), LKnee = D(-36), RKnee = D(-18) },
		grvStampUp = { Waist = D(6, 10, 8), Neck = D(10, 0, -8), LArm = D(-20, 0, -34), RArm = D(54, 0, 20), LElbow = D(60), RElbow = D(80), LLeg = D(-4, 0, -6), RLeg = D(86, 0, 10), LKnee = D(-4), RKnee = D(-96) },
		grvStampDown = { RootDrop = V(0.09), Waist = D(-14, -8, -8), Neck = D(14, 0, 10), LArm = D(50, 0, -20), RArm = D(-20, 0, 34), LElbow = D(80), RElbow = D(60), LLeg = D(20, 0, -10), RLeg = D(26, 0, 12), LKnee = D(-44), RKnee = D(-44) },
		grvClapOpen = { Waist = D(6), Neck = D(12, 0, 8), LArm = D(70, 0, -56), RArm = D(70, 0, 56), LElbow = D(34), RElbow = D(34), LLeg = D(6, 0, -9), RLeg = D(6, 0, 9), LKnee = D(-12), RKnee = D(-12) },
		grvClapShut = { RootDrop = V(0.05), Waist = D(-6), Neck = D(12, 0, -8), LArm = D(78, 0, 17), RArm = D(78, 0, -17), LElbow = D(38), RElbow = D(38), LLeg = D(16, 0, -10), RLeg = D(16, 0, 10), LKnee = D(-32), RKnee = D(-32) },
		grvDrumUp = { Waist = D(8), Neck = D(16), LArm = D(20, 0, -104), RArm = D(20, 0, 104), LElbow = D(36), RElbow = D(36), LLeg = D(4, 0, -10), RLeg = D(4, 0, 10), LKnee = D(-8), RKnee = D(-8) },
		grvDrumDown = { RootDrop = V(0.12), Waist = D(-14), Neck = D(22), LArm = D(14, 0, -56), RArm = D(14, 0, 56), LElbow = D(2), RElbow = D(2), LLeg = D(28, 0, -16), RLeg = D(28, 0, 16), LKnee = D(-56), RKnee = D(-56) },
		-- from cap to cap
		grvHopA = { Waist = D(8, 10), Neck = D(6), LArm = D(60, 0, -84), RArm = D(-30, 0, 66), LElbow = D(24), RElbow = D(30), LLeg = D(84, 0, -10), RLeg = D(-20, 0, 8), LKnee = D(-96), RKnee = D(-50) },
		grvHopB = { Waist = D(8, -10), Neck = D(6), LArm = D(-30, 0, -66), RArm = D(60, 0, 84), LElbow = D(30), RElbow = D(24), LLeg = D(-20, 0, -8), RLeg = D(84, 0, 10), LKnee = D(-50), RKnee = D(-96) },
		grvTwirl = { Waist = D(6, 0, 6), Neck = D(14, 0, 10), LArm = D(60, -10, 24), RArm = D(24, 0, 96), LElbow = D(76), RElbow = D(12), LLeg = D(50, 0, -22), RLeg = D(-2), LKnee = D(-104), RKnee = D(-2) },
		grvTouch = { RootDrop = V(0.12), Waist = D(-12), Neck = D(16), LArm = D(30, 0, -74), RArm = D(30, 0, 74), LElbow = D(24), RElbow = D(24), LLeg = D(40, 0, -14), RLeg = D(18, 0, 14), LKnee = D(-70), RKnee = D(-52) },
		-- on his knees through the moss, leaning back, then a clap
		grvSlide = { Root = D(16), RootDrop = V(0.5), Waist = D(14, 0, 6), Neck = D(8, 0, 8), LArm = D(-14, 0, -96), RArm = D(-14, 0, 104), LElbow = D(16), RElbow = D(22), LLeg = D(2, 0, -16), RLeg = D(2, 0, 16), LKnee = D(-104), RKnee = D(-104) },
		grvSlideClap = { Root = D(4), RootDrop = V(0.5), Waist = D(2, 0, -6), Neck = D(12, 0, -8), LArm = D(96, 0, 15), RArm = D(96, 0, -15), LElbow = D(30), RElbow = D(30), LLeg = D(-6, 0, -16), RLeg = D(-6, 0, 16), LKnee = D(-96), RKnee = D(-96) },
		-- the lights turn round him; the breath before the beat; they are there
		grvTurnSlow = { Waist = D(10), Neck = D(34), LArm = D(34, 0, -92), RArm = D(34, 0, 92), LElbow = D(20), RElbow = D(20), LLeg = D(6, 0, -8), RLeg = D(-10, 0, 8), LKnee = D(-10), RKnee = D(-14) },
		grvBreath = { Waist = D(12), Neck = D(22), LArm = D(12, 0, -40), RArm = D(12, 0, 40), LElbow = D(40), RElbow = D(40), LLeg = D(2, 0, -6), RLeg = D(-2, 0, 6), LKnee = D(-3), RKnee = D(-3) },
		grvStruck = { Root = D(-10), Waist = D(20), Neck = D(16), LArm = D(-40, 0, -58), RArm = D(-40, 0, 58), LElbow = D(20), RElbow = D(20), LLeg = D(26, 0, -10), RLeg = D(-8, 0, 10), LKnee = D(-40), RKnee = D(-20) },
		grvLookL = { Waist = D(4, 22), Neck = D(8, 48), LArm = D(16, 0, -70), RArm = D(8, 0, 20), LElbow = D(20), RElbow = D(40), LLeg = D(6, 0, -8), RLeg = D(-6, 0, 8), LKnee = D(-10), RKnee = D(-8) },
		grvLookDown = { RootDrop = V(0.1), Waist = D(-30), Neck = D(-14, 0, 6), LArm = D(20, 0, -46), RArm = D(20, 0, 46), LElbow = D(30), RElbow = D(30), LLeg = D(26, 0, -10), RLeg = D(20, 0, 10), LKnee = D(-50), RKnee = D(-44) },
		-- three figures, each held for a beat
		grvWhirl = { Waist = D(6, 20, 8), Neck = D(8, 24), LArm = D(30, 0, -98), RArm = D(64, 0, -6), LElbow = D(10), RElbow = D(70), LLeg = D(-2), RLeg = D(44, 0, 20), LKnee = D(-2), RKnee = D(-100) },
		grvFigureA = { Root = D(2), Waist = D(8, 18, 12), Neck = D(16, 26, 8), LArm = D(20, 0, -124), RArm = D(-18, 0, 60), LElbow = D(56), RElbow = D(86), LLeg = D(4, 0, -4), RLeg = D(28, 0, 26), LKnee = D(-4), RKnee = D(-34) },
		grvFigureB = { Root = D(0, 0, 20), RootDrop = V(0.2), Waist = D(-4, 0, 22), Neck = D(6, -14, -26), LArm = D(18, 0, -84), RArm = D(12, 0, 128), LElbow = D(8), RElbow = D(30), LLeg = D(20, 0, -4), RLeg = D(4, 0, 34), LKnee = D(-66), RKnee = D(-4) },
		grvCrouch = { RootDrop = V(0.34), Waist = D(-34), Neck = D(30), LArm = D(-40, 0, -40), RArm = D(-40, 0, 40), LElbow = D(20), RElbow = D(20), LLeg = D(74, 0, -14), RLeg = D(70, 0, 14), LKnee = D(-112), RKnee = D(-110) },
		grvSoar = { Waist = D(20), Neck = D(20), LArm = D(-30, 0, -96), RArm = D(-30, 0, 96), LElbow = D(14), RElbow = D(14), LLeg = D(-34, 0, -10), RLeg = D(56, 0, 12), LKnee = D(-40), RKnee = D(-90) },
		grvFigureC = { RootDrop = V(0.3), Waist = D(-10, -10), Neck = D(26, 4), LArm = D(-30, 0, -70), RArm = D(36, 0, 74), LElbow = D(10), RElbow = D(16), LLeg = D(78, 0, -20), RLeg = D(-16, 0, 14), LKnee = D(-100), RKnee = D(-76) },
		-- the bow: a breath, one arm before the chest, and proudly up out of it
		grvBowRise = { Waist = D(12), Neck = D(14), LArm = D(10, 0, -70), RArm = D(40, 0, 86), LElbow = D(20), RElbow = D(24), LLeg = D(2, 0, -7), RLeg = D(-4, 0, 7), LKnee = D(-4), RKnee = D(-4) },
		grvBow = { RootDrop = V(0.09), Waist = D(-50, 4), Neck = D(4), LArm = D(-34, 0, -70), RArm = D(58, 8, -34), LElbow = D(8), RElbow = D(84), LLeg = D(38, 0, -6), RLeg = D(-22, 0, 10), LKnee = D(-34), RKnee = D(-30) },
		grvProud = { Root = D(2), Waist = D(8, -8, 4), Neck = D(8, 6, 8), LArm = D(-14, 0, -46), RArm = D(-10, 0, 72), LElbow = D(74), RElbow = D(24), LLeg = D(4, 0, -8), RLeg = D(16, 0, 14), LKnee = D(-6), RKnee = D(-28) },
	} do
		BodyPose.POSES[name] = p
	end
end

------------------------------------------------------------------------------------------------------------ times and places

-- scene seconds. What the short cut leaves out lies before 0
local WHOLE = { drop = 1.5, up = 2, poke = 2.5, find = 3, play = 5, slide = 7, rings = 8, moth = 8.5, pond = 9.5, land = 10, turn = 11, dip = 12, leap = 13, hero = 14.5, stats = { 11.5, 12.5, 14 }, Length = 16.9 }
local SHORT = { drop = -9, up = -8.5, poke = -8, find = -7.5, play = -5, slide = -3, rings = -0.4, moth = 0.45, pond = 1.5, land = 2, turn = 3, dip = 99, leap = 3.75, hero = 5, stats = { 2.75, 3.5, 4.5 }, Length = 7 }

-- mushrooms: place, how high of 6.4, colour, note; the first two are his drums, then the three he is carried over, then those that only join in
local DRUMS = {
	{ V(3.5, 0, -2.8), 0.42, rgb(255, 132, 62), 0.75 }, { V(-3.6, 0, -2.7), 0.5, rgb(238, 74, 164), 0.89 },
	{ V(-10.5, 0, -11), 0.74, rgb(255, 176, 60), 1 }, { V(0.5, 0, -17), 1, rgb(236, 72, 128), 1.19 }, { V(11.5, 0, -11.5), 0.86, rgb(150, 92, 255), 1.33 },
	{ V(-21, 0, -9), 1.35, rgb(120, 96, 255), 0.75 }, { V(21.5, 0, -3), 1.15, rgb(255, 120, 96), 0.89 }, { V(-20.5, 0, 9), 0.7, rgb(255, 156, 70), 1.19 }, { V(17, 0, -21), 1.5, rgb(232, 84, 190), 0.67 },
}
-- blossoms: where their stalk begins, size, colour
local BELLS = { { V(-13.5, 17.5, -7), 1.05, rgb(255, 128, 190) }, { V(-6, 21, -20), 1.3, rgb(184, 128, 255) }, { V(7, 19.5, -21.5), 1.15, rgb(255, 168, 110) }, { V(15, 17, -8), 1.1, rgb(255, 122, 176) }, { V(23, 21, -15), 1.4, rgb(140, 150, 255) }, { V(-25, 21, -17), 1.35, rgb(255, 146, 120) } }
local CARDS = { UDim2.fromScale(0.17, 0.47), UDim2.fromScale(0.83, 0.35), UDim2.fromScale(0.83, 0.6) }
local LEAN = { -4, 4, -3 }
local WATER = -0.62
local LIFT = 9.05 -- from a root's foot to the flat of its curl

-- the moth the lights draw, its right half: x out, y up. The outer ring becomes the edge, the middle one the lower wing with its tail, the inner one the eye
local MOTH = {
	{ V(0.8, 1.6, 0), V(3.4, 6.4, 0), V(7.6, 9.4, 0), V(12.4, 9.6, 0), V(12.6, 5.6, 0), V(10.4, 1.4, 0), V(6.2, 0.2, 0), V(1.2, 0.4, 0) },
	{ V(1.2, -0.8, 0), V(6.4, -1.4, 0), V(7.2, -4.4, 0), V(5.6, -7, 0), V(8.6, -9.4, 0), V(5.4, -9.2, 0), V(3, -6, 0), V(0.8, -2.6, 0) },
	{ V(7.4, 4.2, 0), V(8.2, 5.4, 0), V(9.4, 4.6, 0), V(8.6, 3.4, 0), V(7.4, 4.2, 0), V(4.4, 2.6, 0), V(1.4, 1.1, 0) },
}
-- the point at u (0 to 1) of a line's length
local function on(line, u)
	local whole = 0
	for i = 2, #line do
		whole += (line[i] - line[i - 1]).Magnitude
	end
	local d = u * whole
	for i = 2, #line do
		local l = (line[i] - line[i - 1]).Magnitude
		if d <= l or i == #line then
			return line[i - 1]:Lerp(line[i], math.clamp(d / l, 0, 1))
		end
		d -= l
	end
end

-- a way through keys { second, value ... }: every value at T. e: "hit" speeds up into the key, "out" shoots off and slows down, "line" goes evenly
local function glide(keys, T)
	local n, i = #keys, 1
	while i < n and T >= keys[i + 1][1] do
		i += 1
	end
	local a, b = keys[i], keys[math.min(i + 1, n)]
	local u = if a == b then 0 else span(T, a[1], b[1])
	u = if b.e == "hit" then u * u * u elseif b.e == "out" then 1 - (1 - u) ^ 3 elseif b.e == "line" then u else smooth(u)
	local out = {}
	for c = 2, #a do
		out[c - 1] = a[c] + (b[c] - a[c]) * u
	end
	return table.unpack(out)
end
-- something struck at 0 swings and comes to rest
local function swing(t, speed, dies)
	return if t < 0 then 0 else math.sin(t * speed) * math.exp(-dies * t)
end
-- 1 on every beat, gone before the next
local function pulse(T)
	return math.exp(-7 * (T % BEAT))
end

------------------------------------------------------------------------------------------------------------ the set

local parts, places = {}, {}
local function put(p, cf)
	table.insert(parts, p)
	table.insert(places, cf)
end
local function settle()
	if #parts > 0 then
		workspace:BulkMoveTo(parts, places, Enum.BulkMoveMode.FireCFrameChanged)
		table.clear(parts)
		table.clear(places)
	end
end

-- a loose part of a model: how it lies from the model's own origin, its size and its name
local function loose(w, m, base, name)
	local p = Sets.Parts(m, name)[1]
	return { p = p, rel = (w.Space * base):ToObjectSpace(p.CFrame), size = p.Size }
end

function X.Build(w)
	local S = {}
	local function plain(p, color) -- a large face takes a quiet skin: neon would bloom
		p.Material, p.Color = Enum.Material.SmoothPlastic, color
		return p
	end
	w.Prop("GroveGround", CF())
	S.front = {} -- what lies behind the lens in all pictures but one
	for _, name in { "GroveRoots", "GroveCrown" } do
		table.insert(S.front, Sets.Parts(w.Prop(name, CF()), "F")[1])
	end
	plain(Sets.Parts(w.Prop("GroveSky", CF()), "GlowSky")[1], WHITE)
	plain(Sets.Parts(w.Prop("GroveDeep", CF()), "GlowDeep")[1], WHITE)
	S.water = plain(Sets.Parts(w.Prop("GroveWater", CF()), "TintWater")[1], rgb(46, 116, 160))
	S.water.Transparency = 0.6
	S.drums = {}
	for i, d in DRUMS do
		local base = CF(d[1]) * ANG(0, rad(47 * i), 0)
		local m = w.Prop("GroveShroom", base, d[2])
		local e = { at = d[1], s = d[2], color = d[3], note = d[4], base = w.Space * base, cap = loose(w, m, base, "TintCap"), gills = loose(w, m, base, "GlowGills"), spots = loose(w, m, base, "GlowSpots"), hits = {} }
		e.cap.p.Color = d[3]
		S.drums[i] = e
	end
	S.upside = {} -- the two largest stand in the pond as well
	for i = 6, 7 do
		local d = DRUMS[i]
		local m = w.Prop("GroveShroom", CF(d[1] + V(0, 2 * WATER, 0)) * ANG(0, 0, math.pi), d[2])
		for _, p in Sets.Parts(m) do
			local cap = p.Name:find("_TintCap", 1, true)
			if cap then
				p.Color = d[3]:Lerp(rgb(70, 60, 130), 0.3)
			end
			if cap or not p.Name:find("_Glow", 1, true) then
				table.insert(S.upside, p)
			else
				p:Destroy()
			end
		end
	end
	S.bells = {}
	for i, b in BELLS do
		local base = CF(b[1]) * ANG(0, rad(61 * i), 0)
		local m = w.Prop("GroveBlossom", base, b[2])
		local e = { base = w.Space * base, s = b[2], bell = loose(w, m, base, "TintBell"), heart = loose(w, m, base, "GlowHeart"), stalk = loose(w, m, base, "Stalk") }
		e.bell.p.Color, e.heart.p.Color = b[3], GOLD
		S.bells[i] = e
	end
	S.lifts = { w.Prop("GroveLift", CF(0, -40, 0)), w.Prop("GroveLift", CF(0, -40, 0)) }
	S.bough = { w.Prop("GroveBough", CF(0, 14.2, -1.5)) }
	S.sprayA = { w.Prop("GroveSpray", CF(-6, 18.6, 17) * ANG(rad(-14), rad(18), rad(8))), w.Prop("GroveSpray", CF(-17.5, 10, 15) * ANG(rad(-8), rad(196), rad(-40))) }
	S.sprayB = { w.Prop("GroveSpray", CF(-11.8, 14.6, 3.4) * ANG(0, rad(190), rad(-10)), 0.9) }
	S.vines = {}
	for i = 1, 3 do
		S.vines[i] = { w.Prop("GroveVine", CF(0, 60, 0)) }
		S.vines[i].part = Sets.Parts(S.vines[i][1])[1]
		S.vines[i].rel = (w.Space * CF(0, 60, 0)):ToObjectSpace(S.vines[i].part.CFrame)
	end
	-- the lights: small blocks that burn, half as many again upside down for the pond
	local rng = Random.new(14)
	local n = if FXKit.DeviceScale < 1 then 60 else 102
	S.lights, S.below = {}, {}
	local function light(size)
		local p = Instance.new("Part")
		p.Name, p.Material, p.Color, p.Size, p.TopSurface, p.BottomSurface = "GroveLight", Enum.Material.Neon, LIME, V(size, size, size), Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.CFrame, p.Parent = CF(w.P(0, -40, 0)), w.Folder
		return p
	end
	local half = n // 2
	local edge, wing = math.round(0.47 * half), math.round(0.33 * half) -- the outer ring has the most of them, the inner one the fewest
	for i = 1, n do
		local a, j = rng:NextNumber(0, 2 * math.pi), (i - 1) // 2
		local ring = if j < edge then 1 elseif j < edge + wing then 2 else 3
		local first, many = ({ 0, edge, edge + wing })[ring], ({ edge, wing, half - edge - wing })[ring]
		local size = rng:NextNumber(0.2, 0.34)
		local l = { p = light(size), size = size, side = if i % 2 == 0 then 1 else -1, ring = ring, turn = CFrame.Angles(rng:NextNumber(0, 6), rng:NextNumber(0, 6), 0), phase = a }
		local far = rng:NextNumber(17, 30)
		l.home = V(math.sin(a) * far, rng:NextNumber(5, 17), math.cos(a) * far - 6)
		l.out = i * 37 % n / n
		l.near, l.high, l.speed = rng:NextNumber(4.6, 10), rng:NextNumber(1.6, 8.6), rng:NextNumber(0.5, 1.1) * (if i % 4 < 2 then 1 else -1)
		l.angle = math.pi * (2 * (j - first) + i % 2) / many
		l.moth = on(MOTH[ring], (j - first + 0.5) / many) * V(l.side, 1, 1)
		l.wide, l.up = rng:NextNumber(-7, 7), rng:NextNumber(0, 6)
		l.p.Color = ({ LIME, rgb(160, 255, 220), GOLD })[ring]
		S.lights[i] = l
		if j % 3 < 2 then
			S.below[#S.below + 1] = { p = light(size), of = l }
			S.below[#S.below].p.Color = l.p.Color
		end
	end
	S.beams = {}
	for i, q in { { V(-22, 66, -28), V(-7, 0, -9), 7 }, { V(12, 70, -30), V(6, 0, -14), 9 }, { V(30, 60, -10), V(17, 0, -4), 6 } } do -- moonlight through the leaves
		S.beams[i] = w.Flow({ From = q[1], To = q[2], W0 = q[3], W1 = q[3] * 2.4, Tex = TX.godray or TX.beamSoft, Tile = 90, Speed = 0.02 * i, Alpha = 0.72, Fade = 0.94 })
		S.beams[i].Color = ColorSequence.new(rgb(150, 190, 255))
	end
	S.motes = w.Emitter(CF(0, 12, -4), V(60, 22, 50), { tex = TX.glow, rate = 14, life = NumberRange.new(3, 5), size = FXKit.seq({ 0.3 }, 0.12), alpha = FXKit.fade(0.35, 0.2, 0.7), color = ColorSequence.new(rgb(170, 230, 255)), speed = NumberRange.new(0.2, 0.8), accel = V(0, 0.2, 0) })
	S.key, S.drum, S.rim = w.Light(34), w.Light(26), w.Light(46)
	S.key.Color, S.rim.Color = rgb(255, 238, 220), rgb(120, 170, 255)
	S.rim.Parent.Position, S.rim.Brightness = w.P(-9, 17, -13), 1.3
	return S
end

------------------------------------------------------------------------------------------------------------ the film

local NIGHT = { ClockTime = 12.5, Brightness = 0.75, ExposureCompensation = 0, FogEnd = 9000, Ambient = rgb(128, 128, 172), OutdoorAmbient = rgb(134, 136, 182), AtmosphereDensity = 0, AtmosphereColor = rgb(60, 80, 140), AtmosphereDecay = rgb(40, 50, 100) }
local DUSK = { Brightness = 0.4, Ambient = rgb(84, 86, 142), OutdoorAmbient = rgb(90, 94, 152) } -- only the rings burn
local FULL = { Brightness = 0.8, ExposureCompensation = 0, Ambient = rgb(136, 134, 164), OutdoorAmbient = rgb(142, 140, 172) } -- all of the clearing is lit

function X.Film(w)
	local tier = w.Data.Tier or 14
	local def, old = WingsConfig.List[tier], WingsConfig.List[tier - 1]
	local K, S, me, FX = if w.Short then SHORT else WHOLE, w.Set, w.Me, w.FX
	w.K, w.def, w.glow = K, def, -1
	w.old = Sets.Wings(old.Tier, w.Folder)
	w.twin = me:Twin(w.Folder)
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
	local function pose(t, name, blend)
		table.insert(track, { t, name, blend })
	end
	local function top(i) -- the flat of cap i
		return DRUMS[i][1] + V(0, 6.42 * DRUMS[i][2], 0)
	end

	------------------------------------------------ the drums
	for _, d in S.drums do
		table.clear(d.hits)
	end
	local function drum(i, t, loud)
		local d = S.drums[i]
		table.insert(d.hits, t)
		cue(t, { Sfx = "MushroomDrum", Opts = { Pitch = d.note, Volume = loud or 1 }, Do = function()
			w.struck = d
			FX.Dust({ At = w.Space * (top(i) + V(0, 0.2, 0)), N = 6, R = 1.4 * d.s, Out = 6, S0 = 0.5, S1 = 1.5, Life = 0.7, Color = d.color:Lerp(WHITE, 0.55), Alpha = 0.5, Rise = 1.5 })
		end })
	end
	drum(1, K.drop, 1.1)
	drum(1, K.poke, 0.8)
	drum(2, K.find)
	drum(1, K.find + 1.5)
	drum(2, K.find + 1.5)
	drum(3, K.play + 0.5)
	drum(4, K.play + 1)
	drum(5, K.play + 1.5)
	for i = 6, #DRUMS do -- the others join in and stay with the beat
		local t = K.play + (i - 6) * BEAT
		while t < K.rings do
			drum(i, t, 0.35)
			t += 2 * BEAT
		end
	end
	for i in DRUMS do -- all of them for the wings, softly on to the bow
		table.insert(S.drums[i].hits, K.land)
		for t = K.land + BEAT * (1 + i % 2), K.Length, BEAT * 2 do
			table.insert(S.drums[i].hits, t)
		end
	end

	------------------------------------------------ sounds and what bursts
	sound(0, "BedGrove")
	sound(0, "CueGrove", { Land = K.land })
	for i = 0, 4 do
		sound(K.poke + 0.35 + 0.5 * i, "LightChirp", { Volume = 0.5, Pitch = 0.9 + 0.09 * i })
	end
	sound(K.drop - 0.12, "ClothRush", { Volume = 0.35 })
	sound(K.up + 0.02, "BreathIn", { Volume = 0.45, Pitch = 1.2 })
	for _, t in { K.find + 1, K.slide + 0.5 } do
		sound(t, "MushroomDrum", { Volume = 0.45, Pitch = 1.9 }) -- his hands
	end
	sound(K.play + 0.5, "LeafRush", { Volume = 0.6 })
	sound(K.play + 1, "LeafRush", { Volume = 0.6, Pitch = 1.1 })
	cue(K.slide + 0.06, { Sfx = "LeafRush", Opts = { Volume = 0.8 }, Do = function()
		FX.Chunks({ At = w.P(2.4, 0.3, -7), N = 14, R = 1.2, Dir = V(-0.1, 0.8, 0.8), Spread = 0.6, Speed = 15, Size = { 0.16, 0.4 }, Life = 0.9, G = 40, Colors = { rgb(56, 158, 164), rgb(84, 190, 178), rgb(70, 128, 184) } })
	end })
	cue(math.max(K.rings, 0) + 0.02, { Sfx = "Whirl", Opts = { Volume = 0.4 }, Do = function() -- the old pair goes over into light and joins the rings
		w.gone = true
		Sets.Look({ Light = DUSK }, 0.35)
		FX.Chunks({ At = w.P(0, 4.4, -1.4), N = 26, R = 3, Speed = 13, Size = { 0.16, 0.34 }, Life = 0.9, G = -6, Drag = 2, Glow = true, Colors = { SAND, GOLD, LIME } })
	end })
	sound(K.pond - 0.3, "Hush", { For = K.land - K.pond + 0.25, To = 0.1 })
	cue(K.land, { Sfx = "WingUnfurl", Opts = { Volume = 1 }, Shake = { 0.35, 0.3 }, Do = function()
		w.Flash(rgb(226, 255, 190), 0.22)
		me:ShowWings(true)
		FX.Burst("GroveLand", function()
			return FXKit.layers(R.embers(30, 30), R.twinkles(26), Sets.Core(9, 3))
		end, me.Torso.CFrame, LIME, 1)
		FX.Ring({ At = w.P(0, -0.4, 8), R0 = 1.5, R1 = 13, Sec = 0.8, H = 0.7, Color = rgb(190, 255, 210), Floor = true })
		Sets.Look({ Light = FULL }, 0.5)
	end })
	sound(K.land + 0.02, "ChoirHit", { Volume = 0.55 })
	sound(K.land + 0.06, "LeafRush", { Volume = 0.7, Pitch = 0.9 })
	sound(K.turn + 0.05, "WingFlapBig", { Volume = 0.6, Pitch = 1.1 })
	sound(K.dip + 0.1, "FeatherFlutter", { Volume = 0.6 })
	cue(K.leap + 0.5, { Sfx = "WingFlapBig", Opts = { Volume = 0.9 }, Do = function() -- the stroke that blows the petals off all branches
		local layers = function()
			return FXKit.layers(Sets.Flutter(TX.petal, 46, 0.75, 34, rgb(255, 160, 204)), Sets.Flutter(TX.petal, 34, 0.65, 30, rgb(206, 170, 255)))
		end
		FX.Burst("GrovePetals", layers, w.P(0, 11, -5), WHITE, 1)
		FX.Dust({ At = w.P(0, 0.3, -2), N = 14, R = 2, Out = 24, S0 = 1.2, S1 = 4, Life = 0.9, Color = rgb(150, 220, 224), Alpha = 0.5 })
	end })
	sound(K.leap + 0.56, "LeafRush", { Volume = 1, Pitch = 0.85 })
	for i, t in K.stats do
		cue(t, { Do = function()
			w.deck.enter(i, CARDS[i], "Drop", 0.62, LEAN[i])
			w.deck.count(i, 0.45)
		end })
		sound(t, "HarpNote", { Volume = 0.6, Pitch = 0.9 + 0.15 * i })
	end
	cue(K.hero, { Keep = true, Sfx = "HarpGliss", Opts = { Volume = 0.5 }, Do = function(film)
		w.St.cine.Title({ Line1 = string.upper(def.Name), Paint = "gold", At = UDim2.fromScale(0.5, 0.745), Size = UDim2.fromScale(0.62, 0.28) })
		w.gone = true
		if film.T > K.hero + 0.3 then
			me:ShowWings(true)
			Sets.Look({ Light = FULL }, 0)
			w.deck.final()
			for i, c in w.deck.cards do
				c.holder.Position, c.holder.Rotation = CARDS[i], LEAN[i]
			end
		end
	end })
	for i = 0, 3 do -- the lights clap
		sound(K.hero + 1 + 0.25 * i, "LightChirp", { Volume = 0.3, Pitch = 1.1 + 0.1 * (i % 2) })
	end

	------------------------------------------------ his way: second, x, y, z, degrees he has turned from the pond
	local seat = DRUMS[1][1] + V(0, 6.42 * DRUMS[1][2] - 1.55, 0.1)
	local a, b, c = top(3), top(4), top(5)
	w.way = { { K.drop - 1.5, -6.4, 0, -8.6, 62 }, { K.drop - 0.32, 2.2, 0, -3.4, 62, e = "line" }, { K.drop - 0.14, seat.X - 0.5, seat.Y + 1.1, seat.Z, 14 }, { K.drop, seat.X, seat.Y - 0.12, seat.Z, -8, e = "hit" }, { K.drop + 0.12, seat.X, seat.Y, seat.Z, -8 }, { K.up, seat.X, seat.Y, seat.Z, -8 },
		{ K.up + 0.12, 2.2, 1.5, -1.5, 90 }, { K.up + 0.26, 1.15, 0, -1.2, 124, e = "hit" }, { K.find - 0.22, 1.15, 0, -1.2, 124 }, { K.find - 0.04, 0, 0, -2.5, 0 }, { K.play, 0, 0, -2.5, 0 } }
	w.hops = { { K.play + 0.08, K.play + 0.5, V(0, 0, -2.5), a, 4 }, { K.play + 0.56, K.play + 1, a, b, 3.4 }, { K.play + 1.06, K.play + 1.5, b, c, 3.2 }, { K.play + 1.6, K.play + 2, c, V(4.4, 0, -11), 3 } }
	w.spins = { { K.play, 0 }, { K.play + 0.5, -40 }, { K.play + 0.56, -40 }, { K.play + 1, 130 }, { K.play + 1.06, 130 }, { K.play + 1.5, 380 }, { K.play + 2, 384 } }
	w.carry = { { (a + b) / 2, a, b, K.play + 0.56, K.play + 1 }, { (b + c) / 2, b, c, K.play + 1.06, K.play + 1.5 } }
	w.after = { { K.slide, 4.4, 0, -11, 24 }, { K.rings - 0.12, 0.2, 0, -1.6, 10, e = "out" }, { K.rings, 0.2, 0, -1.6, 10 } }
	w.dance = { { K.rings, 0, 0, 0, 0 }, { K.pond - 0.02, 0, 0, 0, 34 }, { K.pond, 0, 0, 1.4, 0 }, { K.turn, 0, 0, 1.4, 0 }, { K.turn + 0.02, 0, 0, -2, 20 }, { K.turn + 0.46, 0, 0, -2, 364, e = "out" }, { math.min(K.dip, K.leap), 0, 0, -2, 360 } }
	if K.dip < K.leap then
		table.insert(w.dance, { K.dip + 0.34, -1.4, 0, -1.6, 372, e = "out" })
	end
	for _, k in { { K.leap, 0, 0, -2, 360 }, { K.leap + 0.24, 0, 0, -2, 360 }, { K.leap + 0.52, 0, 6.4, -2, 360, e = "out" }, { K.stats[3] - 0.2, 0, 6.6, -2, 360 }, { K.stats[3], 0, 0, -2, 360, e = "hit" }, { K.hero, 0, 0, -2, 360 } } do
		table.insert(w.dance, k)
	end

	------------------------------------------------ what he does
	pose(K.drop - 1.5, "grvDragA")
	for i = 1, 3 do
		pose(K.drop - 1.5 + 0.3 * i, if i % 2 == 1 then "grvDragB" else "grvDragA", 0.28)
	end
	pose(K.drop - 0.3, "grvPlop", 0.26)
	pose(K.up, "grvStart", 0.1)
	pose(K.up + 0.28, "grvAim", 0.16)
	pose(K.poke - 0.09, "grvPoke", 0.09)
	pose(K.poke + 0.12, "grvStart", 0.12)
	pose(K.find - 0.22, "grvSlapUp", 0.16)
	pose(K.find - 0.07, "grvSlapDown", 0.07)
	pose(K.find + 0.24, "grvStampUp", 0.18)
	pose(K.find + 0.43, "grvStampDown", 0.07)
	pose(K.find + 0.72, "grvClapOpen", 0.18)
	pose(K.find + 0.93, "grvClapShut", 0.07)
	pose(K.find + 1.2, "grvDrumUp", 0.2)
	pose(K.find + 1.42, "grvDrumDown", 0.08)
	pose(K.play + 0.1, "grvHopA", 0.14)
	pose(K.play + 0.46, "grvTouch", 0.06)
	pose(K.play + 0.62, "grvHopB", 0.12)
	pose(K.play + 0.96, "grvTouch", 0.06)
	pose(K.play + 1.08, "grvTwirl", 0.12)
	pose(K.play + 1.46, "grvTouch", 0.06)
	pose(K.play + 1.62, "grvHopA", 0.12)
	pose(K.slide - 0.06, "grvSlide", 0.12)
	pose(K.slide + 0.43, "grvSlideClap", 0.07)
	pose(K.slide + 0.6, "grvSlide", 0.2)
	pose(math.max(K.rings, 0), "grvTurnSlow", 0.3)
	pose(K.pond - 0.25, "grvBreath", 0.25)
	pose(K.land, "grvStruck", 0.09)
	pose(K.land + 0.3, "grvLookL", 0.22)
	if not w.Short then
		pose(K.land + 0.68, "grvLookDown", 0.2)
	end
	pose(K.turn, "grvWhirl", 0.12)
	pose(K.turn + 0.44, "grvFigureA", 0.08)
	pose(K.dip + 0.02, "grvWhirl", 0.12)
	pose(K.dip + 0.4, "grvFigureB", 0.12)
	table.sort(track, function(x, y)
		return x[1] < y[1]
	end)
	pose(K.leap, "grvCrouch", 0.16)
	pose(K.leap + 0.26, "grvSoar", 0.12)
	pose(K.stats[3] - 0.05, "grvFigureC", 0.09)
	pose(K.hero, "grvBowRise", 0.22)
	pose(K.hero + 0.3, "grvBow", 0.32)
	pose(K.hero + 1.05, "grvProud", 0.38)
	table.sort(track, function(x, y)
		return x[1] < y[1]
	end)

	------------------------------------------------ the pictures
	if not w.Short then
		shot({ At = 0, Cam = { V(-9.5, 13.6, 27), V(-5, 9, 19), V(-1.4, 5.2, 12.6) }, Look = { V(0, 7.6, -14), V(1, 5, -8), V(2.8, 3.4, -3) }, Mm = { 23, 31 }, Hand = 0.2, Grade = { Saturation = 0.1, Contrast = 0.06, In = 0.05 } })
		shot({ At = K.up, Cam = { V(9.6, 5.2, -4.4), V(8.7, 4.7, -3.6) }, Look = { V(1.4, 3.8, -1), V(1.6, 3.5, -1.2) }, Mm = { 27, 31 }, Hand = 0.2 })
		shot({ At = K.find, Cam = { V(-8, 5.4, 8.6), V(-0.5, 3.4, 10.8), V(6.6, 4.4, 8.8) }, Look = { V(-0.4, 3.9, -3), V(0, 3.9, -3), V(0, 4, -3) }, Mm = { 27, 29 }, Hand = 0.2, Ease = "InOut" })
		shot({ At = K.play, Cam = { V(-6, 11.5, 13), V(3, 14.5, 14.5), V(9, 13, 12) }, Look = { V(-4.5, 5, -9), V(0.4, 7, -14), V(5.4, 5.4, -12) }, Mm = { 24, 23 }, Hand = 0.2 })
		shot({ At = K.slide, Cam = { V(2.6, 1.7, 9.4), V(0.6, 2.1, 8) }, Look = { V(3, 3, -8), V(0.2, 2.9, -2) }, Mm = { 26, 30 }, Hand = 0.25 })
	end
	shot({ At = math.max(K.rings, 0), Cam = { V(0, 25, 5), V(0, 34, 5) }, Look = { V(0, 2, 0.2), V(0, 2, -0.2) }, Mm = 25, Roll = { -9, 5 }, Hand = 0.1, Ease = "InOut" })
	shot({ At = K.pond, Cam = { V(-3.6, 6, 29), V(-1.2, 5.2, 26.5) }, Look = { V(0, 0.2, 1), V(0, 0.8, 1) }, Mm = { 23, 24 }, Hand = 0.1 })
	shot({ At = K.turn, Cam = { V(11, 2.8, 14), V(8.6, 3.8, 15.6) }, Look = { V(0, 5.2, -2), V(0, 5.4, -2) }, Mm = { 27, 29 }, Hand = 0.2 })
	if K.dip < K.leap then
		shot({ At = K.dip, Cam = { V(-10, 6.2, 14), V(-8, 4, 15.4) }, Look = { V(-0.6, 4.6, -2), V(-0.8, 4.6, -1.8) }, Mm = { 27, 30 }, Hand = 0.2 })
	end
	shot({ At = K.leap, Cam = { V(3.4, 2, 17), V(1.6, 3.2, 19.5) }, Look = { V(0, 6.6, -2), V(0, 7.6, -2) }, Mm = { 26, 24 }, Hand = 0.25 })
	shot({ At = K.hero, Cam = { V(1.6, 4.4, 27.4), V(0, 5.2, 23.6) }, Look = { V(0, 5.5, -2), V(0, 5, -2) }, Mm = { 25, 26 }, Hand = 0.1, Ease = "Out" })

	return {
		Length = K.Length, Settle = K.hero + 0.4, Shots = shots, Cues = cues, Pace = 1, Track = track,
		Look = { Sky = tier, Turn = 0, Haze = rgb(60, 80, 140), Cloud = rgb(150, 196, 226), Light = NIGHT },
		Start = function() -- behind the cloud, just before the film
			me:Wear(tier)
			me:ShowWings(false)
			me:Mode("idle")
			w.gone = nil
		end,
	}
end

------------------------------------------------------------------------------------------------------------ every frame

-- where he is, and which way he looks
local function body(w, T)
	local K, me = w.K, w.Me
	local x, y, z, turn
	if T < K.play then
		x, y, z, turn = glide(w.way, T)
	elseif T < K.slide then
		local h = w.hops[1]
		for _, k in w.hops do
			if T >= k[1] - 0.06 then
				h = k
			end
		end
		local u = span(T, h[1], h[2])
		local p = h[3]:Lerp(h[4], u) + V(0, h[5] * 4 * u * (1 - u), 0)
		x, y, z, turn = p.X, p.Y, p.Z, glide(w.spins, T)
	elseif T < K.rings then
		x, y, z, turn = glide(w.after, T)
	else
		x, y, z, turn = glide(w.dance, T)
	end
	me.Feet = w.Space * CF(x, y, z) * ANG(0, math.pi + rad(turn), 0)
	me.Grounded = not (T >= K.drop - 0.2 and T < K.up + 0.2 or T >= K.play + 0.06 and T < K.slide)
	-- he bounces with the beat from the moment he has found it, and stands quite still while the music holds its breath
	local groove = if T > K.find + 0.5 and T < K.play or T > K.land + 0.6 and T < K.leap then 1 else 0
	me.Extra = { RootMove = V(0, -0.16 * groove * pulse(T), 0), Neck = V(rad(-7) * groove * pulse(T), 0, 0) }
	me.Look = if T >= K.hero then w.P(0, 4.4, 26) elseif T >= K.up and T < K.find - 0.3 then w.Space * (DRUMS[1][1] + V(0, 1.6, 0)) elseif T >= K.rings and T < K.pond then w.P(0, 30, 6) elseif T >= K.leap then w.P(0, 6, 20) else nil
	return V(x, y, z)
end

local function lights(w, T, he)
	local K, S = w.K, w.Set
	local ring, moth, land = smooth(span(T, K.rings - 0.4, K.rings + 0.35)), smooth(span(T, K.moth, K.moth + 0.45)), span(T, K.land - 0.3, K.land)
	local rise = if T >= K.pond then 1 else 0
	local after = span(T, K.land + 0.05, K.land + 0.9)
	local clap = if T >= K.hero then (if (T - K.hero) % 0.5 < 0.25 then 1 else 0) else 1
	local lens = w.Space:PointToObjectSpace(workspace.CurrentCamera.CFrame.Position)
	local bob = 0.7 * (1 - (2 * (T % BEAT) / BEAT - 1) ^ 2)
	for i, l in S.lights do
		local born = T - (K.poke + 0.3 + 2.6 * l.out)
		local s, p = 0, l.home
		if T >= K.land then -- out of the wings again and all over the clearing, where they blink in time
			s = after
			local a = l.phase + 0.12 * T * l.speed
			local out = V(math.sin(a) * (12 + 14 * l.out), 1.6 + 1.5 * l.high + 0.5 * bob, math.cos(a) * (8 + 10 * l.out) - 9)
			p = (he + V(l.wide, 3 + l.up, -1)):Lerp(out, smooth(after))
			if i % 2 == 0 then
				s *= 0.35 + 0.95 * clap
			else
				s *= 1.3 - 0.95 * clap
			end
		elseif born > 0 then
			s = math.min(born / 0.2, 1) * (1 + 0.5 * math.max(1 - born / 0.5, 0))
			local a = l.phase + l.speed * T
			local round = V(math.sin(a) * l.near, l.high + bob, math.cos(a) * l.near)
			p = l.home:Lerp(he + round, smooth(born / 0.9))
			if ring > 0 then
				local R0 = ({ 12.4, 8.6, 5 })[l.ring]
				local b = l.angle + (if l.ring == 2 then -1.9 else 1.5) * (T - K.rings)
				p = p:Lerp(V(math.sin(b) * R0, 4 + l.ring * 0.7, math.cos(b) * R0), ring)
			end
			if moth > 0 then -- lying for the lens above him, upright behind his back once it has come down
				local m = l.moth
				local flat, up = V(m.X, 5.5, -m.Y - 0.4), V(m.X * 0.8, 4.9 + m.Y * 0.62, 0.2)
				p = p:Lerp(if rise == 1 then up else flat, moth)
				s *= 1 + 0.9 * moth
			end
			if land > 0 then
				p = p:Lerp(he + V(l.wide * 0.12, 3.6 + l.up * 0.16, -0.7), land * land * land)
				s *= 1 - 0.45 * land
			end
		end
		s *= smooth(((p - lens).Magnitude - 5) / 9) -- close to the lens it would be a block, not a light
		l.at, l.s = p, s
		l.p.Transparency = if s <= 0.02 then 1 else 0
		if s > 0.02 then
			local z = math.max(l.size * s, 0.05)
			l.p.Size = V(z, z, z)
			put(l.p, w.Space * CF(p) * l.turn * ANG(T * l.speed, T, 0))
		end
	end
	local mirror = T >= K.pond and T < K.turn
	for _, q in S.below do
		local l = q.of
		local seen = mirror and l.s > 0.02
		q.p.Transparency = if seen then 0.35 else 1
		if seen then
			q.p.Size = l.p.Size
			put(q.p, w.Space * CF(l.at.X, 2 * WATER - l.at.Y, l.at.Z) * l.turn)
		end
	end
end

function X.Step(w, film, dt)
	local T, K, S, me = film.T, w.K, w.Set, w.Me
	local he = body(w, T)
	w.Show(S.sprayA, T < K.up)
	w.Show(S.sprayB, T >= K.play and T < K.slide)
	w.Show(S.front, T >= K.up and T < K.find)
	w.Show(S.bough, T >= K.hero)
	w.Show(S.upside, T >= K.pond and T < K.turn)
	w.Show(S.lifts, T >= K.play and T < K.slide)
	-- the drums: struck, a cap gives way and springs back, and all of it lights up
	local still = T >= K.pond - 0.25 and T < K.land -- the music holds its breath, and so do they
	for _, d in S.drums do
		local g, dent = 0.12, 0
		for _, t in d.hits do
			if T >= t and T < t + 1.6 then
				g += math.exp(-3.4 * (T - t))
				dent += math.exp(-6 * (T - t)) * math.cos(20 * (T - t))
			end
		end
		g = if still then 0.12 else math.min(g, 1)
		local k = V(1 + 0.07 * dent, 1 - 0.2 * dent, 1 + 0.07 * dent)
		for _, e in { d.cap, d.gills, d.spots } do
			e.p.Size = e.size * k
			put(e.p, d.base * (e.rel.Rotation + e.rel.Position * V(1, 1 - 0.035 * dent, 1)))
		end
		d.cap.p.Color = d.color:Lerp(WHITE, 0.28 * g):Lerp(rgb(70, 60, 130), 0.3 * (1 - g))
		local lit = d.color:Lerp(rgb(255, 240, 200), 0.35 + 0.4 * g)
		d.spots.p.Color, d.gills.p.Color = rgb(96, 84, 150):Lerp(lit, 0.25 + 0.75 * g), rgb(60, 44, 110):Lerp(lit, g)
	end
	-- the blossoms open and shut in time; for the wings they all fly open
	for i, b in S.bells do
		local open = 0.16
		if T >= K.play and T < K.rings then
			open = 0.2 + 0.8 * smooth(1 - math.abs(((T / BEAT + i % 2) % 2) - 1))
		elseif T >= K.land then
			open = 1 - 0.75 * math.exp(-5 * (T - K.land)) + 0.12 * swing(T - K.land, 12, 3)
		end
		local lean = b.base * ANG(rad(4 * math.sin(T * 2 + i)), 0, rad(4 * math.sin(T * 1.7 + 2 * i)))
		local wide, long = 0.56 + 0.66 * open, 1.16 - 0.3 * open
		local mouth = -3.5 * b.s
		for _, e in { b.bell, b.heart } do
			local k = if e == b.bell then V(wide, long, wide) else V(1, 1, 1)
			e.p.Size = e.size * k
			local q = e.rel.Position
			put(e.p, lean * CF(q.X * k.X, mouth + (q.Y - mouth) * k.Y, q.Z * k.Z) * e.rel.Rotation)
		end
		put(b.stalk.p, lean * b.stalk.rel)
		b.heart.p.Color = rgb(120, 80, 120):Lerp(rgb(255, 226, 150), open)
	end
	-- two roots carry him over from cap to cap
	for i, c in w.carry do
		local t0, t1 = c[4], c[5]
		local mid, u = c[1], span(T, t0, t1)
		local side = (c[3] - c[2]) * V(1, 0, 1)
		local reach = side.Magnitude / 2
		local up = smooth(span(T, t0 - 0.4, t0 - 0.05)) * (1 - smooth(span(T, t1 + 0.1, t1 + 0.6)))
		local tip = he - V(mid.X, 0, mid.Z) -- the flat of its curl stays under his feet while it carries him
		if u <= 0 or u >= 1 then
			tip = side.Unit * reach * (if u <= 0 then -1 else 1) + V(0, (if u <= 0 then c[2] else c[3]).Y, 0)
		end
		local over = math.asin(math.clamp(tip:Dot(side.Unit) / LIFT, -0.95, 0.95))
		local foot = V(mid.X, tip.Y - LIFT * math.cos(over), mid.Z)
		local lean = CF(foot, foot + side.Unit) * ANG(-over, 0, 0)
		S.lifts[i]:PivotTo(w.Space * CF(0, -16 * (1 - up), 0) * lean)
	end
	lights(w, T, he)
	settle()
	for i, b in S.beams do
		b.Enabled = T < K.rings or T >= K.turn
	end
	-- light that falls on him: the last drum's, the crowd of lights', then all of it
	S.motes.Enabled = true
	S.key.Parent.Position = w.Space * (he + V(-3, 7, 9))
	S.key.Brightness = 0.45 + 0.25 * span(T, K.poke, K.play)
	local d = w.struck
	if d then
		local last = 0
		for _, t in d.hits do
			if t <= T then
				last = math.max(last, math.exp(-3 * (T - t)))
			end
		end
		S.drum.Parent.Position, S.drum.Color, S.drum.Brightness = w.Space * (d.at + V(0, 8 * d.s, 2)), d.color, 2.4 * last
	end
	-- the long wings: shut like a cloak, they fall open; each figure throws them another way
	if T >= K.land then
		local t = T - K.land
		local open = 1 - math.exp(-7 * t) * math.cos(9 * t)
		local shut = 1 - open
		local b = { -34 * shut, 62 * shut, -20 * shut, 44 * shut }
		local l, r = table.clone(b), table.clone(b)
		local sway = 5 * math.sin(T * 2 * math.pi)
		l[1] += sway * 0.6
		r[1] += sway * 0.6
		l[3] += sway
		r[3] += sway
		-- the turn: they trail behind it
		local whirl = math.exp(-((T - K.turn - 0.24) / 0.17) ^ 2)
		l[2] -= 16 * whirl
		l[4] -= 14 * whirl
		r[2] += 30 * whirl
		r[4] += 26 * whirl
		-- the dip: one sweeps the moss, the other stands up
		local dip = smooth(span(T, K.dip + 0.1, K.dip + 0.4)) * (1 - smooth(span(T, K.leap - 0.06, K.leap + 0.1)))
		if K.dip < K.leap then
			l[1] -= 24 * dip
			l[3] -= 18 * dip
			r[1] += 14 * dip
			r[3] += 10 * dip
		end
		-- the jump: up, and one hard stroke
		local s = T - K.leap
		local both = glide({ { 0, 0, 0 }, { 0.26, 20, 16 }, { 0.5, 24, 20 }, { 0.6, -44, -30, e = "hit" }, { 0.8, 8, 14 }, { 1.2, 0, 0 } }, s)
		local _, tip = glide({ { 0, 0, 0 }, { 0.26, 20, 16 }, { 0.5, 24, 20 }, { 0.64, -44, -34, e = "hit" }, { 0.86, 8, 16 }, { 1.2, 0, 0 } }, s)
		l[1] += both
		r[1] += both
		l[3] += tip
		r[3] += tip
		-- the bow: the right one comes round before him, the left one stays open; as he comes up both do
		local bow = smooth(span(T, K.hero + 0.3, K.hero + 0.7)) * (1 - smooth(span(T, K.hero + 1.05, K.hero + 1.5)))
		r[1] += 6 * bow
		r[2] -= 40 * bow
		r[4] -= 30 * bow
		l[1] += 10 * bow
		l[2] += 8 * bow
		me:Bend(l, r)
	end
end

function X.Late(w, film)
	local T, K, S, me = film.T, w.K, w.Set, w.Me
	local worn = not w.gone and T < K.pond
	w.old:Show(worn)
	if worn then -- they hang; every beat lifts them a little
		local tired = 1 - smooth(span(T, K.find, K.play))
		local lift = if T > K.find then 10 * pulse(T) else 0
		local hop = if T >= K.play and T < K.slide then 26 else 0
		w.old:Pose(me.Torso.CFrame * w.old.Attach, -14 - 34 * tired + lift + hop, 24 + 22 * tired - 0.6 * hop, -10 - 16 * tired + lift + 0.5 * hop, 12 + 8 * tired)
	end
	w.twin:Step(w.P(0, WATER, 0), if T >= K.pond and T < K.turn then UP else nil)
	-- the vines the cards hang on: from over the picture down to the card's upper edge
	local cam = workspace.CurrentCamera
	local tall = math.tan(rad(cam.FieldOfView / 2))
	local wide = tall * cam.ViewportSize.X / cam.ViewportSize.Y
	for i, v in S.vines do
		local h = w.deck.cards[i].holder
		local seen = h.Visible
		w.Show(v, seen)
		if seen then
			local at, far = h.Position, 21
			local p = cam.CFrame * V((2 * at.X.Scale - 1) * wide * far, (1 - 2 * (at.Y.Scale - 0.06)) * tall * far, -far)
			v.part.CFrame = CF(p) * (cam.CFrame.Rotation * ANG(0, 0, rad(3 * math.sin(T * 1.6 + i)))) * v.rel
		end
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
	w.twin:Destroy()
	w.deck.hide()
end

return X
