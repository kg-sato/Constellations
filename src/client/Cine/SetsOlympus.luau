--!nocheck
-- Cine/SetsOlympus (2026-12-24, docs/SET_FILMS.md "11 Olympian"): "The knighting". A stair of marble over the clouds, giants of stone left and right, the
-- greatest before the sun. The lens never leaves the middle line and everything is mirrored; only he is not. He puts his tie straight and climbs between
-- the giants: their heads turn after him, and sleep when he looks round. Swords cross over him, he trips on the last step. The greatest lays a sword as
-- long as a house on one shoulder, then on the other: each time a raven wing turns to stone, breaks, and a great wing of light stands there. They close on
-- him and are his, and the giants kneel. Two of them light a bowl of fire each, the greatest the sun under his feet: a stat each. Last: on top of the stair,
-- all of them kneeling, the sun above; he bows, cannot hold it any longer and jumps.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local WingsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WingsConfig"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local X = { Slot = "Olympus", Once = true }
local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, rad = Vector3.new, CFrame.new, CFrame.Angles, math.rad
local smooth, span = Sets.Smooth, Sets.Span
local rgb = Color3.fromRGB
local WHITE, UP, PI = Color3.new(1, 1, 1), Vector3.yAxis, math.pi
local GOLD, WARM = rgb(255, 206, 96), rgb(255, 236, 200)
local STONES = { rgb(206, 192, 178), rgb(178, 164, 158), rgb(146, 134, 142) }
local DEAD = rgb(132, 126, 146) -- the raven wings when they are stone
local GLOW = rgb(200, 116, 46) -- neon shows much brighter: this is warm gold on the screen; 226, 150, 52 was lemon, 130, 94, 37 orange

do -- this film's own poses, in degrees
	local function D(x, y, z)
		return V(rad(x), rad(y or 0), rad(z or 0))
	end
	for name, p in {
		olyAwe = { Waist = D(10), Neck = D(28), LArm = D(-8, 0, -14), RArm = D(-8, 0, 14), LElbow = D(10), RElbow = D(10), LLeg = D(4, 0, -5), RLeg = D(-4, 0, 5) },
		olyGulp = { RootDrop = V(0.05), Waist = D(-6), Neck = D(-14), LArm = D(8, 0, 2), RArm = D(8, 0, -2), LElbow = D(16), RElbow = D(16), LLeg = D(6, 0, -3), RLeg = D(6, 0, 3), LKnee = D(-12), RKnee = D(-12) },
		olyTie = { Waist = D(4), Neck = D(4, 0, 6), LArm = D(25, -11, 48), RArm = D(30, 29, -47), LElbow = D(58), RElbow = D(85), LLeg = D(2, 0, -6), RLeg = D(-2, 0, 6) },
		olyWalk = { Waist = D(-10), Neck = D(4), LArm = D(4, 12, 61), RArm = D(32, 26, -39), LElbow = D(53), RElbow = D(54) },
		olyTurnL = { RootDrop = V(0.06), Waist = D(4, 26), Neck = D(4, 26, -6), LArm = D(-24, 0, -34), RArm = D(26, 0, 22), LElbow = D(34), RElbow = D(46), LLeg = D(-10, 0, -8), RLeg = D(20, 0, 8), LKnee = D(-8), RKnee = D(-26) },
		olyTurnR = { RootDrop = V(0.06), Waist = D(4, -26), Neck = D(4, -26, 6), LArm = D(26, 0, -22), RArm = D(-24, 0, 34), LElbow = D(46), RElbow = D(34), LLeg = D(20, 0, -8), RLeg = D(-10, 0, 8), LKnee = D(-26), RKnee = D(-8) },
		olyDuck = { RootDrop = V(0.16), Waist = D(-22), Neck = D(16), LArm = D(74, -39, 18), RArm = D(75, 12, -44), LElbow = D(84), RElbow = D(84) },
		olyTrip = { Root = D(-30), Waist = D(-10), Neck = D(26), LArm = D(82, 0, -44), RArm = D(64, 0, 66), LElbow = D(14), RElbow = D(20), LLeg = D(-26, 0, -6), RLeg = D(58, 0, 8), LKnee = D(-8), RKnee = D(-46) },
		olyWobble = { Root = D(10), Waist = D(12, 0, 6), Neck = D(-10), LArm = D(24, 0, -88), RArm = D(-30, 0, 78), LElbow = D(16), RElbow = D(20), LLeg = D(30, 0, -10), RLeg = D(-14, 0, 10), LKnee = D(-34), RKnee = D(-10) },
		olyNeat = { Waist = D(3), Neck = D(-20), LArm = D(4, -3, 35), RArm = D(4, 4, -35), LElbow = D(47), RElbow = D(47), LLeg = D(0, 0, -4), RLeg = D(0, 0, 4) },
		olyKneel = { Root = D(-6), RootDrop = V(0.55), Waist = D(-10), Neck = D(-14), LArm = D(58, 0, 51), RArm = D(40, 12, -29), LElbow = D(12), RElbow = D(61), LLeg = D(-4, 0, -6), RLeg = D(82, 0, 6), LKnee = D(-96), RKnee = D(-95) },
		olyPeek = { Root = D(-6), RootDrop = V(0.55), Waist = D(-4, 10), Neck = D(10, 34, -6), LArm = D(55, 0, 49), RArm = D(31, 6, -22), LElbow = D(10), RElbow = D(64), LLeg = D(-4, 0, -6), RLeg = D(82, 0, 6), LKnee = D(-96), RKnee = D(-95) },
		olyRise = { RootDrop = V(0.1), Waist = D(12), Neck = D(16), LArm = D(30, 0, -52), RArm = D(30, 0, 52), LElbow = D(34), RElbow = D(34), LLeg = D(12, 0, -9), RLeg = D(-8, 0, 9), LKnee = D(-22), RKnee = D(-10) },
		olyRight = { Waist = D(2, -16, -4), Neck = D(12, -40, 6), LArm = D(4, 0, -16), RArm = D(10, 0, 66), LElbow = D(26), RElbow = D(22), LLeg = D(4, 0, -8), RLeg = D(-6, 0, 8), RKnee = D(-6) },
		olyLeft = { Waist = D(-2, 20, 4), Neck = D(12, 42, -6), LArm = D(16, 0, -62), RArm = D(12, 33, -47), LElbow = D(34), RElbow = D(101), LLeg = D(-6, 0, -8), RLeg = D(4, 0, 8), LKnee = D(-6) },
		olyHeave = { RootDrop = V(0.2), Waist = D(-14), Neck = D(8), LArm = D(-34, 0, -30), RArm = D(-34, 0, 30), LElbow = D(40), RElbow = D(40), LLeg = D(40, 0, -9), RLeg = D(40, 0, 9), LKnee = D(-72), RKnee = D(-72) },
		olyLift = { Waist = D(14), Neck = D(16), LArm = D(20, 0, -64), RArm = D(20, 0, 64), LElbow = D(22), RElbow = D(22), LLeg = D(-10, 0, -8), RLeg = D(8, 0, 8), LKnee = D(-26), RKnee = D(-40) },
		olyBow = { Waist = D(-40), Neck = D(-14), LArm = D(-26, 0, -34), RArm = D(39, 3, -66), LElbow = D(18), RElbow = D(34), LLeg = D(12, 0, -5), RLeg = D(-14, 0, 5), LKnee = D(-10), RKnee = D(-6) },
		olyProud = { Waist = D(9), Neck = D(4), LArm = D(-12, 0, -34), RArm = D(-12, 0, 34), LElbow = D(26), RElbow = D(26), LLeg = D(2, 0, -8), RLeg = D(-2, 0, 8) },
	} do
		BodyPose.POSES[name] = p
	end
