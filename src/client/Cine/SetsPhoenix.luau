--!nocheck
-- Cine/SetsPhoenix (2026-12-23, docs/SET_FILMS.md "8 Frost Phoenix"): "The hatching", a friendship. He crawls out of a tunnel into a cave of blue
-- ice; in a nest there stands an egg as big as a house. He wipes the frost off it and an eye looks at him. It is cold: he lays his wings of magma
-- round it, and all their fire goes over into it. They crumble, it hatches. The chick sneezes him white, beats its wings three times and is a
-- phoenix; he hangs on to its tail as it leaves through the roof. Over the glacier it comes back to him, beak to nose, and dives through him: snow,
-- silence, and its wings are on his back and still alive. Every stroke he tries brings a flower of ice out of the ground with a stat on it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local WingsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WingsConfig"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local X = { Slot = "Phoenix", Once = true }
local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, rad = Vector3.new, CFrame.new, CFrame.Angles, math.rad
local smooth, span = Sets.Smooth, Sets.Span
local rgb = Color3.fromRGB
local WHITE, UP = Color3.new(1, 1, 1), Vector3.yAxis
local SNOW, ICE, DEEP, COLD = rgb(236, 246, 255), rgb(170, 222, 255), rgb(70, 124, 226), rgb(30, 90, 220)
local FIRE, EMBER, ASH, DAWN = rgb(255, 126, 40), rgb(255, 188, 92), rgb(60, 56, 70), rgb(255, 206, 150)
local MINT, LILAC = rgb(110, 255, 190), rgb(168, 128, 255)

do -- this film's own poses, in degrees
	local function D(x, y, z)
		return V(rad(x), rad(y or 0), rad(z or 0))
	end
	for name, p in {
		-- on hands and knees through the tunnel, then up on one knee
		phxCrawlA = { Root = D(-78), RootDrop = V(1), Waist = D(6, 0, 6), Neck = D(46), LArm = D(108, 0, -10), RArm = D(66, 0, 10), LElbow = D(16), RElbow = D(22), LLeg = D(66, 0, -8), RLeg = D(98, 0, 8), LKnee = D(-84), RKnee = D(-100) },
		phxCrawlB = { Root = D(-78), RootDrop = V(1), Waist = D(6, 0, -6), Neck = D(46), LArm = D(66, 0, -10), RArm = D(108, 0, 10), LElbow = D(22), RElbow = D(16), LLeg = D(98, 0, -8), RLeg = D(66, 0, 8), LKnee = D(-100), RKnee = D(-84) },
		phxRise = { Root = D(-24), RootDrop = V(0.5), Waist = D(-10), Neck = D(30), LArm = D(62, 0, -8), RArm = D(30, 0, 18), LElbow = D(20), RElbow = D(30), LLeg = D(84, 0, -6), RLeg = D(2, 0, 8), LKnee = D(-92), RKnee = D(-88) },
		phxCold = { RootDrop = V(0.06), Waist = D(-16), Neck = D(4), LArm = D(46, -10, 50), RArm = D(38, 10, -52), LElbow = D(92), RElbow = D(84), LLeg = D(14, 0, 4), RLeg = D(10, 0, -4), LKnee = D(-28), RKnee = D(-24) },
		-- his sleeve over the shell, this way and that; then both hands at the pane, his nose nearly on it
		phxWipeA = { RootDrop = V(0.03), Waist = D(-10, -22), Neck = D(6, 14), LArm = D(70, 0, -6), RArm = D(98, 0, -34), LElbow = D(30), RElbow = D(66), LLeg = D(12, 0, -8), RLeg = D(-10, 0, 8), LKnee = D(-16), RKnee = D(-12) },
		phxWipeB = { RootDrop = V(0.03), Waist = D(-10, 20), Neck = D(6, -12), LArm = D(60, 0, -14), RArm = D(112, 0, 40), LElbow = D(40), RElbow = D(18), LLeg = D(12, 0, -8), RLeg = D(-10, 0, 8), LKnee = D(-16), RKnee = D(-12) },
		phxPeer = { RootDrop = V(0.05), Waist = D(-20), Neck = D(16, 0, 8), LArm = D(96, 0, -26), RArm = D(96, 0, 26), LElbow = D(48), RElbow = D(48), LLeg = D(20, 0, -8), RLeg = D(-6, 0, 8), LKnee = D(-24), RKnee = D(-18) },
		phxUp = { RootDrop = V(0.3), Root = D(-14), Waist = D(-18), Neck = D(26), LArm = D(30, 0, -24), RArm = D(46, 0, 16), LElbow = D(24), RElbow = D(40), LLeg = D(72, 0, -10), RLeg = D(24, 0, 12), LKnee = D(-86), RKnee = D(-66) },
		-- one ear on the shell, listening; then arms and wings round as much of it as he can
		phxEar = { Waist = D(-14, 8, 4), Neck = D(-4, -58, -12), LArm = D(94, 0, -36), RArm = D(84, 0, 20), LElbow = D(20), RElbow = D(56), LLeg = D(10, 0, -8), RLeg = D(-16, 0, 8), LKnee = D(-14), RKnee = D(-14) },
		phxHug = { Root = D(-4), Waist = D(-8), Neck = D(-6, -62, -10), LArm = D(92, 0, -62), RArm = D(66, 0, 48), LElbow = D(10), RElbow = D(24), LLeg = D(4, 0, -12), RLeg = D(-4, 0, 12), LKnee = D(-6), RKnee = D(-10) },
		-- the burst: over backward onto one hand; down low, one eye open
		phxBlown = { Root = D(24), RootDrop = V(0.2), Waist = D(10), Neck = D(-14), LArm = D(70, 0, -72), RArm = D(-30, 0, 60), LElbow = D(30), RElbow = D(16), LLeg = D(58, 0, -16), RLeg = D(6, 0, 16), LKnee = D(-36), RKnee = D(-50) },
		phxLow = { RootDrop = V(0.5), Root = D(-6), Waist = D(-14, 10), Neck = D(24, -8), LArm = D(34, 0, -30), RArm = D(40, 0, 22), LElbow = D(44), RElbow = D(50), LLeg = D(84, 0, -14), RLeg = D(30, 0, 16), LKnee = D(-98), RKnee = D(-96) },
		-- sneezed at: stiff as a board, arms off his sides
		phxFrosted = { Root = D(6), Waist = D(6), Neck = D(-4), LArm = D(16, 0, -58), RArm = D(16, 0, 58), LElbow = D(34), RElbow = D(34), LLeg = D(-2, 0, -12), RLeg = D(-2, 0, 12) },
		phxMelt = { Root = D(2), Waist = D(-4), Neck = D(12, 0, 15), LArm = D(34, -8, 40), RArm = D(36, 8, -36), LElbow = D(46), RElbow = D(42), LLeg = D(3, 0, 5), RLeg = D(8, 0, -5), LKnee = D(-14), RKnee = D(-22) },
		phxNose = { Root = D(5), Waist = D(2), Neck = D(14, 0, 8), LArm = D(70, 0, -8), RArm = D(24, 0, 16), LElbow = D(14), RElbow = D(36), LLeg = D(10, 0, -7), RLeg = D(-14, 0, 7), LKnee = D(-10), RKnee = D(-8) },
		-- the gale of its wings: shoved off his feet, then leaning into it with his head back
		phxShoved = { Root = D(20), Waist = D(-26), Neck = D(-4), LArm = D(96, 0, -34), RArm = D(88, 0, 40), LElbow = D(12), RElbow = D(12), LLeg = D(74, 0, -14), RLeg = D(52, 0, 16), LKnee = D(-34), RKnee = D(-50) },
		phxGale = { Root = D(-26), RootDrop = V(0.14), Waist = D(-4, 8), Neck = D(44, -4), LArm = D(24, 0, -66), RArm = D(-26, 0, 58), LElbow = D(30), RElbow = D(20), LLeg = D(72, 0, -10), RLeg = D(-12, 0, 12), LKnee = D(-62), RKnee = D(-14) },
		phxRunA = { Root = D(-16), Waist = D(-4, 12), Neck = D(26, -8), LArm = D(-46, 0, -12), RArm = D(56, 0, 8), LElbow = D(76), RElbow = D(88), LLeg = D(78, 0, -3), RLeg = D(-34, 0, 3), LKnee = D(-74), RKnee = D(-42) },
		phxRunB = { Root = D(-16), Waist = D(-4, -12), Neck = D(26, 8), LArm = D(56, 0, -8), RArm = D(-46, 0, 12), LElbow = D(88), RElbow = D(76), LLeg = D(-34, 0, -3), RLeg = D(78, 0, 3), LKnee = D(-42), RKnee = D(-74) },
		phxLeap = { Root = D(-8), Waist = D(16), Neck = D(20), LArm = D(158, 0, -14), RArm = D(146, 0, 16), LElbow = D(6), RElbow = D(10), LLeg = D(-26, 0, -8), RLeg = D(52, 0, 8), LKnee = D(-30), RKnee = D(-84) },
		phxHang = { Waist = D(10, 8), Neck = D(6, 20), LArm = D(170, 0, 6), RArm = D(168, 0, -6), LElbow = D(8), RElbow = D(8), LLeg = D(34, 0, -16), RLeg = D(-28, 0, 14), LKnee = D(-60), RKnee = D(-26) },
		-- on its neck: astride, one hand on it, the other flat out into the wind
		phxRide = { Root = D(-40), Waist = D(8, 8), Neck = D(24, 10), LArm = D(24, 0, -86), RArm = D(92, 0, 26), LElbow = D(8), RElbow = D(26), LLeg = D(34, 0, -36), RLeg = D(34, 0, 36), LKnee = D(-66), RKnee = D(-66) },
		phxFloat = { Waist = D(8), Neck = D(4), LArm = D(30, 0, -66), RArm = D(16, 0, 50), LElbow = D(20), RElbow = D(24), LLeg = D(22, 0, -12), RLeg = D(-12, 0, 12), LKnee = D(-46), RKnee = D(-30) },
		phxTouch = { Waist = D(-4), Neck = D(8), LArm = D(88, 0, 6), RArm = D(18, 0, 30), LElbow = D(10), RElbow = D(30), LLeg = D(14, 0, -10), RLeg = D(-20, 0, 10), LKnee = D(-40), RKnee = D(-34) },
		phxStruck = { Root = D(14), Waist = D(26), Neck = D(30), LArm = D(-24, 0, -96), RArm = D(-24, 0, 96), LElbow = D(6), RElbow = D(6), LLeg = D(28, 0, -14), RLeg = D(8, 0, 14), LKnee = D(-30), RKnee = D(-54) },
		-- the quiet after it: he looks at his empty hands; the feather comes into them; he holds it to his cheek
		phxEmpty = { Waist = D(-8), Neck = D(-22), LArm = D(40, -8, 14), RArm = D(40, 8, -14), LElbow = D(58), RElbow = D(58), LLeg = D(4, 0, -7), RLeg = D(-4, 0, 7), LKnee = D(-8), RKnee = D(-6) },
		phxSee = { Waist = D(2, 16), Neck = D(6, 34, 6), LArm = D(62, 0, -40), RArm = D(8, 0, 16), LElbow = D(16), RElbow = D(24), LLeg = D(4, 0, -8), RLeg = D(-4, 0, 8), LKnee = D(-8), RKnee = D(-6) },
		phxOpen = { Waist = D(2), Neck = D(20, -6), LArm = D(54, -10, 12), RArm = D(58, 10, -12), LElbow = D(52), RElbow = D(48), LLeg = D(4, 0, -7), RLeg = D(-4, 0, 7), LKnee = D(-8), RKnee = D(-6) },
		phxCheek = { Waist = D(-2, 0, -4), Neck = D(-4, 0, -17), LArm = D(38, -8, 34), RArm = D(46, 6, -10), LElbow = D(60), RElbow = D(58), LLeg = D(4, 0, -6), RLeg = D(0, 0, 6), LKnee = D(-10), RKnee = D(-6) },
		-- a stroke of the left wing, of the right one, of both
		phxReady = { RootDrop = V(0.12), Waist = D(-14), Neck = D(10), LArm = D(-20, 0, -40), RArm = D(-20, 0, 40), LElbow = D(30), RElbow = D(30), LLeg = D(34, 0, -10), RLeg = D(26, 0, 10), LKnee = D(-56), RKnee = D(-48) },
		phxLeft = { RootDrop = V(0.04), Waist = D(2, 24, 10), Neck = D(8, 22, 4), LArm = D(8, 0, -104), RArm = D(-14, 0, 24), LElbow = D(6), RElbow = D(40), LLeg = D(6, 0, -16), RLeg = D(14, 0, 4), LKnee = D(-10), RKnee = D(-34) },
		phxRight = { RootDrop = V(0.04), Waist = D(2, -24, -10), Neck = D(8, -22, -4), LArm = D(-14, 0, -24), RArm = D(8, 0, 104), LElbow = D(40), RElbow = D(6), LLeg = D(14, 0, -4), RLeg = D(6, 0, 16), LKnee = D(-34), RKnee = D(-10) },
		phxBoth = { Waist = D(16), Neck = D(24), LArm = D(-26, 0, -62), RArm = D(-26, 0, 62), LElbow = D(10), RElbow = D(10), LLeg = D(-6, 0, -12), RLeg = D(-6, 0, 12), LKnee = D(-8), RKnee = D(-8) },
		phxFarewell = { Waist = D(8, 4), Neck = D(14), LArm = D(-6, 0, -26), RArm = D(40, 4, -6), LElbow = D(12), RElbow = D(58), LLeg = D(4, 0, -9), RLeg = D(-4, 0, 9), LKnee = D(-6), RKnee = D(-8) },
	} do
		BodyPose.POSES[name] = p
	end