end
local AWE = { JawDrop = 0.6, LeftEyeUpperLidRaiser = 1, RightEyeUpperLidRaiser = 1, LeftOuterBrowRaiser = 1, RightOuterBrowRaiser = 1 }
local SHY = { LeftLipStretcher = 0.8, RightLipStretcher = 0.8, LeftInnerBrowRaiser = 1, RightInnerBrowRaiser = 1 }
local JOY = { JawDrop = 0.4, LeftLipCornerPuller = 1, RightLipCornerPuller = 1, LeftCheekRaiser = 0.6, RightCheekRaiser = 0.6 }
local MOOD = { olyAwe = AWE, olyTurnL = AWE, olyTurnR = AWE, olyTrip = AWE, olyWobble = AWE, olyRise = AWE, olyGulp = SHY, olyTie = SHY, olyWalk = SHY, olyDuck = SHY, olyNeat = SHY,
	olyKneel = { LeftEyeClosed = 1, RightEyeClosed = 1, LeftLipStretcher = 0.6, RightLipStretcher = 0.6 }, olyPeek = { RightEyeClosed = 1, LeftEyeUpperLidRaiser = 1, LeftOuterBrowRaiser = 1, JawDrop = 0.3 },
	olyRight = JOY, olyLeft = JOY, olyHeave = JOY, olyLift = JOY, olyProud = JOY, heelClick = JOY }

-- key times in scene seconds: both cuts share all that follows from them. What the short cut leaves out lies before 0
local WHOLE = { face = 2.2, climb = 3.45, arch = 5.5, edge = 6.85, trip = 7.32, king = 8.12, front = 9.65, t1 = 10.35, back = 11.7, t2 = 12.1, open = 12.65, slow = 0.95, s = { 13.75, 14.95, 16.1 }, stats = { 14.15, 15.3, 16.55 }, last = 17.4, hero = 17.7, Length = 20.5 }
local SHORT = { face = -10, climb = -9, arch = -7, edge = -5.5, trip = -5, king = -1.5, front = 0, t1 = 1, back = 2.05, t2 = 2.4, open = 2.9, slow = 0.45, stats = { 4.25, 4.85, 5.45 }, last = 3.95, hero = 5.95, Length = 7.3 }

-- the giants (set space): three pairs that look at each other over the stair, and the greatest at its end
local ROWS = { { -20, 5, "A" }, { 18, 5, "B" }, { 56, -4.4, "A" } }
local ROW = { waist = 21, neck = 16, arm = V(9.8, 13.2, 0), long = 9.6, high = 1.6, low = -2 }
local GREAT = { waist = 0, neck = 39, arm = V(18.4, 33, 0), long = 18, high = 2.6, low = -4.6 }
local KING = CF(0, -1, -60) * ANG(0, PI, 0)
local BOWL = V(10.5, 0.2, -3)
local REST, ARCH, KNEEL = CF(0, 29.5, -9.5) * ANG(PI, 0, 0), CF(0.9, 33, -13) * ANG(-rad(52), 0, 0), CF(0, 29.5, -11.5) * ANG(PI, 0, 0) -- a sword as its giant holds it: on its point, over the stair, on one knee
local CANE = CF(0, 0, -9.5) * ANG(-rad(20), 0, 0) * CF(0, 29.5, 0) * ANG(PI, 0, 0) -- leaning on it like on a cane, to look at him from near
-- the cards: over the fires and between them, then round him in the last picture
local GIFTS = { UDim2.fromScale(0.17, 0.23), UDim2.fromScale(0.83, 0.23), UDim2.fromScale(0.5, 0.2) }
local CARDS = { UDim2.fromScale(0.17, 0.62), UDim2.fromScale(0.83, 0.62), UDim2.fromScale(0.5, 0.82) }

-- the light: he before the lit clouds, the giants with the sun behind them, and under the greatest's shadow
local FRONT = { Brightness = 1.15, ExposureCompensation = -0.02, Ambient = rgb(88, 78, 104), OutdoorAmbient = rgb(118, 102, 126) }
local BACK = { Brightness = 1.9, ExposureCompensation = 0, Ambient = rgb(98, 84, 110), OutdoorAmbient = rgb(140, 120, 142) }
local SHADE = { Brightness = 1.15, ExposureCompensation = -0.06, Ambient = rgb(90, 82, 112), OutdoorAmbient = rgb(124, 110, 142) }
local ABOVE = { Brightness = 0.85, ExposureCompensation = -0.1, Ambient = rgb(84, 74, 100), OutdoorAmbient = rgb(112, 98, 122) } -- his white wings with the sun full on them
local LAST = { Brightness = 1.7, ExposureCompensation = -0.08, Ambient = rgb(92, 80, 106), OutdoorAmbient = rgb(130, 112, 134) }
local GRADE = { Tint = WHITE, Contrast = 0.1, Saturation = 0.06, In = 0.1 }
local LATITUDE = -34.5 -- at noon the sun then stands where the painted one is: at the end of the middle line, 32 degrees high

local function over(u) -- arrives, goes past it a little, comes back
	u -= 1
	return 1 + 2.2 * u * u * u + 1.2 * u * u
end
local function gentle(u)
	return 1 - (1 - u) ^ 3
end
-- the ground under his feet; soft = the slope of the stair, for the lens
local function ground(z, soft)
	if z < 26 then
		return if z < 15 then 0.3 else 0.27
	end
	local s = (z - 26) / 2.2
	local n = math.floor(s)
	return math.max(-22.2, 0.18 - 0.7 * (if soft then s else n + smooth(span(s - n, 0, 0.45))))
end
-- the values between two keys of a list { { second, a, b, ... }, ... }
local function keyed(list, T)
	local i = 1
	while i < #list - 1 and T >= list[i + 1][1] do
		i += 1
	end
	local a, b = list[i], list[i + 1]
	return a, b, smooth(span(T, a[1], b[1]))
end
local function bent(list, T)
	local a, b, u = keyed(list, T)
	return a[2] + (b[2] - a[2]) * u, a[3] + (b[3] - a[3]) * u, a[4] + (b[4] - a[4]) * u, a[5] + (b[5] - a[5]) * u
end
-- a sword by its point and the way to its grip; its blade lies flat along `side`
local function blade(tip, grip, long, side)
	local y = (tip - grip).Unit
	local x = (side - y * y:Dot(side)).Unit
	return CFrame.fromMatrix(tip - y * long, x, y, x:Cross(y))
end

------------------------------------------------------------------------------------------------------------ giants of many pieces

local batch = { parts = {}, cfs = {} }
local function piece(m)
	local q, at = { m = m }, m:GetPivot()
	for _, p in Sets.Parts(m) do
		table.insert(q, { p = p, rel = at:ToObjectSpace(p.CFrame) })
	end
	return q
end
local function put(q, cf)
	for _, e in ipairs(q) do
		table.insert(batch.parts, e.p)
		table.insert(batch.cfs, cf * e.rel)
	end
end
local function giant(w, cfg, at, names)
	local g = { cfg = cfg, at = at, up = {}, fore = {} }
	local function get(name)
		return piece(w.Prop(name, CF(0, -200, 0)))
	end
	g.robe = names.Robe and get(names.Robe)
	g.torso, g.head, g.sword = get(names.Torso), get(names.Head), get(names.Sword)
	for s = -1, 1, 2 do
		g.up[s], g.fore[s] = get(names.Upper), get(names.Fore)
	end
	g.eyes, g.lids = Sets.Parts(g.head.m, "Eyes"), Sets.Parts(g.head.m, "Lids")
	return g
end
-- p: sink (studs), lean, twist, yaw, nod (degrees), awake, sword (set space): both hands go to its grip, slide = how far along it
local function pose(w, g, p)
	local c, space = g.cfg, w.Space
	local body = g.at * CF(0, c.waist - p.sink, 0) * ANG(0, rad(p.twist or 0), 0) * ANG(-rad(p.lean), 0, 0)
	if g.robe then
		put(g.robe, space * g.at * CF(0, -p.sink, 0))
	end
	put(g.torso, space * body)
	put(g.head, space * body * CF(0, c.neck, 0) * ANG(0, rad(p.yaw or 0), 0) * ANG(rad(p.nod), 0, 0))
	put(g.sword, space * p.sword)
	for s = -1, 1, 2 do
		local from, to = body * (c.arm * V(s, 1, 1)), p.sword * V(0, (if (s > 0) ~= (g.side == 1) then c.high else c.low) + (p.slide or 0), 0)
		local way = to - from
		local n, u = math.min(way.Magnitude, 2 * c.long - 0.02), way.Unit
		local out = body:VectorToWorldSpace(V(s, -0.55, 0.35))
		out = (out - u * out:Dot(u)).Unit
		local elbow = from + u * (n / 2) + out * math.sqrt(c.long * c.long - n * n / 4)
		to = from + u * n
		local up = (from - elbow).Unit
		local x = up:Cross(-out).Unit
		put(g.up[s], space * CFrame.fromMatrix(from, x, up, x:Cross(up)))
		up, x = (elbow - to).Unit, p.sword.UpVector
		x = (x - up * up:Dot(x)).Unit
		put(g.fore[s], space * CFrame.fromMatrix(elbow, x, up, x:Cross(up)))
	end
	if g.awake ~= p.awake then
		g.awake = p.awake
		for _, e in g.eyes do
			e.Transparency = if p.awake then 0 else 1
		end
		for _, e in g.lids do
			e.Transparency = if p.awake then 1 else 0
		end
	end
end

function X.Build(w)
	local S = { rows = {}, coal = {}, fire = {}, lamp = {}, rays = {} }
	local floor, stair = w.Prop("OlympusFloor", CF()), w.Prop("OlympusStair", CF(0, 0, 26))
	S.sun, S.rails = Sets.Parts(floor, "GlowSun")[1], {}
	S.sun.Color = GLOW
	for i = 1, 6 do
		S.rails[i] = Sets.Parts(stair, "GlowRail" .. (i - 1))[1]
		S.rails[i].Color = GLOW
	end
	w.Sea(-29, 3, WHITE)
	for s = -1, 1, 2 do
		local turn = ANG(0, if s < 0 then 0 else PI, 0)
		for _, z in { -39, -1, 37, 75 } do
			w.Prop("OlympusColumn", CF(47 * s, 60, z))
		end
		for _, z in { -26, 21, 68 } do
			w.Prop("OlympusBeam", CF(47 * s, 60, z) * turn)
		end
		w.Prop("OlympusDoor", CF(44 * s, -16, -125) * ANG(0, -rad(14) * s, 0))
		for _, q in { { "Bank", 100, -24, 70, 1.1, 90 }, { "Bank", 150, -10, -60, 1.8, 90 }, { "Tower1", 330, 40, 250, 1.2 }, { "Tower2", 300, 30, -330, 1.3 }, { "Puff1", 78, -24, 112, 2.2 }, { "Puff1", 66, -12, -64, 2.6 },
			{ "Puff2", 26, -15, -84, 2.6 }, { "Puff2", 58, -28, 150, 2 } } do
			w.Cloud(q[1], CF(q[2] * s, q[3], q[4]) * (if q[6] then ANG(0, rad(q[6]) * s, 0) else turn), q[5])
		end
		local at = V(BOWL.X * s, BOWL.Y, BOWL.Z)
		S.coal[s] = Sets.Parts(w.Prop("OlympusBowl", CF(at)), "GlowCoal")[1]
		S.coal[s].Color = rgb(130, 59, 20)
		S.fire[s] = w.Emitter(CF(at + V(0, 4.6, 0)), V(3, 0.4, 3), { tex = TX.flame, book = "loop", rate = 22, life = NumberRange.new(0.4, 0.75), size = FXKit.seqT({ 0, 2, 0.3, 4.4, 1, 0.8 }), alpha = FXKit.fade(0, 0.1, 0.6), rot = NumberRange.new(-10, 10),
			color = FXKit.cs(rgb(255, 206, 104), rgb(250, 134, 40), rgb(206, 60, 28)), light = 0.3, influence = 0, speed = NumberRange.new(6, 11), spread = Vector2.new(9, 9), orient = Enum.ParticleOrientation.FacingCameraWorldUp })
		S.lamp[s] = w.Light(30)
		S.lamp[s].Parent.Position, S.lamp[s].Color = w.Space * (at + V(-1.5 * s, 7, 2)), rgb(255, 178, 92)
		for i, q in { { 46, 6, -6 }, { 26, 2, 34 } } do -- the sun's rays, over the greatest's shoulders and down the hall
			local n = (s + 1) / 2 * 2 + i
			S.rays[n] = w.Flow({ From = V(9 * s, 70, -92), To = V(q[1] * s, q[2], q[3]), W0 = 9, W1 = 24, Speed = 0.04, Tile = 120, Alpha = 0.76, Fade = 1, Tex = TX.godray })
			S.rays[n].Color = ColorSequence.new(rgb(255, 224, 164))
		end
		for i, q in ROWS do
			local at2 = CF(25 * s, q[2], q[1]) * ANG(0, PI / 2 * s, 0)
			w.Prop("OlympusPlinth", at2)
			local g = giant(w, ROW, at2, { Robe = "OlympusRobe" .. q[3], Torso = "OlympusTorso" .. q[3], Head = "OlympusHead" .. q[3], Upper = "OlympusUpper", Fore = "OlympusFore", Sword = "OlympusSword" })
			g.i, g.side, g.z, g.rest, g.cane, g.arch, g.knee = i, s, q[1], at2 * REST, at2 * CANE, at2 * ARCH, at2 * KNEEL
			g.bowl = blade(at + V(0, 4.9, 0), V(18.5 * s, 26, -12), 29, at2.RightVector)
			table.insert(S.rows, g)
		end
	end
	S.king = giant(w, GREAT, KING, { Torso = "OlympusKingTorso", Head = "OlympusKingHead", Upper = "OlympusKingUpper", Fore = "OlympusKingFore", Sword = "OlympusKingSword" })
	S.cracks = {} -- light in the stone wings
	for i = 1, 3 do
		S.cracks[i] = w.Flow({ From = V(-1, 0, 0), To = V(1, 0, 0), W0 = 1.2, Speed = 0, Tile = 7, Alpha = 0, Tex = TX.bolt })
		S.cracks[i].Color, S.cracks[i].LightEmission, S.cracks[i].Enabled = ColorSequence.new(rgb(255, 150, 30)), 0.2, false
	end
	S.key = w.Light(26) -- on his face, when he has the sun behind him. No stronger: these lights burn white wings and gold at once
	S.key.Color = rgb(255, 240, 220)
	return S