end

------------------------------------------------------------------------------------------------------------ times and places

-- scene seconds. What the short cut leaves out lies before 0, or takes no time at all (all at 3.28: from the chick it cuts to the grown bird)
local WHOLE = { rise = 0.85, wide = 1.25, step = 2.45, wipe = { 2.62, 2.88, 3.12 }, eye = 3.28, inside = 3.9, fall = 4.2, side = 4.45, up = 4.9, ear = 5.16, fold = 5.4, crack = 6.05, burst = 6.75, chick = 7.3, hat = 7.64, sneeze = 8.02, close = 8.5,
	nose = 9.1, grow = 9.7, beats = { 9.9, 10.32, 10.76 }, run = 11.12, grab = 11.72, out = 12.32, ride = 13.52, toss = 14.77, meet = 15.07, through = 15.32, calm = 15.57, feather = 16.3, cheek = 16.62, try = 17.07, strokes = { 17.32, 17.8, 18.28 }, hero = 18.82, Length = 20.77 }
local SHORT = { rise = -9, wide = -8.6, step = -8, wipe = { -7.8, -7.6, -7.4 }, eye = -7.2, inside = -7, fall = -6.8, side = -6.4, up = -6, ear = -5.5, fold = -1.3, crack = 0.05, burst = 1.15, chick = 1.6, hat = 1.86, sneeze = 2.18, close = 2.68,
	nose = 2.88, grow = 3.28, beats = { 3.28, 3.28, 3.28 }, run = 3.28, grab = 3.28, out = 3.28, ride = 3.28, toss = 3.28, meet = 3.62, through = 3.8, calm = 4.1, feather = 99, cheek = -1, try = 4.1, strokes = { 4.3, 4.66, 5.02 }, hero = 5.55, Length = 7.5 }

-- set space, the cave: +Z is where he comes from. The glacier above it uses the same numbers: only one of the two is ever there
local EGG, WINDOW, CHICK = V(0, 4, 0), V(0, 13.6, 8.7), CF(0, 7, 0) * ANG(0, math.pi, 0)
local STAND, PANE, NOSE = V(-2.6, 9, 13.6), V(-0.6, 9, 13.4), V(-1, 9, 11.6)
local AIR = V(6, 150, -230) -- where it comes back to him
local PLACE = V(96, 0, 40) -- the level place where he lands
local GROW, BIG = { V(-13, 0, 1), V(13, 0, 0), V() }, 1.7 -- his three flowers, from PLACE; the third shoots up under his feet, this much larger
local CARDS = { UDim2.fromScale(0.19, 0.36), UDim2.fromScale(0.19, 0.555), UDim2.fromScale(0.19, 0.75) }
local PEAKS = { { -420, -620, 1.5, 40 }, { 330, -760, 1.9, 170 }, { -60, -980, 1.7, 100 }, { 500, 640, 1.6, 0 } }
local FLYING, GREET, BACK = { 12.8, -1.6, -8, -8, -4 }, { 50, -10, -34, -40, -22 }, { 24, 14, 8, 0, -8 } -- its neck, joint by joint: straight out in flight; an S that looks down at him; bent round to look back
local NECK = { 6.6, 6.2, 5.8, 0.6 }

-- how high the way up to the egg lies: three steps in the nest
local function stairs(z)
	return 3.1 * smooth((33.4 - z) / 1.4) + 3.1 * smooth((27 - z) / 1.4) + 2.8 * smooth((20.4 - z) / 1.4)
end

-- a way through keys { second, value ... }: every value at T. e: "hit" speeds up into the key, "out" shoots off and slows down
local function glide(keys, T)
	local n, i = #keys, 1
	while i < n and T >= keys[i + 1][1] do
		i += 1
	end
	local a, b = keys[i], keys[math.min(i + 1, n)]
	local u = if a == b then 0 else span(T, a[1], b[1])
	u = if b.e == "hit" then u * u * u elseif b.e == "out" then 1 - (1 - u) ^ 3 else smooth(u)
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

-- how far the stem of flower i is out of the ground at T: 0 = all of it
local function rise(K, i, T)
	local t = T - K.strokes[i]
	local s = if i == 3 then BIG else 1
	return -13 * s * (1 - math.clamp(t / 0.3, 0, 1)) ^ 3 + 0.6 * swing(t - 0.2, 18, 7), s
end

------------------------------------------------------------------------------------------------------------ loose models

-- a model whose parts move on their own: where each one sits in it, by name
local function kit(w, name)
	local m = w.Prop(name, CF())
	local k = { box = { m }, all = {} }
	for _, p in Sets.Parts(m) do
		local rel = w.Space:ToObjectSpace(p.CFrame)
		local e = { p = p, rot = rel.Rotation, pos = rel.Position, size = p.Size, color = p.Color, mat = p.Material, s = 1 }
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
local function settle()
	if #parts > 0 then
		workspace:BulkMoveTo(parts, places, Enum.BulkMoveMode.FireCFrameChanged)
		table.clear(parts)
		table.clear(places)
	end
end

-- an eye looks along the -Z of cf; its lid: 0 shut, 158 open
local function eye(k, cf, s, lid)
	put(k[""], cf, s)
	put(k.GlowSpark, cf, s)
	put(k.Lid, cf * ANG(rad(lid), 0, 0), s)
end
local function blink(T, ...) -- 1 = open; shut for a moment at each of these seconds
	local open = 1
	for _, t in { ... } do
		open = math.min(open, math.abs(T - t - 0.07) / 0.07)
	end
	return open
end

------------------------------------------------------------------------------------------------------------ the set

function X.Build(w)
	local S = {}
	S.cave = { w.Prop("PhoenixCave", CF()), w.Prop("PhoenixNest", CF()) }
	for _, p in Sets.Parts(S.cave[1], "Glow") do
		p.Transparency = 1 -- the thin veins in the wall looked like scratches on the picture
	end
	S.egg, S.eye, S.chick, S.bird, S.cap, S.feather = kit(w, "PhoenixEgg"), kit(w, "PhoenixEye"), kit(w, "PhoenixChick"), kit(w, "PhoenixBird"), kit(w, "PhoenixCap"), kit(w, "PhoenixFeather")
	S.chickEyes, S.birdEyes = { kit(w, "PhoenixEye"), kit(w, "PhoenixEye") }, { kit(w, "PhoenixEye"), kit(w, "PhoenixEye") }
	S.egg.GlowGlint.p.Transparency = 1 -- the two gleams on the pane hung before it like sticks
	S.feather.GlowDrop.p.Color = rgb(170, 250, 255)
	-- where the pieces of the shell fall: on both sides of his way, half sunk in the snow
	local rng, n = Random.new(5), 0
	for _, e in S.egg.all do
		local flat = V(e.pos.X, 0, e.pos.Z)
		e.out = if flat.Magnitude > 1 then flat.Unit else UP
		local a = math.atan2(e.out.X, e.out.Z)
		n += 1
		if math.abs(a) < 0.75 then -- towards him: past him on one side or the other
			a = (if n % 2 == 0 then 1 else -1) * rng:NextNumber(0.75, 1.1)
		end
		e.fall = V(math.sin(a), 0, math.cos(a)) * rng:NextNumber(36, 56) + V(0, 2, 0)
		e.turn, e.high = V(rng:NextNumber(-4, 4), rng:NextNumber(-3, 3), rng:NextNumber(-4, 4)), rng:NextNumber(16, 34)
	end
	-- each flower has its petals six times
	S.flowers = {}
	for i, p in GROW do
		local k = kit(w, "PhoenixFlower")
		k.petals = {}
		for j = 0, 5 do
			for _, name in { "Petal", "Inner" } do
				local e = k[name]
				if j > 0 then
					local p2 = e.p:Clone()
					p2.Parent = k.box[1]
					e = { p = p2, rot = e.rot, pos = e.pos, size = e.size, s = 1 }
				end
				table.insert(k.petals, { e = e, turn = ANG(0, rad(j * 60 + (if name == "Inner" then 30 else 0)), 0), wide = if i == 3 then (if name == "Inner" then 78 else 84) elseif name == "Inner" then 38 else 64 })
			end
		end
		k.GlowHeart.p.Color = rgb(190, 250, 255)
		k.GlowHeart.p.Transparency = if i == 3 then 1 else 0 -- he stands there
		S.flowers[i] = k
	end
	S.glacier, S.peaks = { w.Prop("PhoenixGlacier", CF()) }, {}
	for _, p in PEAKS do
		table.insert(S.peaks, w.Prop("PhoenixPeak", CF(p[1], -30, p[2]) * ANG(0, rad(p[4]), 0), p[3]))
	end
	for _, p in Sets.Parts(S.glacier[1], "Far") do
		table.insert(S.peaks, p)
	end
	-- dawn falls through the hole in the roof, a little green of the northern light with it, and snow
	local ray = TX.godray or TX.beamSoft
	S.shaft = { w.Flow({ From = V(9, 174, -12), To = V(0, 3, 3), W0 = 60, W1 = 52, Tex = ray, Speed = 0.02, Tile = 176, Alpha = 0.62, Fade = 0.88 }), w.Flow({ From = V(-2, 174, -6), To = V(2, 3, 0), W0 = 34, W1 = 30, Tex = ray, Speed = -0.03, Tile = 176, Alpha = 0.7, Fade = 0.9 }),
		w.Flow({ From = V(-14, 170, -10), To = V(-34, 2, -26), W0 = 40, W1 = 46, Tex = ray, Speed = 0.025, Tile = 172, Alpha = 0.76, Fade = 0.95 }) }
	S.shaft[1].Color, S.shaft[2].Color, S.shaft[3].Color = ColorSequence.new(DAWN), ColorSequence.new(rgb(255, 236, 206)), ColorSequence.new(MINT)
	S.motes = w.Emitter(CF(0, 74, 0), V(46, 110, 46), { tex = TX.snow, rate = 26, life = NumberRange.new(5, 8), size = FXKit.seq({ 0.24 }, 0.1), alpha = FXKit.fade(0.05, 0.15, 0.8), color = ColorSequence.new(rgb(255, 240, 220)), light = 0.7,
		speed = NumberRange.new(0.4, 1.4), accel = V(0, -0.8, 0), spin = NumberRange.new(-40, 40) })
	S.breath = w.Emitter(CF(), V(0.3, 0.3, 0.3), { tex = TX.smoke, book = "once", rate = 9, life = NumberRange.new(0.4, 0.7), size = FXKit.seq({ 0.2, 0.9 }, 0.2), alpha = FXKit.fade(0.7, 0.1, 0.4), light = 0.9, influence = 0,
		speed = NumberRange.new(2.5, 5), drag = 2.5, dir = Enum.NormalId.Front, spread = Vector2.new(12, 12), accel = V(0, 1.5, 0) })
	S.aurora = { w.Band({ At = V(0, 350, 0), R = 1050, H = 600, Lean = ANG(0.03, 0, 0.04), Tex = Sets.CURTAIN, Speed = 22, Glow = 1 }), w.Band({ At = V(30, 470, -80), R = 760, H = 380, Lean = ANG(-0.06, 0.7, 0.05), Tex = Sets.CURTAIN, Speed = -30, Glow = 1 }) }
	return S
end

------------------------------------------------------------------------------------------------------------ the egg

local function egg(w, T)
	local S, K = w.Set, w.K
	local k = S.egg
	w.Show(k.box, T < K.out)
	w.Show(S.eye.box, T >= K.step - 0.1 and T < K.burst and not (T >= K.inside and T < K.side))
	if T >= K.out then
		return
	end
	local warm, crack, gap = smooth(span(T, K.fold + 0.15, K.crack + 0.35)), span(T, K.crack, K.burst), 0
	for i = 0, 2 do
		gap += 0.42 * smooth(span(T, w.cracks[i + 1], w.cracks[i + 1] + 0.07))
	end
	local cold = 0.5 * span(T, K.eye, K.eye + 0.3) * (1 - warm)
	local a = rad(if w.Calm then 0 else cold + 1.5 * crack * crack)
	local at = w.Space * CF(EGG) * ANG(a * math.sin(T * 43), 0, a * math.sin(T * 37 + 1))
	-- its light: dark blue, then his fire goes round in it and beats like a heart
	local beat = math.max(0, math.sin((T - K.fold) * 9)) ^ 3 * warm
	local glow = COLD:Lerp(FIRE, warm):Lerp(EMBER, 0.5 * beat + 0.5 * crack)
	k.GlowCore.p.Color = glow
	-- seen from inside, the pane and what is behind it are out of the way
	local within = T >= K.inside and T < K.side
	if within ~= w.within then
		w.within = within
		for _, name in { "Window", "GlowCore" } do
			k[name].p.Transparency = if within then 1 else 0
		end
	end
	local t = T - K.burst
	if t >= 0 and not w.open then
		w.open = true
		k.GlowCore.p.Transparency = 1
	end
	for _, e in k.all do
		local name = e.p.Name
		if e == k.Cup then
			put(e, at)
		elseif e == k.Hat and T < K.hat then
			if t < 0 then
				put(e, at * CF(0, 1.3 * gap, 0) * ANG(0, 0.05 * gap, 0.04 * gap))
			else -- it rides on the chick's head like a cap
				put(e, w.crown * CF(0.4, 13.9 - 22.4, 0.5) * ANG(0, 0.4, 0.1 * math.sin(T * 14)))
			end
		elseif t < 0 or e == k.GlowCore then
			local wiped = name:match("Frost(%d)")
			local at2 = if e == k.GlowCore or wiped then at else at * CF(e.out * gap * (0.85 + 0.15 * math.sin(T * 47 + e.high)) + UP * (gap * if name:find("_Up") then 0.8 else 0.35))
			if wiped then -- swept along with his sleeve
				local u = T - w.wiped[tonumber(wiped)]
				if u > 0 then
					at2 *= CF(5 * u, -9 * u * u, 1.6 * u)
					e.p.Transparency = math.clamp(u / 0.32, 0, 1)
				else
					e.p.Transparency = 0
				end
			end
			put(e, at2)
		else -- out, up, over, and into the snow
			local from, off = e.pos + EGG, if e == k.Hat then K.hat - K.burst else 0
			local fall, high = e.fall, e.high
			if e == k.Window or e == k.GlowGlint then
				e = k.Window
			end
			if off > 0 then
				from, fall, high = (w.Space:Inverse() * w.crown) * V(0, 15, 0), V(-34, 2.5, 30), 14
			end
			local u = math.clamp((t - off) / (if off > 0 then 0.7 else 1), 0, 1)
			local p = from:Lerp(fall, 1 - (1 - u) ^ 1.25) + V(0, 4 * high * u * (1 - u), 0)
			local r = e.turn * u
			table.insert(parts, if name:find("Glint") then k.GlowGlint.p else e.p)
			table.insert(places, w.Space * CF(p) * ANG(r.X, r.Y, r.Z) * e.rot)
		end
	end
	if S.eye.box.on then
		local lid = glide(w.eyeKeys, T) * blink(T, K.up + 0.1, K.fold + 0.2)
		local look = rad(10 + 8 * math.sin(T * 2.2))
		eye(S.eye, at * CF(WINDOW - EGG) * ANG(0, math.pi - look, 0), 1.62, lid)
	end
end

------------------------------------------------------------------------------------------------------------ the chick

local HEAD, SPOT = V(0, 7.4, -0.4), V(2.45, 10.35, -3.75) -- the joint of its head, its eyes
local function chick(w, T)
	local S, K = w.Set, w.K
	local k = S.chick
	local on = T >= K.burst and T < K.beats[2]
	w.Show(k.box, on)
	for _, e in S.chickEyes do
		w.Show(e.box, on)
	end
	if not on then
		w.crown = w.Space * CHICK
		return
	end
	local y, lean, nod, turn, tilt, jaw, wing, lid, s = glide(w.chickKeys, T)
	lid *= blink(T, K.chick + 0.24, K.chick + 0.4, K.close + 0.24, K.nose + 0.4)
	local breath = 1 + 0.012 * math.sin(T * 7)
	local root = w.Space * CHICK * CF(0, y, 0)
	local body = root * ANG(-rad(lean), 0, 0)
	local head = body * CF(HEAD * s) * ANG(rad(nod), rad(turn), rad(tilt)) * CF(-HEAD * s)
	put(k.Body, body, s * breath)
	put(k.Feet, root, s)
	put(k.Head, head, s)
	put(k.Beak, head, s)
	local hinge = V(0, 8.7, -4.4) * s
	put(k.Jaw, head * CF(hinge) * ANG(-rad(jaw), 0, 0) * CF(-hinge), s)
	for i, side in { -1, 1 } do
		local j = V(side * 4.6, 7.6, 0.4) * s
		put(k[if side < 0 then "Left" else "Right"], body * CF(j) * ANG(0, 0, side * rad(wing)) * CF(-j), s)
		eye(S.chickEyes[i], head * CF(V(side * SPOT.X, SPOT.Y, SPOT.Z) * s) * ANG(rad(6), -side * rad(33), 0), 1.62 * s, lid)
	end
	w.crown = head
end

------------------------------------------------------------------------------------------------------------ the phoenix

-- from the middle of its back to its head, or to the last joint of its tail (size 1)
local function headOf(bend, turn, tilt)
	local j = CF(0, 1.6, -11.6)
	for i = 1, 4 do
		j = j * ANG(rad(bend[i]), rad(turn * 0.2), 0) * CF(0, 0, -NECK[i])
	end
	return j * ANG(rad(bend[5]), rad(turn * 0.2), rad(tilt or 0))
end
local function tailOf(droop, sway, n)
	local j = CF(0, 1, 11)
	for i = 1, n do
		j = j * ANG(rad(droop[i]), rad(sway * i), 0)
		if i < n then
			j *= CF(0, 0, if i == 1 then 14 else 18)
		end
	end
	return j
end
local BEAK, GRIP = V(0, -0.2, -13.4), V(0, 0.4, 17.5) -- in the space of its head, of the last piece of its tail

-- at = the middle of its back (world), s = its size; o: Neck, Turn, Tilt, Jaw, Tail, Sway, Wings { inner flap, inner sweep, outer flap, outer sweep }, Lid, Crest
local function bird(w, at, s, o)
	local S = w.Set
	local k = S.bird
	local turn, sway = o.Turn or 0, o.Sway or 0
	put(k.Body, at, s)
	local j = at * CF(0, 1.6 * s, -11.6 * s)
	for i = 1, 3 do
		j = j * ANG(rad(o.Neck[i]), rad(turn * 0.2), 0)
		put(k["Neck" .. i], j, s)
		if i == 2 then
			w.nape = j
		end
		j *= CF(0, 0, -NECK[i] * s)
	end
	local head = j * ANG(rad(o.Neck[4]), rad(turn * 0.2), 0) * CF(0, 0, -NECK[4] * s) * ANG(rad(o.Neck[5]), rad(turn * 0.2), rad(o.Tilt or 0))
	put(k.Head, head, s)
	put(k.Jaw, head * ANG(-rad(o.Jaw or 0), 0, 0), s)
	local crest = head * ANG(rad(o.Crest or 0), 0, 0)
	put(k.Crest, crest, s)
	put(k.GlowCrest, crest, s)
	for i, side in { -1, 1 } do
		eye(S.birdEyes[i], head * CF(V(side * 2.18, 1.75, -4.5) * s) * ANG(0, -side * rad(52), 0), 1.18 * s, o.Lid or 158)
	end
	j = at * CF(0, s, 11 * s)
	for i = 1, 4 do
		j = j * ANG(rad(o.Tail[i]), rad(sway * i), 0)
		put(k["Tail" .. i], j, s)
		if i > 2 then
			put(k["GlowTail" .. i], j, s)
		end
		if i < 4 then
			j *= CF(0, 0, (if i == 1 then 14 else 18) * s)
		end
	end
	w.head, w.grip = head, j * (GRIP * s)
	local g = o.Wings
	w.big:Pose(at * CF(0, 4.4 * s, -4.5 * s), g[1], g[2], g[3], g[4], 5.6 * s)