end

------------------------------------------------------------------------------------------------------------ the film

function X.Film(w)
	local tier = w.Data.Tier or 11
	local def, old = WingsConfig.List[tier], WingsConfig.List[tier - 1]
	local K, me, FX, S, P = table.clone(if w.Short then SHORT else WHOLE), w.Me, w.FX, w.Set, w.P
	w.K, w.lat, w.amp, w.mask = K, Lighting.GeographicLatitude, 0, {}
	K.b1, K.b2, K.turn = K.t1 + 0.8, K.t2 + 0.3, if K.s then K.s[1] else K.last -- the stone breaks; he looks at the lens from here on
	w.old, w.stone = Sets.Wings(old.Tier, w.Folder), Sets.Wings(old.Tier, w.Folder)
	w.light = { [-1] = Sets.Wings(tier, w.Folder), [1] = Sets.Wings(tier, w.Folder) }
	for key, r in { old = w.old, stone = w.stone, l = w.light[-1], r = w.light[1] } do
		for _, e in r.all do
			local on = e
			while on and not on.side do
				on = on.parent
			end
			e.of, e.far = if on then on.side else 0, if on then on.outer else false
			if key == "stone" and e.p:IsA("MeshPart") then
				e.p.TextureID, e.stone = "", Sets.Stone(DEAD)
				if e.stone then
					e.stone.Parent = e.p
				end
			elseif key == "l" or key == "r" then
				e.p.Material, e.p.Color = Enum.Material.Neon, rgb(214, 180, 122)
				e.p.LocalTransparencyModifier = if e.of == (if key == "l" then -1 else 1) then 0 else 1
			end
		end
	end
	w.deck = w.St.cine.WingStats(w.St, tier)
	local shots, cues, track = {}, {}, {}
	local function shot(o)
		if o.At >= 0 then
			table.insert(shots, o)
		end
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
	local function act(t, name, blend)
		table.insert(track, { t, name, blend })
	end
	local function light(t, look, seconds)
		cue(t, { Keep = true, Do = function()
			Sets.Look({ Light = look }, seconds or 0)
		end })
	end
	local function shoulder(side) -- where the point of the sword rests, set space
		return w.Space:PointToObjectSpace(me.Torso.Position) + V(1.6 * side, 1.75, -0.1)
	end

	-- the giants' own times: they wake, lift their swords, kneel
	for _, g in S.rows do
		g.h = nil
		g.wake = ({ K.arch + 0.45, K.arch - 0.35, K.climb - 0.12 })[g.i]
		g.lift = ({ K.arch + 0.55, K.arch + 0.05, K.arch - 0.4 })[g.i]
		g.kneel = K.open + 0.28 + 0.14 * g.i
	end
	local function touch(side, lift)
		return function()
			return blade(shoulder(side) + UP * lift, V(side * 0.6, 33 + 0.6 * lift, -41.5), 52, -Vector3.xAxis)
		end
	end
	local rest, mid, high = KING * CF(0, 24, -14.6) * ANG(PI, 0, 0), KING * CF(0, 42, -19) * ANG(-PI / 2, 0, 0), KING * CF(0, 70, -7)
	w.king = { -- second, sink, lean, nod, sword, his hands' slide along its hilt, how it gets there
		{ K.king + 0.1, 0, 0, 0, rest, 0 }, { K.king + 0.4, 0, 3, -20, rest, 0 }, { K.king + 0.66, 0, 3, -20, rest, 0 }, { K.king + 1, 0, 2, -20, mid, -3 }, { K.king + 1.34, 0, -3, -24, high, -8 }, { K.front - 0.05, 0, -3, -24, high, -8 },
		{ K.t1, 0, 9, -24, touch(-1, 0), 0, gentle }, { K.t1 + 0.4, 0, 9, -24, touch(-1, 0), 0 }, { K.t1 + 0.95, 0, 7, -24, touch(-1, 8), 0 }, { (K.back + K.t2) / 2, 0, 8, -24, touch(0, 7), 0 },
		{ K.t2, 0, 9, -24, touch(1, 0), 0, gentle }, { K.t2 + 0.2, 0, 9, -24, touch(1, 0), 0 }, { K.open, 0, -4, -20, high, -8 }, { K.open + 0.35, 0, -4, -22, high, -8 }, { K.open + 1.05, 10, 16, -26, KING * CF(0, 14, -19) * ANG(PI, 0, 0), 0 } }
	-- his way along the middle line: second, z. Two with one second are a cut
	w.way = { { 0, 100 }, { K.face, 100 }, { K.face, 98 }, { K.climb - 0.2, 98 }, { K.climb, 96.4 }, { K.climb, 45 }, { K.climb + 0.6, 40.4 }, { K.climb + 1.35, 40.4 }, { K.arch, 35.6 }, { K.arch, 42 }, { K.edge, 31.5 }, { K.edge, 33.5 },
		{ K.trip, 27 }, { K.trip + 0.3, 23.4 }, { K.king, 23.4 }, { K.king, 6 }, { K.king + 0.75, 0 }, { K.last, 0 }, { K.last, 18 }, { K.Length, 18 } }
	-- the old wings: close to him, a start, wide for the sword
	local shut, low = { -44, 40, -34, 18 }, { -72, 40, -50, 10 }
	local function fold(t, b)
		return { t, b[1], b[2], b[3], b[4] }
	end
	w.fold = { fold(0, shut), fold(K.climb + 0.6, shut), fold(K.climb + 0.7, { 4, 16, 0, 10 }), fold(K.climb + 1.4, shut), fold(K.arch, shut), fold(K.arch, low), fold(K.edge, low), fold(K.edge, shut), fold(K.trip, shut), fold(K.trip + 0.08, { 34, 0, 24, 0 }), fold(K.trip + 0.45, { 8, 10, 4, 6 }),
		fold(K.king, shut), fold(K.front, shut), fold(K.front, { 12, 0, 8, 0 }), fold(K.t1, { 12, 0, 8, 0 }), fold(K.t1 + 0.1, { 22, 0, 14, 0 }), fold(K.t1 + 0.4, { 14, 0, 9, 0 }), fold(K.Length, { 14, 0, 9, 0 }) }
	-- his new ones: out of the great wings' beat, then the right one, the left one, both
	w.spread = { fold(K.open, { 66, 12, 34, 10 }), fold(K.open + 0.16, { 4, -10, -10, -6 }), fold(K.open + 0.6, { 14, 0, 8, 0 }), fold(K.last, { 14, 0, 8, 0 }), fold(K.last, { 0, -4, -4, -4 }), fold(K.Length, { 0, -4, -4, -4 }) }
	if K.s then
		w.spread = { w.spread[1], w.spread[2], w.spread[3], fold(K.s[3], { 14, 0, 8, 0 }), fold(K.stats[3] - 0.12, { 52, 0, 26, 0 }), fold(K.stats[3] + 0.12, { -34, 0, -16, 0 }), fold(K.stats[3] + 0.6, { 18, 0, 10, 0 }), fold(K.last, { 14, 0, 8, 0 }), fold(K.last, { 0, -4, -4, -4 }), fold(K.Length, { 0, -4, -4, -4 }) }
	end

	------------------------------------------------ what is heard and what happens on it
	sound(0, "BedOlympus")
	sound(0, "CueOlympus", { Land = K.open })
	sound(if w.Short then -1 else 0.35, "TrumpetCall", { Volume = 0.8 })
	sound(K.face + 0.02, "BreathIn", { Volume = 0.7 })
	sound(K.face + 0.42, "ClothRush", { Volume = 0.5 })
	for i = 1, #w.way - 1 do -- his steps, a soft drum under every second one
		local a, b = w.way[i], w.way[i + 1]
		local n = math.floor(math.abs(b[2] - a[2]) / 2.2)
		for j = 1, if b[1] > a[1] and n < 9 then n else 0 do
			local t = a[1] + (b[1] - a[1]) * j / n
			sound(t, "BodyThud", { Volume = 0.16, Pitch = 1.7 })
			if j % 2 == 1 then
				sound(t, "HitSub", { Volume = 0.35 })
			end
		end
	end
	local function heads(t, volume, pitch, i) -- stone on stone; a little dust from their necks
		cue(t, { Sfx = "StoneTurn", Opts = { Volume = volume, Pitch = pitch, For = 0.7 }, Do = function()
			for _, s in { -1, 1 } do
				local q = ROWS[i]
				FX.Dust({ At = P(22 * s, q[2] + 37, q[1]), N = 5, R = 3, Out = 3, S0 = 1.2, S1 = 4, Life = 1, Color = STONES[1], Alpha = 0.55, Rise = -5 })
			end
		end })
	end
	heads(K.climb + 0.08, 0.9, 1, 3)
	sound(K.climb + 0.5, "StoneTurn", { Volume = 0.8, Pitch = 1.7, For = 0.25 })
	sound(K.climb + 0.64, "Heartbeat", { Volume = 0.7 })
	heads(K.climb + 1.4, 0.8, 1.1, 3)
	for _, t in { K.arch + 0.05, K.arch + 0.55 } do -- a pair of swords meets over his head
		sound(t, "StoneTurn", { Volume = 0.6, Pitch = 1.2, For = 0.5 })
		cue(t + 0.34, { Sfx = "HitMetal", Opts = { Volume = 0.55, Pitch = 1.1 }, Shake = { 0.5, 0.25 }, Do = function()
			FX.Burst("OlyCross", function() return FXKit.layers(R.embers(12, 26), R.twinkles(5)) end, CF(P(0, 43, if t < K.arch + 0.3 then 18 else -20)), GOLD, 1.4)
		end })
	end
	cue(K.trip, { Sfx = "BodyThud", Opts = { Volume = 0.6, Pitch = 1.2 }, Shake = { 0.35, 0.2 } })
	sound(K.trip + 0.04, "WingFlap", { Volume = 0.7 })
	sound(K.trip + 0.62, "ClothRush", { Volume = 0.4 })
	-- the greatest wakes, and lifts his sword over us into the sun
	cue(K.king + 0.1, { Sfx = "StoneTurn", Opts = { Pitch = 0.7 }, Shake = { 0.8, 1 } })
	sound(K.king + 0.64, "WhooshLow")
	cue(K.king + 1.34, { Sfx = "CrystalRing", Do = function()
		FX.Burst("OlyGlint", function() return FXKit.layers(R.twinkles(10), R.embers(12, 30)) end, w.Space * high * CF(0, 18, 0), GOLD, 3)
	end })
	sound(K.king + 0.98, "BodyThud", { Volume = 0.4, Pitch = 1.3 }) -- his knee
	-- a held breath; the sword on his shoulder; the raven wing turns to stone, light in its cracks, it breaks
	for n, side in { -1, 1 } do
		local t, b = if n == 1 then K.t1 else K.t2, if n == 1 then K.b1 else K.b2
		sound(t - 0.3, "Hush", { For = 0.3, To = 0.08 })
		cue(t, { Sfx = "SwordTouch", Opts = { Pitch = if n == 1 then 1 else 1.12 }, Do = function()
			local at = w.Space * shoulder(side)
			FX.Ring({ At = at, R0 = 0.8, R1 = 15, Sec = 0.6, H = 0.9, Color = GOLD, Floor = false })
			FX.Burst("OlyTouch", function() return FXKit.layers(R.twinkles(12), R.embers(10, 16)) end, CF(at), GOLD, 0.8)
		end })
		cue(t + (if n == 1 then 0.46 else 0.14), { Sfx = "MarbleCrack", Opts = { Pitch = if n == 1 then 1 else 1.1 }, Shake = { 0.4, 0.3 } })
		cue(b, { Sfx = "HitMagic", Opts = { Volume = 0.7 }, Shake = { 1.1, 0.3 }, Do = function()
			local at = me.Torso.Position + V(4.4 * side, 2, 0.8)
			if n == 1 then
				w.Flash(WARM, 0.18)
			end
			FX.Chunks({ At = at, N = if n == 1 then 24 else 16, R = 2.6, Dir = V(side, 0.7, 0), Spread = 1, Speed = 34, Size = { 0.4, 1.3 }, Life = 1.3, G = 70, Colors = STONES })
			FX.Dust({ At = at, N = if n == 1 then 9 else 4, R = 1.5, Out = 14, S0 = 1.2, S1 = 4, Life = if n == 1 then 0.8 else 0.5, Color = STONES[1], Alpha = 0.6, Dir = V(side, 0.3, 0.6), Spread = 0.7 })
			FX.Burst("OlyBreak", function() return FXKit.layers(R.embers(26, 46), R.twinkles(14)) end, CF(at), GOLD, 1.2)
		end })
	end
	-- the great wings close on him: his
	sound(K.open - 0.24, "WhooshFast")
	cue(K.open, { Sfx = "WingUnfurl", Shake = { 2, 0.6 }, Do = function()
		w.Flash(WARM, 0.24)
		w.St.punch(70, 0.25)
		local at = me.Torso.Position
		FX.Ring({ At = P(0, 0.4, 0), R0 = 5, R1 = 120, Sec = 0.9, H = 9, Color = GOLD, Stones = STONES })
		FX.Burst("OlyOpen", function() return FXKit.layers(R.embers(40, 74), R.twinkles(22), Sets.Core(9, 8), Sets.Flutter(TX.feather, 14, 1.5, 40, WHITE, 4)) end, CF(at), GOLD, 1.5)
		FX.Dust({ At = P(0, 0.4, 0), N = 14, R = 13, Out = 60, S0 = 1.6, S1 = 7, Life = 1, Color = STONES[1], Alpha = 0.62, Rise = 1, Clear = Vector3.zAxis })
	end })
	sound(K.open, "ChoirHit")
	cue(K.stats[3], { Keep = true, Do = function() -- leaves of gold in the air for the last picture; earlier they would pass before his face
		FX.Air({ tex = TX.petal, rate = 22, life = NumberRange.new(3.6, 5.4), size = FXKit.seq({ 0.9 }, 0.3), alpha = FXKit.fade(0, 0.12, 0.75), color = FXKit.cs(rgb(255, 222, 120), rgb(240, 176, 60)), light = 0.15, influence = 0,
			speed = NumberRange.new(0.5, 2), spread = Vector2.new(180, 180), accel = V(0, -1.6, 0), spin = NumberRange.new(-90, 90), Box = V(80, 46, 70) })
	end })
	sound(K.open + 0.45, "SparkleRise")
	sound(K.open + 0.4, "StoneTurn", { Pitch = 0.8 })
	for i = 1, 3 do -- pair after pair goes down on its knee
		cue(K.open + 0.74 + 0.14 * i, { Sfx = "HitBoom", Opts = { Volume = 0.45, Pitch = 0.9 + 0.08 * i }, Shake = { 0.8, 0.3 }, Do = function()
			for _, s in { -1, 1 } do
				local q = ROWS[i]
				FX.Dust({ At = P(15 * s, q[2] + 0.4, q[1]), N = 8, R = 4, Out = 14, S0 = 1.6, S1 = 6, Life = 1.1, Color = STONES[1], Alpha = 0.55, Rise = 1 })
			end
		end })
	end
	-- three gifts: a fire from the left, a fire from the right, the sun in the floor from the greatest
	for i, t in K.stats do
		sound(t - 0.3, if i < 3 then "WhooshFast" else "WhooshBig", { Volume = 0.6 })
		cue(t, { Sfx = "TrumpetCall", Opts = { Pitch = ({ 1, 1.26, 1.5 })[i] }, Shake = if i < 3 then { 0.3, 0.2 } else { 1.2, 0.4 }, Do = function()
			if i < 3 then
				FX.Burst("OlyFire", function() return FXKit.layers(R.embers(26, 34), R.twinkles(8)) end, CF(P(BOWL.X * (2 * i - 3), 5.4, BOWL.Z)), rgb(255, 170, 70), 1)
			else
				FX.Ring({ At = me.Feet.Position * V(1, 0, 1) + UP * P(0, 0.5, 0).Y, R0 = 3, R1 = 44, Sec = 0.7, H = 4, Color = GOLD })
			end
			w.deck.enter(i, if K.s then GIFTS[i] else CARDS[i], if i == 1 then "Left" elseif i == 2 then "Right" elseif K.s then "Top" else "Bottom", 0.4, 0)
			w.deck.count(i, 0.6)
		end })
		sound(t, if i < 3 then "FireBowl" else "HitMagic")
	end
	if K.s then
		sound(K.stats[3] - 0.05, "WingFlapBig")
	end
	cue(if K.s then K.last else -1, { Do = function()
		for i, c in w.deck.cards do
			c.holder.Position = CARDS[i]
		end
	end })
	cue(K.hero, { Keep = true, Sfx = "ChoirSwell", Do = function(film) -- the name; a skip comes here (then film.T is past it)
		w.St.cine.Title({ Line1 = string.upper(def.Name), Paint = "gold" })
		if film.T > K.hero + 0.3 then
			w.deck.final()
			for i, c in w.deck.cards do
				c.holder.Position, c.holder.Rotation = CARDS[i], 0
			end
		end
	end })
	sound(K.last + 0.75, "ClothRush", { Volume = 0.4 })
	sound(K.last + 1.95, "WingFlap", { Volume = 0.7 })

	------------------------------------------------ the lens: always at x = 0
	local function up(z, y)
		return V(0, ground(z, true) + y, z)
	end
	shot({ At = if w.Short then -1 else 0, Cam = { V(0, -14.4, 114), V(0, -8, 126), V(0, 7, 158) }, Look = { V(0, -17, 80), V(0, -19, 50), V(0, -8, 10) }, Mm = { 26, 22 }, Ease = "InOut", Grade = GRADE })
	shot({ At = K.face, Cam = { V(0, -17.6, 88), V(0, -17.6, 88.6) }, Look = V(0, -17.9, 98), Mm = 37 })
	shot({ At = K.climb, Cam = { V(0, 12, -4), V(0, 12, -8) }, Look = V(0, 15.2, 46), Mm = 19 })
	shot({ At = K.arch, Cam = { up(59, 4), up(48, 4.4) }, Look = { up(32, 16.6), up(21, 11.6) }, Mm = 20, Ease = "Linear" })
	shot({ At = K.edge, Cam = { V(0, 2.2, 13), V(0, 2.6, 10.6) }, Look = { V(0, 2.4, 27), V(0, 4, 23) }, Mm = { 28, 32 } })
	shot({ At = K.king, Cam = { V(0, 2.6, 26), V(0, 1.4, 24) }, Look = { V(0, 18, -30), V(0, 28.6, -30) }, Mm = { 20, 18 } })
	shot({ At = K.front, Cam = { V(0, 3.2, -12.2), V(0, 3.4, -13.4) }, Look = { V(0, 3.8, 0), V(0, 5.3, 0) }, Mm = { 34, 26 }, Ease = "InOut", Grade = GRADE })
	shot({ At = K.back, Cam = { V(0, 3.4, 21), V(0, 4, 24), V(0, 4.4, 32) }, Look = { V(0, 14, -30), V(0, 15, -30), V(0, 13, -30) }, Mm = 20 })
	if K.s then
		shot({ At = K.s[1], Cam = { V(0, 2.4, 21), V(0, 3.8, 14.6) }, Look = { V(0, 6.6, 0), V(0, 6.6, 0) }, Mm = 28 }) -- his face, and a wing on each side of it
		shot({ At = K.s[3], Cam = { V(0, 11.6, -19), V(0, 16.4, -26) }, Look = { V(0, 4.6, 6), V(0, 5.4, 8) }, Mm = 26 })
	end
	shot({ At = K.last, Cam = { V(0, 1.6, 41), V(0, -2, 56), V(0, -4, 67) }, Look = { V(0, 5, 18), V(0, 8, 18), V(0, 8.6, 18) }, Mm = { 26, 28 }, Ease = "Out" })
	light(K.face, FRONT)
	light(K.arch, BACK)
	light(K.edge, FRONT)
	light(K.king, BACK)
	light(K.king + 0.4, SHADE, 0.5)
	light(K.front, FRONT)
	light(K.back, SHADE)
	if K.s then
		light(K.s[3], ABOVE)
	end
	light(K.last, LAST)

	------------------------------------------------ what he does
	act(0, if w.Short then "olyKneel" else "olyAwe", 0.01)
	if not w.Short then
		act(1.5, "olyGulp", 0.3)
		act(K.face + 0.3, "olyTie", 0.2)
		act(K.climb - 0.22, "olyWalk", 0.18)
		act(K.climb + 0.62, "olyTurnL", 0.1)
		act(K.climb + 0.98, "olyTurnR", 0.16)
		act(K.climb + 1.34, "olyWalk", 0.14)
		act(K.arch + 0.3, "olyDuck", 0.1)
		act(K.arch + 0.62, "olyWalk", 0.2)
		act(K.arch + 0.82, "olyDuck", 0.1)
		act(K.arch + 1.15, "olyWalk", 0.2)
		act(K.trip, "olyTrip", 0.08)
		act(K.trip + 0.28, "olyWobble", 0.12)
		act(K.trip + 0.56, "olyNeat", 0.16)
		act(K.king, "olyAwe", 0.01)
		act(K.king + 0.86, "olyKneel", 0.24)
	end
	act(K.b1, "olyPeek", 0.16)
	act(K.back, "olyKneel", 0.01)
	act(K.open - 0.04, "olyRise", 0.4)
	if K.s then
		act(K.s[1], "olyRise", 0.01)
		act(K.s[1] + 0.12, "olyRight", 0.35)
		act(K.s[2] - 0.06, "olyLeft", 0.4)
		act(K.s[3], "olyHeave", 0.01)
		act(K.stats[3] - 0.1, "olyLift", 0.16)
		act(K.stats[3] + 0.6, "olyRise", 0.25)
	end
	act(K.last, "olyProud", 0.01)
	act(K.last + 0.7, "olyBow", 0.32)
	act(K.last + 1.45, "olyProud", 0.2)
	act(K.last + 1.78, "heelClick", 0.1)
	return {
		Length = K.Length, Settle = K.hero + 0.4, Shots = shots, Cues = cues, Track = track,
		Slow = { { At = K.open + 0.06, Speed = 0.2, For = K.slow, In = 0.06, Out = 0.1 } },
		Look = { Sky = 11, Turn = 0, Haze = rgb(255, 232, 196), Cloud = rgb(255, 240, 216), Light = { ClockTime = 12, Brightness = BACK.Brightness, ExposureCompensation = BACK.ExposureCompensation, FogEnd = 9000,
			Ambient = BACK.Ambient, OutdoorAmbient = BACK.OutdoorAmbient, AtmosphereDensity = 0.12, AtmosphereColor = rgb(255, 216, 170), AtmosphereDecay = rgb(160, 116, 130) } },
		Start = function()
			me:Wear(tier)
			me:ShowWings(false)
			me:Mode("lie")
			Lighting.GeographicLatitude = LATITUDE
		end,
	}
end

-- one of the six in the rows: it sleeps, wakes and looks after him, holds its sword over the stair, kneels, lights a bowl
local function guard(w, g, T, z)
	local K, i, s = w.K, g.i, g.side
	local wake, knee = smooth(span(T, g.wake, g.wake + 0.3)), smooth(span(T, g.kneel, g.kneel + 0.6))
	local arch = smooth(span(T, g.lift, g.lift + 0.38)) - (if i == 1 then smooth(span(T, K.king - 0.05, K.king + 0.4)) else 0)
	local shy = if i == 3 then smooth(span(T, K.climb + 0.48, K.climb + 0.58)) - smooth(span(T, K.climb + 1.42, K.climb + 1.72)) else 0 -- he looks round: they never moved
	local t = K.stats[if s < 0 then 1 else 2]
	local give = if i == 1 then smooth(span(T, t - 0.45, t - 0.02)) - smooth(span(T, t + 0.35, t + 0.8)) else 0
	local fond = if i == 1 then smooth(span(T, t + 0.35, t + 0.8)) else 0 -- the two who gave look at him from then on
	local turn = math.clamp(math.deg(math.atan2(g.z - z, 25)), -70, 70) * wake * (1 - shy) * (1 - knee * (1 - fond))
	local peek = if i == 3 then wake * (1 - shy) * (1 - arch) else 0 -- behind his back they bend down to him
	local h = wake + 3 * arch + 7 * knee + 11 * give + 17 * shy + 0.13 * turn + 23 * fond + 29 * peek
	if h == g.h then
		return
	end
	g.h = h
	local sword = g.rest:Lerp(g.cane, peek):Lerp(g.arch, arch)
	if knee > 0 then
		sword = sword:Lerp(g.knee, knee)
	end
	if give > 0 then
		sword = sword:Lerp(g.bowl, give)
	end
	pose(w, g, { sink = 11 * knee - 2 * give + 4 * peek, lean = 4 * arch * (1 - knee) + 20 * knee - 4 * give - 12 * fond + 26 * peek, twist = s * (24 * give - 16 * peek), yaw = s * (30 * give - turn), nod = -26 * wake * (1 - shy) + 16 * peek + 14 * fond, awake = wake > 0.4 and shy < 0.5 and (knee < 0.6 or give + fond > 0.3), sword = sword })