end

-- the glide over the glacier: down the valley, along -Z
local function glideAt(w, T)
	local t = T - w.K.ride
	return w.Space * CF(4 + 10 * math.sin(t * 0.8), 118 + 5 * math.sin(t * 1.3), -120 - (if w.Calm then 5 else 105) * t) * ANG(rad(2), rad(-6 * math.cos(t * 0.8)), rad(7 * math.sin(t * 0.9)))
end

local function phoenix(w, T)
	local S, K = w.Set, w.K
	local ghost = T >= K.hero
	local on = T >= K.beats[2] and T < K.through + 0.1 or ghost
	w.Show(S.bird.box, on)
	for _, e in S.birdEyes do
		w.Show(e.box, on)
	end
	w.big:Show(on)
	if not on then
		return
	end
	-- it goes through him and is light; when he looks up after it, it is itself again
	local thin = if T >= K.through and not ghost then 1 else 0
	if thin ~= w.thin then
		w.thin = thin
		local clear = 0.45 * thin
		local function dress(e, trans)
			e.p.Transparency = math.max(trans or 0, clear)
			e.p.Color = if thin == 0 then e.color else WHITE
		end
		for _, e in S.bird.all do
			dress(e)
		end
		for _, k in S.birdEyes do
			for _, e in k.all do
				dress(e)
			end
		end
		for _, e in w.big.all do
			dress(e, e.trans)
		end
	end
	local t = T
	if ghost then
		-- up into the northern light, its back to him; once it looks round at him and calls, its wings held wide
		local u = T - K.hero
		local back = smooth(span(u, 0.1, 0.42)) * (1 - smooth(span(u, 1.45, 1.8)))
		local call = smooth(span(u, 0.46, 0.56)) * (1 - smooth(span(u, 0.95, 1.15)))
		local f, late, neck = math.sin(u * 7 + 0.6), math.sin(u * 7 - 0.4), {}
		for i, a in FLYING do
			neck[i] = a + (BACK[i] - a) * back
		end
		local at = w.Space * CF(PLACE + V(-103 - 6 * u, 47 + 6 * u, -109 - 8 * u)) * ANG(0, rad(48), 0) * ANG(rad(64), 0, rad(4 * math.sin(u * 2)))
		bird(w, at, 0.94, { Neck = neck, Turn = -138 * back, Tilt = 68 * back, Jaw = 28 * call, Crest = 10 * call, Lid = 158 * blink(T, K.hero + 1.25), Tail = { 6 + 2 * late, 9, 11 + 2 * f, 11 }, Sway = -8 + 1.5 * math.sin(u * 2.4),
			Wings = { (10 + 22 * f) * (1 - back) - 4 * back, 4, (6 + 22 * late) * (1 - back) + 4 * back, 4 } })
	elseif T >= K.toss then
		-- out of the light straight at him; it stops with its beak at his nose; then on, through him
		local d = 190 * (1 - span(T, K.toss, K.meet)) ^ 2.2
		local off = T - K.through
		if off > 0 then
			d = -900 * off * off * 4 - 60 * off
		end
		local rest = smooth(span(T, K.meet - 0.12, K.meet + 0.06))
		local turn = CFrame.fromMatrix(V(), V(0, 0, -1), UP) -- looks along -X
		local neck = { 12.8 + 10 * rest, -1.6, -8 - 5 * rest, -8 - 5 * rest, -4 }
		local nose = headOf(neck, 0) * BEAK
		local at = w.Space * CF(AIR + V(0.95 + 0.25 * rest + d, 1.35, 0)) * turn * CF(-nose)
		local f = math.sin((T - K.meet) * 7)
		bird(w, at, 1, { Neck = neck, Tail = { 2, 3, 4, 4 }, Sway = 2 * math.sin(t * 3), Lid = 158 - 34 * rest, Jaw = 0, Crest = 8 * rest,
			Wings = { 14 - 34 * rest * (1 - span(T, K.meet, K.through)) + 6 * f, if off > 0 then 55 else 4, 10 + 14 * rest, if off > 0 then 40 else 0 } })
	elseif T >= K.ride then
		local f, late = math.sin((T - K.ride) * 5.2 + 0.6), math.sin((T - K.ride) * 5.2 - 0.4)
		bird(w, glideAt(w, T) * CF(0, -1.6 * f, 0), 1, { Neck = { 12.8 - f, -1.6, -8 + f, -8, -4 }, Turn = 26 * smooth(span(T, K.ride + 0.25, K.ride + 0.6)), Tail = { 5 + 4 * late, 6 + 4 * f, 5, 5 }, Sway = 2 * f, Lid = 158 * blink(T, K.ride + 0.72),
			Wings = { 8 + 17 * f, 4, 4 + 20 * late, 6 } })
	elseif T >= K.out then
		-- out of the ice like a rocket, then the wings open
		local u = T - K.out
		local open = smooth(span(u, 0.22, 0.55))
		local at = w.Space * CF(0, -30 + 170 * u - 42 * u * u, -6 + 12 * u * u) * ANG(0, rad(20), 0) * ANG(rad(80 + 16 * u), 0, rad(8 * math.sin(3 * u))) -- its back to the lens, both wings wide
		local f = math.sin((u - 0.5) * 8)
		bird(w, at, 1, { Neck = { 6, -2, -6, -6, -4 }, Jaw = 26 * smooth(span(u, 0.2, 0.35)) * (1 - span(u, 0.7, 0.95)), Tail = { 3, 4, 4, 4 }, Sway = 3 * math.sin(u * 7), Wings = { -10 + 24 * open + 20 * open * f, 66 * (1 - open), 6 + 24 * open * math.sin((u - 0.5) * 8 - 0.9), 46 * (1 - open) } })
	elseif T >= K.run then
		-- up under the roof; its tail comes down past him once: what he holds on to leads, the bird is where that hangs
		local a = T - K.grab
		local p = if a < 0 then V(-9 * (-a / 0.6), 15.6 + 13 * (-a / 0.6) ^ 1.5, 17 + 12 * (-a / 0.6)) else V(0, 15.6 + 5 * a + 205 * a * a, 17 - 18 * smooth(a / 0.6))
		local up = rad(66 + 16 * smooth(span(T, K.run, K.out)))
		local tail, sway = { 3, 4 - 3 * a, 5, 7 }, 3 * math.sin(T * 6)
		local fold = smooth(span(T, K.grab + 0.2, K.grab + 0.45))
		local at = w.Space * CF(p) * ANG(up, 0, 0) * CF(-(tailOf(tail, sway, 4) * GRIP))
		local f = math.sin(a * 11)
		bird(w, at, 1, { Neck = { 6, -2, -6, -6, -4 }, Tail = tail, Sway = sway, Wings = { (14 + 26 * f) * (1 - fold), 62 * fold, (10 + 22 * f) * (1 - fold), 44 * fold } })
	else
		-- over the nest: larger with every beat, and it looks down at him
		local y, z, up, s, fi, fo, nod, jaw = glide(w.birdKeys, T)
		local neck = { GREET[1], GREET[2], GREET[3], GREET[4], GREET[5] + nod }
		bird(w, w.Space * CF(0, y, z) * ANG(0, math.pi, 0) * ANG(rad(up), 0, 0), s, { Neck = neck, Jaw = jaw, Tail = { 0, -6, -12, -14 }, Sway = 2 * math.sin(T * 4), Lid = 158 * blink(T, K.beats[3] + 0.32), Wings = { fi, -6, fo, -4 }, Crest = 0.4 * jaw })
	end
end

------------------------------------------------------------------------------------------------------------ him

local function body(w, T)
	local K, me = w.K, w.Me
	local S = w.Space
	local h = me.StandY
	me.Flying, me.Grounded, me.Extra, me.Look = false, true, nil, nil
	local function at(x, y, z, yaw)
		me.Feet = S * CF(x, y, z) * ANG(0, rad(yaw or 0), 0)
	end
	if T < K.wide then
		at(0, 0, 100.5 - 7.4 * math.min(T, K.rise) - 0.6 * span(T, K.rise, K.wide))
		me.Look = w.P(0, 3 + 22 * smooth(span(T, 0.5, K.wide)), 74)
	elseif T < K.step then -- he goes to it, stiff with cold
		local t = T - K.wide
		at(-3, 0, 52 - 9.5 * t, 2)
		local a, q = math.sin(t * 13), if w.Calm then 0 else 0.03 * math.sin(T * 90)
		me.Extra = { LLeg = V(0.45 * a, 0, 0), RLeg = V(-0.45 * a, 0, 0), LKnee = V(-0.5 * math.max(0, -a), 0, 0), RKnee = V(-0.5 * math.max(0, a), 0, 0), Waist = V(0, q, 0), RootMove = V(0, 0.12 * math.abs(a), 0) }
		me.Look = w.P(0, 24, 0)
	elseif T < K.burst then
		local p, yaw = STAND, -10
		if T >= K.inside then
			p, yaw = if T < K.side then PANE else V(0, 9, 15.4):Lerp(V(0, 9, 12), smooth(span(T, K.ear - 0.25, K.ear + 0.05))), 0
		end
		at(p.X, p.Y, p.Z, yaw)
		if T > K.side and T < K.ear - 0.2 then
			me.Look = w.P(0, 13.6, 8)
		elseif T > K.crack then
			local q = rad(2.4 * span(T, K.crack, K.burst))
			me.Extra = { Waist = V(q * math.sin(T * 61), 0, q * math.sin(T * 53)) }
		end
	elseif T < K.beats[1] then
		local back = 1 - (1 - span(T, K.burst, K.burst + 0.4)) ^ 3
		if T < K.close then
			local p = V(0, 9, 12):Lerp(V(-2.6, 9, 18.4), back)
			at(p.X, p.Y + 1.2 * math.sin(math.pi * span(T, K.burst, K.burst + 0.4)), p.Z, -8 * back)
			me.Look = w.crown * V(0, 9.6, -5)
		else -- before its beak, half turned to the lens; he looks up into its eye
			at(NOSE.X, NOSE.Y, NOSE.Z, if T < K.grow then -45 else 0)
			me.Look = if T < K.close + 0.26 then nil else w.crown * V(-1.8, 10.2, -5)
		end
		if T >= K.sneeze and T < K.close + 0.3 and not w.Calm then -- his teeth chatter
			me.Extra = { Neck = V(0, 0.05 * math.sin(T * 80), 0), LKnee = V(-0.06 * math.sin(T * 74), 0, 0) }
		end
	elseif T < K.run then
		local x, z = glide(w.shoves, T)
		local hop = 0
		for i, b in K.beats do
			hop = math.max(hop, (1 + 1.4 * i) * math.sin(math.pi * span(T, b + 0.02, b + 0.2 + 0.1 * i)))
		end
		at(x, stairs(z) + hop, z)
		me.Look = if T < K.beats[2] then w.crown * V(0, 9, -5) else w.head * V(0, 0, -8)
	elseif T < K.out then
		local jump = K.grab - 0.24
		if T < jump then
			local z = 36 - 34 * (T - K.run)
			at(0.4, stairs(z), z)
			me.Look = w.grip
		else
			local u = span(T, jump, K.grab)
			local z = 36 - 34 * (jump - K.run)
			local hold = w.grip - UP * 3
			local p = w.P(0.4, stairs(z) + h, z):Lerp(hold, u) + UP * (2.6 * math.sin(math.pi * u))
			me.Feet = CF(p) * S.Rotation * ANG(rad(16 * swing(T - K.grab, 9, 1.2)), 0, rad(8 * swing(T - K.grab, 7, 0.8))) * CF(0, -h - 0.0, 0)
			me.Grounded = false
			me.Look = if T < K.grab then w.grip else w.P(0, 160, 0)
			if T >= K.grab then
				local a = math.sin(T * 16)
				me.Extra = { LLeg = V(0.5 * a, 0, 0), RLeg = V(-0.5 * a, 0, 0) }
			end
		end
	elseif T < K.ride then
		local a = math.sin(T * 9)
		me.Feet = CF(w.grip - UP * 3) * S.Rotation * ANG(rad(-24 + 10 * a), rad(180), rad(9 * math.sin(T * 6))) * CF(0, -h, 0)
		me.Grounded = false
		me.Extra = { LLeg = V(0.5 * a, 0, 0), RLeg = V(-0.5 * a, 0, 0) }
	elseif T < K.toss then -- astride its neck, close behind its eye; his hand rides on the wind
		me.Feet = w.nape * CF(-2, 4.5, 1.4) * ANG(0, 0, rad(12)) * CF(0, -h, 0)
		me.Extra = { LArm = V(0, 0, 0.3 * math.sin(T * 7)), LElbow = V(0.2 * math.sin(T * 7 - 1), 0, 0) }
		me.Grounded = false
		me.Look = if T < K.ride + 0.55 then w.head * V(-6, 3, -30) else w.head * V(-2.2, 1.75, -4.5)
	elseif T < K.calm then
		local struck = math.max(0, T - K.through)
		me.Feet = S * CF(AIR + V(-26 * struck, 0.35 * math.sin(T * 2.6) + 5 * struck, 0)) * ANG(0, rad(-104), 0) * CF(0, -h, 0) -- a little to the lens: his face
		me.Grounded = false
		me.Look = if T < K.through then w.head * V(-2.6, 1.75, -4.5) else nil
	else
		-- on the ice: he faces the lens. The third flower lifts him up; there he turns away, after the bird
		local turn, up = smooth(span(T, K.hero - 0.22, K.hero + 0.24)), 0
		for i, t in K.strokes do
			up = math.max(up, (if i == 3 then 1.4 else 0.35) * math.sin(math.pi * span(T, t, t + 0.36)))
		end
		if T >= K.strokes[3] then
			up += math.max(0, rise(K, 3, T) + 6.05 * BIG)
		end
		at(PLACE.X, PLACE.Y + up, PLACE.Z, 180 + (if T < K.try then 14 else 0) - 140 * turn)
		if T >= K.hero - 0.26 then
			me.Look = w.P(PLACE.X - 112, 66, PLACE.Z - 114)
		elseif T >= K.strokes[3] - 0.24 then
			me.Look = w.P(PLACE.X, 6 + up, PLACE.Z + 14)
		elseif T >= K.strokes[1] - 0.25 then -- at the wing that beats: his right one, his left one
			me.Look = me:Tip(T >= K.strokes[2] - 0.2)
		elseif T > K.calm + 0.28 and T < K.feather - 0.34 then -- along the wing from its root to its tip
			me.Look = (me.Root.CFrame * V(-2, 2.4, 0.4)):Lerp(me:Tip(true), smooth(span(T, K.calm + 0.3, K.feather - 0.45)))
		elseif T >= K.feather - 0.34 and T < K.cheek then
			me.Look = w.quill or nil
		end
	end
end

-- one stroke of a wing: up, down hard, and out of it
local function stroke(T, t)
	return glide({ { t - 0.3, 0 }, { t - 0.06, 48 }, { t + 0.07, -40, e = "hit" }, { t + 0.5, 0 } }, T)
end

------------------------------------------------------------------------------------------------------------ the film