end

local function lit(part, on) -- a piece of light in the stone
	if part and part:GetAttribute("On") ~= on then
		part:SetAttribute("On", on)
		part.Transparency = if on then 0 else 1
	end
end

function X.Step(w, film)
	local T, K, S, me = film.T, w.K, w.Set, w.Me
	-- he
	local a, b = 1, nil
	while a < #w.way - 1 and T >= w.way[a + 1][1] do
		a += 1
	end
	a, b = w.way[a], w.way[a + 1]
	local long = math.max(b[1] - a[1], 0.001)
	local z = a[2] + (b[2] - a[2]) * span(T, a[1], b[1])
	local going = if T < b[1] then math.min(1, math.abs(b[2] - a[2]) / long / 5) else 0
	w.amp += (going - w.amp) * 0.3
	local hop = if K.s then span(T, K.stats[3] - 0.06, K.stats[3] + 0.8) else 0
	hop = 10 * hop * (1 - hop)
	me.Feet = w.Space * CF(0, ground(z) + hop + 0.12 * w.amp * math.abs(math.cos(z / 2.2 * PI)), z) * ANG(0, if T >= K.turn then PI else 0, 0)
	me.Grounded = hop <= 0
	local extra = {}
	if w.amp > 0.02 then -- a step of the stair to each foot
		for k, ph in { L = z / 2.2 * PI, R = (z / 2.2 + 1) * PI } do
			extra[k .. "Leg"] = V(rad(16 + 30 * math.sin(ph)) * w.amp, 0, 0)
			extra[k .. "Knee"] = V(-rad(14 + 46 * math.max(0, math.sin(ph + 0.9))) * w.amp, 0, 0)
		end
	end
	for n, t in { K.t1, K.t2 } do -- he feels the weight of the sword
		local dip = smooth(span(T, t, t + 0.06)) - smooth(span(T, t + 0.16, t + 0.5))
		if dip > 0 then
			extra.Waist = V(-0.06 * dip, 0, (if n == 1 then 0.16 else -0.16) * dip)
		end
	end
	me.Extra = extra
	me.Look = if T < K.face then w.P(0, 34, -60) elseif T >= K.king and T < K.king + 0.86 then w.P(0, 50, -50) else nil
	me:ShowWings(T >= K.open)
	if T >= K.open then
		local fi, si, fo, so = bent(w.spread, T)
		local sway = 3 * math.sin((T - K.open) * 2.2)
		local show = if K.s then smooth(span(T, K.s[1] + 0.2, K.s[1] + 0.6)) - smooth(span(T, K.s[2] - 0.1, K.s[2] + 0.2)) else 0 -- the wing he looks at comes forward and moves
		local other = if K.s then smooth(span(T, K.s[2], K.s[2] + 0.4)) - smooth(span(T, K.s[3] - 0.2, K.s[3])) else 0
		local wave = 9 * math.sin((T - K.open) * 6)
		me:Bend({ fi + sway + wave * other, si - 16 * other, fo + sway + 1.4 * wave * other, so - 12 * other }, { fi + sway + wave * show, si - 16 * show, fo + sway + 1.4 * wave * show, so - 12 * show })
	end

	-- the giants
	for _, g in S.rows do
		guard(w, g, T, z)
	end
	local p, q, u = keyed(w.king, T)
	if q[7] then
		u = q[7](span(T, p[1], q[1]))
	end
	local from, to = if type(p[5]) == "function" then p[5]() else p[5], if type(q[5]) == "function" then q[5]() else q[5]
	pose(w, S.king, { sink = p[2] + (q[2] - p[2]) * u, lean = p[3] + (q[3] - p[3]) * u, nod = p[4] + (q[4] - p[4]) * u, slide = p[6] + (q[6] - p[6]) * u, sword = from:Lerp(to, u), awake = T > K.king + 0.12 and T < K.open + 0.75 })
	workspace:BulkMoveTo(batch.parts, batch.cfs, Enum.BulkMoveMode.FireCFrameChanged)
	table.clear(batch.parts)
	table.clear(batch.cfs)

	-- lights: the rails from top to bottom, the bowls, the sun in the floor
	for i, r in S.rails do
		lit(r, T >= K.open + 0.35 + 0.12 * i)
	end
	for i, s in { -1, 1 } do
		local on = T >= K.stats[i]
		lit(S.coal[s], on)
		S.fire[s].Enabled = on
		S.lamp[s].Brightness = if on then 0.2 + 0.05 * math.sin(T * 13 + i) + 0.4 * (1 - span(T, K.stats[i], K.stats[i] + 0.4)) else 0
	end
	lit(S.sun, T >= K.stats[3])
	local rise = 0.08 * math.sin(T * 1.3) - 0.2 * (smooth(span(T, K.open, K.open + 0.15)) - 0.6 * smooth(span(T, K.open + 0.5, K.open + 1.4)))
	local alpha = math.floor((0.76 + rise) * 40) / 40
	if alpha ~= S.alpha then
		S.alpha = alpha
		for _, r in S.rays do
			r.Transparency = NumberSequence.new(alpha, 1)
		end
	end
	S.key.Brightness = if T >= K.turn then 0.35 else 0
	S.key.Parent.Position = (me.Feet * CF(0, 6, -12)).Position