function X.Film(w)
	local tier = w.Data.Tier or 8
	local def, old = WingsConfig.List[tier], WingsConfig.List[tier - 1]
	local K, S, me, FX = if w.Short then SHORT else WHOLE, w.Set, w.Me, w.FX
	w.K, w.def = K, def
	w.old, w.big = Sets.Wings(old.Tier, w.Folder), Sets.Wings(8, w.Folder)
	w.deck = w.St.cine.WingStats(w.St, tier)
	w.crown, w.head, w.grip, w.nape, w.quill = w.Space * CHICK, w.Space, w.P(0, 16, 17), w.Space, nil
	w.cracks = { K.crack + 0.08, K.crack + 0.08 + (K.burst - K.crack - 0.3) / 2.4, K.crack + 0.08 + (K.burst - K.crack - 0.3) / 1.2 }
	w.wiped = { K.wipe[1] + 0.02, K.wipe[1] + 0.1, K.wipe[2] + 0.06, K.wipe[3] + 0.06, K.wipe[3] + 0.02 }

	------------------------------------------------ the animals' keys
	w.eyeKeys = { { K.eye, 0 }, { K.eye + 0.1, 74 }, { K.eye + 0.2, 80 }, { K.eye + 0.3, 158 }, { K.fold + 0.4, 158 }, { K.fold + 0.7, 112 } }
	local z, c = K.sneeze, K.chick
	-- height, lean, nod, turn, tilt, beak, wings, lids, size
	w.chickKeys = { { c - 0.12, -9, 0, -10, 0, 0, 0, 0, 0, 1 }, { c + 0.16, 1.1, -5, 8, 0, 0, 18, 46, 158, 1, e = "out" }, { c + 0.3, 0, 4, 2, 0, 6, 0, 6, 158, 1 }, { K.hat - 0.08, 0, 2, 2, -24, -8, 0, 4, 158, 1 }, { K.hat + 0.06, 0, 4, 4, 22, 12, 8, 14, 158, 1, e = "hit" },
		{ z - 0.24, 0, -2, 6, 4, 0, 6, 10, 120, 1 }, { z - 0.07, 0.7, -14, 30, 0, 0, 22, 36, 34, 1 }, { z + 0.05, 0, 27, 2, 0, 0, 40, -4, 0, 1, e = "hit" }, { z + 0.22, 0, 22, 4, 0, 0, 14, 6, 20, 1 }, { z + 0.42, 0, 12, 10, 0, 16, 0, 0, 158, 1 } }
	for _, k in { { K.close - 0.05, 0, 22, 12, 0, -8, 0, 4, 158, 1 }, { K.nose - 0.12, 0, 24, 13, 0, -9, 0, 6, 158, 1 }, { K.nose + 0.06, 0, 31.5, 19, 0, 4, 0, 12, 158, 1 }, { K.nose + 0.3, 0, 31, 18.5, 0, 7, 0, 6, 122, 1 } } do
		table.insert(w.chickKeys, k)
	end
	if not w.Short then
		for _, k in { { K.grow - 0.02, 0, 31, 18.5, 0, 7, 0, 6, 136, 1 }, { K.grow, 0, 24, 18, 0, 0, 0, 8, 158, 1 }, { K.beats[1] - 0.06, 1.2, -8, 22, 0, 0, 6, 96, 158, 1 }, { K.beats[1] + 0.06, 1, 4, 6, 0, 0, 26, -14, 158, 1.42, e = "hit" },
			{ K.beats[1] + 0.2, 1.6, 0, 8, 0, 0, 12, 20, 158, 1.34 }, { K.beats[2] - 0.04, 3, -8, 20, 0, 0, 0, 104, 158, 1.36 } } do
			table.insert(w.chickKeys, k)
		end
		local a, b = K.beats[2], K.beats[3]
		-- height, z, pitch, size, wings inner, outer, nod, beak
		w.birdKeys = { { a, 19, 0, 30, 0.42, 58, 36, 0, 0 }, { a + 0.09, 24, 0, 34, 0.56, -26, -34, 0, 10, e = "hit" }, { a + 0.3, 26, -1, 34, 0.54, 26, 30, 4, 0 }, { b - 0.05, 29, -2, 36, 0.56, 60, 44, 8, 0 }, { b + 0.1, 38, -9, 30, 1.03, -24, -30, 0, 30, e = "hit" }, { b + 0.35, 40, -10, 28, 1, 8, 2, -4, 34 }, { K.run + 0.02, 44, -10, 28, 1, 34, 26, -4, 8 } }
		w.shoves = { { K.beats[1] + 0.02, NOSE.X, NOSE.Z }, { K.beats[1] + 0.3, -1.4, 18.6, e = "out" }, { a + 0.02, -1.4, 18.6 }, { a + 0.4, 1.6, 30, e = "out" }, { b + 0.02, 1.6, 30 }, { b + 0.5, -0.8, 48, e = "out" } }
	end
	-- the old wings, degrees: inner flap, inner sweep, outer flap, outer sweep
	w.oldKeys = { { 0, -66, 24, -16, 14 }, { K.rise, -60, 26, -16, 14 }, { K.rise + 0.35, -18, 52, -18, 26 }, { K.step, -16, 60, -16, 32 }, { K.fall - 0.02, -14, 64, -14, 34 }, { K.fall + 0.12, 16, 54, 12, 22 }, { K.up, -10, 62, -10, 30 }, { K.fold, -4, 56, -6, 28 }, { K.fold + 0.2, 66, 14, 12, 4, e = "hit" },
		{ K.fold + 0.45, 74, 12, -30, -14 }, { K.crack - 0.02, 78, 10, -36, -18 }, { K.crack, 8, -20, -2, -34 }, { K.burst, 5, -22, -4, -38 } }

	------------------------------------------------ cues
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
	local function drift(rate, size, fall, box) -- what hangs in the air round the lens
		return { tex = TX.snow, rate = rate, life = NumberRange.new(2.5, 4), size = FXKit.seq({ size }, size * 0.4), alpha = FXKit.fade(0.05, 0.15, 0.75), light = 0.5, speed = NumberRange.new(0.3, 1.5), accel = V(0, -fall, 0), spin = NumberRange.new(-50, 50), Box = box or V(60, 34, 50) }
	end
	local CAVE = { ClockTime = 12.4, Brightness = 1.15, ExposureCompensation = 0.12, FogEnd = 9000, Ambient = rgb(70, 98, 158), OutdoorAmbient = rgb(84, 114, 178), AtmosphereDensity = 0.24, AtmosphereColor = rgb(120, 172, 240), AtmosphereDecay = rgb(50, 84, 160) }
	local GLACIER = { ClockTime = 6.7, Brightness = 2.2, ExposureCompensation = 0.06, FogEnd = 9000, Ambient = rgb(98, 112, 168), OutdoorAmbient = rgb(124, 138, 196), AtmosphereDensity = 0.2, AtmosphereColor = rgb(210, 200, 240), AtmosphereDecay = rgb(110, 120, 200) }

	local TUNNEL = table.clone(CAVE)
	TUNNEL.Ambient, TUNNEL.OutdoorAmbient = rgb(116, 146, 214), rgb(128, 160, 226)
	cue(K.wide, { Do = function()
		Sets.Look({ Light = CAVE }, 0)
	end })
	local DIM = table.clone(CAVE)
	DIM.Ambient, DIM.OutdoorAmbient, DIM.Brightness = rgb(44, 62, 118), rgb(54, 76, 134), 0.8
	cue(K.fold, { Do = function()
		Sets.Look({ Light = DIM }, 0.45)
	end })
	cue(K.burst, { Do = function()
		Sets.Look({ Light = CAVE }, 0.1)
	end })
	sound(0, "BedIce")
	sound(0, "CuePhoenix", { Land = K.through + (if w.Calm then 0 elseif w.Short then 0.42 else 0.63) }) -- the slow motion before it is not in the scene clock
	if not w.Short then
		sound(0.35, "ClothRush", { Volume = 0.4 })
		sound(K.rise + 0.1, "IceBreath", { Volume = 0.35, Pitch = 1.2 })
		sound(K.wide, "WindHiss", { Volume = 0.35 })
		for i, t in K.wipe do
			cue(t, { Sfx = "ClothRush", Opts = { Volume = 0.55, Pitch = 1.1 + 0.08 * i }, Do = function()
				FX.Chunks({ At = me.Hand.Position + V(0, 0, -0.6), N = 7, R = 0.7, Dir = V(1, 0.3, 0.5), Spread = 0.7, Speed = 13, Size = { 0.12, 0.42 }, Life = 0.8, G = 34, Near = 2, Colors = { SNOW, WHITE, ICE } })
			end })
		end
		sound(K.eye, "CrystalRing", { Volume = 0.35, Pitch = 0.8 })
		sound(K.eye + 0.4, "PhoenixChirp", { Volume = 0.45, Pitch = 0.7 })
		sound(K.fall, "WhooshFast", { Volume = 0.5, Pitch = 1.2 })
		cue(K.fall + 0.4, { Sfx = "BodyThud", Shake = { 0.35, 0.2 }, Do = function()
			FX.Dust({ At = me.Feet * V(0, 0.4, 1), N = 8, R = 0.8, Out = 13, S0 = 0.8, S1 = 2, Life = 0.5, Color = SNOW, Alpha = 0.45 })
		end })
		sound(K.up, "ClothRush", { Volume = 0.35 })
		sound(K.ear + 0.05, "Heartbeat", { Volume = 0.7 })
		cue(K.fold, { Sfx = "FireWings", Opts = { Volume = 0.8 }, Do = function()
			FX.Burst("PhxFold", function()
				return FXKit.layers(R.embers(18, 16))
			end, CF(me.Torso.Position), FIRE, 1)
		end })
		sound(K.fold + 0.42, "Heartbeat", { Volume = 0.9, Pitch = 1.1 })
	end
	for _, t in { K.fold + 0.3, K.fold + 0.62, K.crack + 0.1 } do -- the fire goes over from the wings into the ice
		cue(if w.Short then t + 1.3 else t, { Do = function()
			for _, side in { -1, 1 } do
				FX.Stream({ From = function()
					return me.Torso.CFrame * V(side * 4.6, 1.2, -0.4)
				end, To = function()
					return w.P(side * 2.4, 16, 8.6)
				end, N = 10, Sec = 0.42, Over = 0.3, Arc = 2.4, R = 2, Size = { 0.08, 0.24 }, Near = 12, Colors = { FIRE, EMBER, rgb(255, 92, 30) }, Glow = true })
			end
		end })
	end
	for i = 0, 2 do -- cracks
		cue(w.cracks[i + 1], { Sfx = "IceCrack", Opts = { Volume = 0.6 + 0.15 * i, Pitch = 1.15 - 0.1 * i }, Shake = { 0.3 + 0.2 * i, 0.2 }, Do = function()
			FX.Chunks({ At = w.P(3 * i - 3, 16 + 3 * i, 9.5), N = 6, R = 2, Dir = V(0, 0.4, 1), Spread = 1, Speed = 20, Size = { 0.25, 0.8 }, Life = 1, G = 60, Colors = { ICE, SNOW, DEEP } })
		end })
	end
	sound(K.burst - 0.24, "Hush", { For = 0.24, To = 0.06 })
	cue(K.burst, { Sfx = "IceBurst", Shake = { 1.8, 0.7 }, Do = function()
		w.Flash(EMBER, 0.28)
		local at = w.P(0, 16, 2)
		FX.Burst("PhxHatch", function()
			return FXKit.layers(Sets.Core(30), R.embers(34, 70), R.twinkles(16))
		end, CF(at), FIRE, 1)
		FX.Chunks({ At = at, N = 30, R = 8, Spread = 1, Speed = 74, Size = { 0.6, 2.4 }, Life = 1.2, G = 84, Near = 10, Colors = { ICE, SNOW, DEEP, WHITE } })
		FX.Chunks({ At = me.Torso.CFrame * V(0, 0.8, 0.8), N = 24, R = 2.6, Dir = V(0, 0.5, 1), Spread = 1, Speed = 26, Size = { 0.2, 0.6 }, Life = 1, G = 60, Near = 14, Colors = { ASH, rgb(84, 78, 92), rgb(40, 36, 48) } }) -- his old wings, burnt out
		FX.Ring({ At = w.P(0, 9.4, 0), R0 = 9, R1 = 84, Sec = 0.65, H = 6, Color = EMBER })
		FX.Dust({ At = w.P(0, 9.6, 8), N = 12, R = 9, Out = 30, S0 = 1.5, S1 = 5, Life = 0.7, Color = SNOW, Alpha = 0.5 })
	end })
	sound(K.burst, "HitGlass", { Volume = 0.8 })
	sound(K.burst, "HitSub")
	cue(K.burst + 0.16, { Sfx = "RockDebris", Opts = { Volume = 0.8 }, Do = function() -- ice comes down from the roof
		FX.Chunks({ At = w.P(0, 62, 14), N = 14, R = 26, Dir = -UP, Spread = 0.2, Speed = 40, Size = { 1.4, 3.8 }, Life = 1.4, G = 96, Drag = 0, Near = 9, Colors = { ICE, SNOW, DEEP } })
	end })
	cue(c + 0.04, { Sfx = "PhoenixChirp", Opts = { Pitch = 1.1 }, Do = function()
		FX.Chunks({ At = w.P(0, 14, 0), N = 14, R = 6, Dir = UP, Spread = 0.8, Speed = 26, Size = { 0.3, 0.9 }, Life = 0.9, G = 60, Near = 10, Colors = { SNOW, WHITE, ICE } })
	end })
	sound(K.hat, "WhooshFast", { Volume = 0.45, Pitch = 1.35 })
	sound(K.hat + 0.62, "BodyThud", { Volume = 0.3, Pitch = 1.3 })
	sound(z - 0.26, "BreathIn", { Pitch = 1.5, Volume = 0.8 })
	cue(z, { Sfx = "IceBreath", Shake = { 0.8, 0.3 }, Do = function()
		local from = w.crown * V(0, 8.8, -6.4)
		local way = (me.Head.Position - from).Unit
		FX.Dust({ At = from, N = 12, R = 0.4, Dir = way, Spread = 0.16, Out = 50, S0 = 0.6, S1 = 2.2, Life = 0.4, Color = SNOW, Alpha = 0.4, Rise = 0 })
		FX.Chunks({ At = from, N = 26, R = 0.6, Dir = way, Spread = 0.3, Speed = 52, Size = { 0.15, 0.5 }, Life = 0.6, G = 30, Near = 12, Colors = { WHITE, SNOW, ICE } })
	end })
	sound(K.close + 0.3, "SparkleRise", { Volume = 0.45 })
	cue(K.nose + 0.04, { Sfx = "PhoenixChirp", Opts = { Volume = 0.55, Pitch = 1.35 }, Do = function() -- beak to nose: a little snow drops off his hair
		FX.Chunks({ At = me.Head.Position + V(-0.3, 1, 0.2), N = 9, R = 0.6, Dir = V(-0.6, 0.4, 0.5), Spread = 0.6, Speed = 7, Size = { 0.1, 0.32 }, Life = 0.7, G = 26, Near = 6, Colors = { WHITE, SNOW } })
	end })
	if not w.Short then
		for i, t in K.beats do
			cue(t, { Sfx = "WingFlapBig", Opts = { Pitch = 1.4 - 0.3 * i }, Shake = { 0.5 * i, 0.4 }, Do = function()
				local at = w.P(0, 12 + 9 * i, 0)
				FX.Dust({ At = w.P(0, 7, 14), N = 9, R = 5, Out = 34 + 20 * i, S0 = 1.5, S1 = 3 + i, Life = 0.6, Color = SNOW, Alpha = 0.5, Dir = V(0, 0.02, 1), Spread = 0.9 })
				FX.Chunks({ At = at, N = 10 + 6 * i, R = 5 * i, Dir = V(0, 0.2, 1), Spread = 1.4, Speed = 40 + 24 * i, Size = { 0.2, 0.5 + 0.3 * i }, Life = 0.9, G = 40, Near = 16, Colors = { SNOW, WHITE, ICE, def.Colors.Primary } })
				FX.Burst("PhxGrow", function()
					return FXKit.layers(Sets.Core(14, 6), Sets.Flutter(TX.feather, 12, 2, 52, rgb(150, 224, 255), 1), R.twinkles(12))
				end, CF(at), def.Colors.Trail, 0.6 + 0.4 * i)
				if i > 1 then
					w.Flash(ICE, 0.16)
				end
				if i == 3 then
					FX.Ring({ At = w.P(0, 6, 0), R0 = 14, R1 = 110, Sec = 0.7, H = 6, Color = def.Colors.Trail })
				end
			end })
		end
		cue(K.beats[1] + 0.05, { Do = function() -- the gust takes the snow off his head
			FX.Chunks({ At = me.Head.Position, N = 12, R = 0.9, Dir = V(0, 0.4, 1), Spread = 0.5, Speed = 30, Size = { 0.2, 0.6 }, Life = 0.9, G = 30, Near = 3, Colors = { WHITE, SNOW } })
		end })
		sound(K.beats[2], "StormGust", { Volume = 0.6 })
		sound(K.beats[3], "HitSub")
		sound(K.beats[3] + 0.04, "PhoenixCry")
		sound(K.run, "RiserShort", { Land = K.grab - K.run })
		cue(K.grab, { Sfx = "ClothRush", Shake = { 0.5, 0.25 }, Do = function()
			FX.Chunks({ At = w.grip, N = 12, R = 1.5, Spread = 1, Speed = 16, Size = { 0.2, 0.6 }, Life = 0.8, G = 40, Near = 14, Colors = { SNOW, WHITE, ICE } })
		end })
		sound(K.grab + 0.06, "WhooshBig", { Land = 0.4 })
		cue(K.out, { Do = function()
			Sets.Look({ Light = GLACIER }, 0)
			FX.Air(drift(26, 0.4, 2, V(150, 80, 120)))
		end })
		cue(K.out + 0.04, { Sfx = "IceBurst", Opts = { Pitch = 0.85 }, Shake = { 1.4, 0.6 }, Do = function()
			FX.Chunks({ At = w.P(0, 4, 0), N = 46, R = 18, Dir = UP, Spread = 0.6, Speed = 150, Size = { 1.6, 6.5 }, Life = 1.7, G = 120, Near = 9, Colors = { ICE, SNOW, DEEP, WHITE } })
			FX.Dust({ At = w.P(0, 4, 0), N = 16, R = 24, Out = 44, S0 = 5, S1 = 15, Life = 1.2, Color = SNOW, Alpha = 0.35 })
			FX.Ring({ At = w.P(0, 1, 0), R0 = 28, R1 = 120, Sec = 0.8, H = 12, Color = ICE })
		end })
		sound(K.out + 0.05, "LaunchWhoosh")
		sound(K.out + 0.3, "PhoenixCry", { Volume = 0.8, Pitch = 1.05 })
		sound(K.ride, "GlideShimmer")
		sound(K.ride + 0.12, "WingFlapBig", { Volume = 0.5, Pitch = 0.8 })
		sound(K.ride + 0.74, "PhoenixChirp", { Volume = 0.5, Pitch = 0.6 })
	else
		cue(K.out, { Do = function()
			Sets.Look({ Light = GLACIER }, 0)
			FX.Air(drift(26, 0.4, 2, V(150, 80, 120)))
		end })
	end
	sound(K.toss, "WhooshBy", { Land = K.meet - K.toss - 0.1 })
	sound(K.meet, "TimeStop", { Volume = 0.6 })
	sound(K.meet + 0.05, "PhoenixChirp", { Volume = 0.45, Pitch = 0.55 })
	sound(K.through - 0.05, "Hush", { For = 0.05, To = 0.06 })
	cue(K.through, { Sfx = "HitMagic", Shake = { 1.6, 0.6 }, Do = function()
		w.Flash(WHITE, 0.3)
		local at = CF(me.Torso.Position)
		FX.Burst("PhxThrough", function()
			return FXKit.layers(Sets.Core(20), Sets.Flutter(TX.feather, 16, 1.7, 54, rgb(140, 226, 255), 1), Sets.Flutter(TX.snow, 20, 1.2, 60, WHITE), R.twinkles(16))
		end, at, def.Colors.Trail, 1)
		FX.Chunks({ At = at.Position, N = 44, R = 2, Dir = V(-1, 0.15, 0), Spread = 0.9, Speed = 110, Size = { 0.3, 1.3 }, Life = 1.2, G = 14, Near = 14, Colors = { WHITE, SNOW, ICE, def.Colors.Primary } })
	end })
	sound(K.through, "ChoirHit")
	sound(K.through, "WhooshBig", { Pitch = 0.9, Land = 0.1 })
	cue(K.calm, { Do = function()
		FX.Air(drift(44, 0.34, 1.6, V(34, 20, 30)))
	end })
	if not w.Short then
		sound(K.calm, "WindHiss", { Volume = 0.25 })
		sound(K.calm + 0.3, "WingUnfurl", { Volume = 0.45, Pitch = 0.8 })
		sound(K.feather - 0.5, "FeatherFlutter", { Volume = 0.7 })
		sound(K.cheek, "HarpGliss", { Volume = 0.5 })
	else
		sound(K.feather - 0.4, "FeatherFlutter", { Volume = 0.6 })
	end
	for i, t in K.strokes do
		cue(t, { Sfx = if i == 3 then "WingFlapBig" else "WingFlap", Shake = { 0.3 + 0.2 * i, 0.25 }, Do = function()
			local at = w.P(PLACE.X, 0, PLACE.Z) + GROW[i]
			FX.Chunks({ At = at + UP, N = 16, R = 1.6, Dir = UP, Spread = 0.7, Speed = 34, Size = { 0.3, 1.1 }, Life = 1.1, G = 60, Colors = { ICE, SNOW, WHITE, def.Colors.Primary } })
			FX.Dust({ At = at + UP * 0.6, N = 14, R = 1.4, Out = 17, S0 = 1.6, S1 = 5.5, Life = 0.9, Color = SNOW, Alpha = 0.35 })
			if i == 3 then
				FX.Ring({ At = w.P(PLACE.X, 0, PLACE.Z), R0 = 3, R1 = 60, Sec = 0.6, H = 7, Color = def.Colors.Trail })
			end
		end })
		cue(if i == 3 then t + 0.2 else t, { Do = function() -- the third once he is up there, else it would lie on him
			w.deck.follow(i, function()
				return w.bloom[i]
			end)
			w.deck.show(i, w.deck.cards[i].holder.Position, 0.1)
			w.deck.count(i, 0.6)
		end })
		sound(t + 0.03, "IceCrack", { Volume = 0.7, Pitch = 0.9 + 0.12 * i })
		sound(t + 0.14, "CrystalRing", { Volume = 0.6, Pitch = ({ 1, 1.12, 1.26 })[i] })
	end
	cue(K.hero, { Keep = true, Sfx = "ChoirSwell", Do = function(film) -- the last picture; a skip comes here (then film.T is past it)
		w.St.cine.Title({ Line1 = string.upper(def.Name), Paint = "sky" })
		local skipped = film.T > K.hero + 0.3
		if skipped then
			Sets.Look({ Light = GLACIER }, 0)
			FX.Air(drift(44, 0.34, 1.6, V(34, 20, 30)))
			w.deck.final()
		end
		for i, card in w.deck.cards do -- a column at the left, clear of him and of the bird
			card.free = true
			local turn = if i == 2 then 2 else -3
			if skipped or w.Calm then
				card.holder.Position, card.holder.Rotation, card.holder.Visible = CARDS[i], turn, true
			else
				TweenService:Create(card.holder, TweenInfo.new(0.45 + 0.08 * i, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = CARDS[i], Rotation = turn }):Play()
			end
		end
	end })
	sound(K.hero - 0.34, "PhoenixCry", { Volume = 0.3, Pitch = 0.86 }) -- far off: he turns round
	sound(K.hero + 0.47, "PhoenixCry", { Volume = 0.85 })
	sound(K.hero + 0.86, "WingFlap", { Volume = 0.5, Pitch = 1.15 })
	sound(K.hero + 1.2, "WingFlap", { Volume = 0.45, Pitch = 1.25 })
	w.bloom = { w.P(PLACE.X - 11, 4, PLACE.Z), w.P(PLACE.X + 11, 4, PLACE.Z), w.P(PLACE.X, 9, PLACE.Z) }

	------------------------------------------------ what he does
	if not w.Short then
		for i = 0, 4 do
			pose(0.2 * i, if i % 2 == 0 then "phxCrawlA" else "phxCrawlB", if i == 0 then 0.01 else 0.2)
		end
		pose(K.rise, "phxRise", 0.18)
		pose(K.rise + 0.2, "phxCold", 0.25)
		for i, t in K.wipe do
			pose(t - (if i == 1 then 0.16 else 0.1), "phxWipeA", if i == 1 then 0.01 else 0.09)
			pose(t, "phxWipeB", 0.14)
		end
		pose(K.eye - 0.04, "phxPeer", 0.2)
		pose(K.fall, "sitDown")
		pose(K.up, "phxUp", 0.2)
		pose(K.ear - 0.12, "phxEar", 0.24)
	end
	pose(K.fold, "phxHug", 0.32)
	pose(K.burst, "phxBlown", 0.1)
	pose(K.burst + 0.42, "phxLow", 0.25)
	pose(K.sneeze + 0.05, "phxFrosted", 0.07)
	pose(K.close + 0.3, "phxMelt", 0.24)
	pose(K.nose + 0.02, "phxNose", 0.16)
	if not w.Short then
		for i, t in K.beats do
			pose(t + 0.02, "phxShoved", 0.09)
			pose(t + 0.22 + 0.08 * i, "phxGale", 0.16)
		end
		local t, i = K.run, 0
		while t < K.grab - 0.26 do
			pose(t, if i % 2 == 0 then "phxRunA" else "phxRunB", if i == 0 then 0.01 else 0.11)
			t += 0.12
			i += 1
		end
		pose(K.grab - 0.24, "phxLeap", 0.12)
		pose(K.grab, "phxHang", 0.1)
		pose(K.ride, "phxRide", 0.01)
	end
	pose(K.toss, "phxFloat", 0.01)
	pose(K.meet - 0.1, "phxTouch", 0.16)
	pose(K.through, "phxStruck", 0.05)
	if not w.Short then
		pose(K.calm - 0.05, "phxEmpty", 0.01)
		pose(K.calm + 0.28, "phxSee", 0.28)
		pose(K.feather - 0.36, "phxOpen", 0.25)
		pose(K.cheek - 0.08, "phxCheek", 0.26)
	end
	for i, name in { "phxRight", "phxLeft", "phxBoth" } do
		pose(K.strokes[i] - 0.22, "phxReady", if w.Short and i == 1 then 0.01 else 0.16)
		pose(K.strokes[i] - 0.02, name, 0.1)
	end
	pose(K.hero - 0.2, "phxFarewell", 0.34)

	------------------------------------------------ pictures
	local function on(p, q) -- a point by the place where he stands on the glacier
		return PLACE + V(p, q[1], q[2])
	end
	local function lifted(a, b) -- a slow way from a to b; the most of it as the third flower lifts him
		return if w.Calm then a:Lerp(b, 0.8) else function()
			local T = w.Film.T
			return w.Space * a:Lerp(b, 0.2 * span(T, K.try, K.strokes[3]) + 0.8 * smooth(span(T, K.strokes[3] - 0.04, K.strokes[3] + 0.36)))
		end
	end
	if not w.Short then
		shot({ At = 0, Cam = { V(3, 2.1, 83.5), V(2.2, 2.7, 84.6) }, Look = { V(-0.2, 2.6, 96), V(-0.1, 3.7, 95) }, Mm = { 30, 36 }, Hand = 0.3, Grade = { Saturation = 0.08, Contrast = 0.08, In = 0.05 } })
		shot({ At = K.wide, Cam = { V(16.5, 3.3, 88), V(14.5, 5.2, 84.5) }, Look = { V(-1, 17.5, 8), V(-1, 24, 4) }, Mm = { 20, 21 }, Hand = 0.15 })
		shot({ At = K.step, Cam = { V(9.2, 14.6, 21.5), V(8, 14.2, 19.6) }, Look = { V(-1, 13.4, 11), V(-0.5, 13.5, 10.4) }, Mm = { 33, 42 }, Soft = 0.2, Hand = 0.2 })
		shot({ At = K.inside, Cam = { V(0.5, 13.1, -2.4), V(0.3, 13.3, -1.4) }, Look = { V(-0.5, 13.5, 13), V(-0.6, 13.4, 13) }, Mm = { 38, 44 }, Hand = 0.2 })
		shot({ At = K.side, Cam = { V(14, 13, 18.4), V(12.6, 13.6, 13.6) }, Look = { V(0, 11.6, 13.4), V(0, 13.9, 11.4) }, Mm = { 32, 45 }, Soft = 0.2, Hand = 0.15 })
	end
	shot({ At = math.max(K.crack, 0), Cam = { V(-12, 11, 38), V(-15, 9.5, 43) }, Look = { V(0, 15.4, 5), V(0, 19, 3) }, Mm = { 30, 24 }, Hand = 0.25 })
	shot({ At = K.chick, Cam = { V(9.5, 12.6, 31), V(7.4, 13, 27.5) }, Look = { V(0, 17, 4), V(-0.4, 14.8, 7) }, Mm = { 32, 38 }, Hand = 0.2, Soft = 0.15 })
	shot({ At = K.close, Cam = { V(21, 14.5, 7), V(18.6, 14.3, 7.6) }, Look = { V(0.5, 14.5, 10), V(0, 14.35, 10.5) }, Mm = { 56, 76 }, Soft = 0.25, Hand = 0.12 }) -- his face at last, the chick's eye beside it
	if not w.Short then
		shot({ At = K.grow, Cam = { V(8, 3.4, 60), V(5, 2.4, 66) }, Look = if w.Calm then V(0, 38, -2) else { V(0, 14.5, 4), V(0, 38, -2) }, Mm = if w.Calm then 18 else { 40, 18 }, Hand = 0.3, Ease = "InOut" })
		shot({ At = K.run, Cam = { V(-9, 3.6, 47), V(-8, 5, 40) }, Look = if w.Calm then V(0, 29, 8) else function()
			local up = smooth(span(w.Film.T, K.grab - 0.05, K.out))
			return (me.Root.Position + UP * 1.5):Lerp(w.grip:Lerp(w.head.Position, 0.25), up)
		end, Mm = if w.Calm then 16 else { 25, 21 }, Hand = 0.35 })
		-- it rises out of the ice, its back to the lens and both wings wide, he a dot at the end of its tail
		shot({ At = K.out, Cam = { V(46, 12, 128), V(42, 15, 121) }, Look = if w.Calm then V(0, 74, 0) else function()
			return w.P(0, 30, 0):Lerp(w.grip:Lerp(w.head.Position, 0.5), 0.86 * smooth(span(w.Film.T, K.out, K.out + 0.7)))
		end, Mm = if w.Calm then 18 else { 24, 21 }, Hand = 0.3 })
		shot({ At = K.ride, Cam = function()
			local u = span(w.Film.T, K.ride, K.toss)
			return glideAt(w, w.Film.T) * V(-27 + u, 13.5 - 0.6 * u, -60 + 6.5 * u)
		end, Look = function()
			local u = span(w.Film.T, K.ride, K.toss)
			return glideAt(w, w.Film.T) * V(0, 6.4 - 0.8 * u, -33 + 2.4 * u) -- the tip of the beak stays in the picture
		end, Mm = { 32, 35 }, Hand = 0.25 })
	end
	shot({ At = K.toss, Cam = { AIR + V(1, 2.4, 26), AIR + V(4.4, 1.5, 17.5) }, Look = { AIR + V(4.2, 1.7, 0), AIR + V(5, 1.6, 0) }, Mm = { 31, 40 }, Hand = 0.15 })
	if not w.Short then
		shot({ At = K.calm, Cam = { on(5.4, { 4.6, 14.5 }), on(3.4, { 4.9, 10.5 }) }, Look = { on(-0.4, { 4.4, 0 }), on(-0.1, { 4.7, 0 }) }, Mm = { 44, 56 }, Soft = 0.3, Hand = 0.12 })
	end
	shot({ At = K.try, Cam = lifted(on(-2, { 2.6, 28 }), on(0.6, { 5, 30.5 })), Look = lifted(on(-0.3, { 6.3, 0 }), on(0, { 13.2, 0 })), Mm = { 27, 25 }, Hand = 0.2 })
	shot({ At = K.hero, Cam = { on(4.9, { 11.8, 24 }), on(5.9, { 13.4, 27.4 }) }, Look = { on(-24.4, { 20, -15.6 }), on(-23.2, { 20.8, -12.6 }) }, Mm = 27, Hand = 0.1, Ease = "Out" }) -- from behind: the back of the wings

	return {
		Length = K.Length, Settle = K.hero + 0.4, Shots = shots, Cues = cues, Pace = 1, Track = track,
		Slow = { { At = K.meet, Speed = 0.2, For = if w.Short then 0.45 else 0.72, In = 0.08, Out = 0.06 } },
		Look = { Sky = tier, Turn = 0, Haze = rgb(190, 214, 250), Cloud = rgb(196, 220, 252), Light = if w.Short then DIM else TUNNEL },
		Start = function() -- behind the cloud, just before the film
			me:Wear(tier) -- only a test needs it: after a purchase he has them already
			me:ShowWings(false)
			me:Mode("idle")
			FX.Air(drift(12, 0.16, 0.8))
		end,
	}
end

------------------------------------------------------------------------------------------------------------ every frame

function X.Step(w, film, dt)
	local T, K, S, me = film.T, w.K, w.Set, w.Me
	local cave = T < K.out
	w.Show(S.cave, cave)
	w.Show(S.glacier, not cave)
	w.Show(S.peaks, not cave and T < K.hero) -- nothing far off in the last picture: the sky behind the bird, and its triangles saved
	for _, b in S.shaft do
		b.Enabled = cave
	end
	S.motes.Enabled = cave
	S.aurora[1].Set(MINT, if cave then 0 else (if T >= K.hero then 0.45 else 0.62) + 0.1 * math.sin(T * 1.3))
	S.aurora[2].Set(LILAC, if cave then 0 else 0.5 + 0.1 * math.sin(T * 1.7 + 1))
	chick(w, T) -- first: a piece of the shell sits on its head, and he looks at it
	egg(w, T)
	phoenix(w, T)
	body(w, T)
	-- the flowers shoot up and open; their stats ride on them
	for i, k in S.flowers do
		local t = T - K.strokes[i]
		w.Show(k.box, t >= 0)
		if t >= 0 then
			local y, s = rise(K, i, T)
			local base = w.Space * CF(PLACE + GROW[i]) * ANG(rad(3 * swing(t - 0.1, 16, 5)), rad(40 * i), rad(3 * swing(t - 0.1, 13, 5))) * CF(0, y, 0)
			put(k.Stem, base, s)
			put(k.GlowHeart, base, s)
			local open = (if i == 3 then 1 else smooth((t - 0.1) / 0.34)) + 0.16 * swing(t - 0.38, 14, 5)
			for _, p in k.petals do
				put(p.e, base * CF(0, 6 * s, 0) * p.turn * ANG(rad(-6 + (p.wide + 6) * open), 0, 0) * CF(0, -6 * s, 0), s)
			end
			w.bloom[i] = w.Space * (PLACE + GROW[i] * 1.22 + V(0, y + (if i == 3 then 23 else 11.6), 0))
		end
	end
	settle()
	-- his new wings are alive: they beat in the bird's own time, and one of them bends round to him
	local on = T >= K.through
	me:ShowWings(on)
	if on then
		local a, b = 7 * math.sin(T * 2.6), 9 * math.sin(T * 2.6 - 0.8)
		local round = if w.Short then 0 else smooth(span(T, K.calm + 0.2, K.feather - 0.4)) * (1 - smooth(span(T, K.feather - 0.2, K.feather + 0.15)))
		local both = stroke(T, K.strokes[3])
		local l, r = stroke(T, K.strokes[2]) + both, stroke(T, K.strokes[1]) + both
		local h = K.hero
		local wave = glide({ { h + 0.76, 0 }, { h + 0.96, 1 }, { h + 1.12, 0.1 }, { h + 1.3, 1 }, { h + 1.66, 0 } }, T) -- the wing on the bird's side answers it
		me:Bend({ a + l + 6 * round + 16 * wave, -56 * round - 12 * wave, b + 0.8 * l + 48 * wave, -64 * round - 26 * wave }, { a + r, 0, b + 0.8 * r, 0 })
	end
	-- his breath, while it is cold
	S.breath.Enabled = T < K.inside and T > K.step and (T - K.step) % 0.7 < 0.3