end

function X.Late(w, film) -- after the bodies: what hangs on him
	local T, K, S, me = film.T, w.K, w.Set, w.Me
	local sky = Lighting:FindFirstChild("FilmSky")
	if sky then
		sky.SkyboxOrientation = Vector3.zero -- the painted sun stands at the end of the middle line, and stays there
	end
	local at = me.Torso.CFrame * w.old.Attach
	local early = T < K.b2 + 0.05
	w.old:Show(early)
	w.stone:Show(early and T >= K.t1)
	local fi, si, fo, so = bent(w.fold, T)
	local breath = 2 * math.sin(T * 2)
	if early then
		w.old:Pose(at, fi + breath, si, fo + breath, so)
	end
	if early and T >= K.t1 then
		w.stone:Pose(at, fi + breath, si, fo + breath, so)
		for n, side in { -1, 1 } do
			local t, b = if n == 1 then K.t1 else K.t2, if n == 1 then K.b1 else K.b2
			local quick = if n == 1 then 1 else 0.5
			for _, e in w.old.all do
				if e.of == side or side == 1 and e.of == 0 then
					e.p.LocalTransparencyModifier = if T >= t + (if e.far then 0.34 else 0.12) * quick then 1 else 0
				end
			end
			for _, e in w.stone.all do
				if e.of == side or side == 1 and e.of == 0 then
					e.p.LocalTransparencyModifier = if T >= t + (if e.far then 0.34 else 0.12) * quick and T < b then 0 else 1
					if e.stone and T < b then
						e.stone.Color = DEAD:Lerp(rgb(255, 206, 110), smooth(span(T, b - 0.2 * quick, b)))
					end
				end
			end
		end
	end
	-- the cracks run over the stone from its root to the tips, on the side the lens sees
	local side = if T >= K.t1 + 0.46 and T < K.b1 then -1 elseif T >= K.t2 + 0.12 and T < K.b2 then 1 else nil
	for i, beam in S.cracks do
		beam.Enabled = side ~= nil
		if side then
			local near = if side < 0 then -0.9 else 1.3
			local root = w.Space:PointToObjectSpace(me.Torso.Position) + V(1.2 * side, 0.9, 0.7 + near)
			local tip = root + ({ V(2.2 * side, 4.6, 0), V(4 * side, 2.6, 0), V(2.9 * side, -0.6, 0) })[i]
			local u = if side < 0 then span(T, K.t1 + 0.46, K.t1 + 0.66) else span(T, K.t2 + 0.12, K.t2 + 0.2)
			beam.Attachment0.CFrame, beam.Attachment1.CFrame = CF(root), CF(root:Lerp(tip, math.max(u, 0.05)))
		end
	end
	-- the great wings of light: they shoot out of the breaking stone, wait, and close on him
	for n, s in { -1, 1 } do
		local r, b = w.light[s], if n == 1 then K.b1 else K.b2
		r:Show(T >= b and T < K.open)
		if T >= b and T < K.open then
			local grow, close = over(span(T, b, b + 0.34)), span(T, K.open - 0.22, K.open) ^ 2
			local beat = 3 * math.sin((T - b) * 3)
			r:Pose(at, -34 + 44 * grow + beat + 60 * close, 26 - 26 * grow + 14 * close, -16 + 20 * grow + beat + 26 * close, 14 - 14 * grow, 0.6 + 1.6 * grow - 1.1 * close)
		end
	end
	-- his face, when he has one that moves
	if me.mask and me.Track[me.key] then
		local mood = MOOD[me.Track[me.key][2]] or {}
		for _, list in { AWE, SHY, JOY, MOOD.olyKneel, MOOD.olyPeek } do
			for k in list do
				w.mask[k] = w.mask[k] or 0
			end
		end
		for k, v in w.mask do
			v += ((mood[k] or 0) - v) * 0.2
			w.mask[k], me.mask[k] = v, v
		end
	end
end

function X.Stand(w, char)
	local me, back = w.Me, char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso")
	if me.held then
		me:Vanish(me.held)
	end
	if back then
		w.old:Pose(back.CFrame * w.old.Attach, 12, 0, 6, 0)
	end
	for _, r in { w.stone, w.light[-1], w.light[1] } do
		r:Show(false)
	end
end
function X.Door(w)
	w.Me:ShowWings(false)
	w.old:Pose(w.Me.Torso.CFrame * w.old.Attach, 12, 0, 6, 0)
end

function X.Clean(w)
	if w.lat then
		Lighting.GeographicLatitude = w.lat
	end
	for _, r in { w.old, w.stone, w.light and w.light[-1], w.light and w.light[1] } do
		r.Model:Destroy()
	end
	if w.deck then
		w.deck.hide()
	end
end

return X