end

function X.Late(w, film)
	local T, K, S, me = film.T, w.K, w.Set, w.Me
	local back = me.Torso.CFrame * w.old.Attach
	local on = T < K.burst
	w.old:Show(on)
	if on then
		w.old:Pose(back, glide(w.oldKeys, T))
		-- they give all their fire away and are cold stone
		local out = smooth(span(T, K.fold + 0.35, K.crack + 0.5))
		if out ~= w.burnt then
			w.burnt = out
			for _, e in w.old.all do
				e.p.Color = e.color:Lerp(if e.glow then rgb(96, 60, 56) else ASH, out)
				if out >= 1 then
					e.p.Material = Enum.Material.SmoothPlastic
				end
			end
		end
	end
	S.breath.Parent.CFrame = me.Head.CFrame * CF(0, -0.3, -0.75)
	-- the snow the chick has sneezed on him
	local white = T >= K.sneeze + 0.06 and T < (if w.Short then K.out else K.beats[1] + 0.06)
	w.Show(S.cap.box, white)
	if white then
		local s = math.clamp(me.Head.Size.Y / 1.2, 0.8, 1.3)
		put(S.cap.Top, me.Head.CFrame, s)
		put(S.cap.Side, me.Torso.CFrame * CF(0, 1.55, 0), s)
	end
	-- one long feather sails down into his hands and stays with him
	local t = T - (K.feather - 0.95)
	local held = t >= 0 and T < K.hero -- after that his back is turned: he has it before him
	w.Show(S.feather.box, held)
	if held then
		local hand = CF(me.Hand.CFrame * V(0, if me.Hand.Name == "Right Arm" then -1 else -0.25, 0)) * me.Torso.CFrame.Rotation * ANG(rad(-8), 0, -rad(3 + 24 * smooth(span(T, K.try - 0.1, K.try + 0.2)))) * CF(0, -0.3, 0)
		local u = math.clamp(t / 0.95, 0, 1)
		local cf = hand
		if u < 1 then
			local a = t * 5.4
			local p = hand.Position + V((1.9 * math.sin(a) - 1.4) * (1 - u), 8.5 * (1 - u) ^ 1.15, 1.6 * (1 - u))
			cf = (CF(p) * ANG(rad(76), 0, rad(38 * math.cos(a)))):Lerp(hand, smooth((u - 0.78) / 0.22))
		end
		w.quill = cf * V(0, 1.6, 0)
		put(S.feather.Vane, cf, 0.7)
		put(S.feather.GlowDrop, cf, 0.7)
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
	w.big.Model:Destroy()
	w.deck.hide()
end

return X
