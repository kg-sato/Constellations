--!nocheck
-- Cine/SetsForge (2026-12-21, docs/FILM_PLAN.md row 3): new wings are forged. A hollow mountain hangs over a sea of cloud, three
-- winged stone giants hold the altar on chains, and a hand the size of a tower comes out of the lava and beats this tier's own
-- wings, a wing span of 84 studs, on the anvil: the first blow forges the arms of the wings, the second the outer wings, the
-- third what shines on them. They rise, dive onto his back, open against the light of the fire gate, carry him once round a
-- giant and back, and then he looks at them, left, right and over the shoulder, while the three stats come one by one.
-- Every place and pose follows from the scene second and a table of key times, so the whole film and the short cut (the last
-- blow, the wings, the landing) share all of it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local WingsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WingsConfig"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local Forge = { Slot = "Forge" }

local R, TX = FXKit.recipe, FXKit.T
local V, CF, rad = Vector3.new, CFrame.new, math.rad
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, SOOT = Color3.new(1, 1, 1), Color3.fromRGB(58, 48, 66)
local STONES = { SOOT, Color3.fromRGB(84, 74, 96), Color3.fromRGB(112, 106, 134) }
local ANVIL = V(0, 24, -14) -- the middle of the anvil's face
local STAND, LANDED = V(0, 0, 28), V(0, 24, -8) -- where he waits for the wings, and where he lands with them: on the anvil, before the fire gate
local OPEN = V(0, 66, 8) -- where the wings open: between the lens and the fire gate
local GIANTS = { V(190, -14, -120), V(-190, -14, -120), V(0, -14, 226) }
local RINGS = { V(49, 0, -31), V(-49, 0, -31), V(0, 0, 58) } -- the altar's chain rings, one a giant
-- where fire falls from the mountain's rim into the lake, just before the stepped channels of the model: { degrees, r and y of the lip, r of the foot }
local FALLS = { { -62, 177, 72, 132 }, { -118, 138, 16, 138 }, { -90, 166, 58, 137 }, { 28, 151, 2, 131 }, { 152, 167, 44, 137 }, { 62, 163, 30, 137 }, { 118, 170, 58, 137 }, { -20, 156, 16, 132 }, { 200, 146, 16, 145 } }
local SEA = -352 -- the highest heads of the cloud sea, under the mountain's root
local GIANT_SPAN = 84 -- studs from tip to tip on the anvil
local NOD = {} -- his head's own movement while he admires them

-- the same fire, cooler: yellow goes to red, cyan to blue, and it is darker. For the large faces: as bright as the flames that run over
-- them they were sheets of paper
local function ember(c)
	local h, s = c:ToHSV()
	if h < 0.2 then -- never as far as pure red: that is paint
		h = math.max(h - 0.05, math.min(h, 0.025))
	elseif h < 0.9 then
		h += math.clamp(0.62 - h, -0.085, 0.085)
	end
	return Color3.fromHSV(h, math.clamp(s, 0.72, 0.88), 0.7)
end

-- the last picture: low, close, he stands left of the middle and the three stats right of him
local HERO = { Cam = { LANDED + V(1.5, 2.6, 12.5), LANDED + V(4.4, 3.2, 17.5) }, Look = { LANDED + V(1.5, 4.9, 0), LANDED + V(4.4, 5.8, 0) }, Mm = { 36, 24 } }

-- key times, scene seconds. blows = the hammer meets the anvil
-- 2026-12-23, the owner: "Make forge / wing upgrade scene a little shorter." 26.5 s became 21.2, the short cut 9.7 became 7.7. The time
-- came out of the holds: one shot flies in, one raises the arm and strikes, the second blow and the giant's face are quick looks.
-- What moves still moves as fast as it did, and the wings open as slowly
local WHOLE = { near = 1.85, land = 2.2, burst = 2.6, hand = 2.9, blows = { 4.66, 5.41, 6.2 }, rise = 6.9, slam = 8.24, open = 8.69, snap = 9.05, climb = 9.14, over = 10.14, top = 10.77, touch = 11.65,
	left = 12.07, right = 13.17, power = 14.27, hero = 15.44, Length = 17.34 }
local SHORT = { land = -9, burst = -9, hand = -9, blows = { -9, -8, 0.78 }, rise = 1.3, slam = 2.28, open = 2.65, snap = 3.03, top = 3.08, touch = 3.58, hero = 4.1, Length = 5.92 }

local PACE, PACE_SHORT = { 1.08, 1.19, 1.04, 1.13, 1.19, 1.22, 1.63, 1.2, 1.25, 1.07, 1.08, 1.18, 1.18, 1.22, 1 }, { 1.12, 1.69, 1.2, 1.1, 1.2, 1 }

-- the flights (set space): in from the clouds past the south giant, round the east giant under his wing and over his face, down
local IN = { V(304, 154, 514), V(240, 140, 400), V(172, 118, 300), V(108, 84, 200), V(48, 44, 110), V(10, 18, 56), V(0, 3, 28) }
local ROUND = { OPEN, V(85, 74, 14), V(166, 79, -12), V(219, 57, -51), V(260, 31, -111), V(230, 29, -170), V(165, 55, -167), V(145, 110, -177), V(117, 117, -137), V(106, 140, -92), V(138, 168, -52), V(184, 204, -66), V(206, 236, -124) }
local DOWN = { V(206, 236, -124), V(150, 246, -76), V(74, 168, -14), V(24, 88, 0), V(5, 40, -4), LANDED + V(0, 3, 0) }
local DOWN_SHORT = { OPEN, V(10, 92, 4), V(7, 58, -2), LANDED + V(0, 3, 0) }

do
	local function D(x, y, z)
		return V(rad(x), rad(y or 0), rad(z or 0))
	end
	local P = BodyPose.POSES
	-- thrown up with the new wings opening: chest to the sky, arms wide, legs trailing
	P.forgeOpen = { Waist = D(16), Neck = D(26), LArm = D(-20, 0, -98), RArm = D(-20, 0, 98), LElbow = D(8), RElbow = D(8), LLeg = D(-14, 0, -9), RLeg = D(-24, 0, 7), LKnee = D(-26), RKnee = D(-44) }
	-- the admiring looks: Neck / Waist Y + turns to his left
	P.lookLeftWing = { Waist = D(-4, 22), Neck = D(-14, 48, 8), LArm = D(16, 0, -42), RArm = D(6, 0, 10), LElbow = D(26), RElbow = D(14), LKnee = D(-4), RKnee = D(-4) }
	P.touchWing = { Waist = D(-2, -26), Neck = D(-10, -54, -6), RArm = D(-35, 0, 60), RElbow = D(45), LArm = D(8, 0, -12), LElbow = D(14), LKnee = D(-4), RKnee = D(-4) }
	P.lookOverShoulder = { Waist = D(2, -30), Neck = D(4, -66), LArm = D(10, 0, -42), RArm = D(10, 0, 42), LElbow = D(20), RElbow = D(20), LKnee = D(-6), RKnee = D(-6) }
end

------------------------------------------------------------------------------------------------------------ the set

function Forge.Build(w)
	local S = { groups = {} }
	-- rock = a channel or a wall behind the fire: as lamps these large faces were sheets of one pure colour, so they are dark rock and
	-- the streams that run over them are the fire
	local function rocky(parts)
		for _, p in parts do
			p.Material = Enum.Material.SmoothPlastic
		end
		return parts
	end
	local function lights(model, key, after, rock)
		local parts = Sets.Parts(model, key)
		table.insert(S.groups, { parts = if rock then rocky(parts) else parts, after = after, lit = -1, rock = rock })
	end
	local mountain = w.Prop("ForgeMountain", CF())
	local altar = w.Prop("ForgeAltar", CF())
	S.anvil = w.Prop("ForgeAnvil", CF(0, 0, -14))
	local peak = w.Prop("ForgePeak", CF(0, -14, -330) * CFrame.Angles(0, math.pi, 0))
	S.lake = rocky(Sets.Parts(w.Prop("ForgeLake", CF(0, -86, 0)), "Glow"))
	S.gate = Sets.Parts(peak, "Glow")
	for i = #S.gate, 1, -1 do -- the gate is the plain "_Glow", its channels are numbered
		if S.gate[i].Name:match("%d$") then
			table.remove(S.gate, i)
		end
	end
	rocky(S.gate)
	lights(altar, "Glow1", 0.1)
	lights(altar, "Glow2", 0.22)
	lights(S.anvil, "Glow", 0.34)
	for i = 1, 3 do
		lights(mountain, "Glow" .. i, 0.3 + 0.16 * i, true)
	end
	for i, p in GIANTS do
		local cf = CFrame.lookAt(p, V(0, p.Y, 0))
		local giant = w.Prop("ForgeColossus", cf)
		lights(giant, "Glow", 0.75 + 0.14 * i)
		-- the chain from his fists to the altar: 72 studs a piece
		local from, to = cf * V(0, 106, -52), RINGS[i]
		local d = to - from
		local n = math.max(1, math.round(d.Magnitude / 72))
		local turn = CFrame.lookAlong(V(), d.Unit) * CFrame.Angles(math.pi / 2, 0.07, 0) -- the links hang along -Y, turned a little so that no side lies in one plane with the altar's rings
		for k = 0, n - 1 do
			w.Prop("ForgeChain", CF(from + d * (k / n)) * turn, d.Magnitude / (72 * n))
		end
	end
	for i = 1, 3 do
		lights(peak, "Glow" .. i, 0.9 + 0.14 * i, true)
	end
	S.hand, S.hammer = w.Prop("ForgeHand", CF()), w.Prop("ForgeHammer", CF())
	S.armGlow = Sets.Parts(S.hand, "Glow")
	for _, p in Sets.Parts(S.hammer, "Glow") do
		table.insert(S.armGlow, p)
	end
	-- the mountain hangs free over a sea of cloud. Round it, out of that sea, stand clouds like towers and the forges of other giants
	local function round(az, r, y) -- degrees to the right of the gate, studs from the anvil
		return CF(math.sin(rad(az)) * r, y, -math.cos(rad(az)) * r) * CFrame.Angles(0, -rad(az), 0)
	end
	S.sky = {}
	for i, c in { { -90, 1500, 2 }, { 36, 1950, 2.2 }, { 92, 1650, 2 }, { -152, 1750, 2.2 } } do
		S.sky[i] = w.Cloud(if i % 2 == 0 then "Tower2" else "Tower1", round(c[1], c[2], SEA + 4 + 170.2 * c[3]), c[3])
	end
	w.Drift(S.sky, 0.2)
	S.rest = table.clone(S.sky) -- what stands round the forge once he is in it
	-- and what only a lens above the rim sees: the sea. For the way in, with a tower and another forge at the sides of the picture (the
	-- engine draws nothing much farther than 1600 studs from the lens); for the dive, on the side he turns to
	S.first, S.sea = w.Sea(SEA, 6.3, WHITE, 2, V(-500, 0, 50)), w.Sea(SEA, 6.3, WHITE, 2, V(1390, 0, -895), 1)
	S.first[4]:Destroy() -- nobody looks that way
	S.first[4] = w.Cloud("Tower1", round(-83.6, 867, SEA + 4 + 170.2 * 1.8), 1.8)
	for _, list in { S.first, S.sea } do
		table.move(list, 1, #list, #S.sky + 1, S.sky)
	end
	S.far = {}
	for i, c in { { 27, 1001, 1.1 }, { -60, 1500, 1.4 }, { 60, 1500, 1.4 }, { 172, 1600, 1.6 } } do
		local m = w.Prop("FarForge", round(c[1], c[2], SEA + 62 * c[3]) * CFrame.Angles(0, math.pi, 0), c[3])
		table.move(Sets.Parts(m, "Glow"), 1, 9, #S.far + 1, S.far)
		table.insert(if i == 1 then S.first else S.rest, m)
	end
	-- high over the island: from the floor he climbs and dives before them, not before an even blue
	S.high = { w.Band({ At = V(0, 330, 0), R = 330, H = 190, Cone = 45, Lean = CFrame.Angles(0.06, 0, 0.05), Tex = Sets.CLOUDS, Speed = 24, Glow = 0.2 }), w.Band({ At = V(0, 470, 0), R = 210, H = 150, Cone = 62, Lean = CFrame.Angles(-0.08, 1.3, 0.04), Tex = Sets.CLOUDS, Speed = 16, Glow = 0.2 }) }
	S.curtain = w.Band({ At = V(0, 280, 0), R = 1000, H = 600, Tex = Sets.CURTAIN, Speed = 20, Glow = 1 }) -- light in the wings' colour hangs behind the giants
	-- the melted old wings on the anvil: a heap of chunky blocks that grows with every piece that lands
	S.ingot = {}
	local rng = Random.new(7)
	for i = 1, 14 do
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.Material = if i % 4 == 0 then Enum.Material.SmoothPlastic else Enum.Material.Neon
		p.Name = if i % 4 == 0 then "Crust" else "Melt"
		p.Parent = w.Folder
		local col, row = (i - 1) % 5 - 2, (i - 1) // 5
		S.ingot[i] = { p = p, size = V(6.5, 4.5, 6) * rng:NextNumber(0.85, 1.25), cf = w.Space * CF(ANVIL + V(col * 5.6 + row, 2 + row * 3.4, rng:NextNumber(-2.5, 2.5))) * CFrame.Angles(0, rng:NextNumber(-0.3, 0.3), 0) }
	end
	S.glow, S.face = w.Light(60), w.Light(40) -- the fire of the anvil, and its shine on his face
	-- fire runs from the anvil's foot out through the altar's eight channels, and stands in the gate behind it
	S.flows = {}
	local function licks(size, speed, rate, life)
		return { tex = TX.flame, book = "loop", rate = rate, life = NumberRange.new(life * 0.6, life), size = FXKit.seqT({ 0, size * 0.4, 0.3, size, 1, size * 0.2 }), alpha = FXKit.fade(0.1, 0.15, 0.5), speed = NumberRange.new(speed * 0.45, speed),
			spread = Vector2.new(8, 8), rot = NumberRange.new(-10, 10), orient = Enum.ParticleOrientation.FacingCameraWorldUp }
	end
	for i = 0, 7 do
		local a = rad(22.5 + 45 * i)
		local dir, far = V(math.cos(a), 0, math.sin(a)), 20
		while far < 70 do -- to the altar's rim, an octagon 58 studs out
			local p = dir * (far + 1) - V(0, 0, 14)
			if math.max(math.abs(p.X), math.abs(p.Z)) > 54 or math.abs(p.X) + math.abs(p.Z) > 76 then
				break
			end
			far += 1
		end
		local from, to = dir * 20 + V(0, 0.25, -14), dir * far + V(0, 0.25, -14)
		table.insert(S.flows, { group = i % 2 + 1, wide = 7.5, beam = w.Flow({ From = from, To = to, Side = V(-dir.Z, 0, dir.X), W0 = 7.5, Speed = 0.7, Tile = 24, Alpha = 0.05, Fade = 0.5 }),
			lick = w.Emitter(CF((from + to) / 2) * CFrame.lookAlong(V(), dir), V(2, 0.2, far - 20), licks(3, 9, 7, 0.65)) })
	end
	for i, f in FALLS do
		local out = V(math.cos(rad(f[1])), 0, math.sin(rad(f[1])))
		local lip, foot = out * f[2] + V(0, f[3], 0), out * f[4] - V(0, 86, 0)
		table.insert(S.flows, { group = 4 + (i - 1) % 3, wide = 28, foot = 1.35, beam = w.Flow({ From = lip, To = foot, W0 = 28, Speed = 0.42, Tile = 105, Alpha = 0.05, Fade = 0.2 }) })
		table.insert(S.flows, { group = 4 + (i - 1) % 3, wide = 13, foot = 1.2, core = true, beam = w.Flow({ From = lip + out * 0.5, To = foot + out * 0.5, W0 = 13, Speed = 0.66, Tile = 74, Alpha = 0.3, Fade = 0.6 }) })
	end
	for i, z in { -98, 0, 98 } do -- it runs on over the lake, slowly
		table.insert(S.flows, { wide = 100, foot = 1, beam = w.Flow({ From = V(-150, -84.6, z), To = V(150, -84.6, z), Side = V(0, 0, 1), W0 = 100, Speed = 0.05 + 0.02 * i, Tile = 210, Alpha = 0.5 }) })
	end
	for i, x in { -42, 40, 0 } do
		table.insert(S.flows, { wide = 104, core = i == 3, beam = w.Flow({ From = V(x, -14, -374 + 3 * i), To = V(x * 0.8, 140 + 14 * i, -374 + 3 * i), Side = V(1, 0, 0), W0 = 104, Speed = 0.3 + 0.12 * i, Tile = 170, Alpha = 0.1, Fade = 1 }),
			lick = if i == 3 then w.Emitter(CF(0, -8, -366), V(130, 4, 6), licks(54, 60, 6, 1.5)) else nil })
	end
	return S
end

------------------------------------------------------------------------------------------------------------ the bodies

-- the arm's keys: { T, elbow y, elbow z, pitch of the forearm, cock of the hammer }; a strike speeds up into the blow
local function armKeys(K)
	local b, keys = K.blows, {}
	local function key(t, y, z, pitch, cock, ease)
		table.insert(keys, { t, y, z, pitch, cock, ease })
	end
	key(K.hand, -300, -128, 84, 0)
	key(K.hand + 0.85, -34, -140, 78, 4, "out")
	for i, t in b do
		local high = if i == 2 then 0.72 else 1
		key(t - 0.24, 157 - 32 * high, -180 - 62 * high, -50 + 74 * high, 40 - 50 * high)
		key(t, 157, -180, -50, 40, "hit")
		key(t + 0.1, 160, -182, -45, 34, "out")
	end
	key(b[3] + 0.34, 158, -186, -36, 28)
	key(b[3] + 0.95, -40, -146, 80, 6)
	key(b[3] + 1.7, -300, -128, 84, 0) -- back into the lava: the fire gate is clear when the wings open before it
	return keys
end

local function arm(w, T)
	local S, keys = w.Set, w.armKeys
	if T <= keys[1][1] then
		S.hand.Parent, S.hammer.Parent = nil, nil
		return
	end
	S.hand.Parent, S.hammer.Parent = w.Folder, w.Folder
	local n = #keys
	while n > 1 and T < keys[n][1] do
		n -= 1
	end
	local a, b = keys[n], keys[math.min(n + 1, #keys)]
	local u = if a == b then 1 else span(T, a[1], b[1])
	u = if b[6] == "hit" then u * u * u elseif b[6] == "out" then 1 - (1 - u) ^ 2 else smooth(u)
	local function at(k)
		return a[k] + (b[k] - a[k]) * u
	end
	local hand = w.Space * CF(0, at(2), at(3)) * CFrame.Angles(0, math.pi, 0) * CFrame.Angles(rad(at(4)), 0, 0)
	S.hand:PivotTo(hand)
	S.hammer:PivotTo(hand * CF(0.15, 0, -128) * CFrame.Angles(rad(-at(5)), 0, 0))
end

-- the giant wings: forged part by part on the anvil, standing up over it, then down onto his back
local FLAT, UPRIGHT = CF(ANVIL + V(2, 1.6, 0)) * CFrame.Angles(-math.pi / 2, 0, 0), CF(0, 58, -16)
local function giantWings(w, T)
	local K, g = w.K, w.giant
	local on = T >= K.blows[1] and T < K.slam
	g:Show(on)
	if not on then
		return
	end
	local done = if T >= K.blows[3] then 3 elseif T >= K.blows[2] then 2 else 1
	local cool = smooth(span(T, K.blows[3] + 0.3, K.rise + 0.75))
	if done ~= w.done or (cool > 0 and w.cool ~= 1) then
		w.done, w.cool = done, cool
		for _, e in g.all do
			local need = if e.glow then 3 elseif e.outer and not g.fold then 2 else 1
			e.p.Transparency = if done >= need then e.trans else 1
			if cool >= 1 then
				e.p.Color, e.p.Material = e.color, e.mat
			else
				e.p.Material, e.p.Color = Enum.Material.Neon, w.Hot:Lerp(WHITE, if e.outer then 0.1 else 0.35):Lerp(e.color, cool)
			end
		end
	end
	local gs = GIANT_SPAN / g.Span
	local up = smooth(span(T, K.rise, K.rise + 0.95))
	local beat = span(T, K.slam - 0.62, K.slam - 0.36)
	local cf = FLAT:Lerp(UPRIGHT, up)
	local stir = math.sin(T * 26) * 3 * (1 - up) * span(T, K.rise - 0.3, K.rise)
	local fold = 50 * math.sin(math.pi * up) -- folded forward on the way up, wide open at the top
	local f = stir + 26 * math.sin(math.pi * math.min(1, beat * 1.6)) - 34 * smooth(beat)
	if g.fold then -- a folding pair comes out of the forge shut; each blow opens it further
		fold += 74 - 34 * smooth(span(T, K.blows[2], K.blows[2] + 0.25)) - 40 * smooth(span(T, K.blows[3], K.blows[3] + 0.3))
	end
	local dive = span(T, K.slam - 0.42, K.slam)
	if dive > 0 then
		local fit = (w.Me.Wings and w.Me.Wings:GetScale() or g.Model:GetScale()) / g.Model:GetScale()
		local back = w.Me.Torso.CFrame * g.Attach
		local p = w.dive(dive ^ 1.6)
		local rot = UPRIGHT.Rotation:Lerp(w.Space.Rotation:Inverse() * back.Rotation, smooth(dive * 1.6))
		local world = (w.Space * (CF(p) * rot)):Lerp(back, smooth(span(dive, 0.7, 1)))
		g:Pose(world, 24 * (1 - dive), 40 * dive, 10, 55 * dive, gs + (fit - gs) * smooth(dive))
	else
		g:Pose(w.Space * cf, f, -14 * (1 - up) + fold, f * 0.7 + stir, -10 * (1 - up) + fold * 0.8, gs)
	end
end

-- how far round the giant he is: with the lens under his wing, then, seen from the altar, out from behind the stone and past his face
local function roundU(K, T)
	return if T < K.over then 0.355 * span(T, K.climb, K.over) ^ 1.25 else 0.66 + 0.34 * span(T, K.over, K.top)
end

local function body(w, T)
	local K, me = w.K, w.Me
	me.Flying, me.Roll, me.Grounded = false, 0, T < K.slam or T >= K.touch
	if T < K.land then
		local u = 1 - (1 - math.clamp(T / K.land, 0, 1)) ^ 1.18
		local p, d = w.flyIn(u)
		local flat = smooth(span(T, K.land - 0.5, K.land - 0.02))
		me.Flying = flat < 0.6
		me:FlyAt(w.Space * p, d:Lerp(V(0, 0, -1), flat).Unit, 0.35 * math.sin(T * 2.1) * (1 - flat), 58 * (1 - flat))
	elseif T < K.slam + 0.06 then
		local push = 0
		for _, b in K.blows do -- each blow shoves him back a step
			push = math.max(push, 1.1 * math.exp(-7 * math.max(T - b, 0)) * (if T >= b then 1 else 0))
		end
		me.Feet = w.Space * CF(STAND + V(0, 0, push))
	elseif T < (K.climb or K.top) then
		-- thrown up by the wings, turning to the lens, then hanging in the light
		local u = 1 - (1 - span(T, K.slam + 0.06, K.open)) ^ 2.4
		local p = STAND:Lerp(OPEN - V(0, me.StandY, 0), u) + V(0, 1.6 * span(T, K.open, K.snap), 0)
		me.Feet = w.Space * CF(p) * CFrame.Angles(0, math.pi * smooth(u * 1.1), 0) * CFrame.Angles(rad(-7) * u, 0, 0)
	elseif T < K.touch then
		local p, d
		local flat = smooth(span(T, K.touch - 0.12, K.touch))
		if K.climb and T < K.top then
			p, d = w.round(roundU(K, T))
		else
			p, d = w.down(span(T, K.top, K.touch) ^ 1.25)
		end
		me.Flying = true
		-- he rolls into the turn: how fast the way bends
		local side = (w.lastDir or d):Cross(d).Y
		w.lastDir = d
		w.roll += (math.clamp(side * 14, -1.15, 1.15) - w.roll) * 0.2
		me.Roll = w.roll
		me:FlyAt(w.Space * p, d:Lerp(V(0, 0, 1), flat).Unit, w.roll, 62 * (1 - flat))
	else
		-- landed, facing the lens; for the third stat he turns his back on it and round again
		local turn = 0
		if K.power then
			turn = 165 * (smooth(span(T, K.power - 0.05, K.power + 0.45)) - smooth(span(T, K.hero - 0.05, K.hero + 0.4)))
		end
		me.Feet = w.Space * CF(LANDED) * CFrame.Angles(0, math.pi + rad(turn), 0)
	end
end

------------------------------------------------------------------------------------------------------------ the big moments

local function sparks(size, n, speed)
	return function()
		return FXKit.layers(Sets.Core(size), if TX.spark then { n = n, tint = "hot", spec = { tex = TX.spark, life = NumberRange.new(0.5, 1.1), size = FXKit.seq({ 5, 3, 0 }, 0.3),
			alpha = FXKit.fade(0, 0.02, 0.6), speed = NumberRange.new(speed * 0.4, speed), drag = 1.6, accel = V(0, -70, 0) } } else nil)
	end
end

local function blow(w, i)
	local FX, at = w.FX, w.Space * (ANVIL + V(0, 3, 0))
	FX.Burst("ForgeHit", sparks(70, 34, 170), at, w.Hot, 1)
	FX.Chunks({ At = at, N = 40, R = 16, Dir = V(0, 1, 0.35), Spread = 1.3, Speed = 150, Size = { 1.2, 4.2 }, Life = 1.5, G = 130, Colors = { w.Hot, w.Hot:Lerp(WHITE, 0.55), w.Color }, Glow = true, Cool = STONES[2] })
	FX.Ring({ At = w.P(0, 0.3, -14), R0 = 26, R1 = if i == 3 then 210 else 140, Sec = 0.75, H = if i == 3 then 30 else 20, Color = w.Hot, Stones = if i == 2 then nil else STONES })
	FX.Dust({ At = w.P(0, 2, -14), N = 20, R = 26, Out = 80, S0 = 7, S1 = 22, Life = 1.6, Color = w.Smoke, Alpha = 0.5 })
	w.flash = 1
	w.Flash(w.Hot, 0.12 + 0.05 * i)
	w.St.punch(if i == 3 then 70 else 60, 0.2)
end

local function feathers(n, speed)
	return if TX.feather then { n = n, tint = "flat", spec = { tex = TX.feather, light = 0.4, life = NumberRange.new(1.5, 2.5), size = FXKit.seq({ 1.6, 1.4, 0.8 }, 0.3),
		alpha = FXKit.fade(0, 0.05, 0.6), speed = NumberRange.new(speed * 0.35, speed), drag = 1.4, accel = V(0, -9, 0), spin = NumberRange.new(-140, 140) } } else nil
end

local function wingBurst()
	return FXKit.layers(Sets.Core(26), feathers(14, 36), R.embers(26, 60), R.twinkles(12))
end

-- close to the lens: no flash over him
local function wingShine()
	return FXKit.layers(feathers(12, 20), R.embers(18, 40), R.twinkles(14))
end

------------------------------------------------------------------------------------------------------------ the film

local function name(def)
	return string.upper(def.Name)
end

function Forge.Film(w)
	local tier = w.Data.Tier or 2
	local def, old = WingsConfig.List[tier] or WingsConfig.List[2], WingsConfig.List[tier - 1] or WingsConfig.List[1]
	local K, S, me, FX = if w.Short then SHORT else WHOLE, w.Set, w.Me, w.FX
	-- the forge burns in the strongest of the wings' colours
	local best = -1
	for _, c in def.Colors do
		local _, s, v = c:ToHSV()
		if s * v > best then
			best, w.Hot = s * v, Sets.Vivid(c, 0.68, 1, 0.8) -- pure cyan or yellow reads as paper, not as heat
		end
	end
	local pale = Sets.Vivid(def.Colors.Secondary, 0.35, 1)
	w.K, w.Color, w.Smoke, w.Lava = K, pale, SOOT:Lerp(w.Hot, 0.12), ember(w.Hot)
	w.Gem = w.Hot:Lerp(WHITE, 0.12):Lerp(SOOT, 0.12) -- the small lamps
	w.Dark = w.Hot:Lerp(Color3.fromRGB(26, 20, 34), 0.86)
	w.armKeys, w.flash, w.done, w.cool, w.roll, w.lastDir, w.piled = armKeys(K), 0, 0, 0, 0, nil, if K.burst < 0 then #S.ingot else 0
	w.old = Sets.Wings(old.Tier, w.Folder)
	w.giant = Sets.Wings(tier, w.Folder)
	w.giant:Show(false)
	w.flyIn, w.round, w.down = Sets.Curve(IN), Sets.Curve(ROUND), Sets.Curve(if w.Short then DOWN_SHORT else DOWN)
	w.dive = Sets.Curve({ UPRIGHT.Position, V(0, 78, 10), V(0, 52, 48), STAND + V(0, 5, 3) })
	for _, g in S.groups do
		g.lit = -1
	end
	Sets.Paint(S.sky, WHITE:Lerp(w.Hot, 0.16))
	Sets.Paint(S.far, w.Hot)
	-- deep colour outside, the wings' own in the middle of the way, white-hot inside
	local h, s = w.Lava:ToHSV()
	local deep = Color3.fromHSV(h, s, 1)
	local fire, core, cooling = ColorSequence.new(w.Hot, deep), ColorSequence.new(WHITE:Lerp(w.Hot, 0.12), WHITE:Lerp(w.Hot, 0.5)), FXKit.cs(WHITE, WHITE:Lerp(w.Hot, 0.6), w.Hot, w.Hot:Lerp(SOOT, 0.6))
	for _, f in S.flows do
		f.beam.Color, f.beam.Enabled = if f.core then core else fire, false
		if f.lick then
			f.lick.Color, f.lick.Enabled = cooling, false
		end
	end
	S.glow.Color, S.face.Color = Sets.Warm(w.Hot:Lerp(WHITE, 0.35)), Sets.Warm(w.Hot:Lerp(WHITE, 0.7))
	w.deck = w.St.cine.WingStats(w.St, tier) -- hidden until its beats, so its pictures are there by then
	-- round the giant and down from the sky he is a speck: the light behind his new wings draws his way
	local wake = Instance.new("Trail")
	for i, x in { -2.2, 2.2 } do
		local a = Instance.new("Attachment")
		a.Position, a.Parent = V(x, 0, 1), me.Root
		wake["Attachment" .. (i - 1)] = a
	end
	wake.Texture, wake.FaceCamera, wake.LightEmission, wake.LightInfluence = FXKit.T.beamSoft or "", true, 0.7, 0
	wake.Color, wake.WidthScale, wake.Transparency = core, FXKit.seq({ 1, 0.7, 0.15 }), FXKit.seqT({ 0, 0.1, 0.5, 0.45, 1, 1 })
	wake.Lifetime, wake.Enabled, wake.Parent = 1.1, false, me.Root
	w.wake, w.meteor = wake, FX.Fire(1, { Size = 9, Color = w.Hot, Wake = 0.8 })

	local round, flyIn = w.round, w.flyIn
	local function world(p)
		return w.Space * p
	end
	local function at() -- his chest
		return me.Feet.Position + V(0, 4, 0)
	end
	local function T()
		return w.Film.T
	end
	local d = K.blows
	local cues, shots = {}, {}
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

	-- the hammer, the wings and the landing are the same in both cuts
	for i, b in d do
		sound(b - 0.55, "WhooshLow", { Land = 0.55 })
		sound(b - 0.22, "Hush", { For = 0.24, To = 0.18 }) -- the air goes out of the forge before the hammer lands
		cue(b, { Sfx = "HitMetal", Opts = { Pitch = 1.06 - 0.06 * i, Volume = 0.85 }, Shake = { 1.1 + 0.25 * i, 0.55 }, Do = function()
			blow(w, i)
		end })
		sound(b, "HitSub", { Volume = 0.8 })
		sound(b + 0.04, "RockDebris", { Volume = 0.5 })
	end
	sound(d[3], "HitBoom", { Volume = 0.8 })
	sound(K.slam - 0.2, "Hush", { For = 0.22, To = 0.2 })
	cue(K.slam, { Sfx = "WingSlam", Opts = { Volume = 0.8 }, Shake = { 1.0, 0.35 }, Do = function()
		FX.Burst("ForgeSlam", wingBurst, at(), w.Hot, 1)
		FX.Ring({ At = world(STAND), R0 = 2, R1 = 60, Sec = 0.55, H = 10, Color = w.Hot, Stones = STONES })
		FX.Dust({ At = world(STAND), N = 18, R = 3, Out = 46, S0 = 3, S1 = 11, Life = 1.2, Color = w.Smoke })
		w.flash = 0.7
		w.Flash(w.Hot, 0.2)
	end })
	sound(K.slam, "HitBoom", { Volume = 0.75 })
	sound(K.slam + 0.05, "LaunchWhoosh")
	cue(K.open, { Sfx = "WingUnfurl", Do = function()
		FX.Burst("ForgeOpen", function()
			return FXKit.layers(R.twinkles(20), R.embers(30, 46), feathers(22, 40)) -- no flash: the slow motion would hold it over him
		end, CF(at() - V(0, 0, 3)), pale, 1)
		w.flash = 0.35
	end })
	sound(K.open, "ChoirSwell")
	cue(K.snap, { Sfx = "WingFlapBig", Shake = { 1.2, 0.4 }, Do = function()
		me:Bend(nil, nil)
		me:Flap(1.7)
		FX.Ring({ At = at() - V(0, 6, 0), R0 = 30, R1 = 150, Sec = 0.6, H = 14, Color = w.Hot, Floor = false }) -- from behind the lens on: a wall in front of him would hide him
		FX.Burst("ForgeSlam", wingBurst, at(), w.Hot, 1.2)
		w.flash = 0.8
		w.Flash(WHITE, 0.25)
	end })
	sound(K.snap, "HitThunder1")
	cue(K.snap + 0.12, { Do = function()
		me:Mode("fly")
	end })
	sound(K.touch - 0.75, "WhooshBig", { Land = 0.75 })
	sound(K.touch - 0.2, "Hush", { For = 0.22, To = 0.25 })
	cue(K.touch, { Sfx = "HitCrater", Shake = { 1.5, 0.6 }, Do = function()
		local p = world(LANDED)
		me:Mode("flare")
		FX.Burst("ForgeLand", sparks(16, 24, 90), p + V(0, 1, 0), w.Hot, 1)
		FX.Ring({ At = p, R0 = 3, R1 = 74, Sec = 0.7, H = 13, Color = w.Hot })
		FX.Chunks({ At = p - V(0, 0, 3), N = 26, R = 4, Dir = V(0.35, 0.9, -0.8), Spread = 0.8, Speed = 62, Size = { 0.7, 2.2 }, Life = 1.4, G = 95, Colors = STONES }) -- away from the lens: his face is free
		FX.Dust({ At = p, N = 20, R = 4, Out = 42, S0 = 3, S1 = 9, Life = 1.2, Color = w.Smoke, Clear = V(0, 0, 1) })
		w.flash = 0.8
		w.Flash(w.Hot, 0.2)
	end })
	sound(K.touch, "HitSub", { Volume = 0.7 })
	-- the last picture: the name and the three stats. A skip comes here
	cue(K.hero, { Keep = true, Do = function(film)
		w.St.cine.Title({ Line1 = name(def), Paint = "gold" })
		me:Bend(nil, nil)
		me:Mode("flare")
		if w.Short then
			for i = 1, 3 do
				w.deck.show(i, nil, if film.T > K.hero + 0.3 then 1 else 0.35)
				w.deck.count(i, 0.6)
			end
		elseif film.T > K.hero + 0.3 then -- a skip; the film itself has sent them down already
			w.deck.final()
		end
	end })
	sound(K.hero, "Fanfare", { Volume = 0.6 })
	cue(K.hero + 0.12, { Sfx = "WingFlapBig", Opts = { Volume = 0.5 }, Do = function()
		me:Flap(1.3)
		FX.Burst("ForgeShine", wingShine, at(), pale, 0.8)
	end })
	cue(K.hero + 0.5, { Do = function()
		me:Mode("flare")
	end })

	local slam = { At = K.slam - 0.43, Cam = { V(42, 3.5, 43), V(36, 3, 40) }, Look = function()
		return world(V(0, 19, 18)):Lerp(at(), smooth(span(T(), K.slam - 0.08, K.slam + 0.25)))
	end, Mm = { 21, 25 }, Hand = 0.5 }
	local final = { Grade = { Tint = WHITE, Contrast = 0.08, Saturation = 0.12, In = 0.6 } }
	if w.Short then
		sound(0, "BedForge")
		sound(0, "CueForge", { Land = K.snap })
		shot({ At = 0, Cam = { V(118, 66, 116), V(92, 40, 66) }, Look = { V(0, 96, -90), V(0, 40, -22) }, Mm = 24, Hand = 0.2, Ease = "In", Grade = { Tint = Sets.Warm(WHITE:Lerp(w.Hot, 0.12)), Contrast = 0.14, Saturation = 0.08, In = 0.1 } })
		shot({ At = d[3] + 0.37, Cam = { V(12, 4, 58), V(8, 3.6, 52) }, Look = { V(0, 16, -14), V(0, 48, -14) }, Mm = 26, Hand = 0.25 })
		shot(slam)
		shot({ At = K.open - 0.12, Cam = { V(0, 58, 50), V(0, 61, 36) }, Look = V(0, 67.5, 8), Mm = { 44, 50 }, Ease = "Linear" })
		shot({ At = K.top, Cam = { LANDED + V(-9, 1.8, 17), LANDED + V(-6, 2.6, 16) }, Look = at, Mm = 24, Hand = 0.5 })
		shot({ At = K.hero, Cam = HERO.Cam, Look = HERO.Look, Mm = HERO.Mm, Ease = "Out", Grade = final.Grade })
	else
		-- 1 to 3: he comes out of the clouds on his old wings, they burst, and the arm rises out of the lava and strikes
		sound(0, "BedForge")
		sound(0, "CueForge", { Land = d[1] })
		sound(0.15, "WhooshBy")
		sound(0.4, "WhooshFast")
		local function way(ahead) -- his way in, so much of it before or behind him
			return flyIn(math.clamp(1 - (1 - math.clamp(T() / K.land, 0, 1)) ^ 1.18 + ahead, 0, 1))
		end
		local function rush() -- the whole forge in the picture while he shoots past the lens, then it goes after him
			return if w.Calm then 0 else smooth(span(T(), 0.3, 1.2))
		end
		shot({ At = 0, Cam = function()
			return world(V(282, 134, 478):Lerp(V(262, 124, 446), if w.Calm then 0.5 else T()):Lerp(way(-0.045) + V(3, 4.5, 0), rush()))
		end, Look = function()
			return world(V(14, 56, -52):Lerp(way(0.062), rush()))
		end, Mm = { 23, 26 }, Hand = 0.3, Ease = "Linear", Grade = { Tint = Color3.fromRGB(214, 222, 255), Contrast = 0.12, Saturation = -0.12, In = 0.1 } })
		shot({ At = K.near, Cam = { V(9.5, 2, 45), V(7, 2.4, 42) }, Look = function()
			return at():Lerp(world(V(0, 12, 0)), smooth(span(T(), K.burst, K.burst + 0.6)))
		end, Mm = 24, Hand = 0.35 })
		sound(K.land - 0.16, "Hush", { For = 0.18, To = 0.3 })
		sound(K.land, "HitSub", { Volume = 0.5 })
		cue(K.land, { Sfx = "BodyThud", Shake = { 0.6, 0.3 }, Do = function()
			FX.Dust({ At = world(STAND), N = 16, R = 2, Out = 30, S0 = 2, S1 = 7, Life = 1.1, Color = w.Smoke })
			FX.Chunks({ At = world(STAND), N = 12, R = 2, Dir = V(0, 1, 0), Spread = 1.2, Speed = 34, Size = { 0.25, 0.8 }, Life = 0.9, Colors = { SOOT, Color3.fromRGB(112, 106, 134) } })
		end })
		cue(K.burst, { Sfx = "CloudShatter", Shake = { 0.5, 0.25 }, Do = function()
			local c = { old.Colors.Primary, old.Colors.Secondary, old.Colors.Primary:Lerp(WHITE, 0.3) }
			FX.Burst("ForgeSlam", wingBurst, at(), old.Colors.Secondary, 0.5)
			FX.Stream({ From = function()
				return me.Torso.Position + V(0, 1, 1)
			end, To = function()
				return world(ANVIL + V(0, 6, 0))
			end, N = 46, Sec = 0.75, Over = 0.4, Arc = 12, R = 4, Size = { 0.35, 1.1 }, Near = 16, Colors = c, Land = function(k, n)
				w.piled = math.max(w.piled, math.ceil(k / n * #S.ingot))
			end })
		end })
		sound(K.burst + 0.1, "SparkleRise")
		sound(K.burst + 0.7, "MoltenPour", { Volume = 0.7 })
		shot({ At = K.hand + 0.27, Cam = { V(20, 8, 66), V(66, 28, 66) }, Look = if w.Calm then V(0, 50, -60) else function() -- the lens goes up with the arm and comes down with the hammer
			return world(V(0, 22, -110):Lerp(V(0, 84, -80), smooth(span(T(), K.hand + 0.5, d[1] - 0.2))):Lerp(V(0, 30, -20), span(T(), d[1] - 0.24, d[1]) ^ 2))
		end, Mm = { 22, 25 }, Hand = 0.45, Roll = { 0, -3 }, Ease = "InOut", Grade = { Tint = Sets.Warm(WHITE:Lerp(w.Hot, 0.14)), Contrast = 0.16, Saturation = 0.06, In = 0.9 } })
		cue(K.hand + 0.28, { Sfx = "HitCrater", Shake = { 1.3, 0.9 }, Do = function()
			local p = w.P(0, -78, -136)
			FX.Chunks({ At = p, N = 46, R = 26, Dir = V(0, 1, 0.12), Spread = 0.75, Speed = 190, Size = { 3, 9 }, Life = 1.9, G = 120, Colors = { w.Hot, w.Hot:Lerp(WHITE, 0.4), SOOT }, Glow = true, Cool = SOOT })
			FX.Dust({ At = p + V(0, 20, 0), N = 16, R = 26, Dir = V(0, 1, 0), Spread = 0.9, Out = 90, S0 = 24, S1 = 70, Life = 2.1, Color = w.Smoke, Alpha = 0.5 })
			w.flash = 0.8
		end })
		sound(K.hand + 0.28, "StoneRise")
		sound(K.hand + 0.5, "ChainRattle")
		sound(K.hand + 0.75, "RiserShort", { Land = d[1] - K.hand - 0.75 })
		-- 4 and 5: the second blow on his face, the third from above
		shot({ At = d[1] + 0.37, Cam = { STAND + V(3.6, 1.7, -9.5), STAND + V(2.7, 1.5, -8.4) }, Look = function() -- from below: the third giant's wings behind his head
			return at() + V(0, 1.6, 0)
		end, Mm = { 36, 40 }, Hand = 0.8, Soft = 0.35 })
		shot({ At = d[2] + 0.33, Cam = { V(10, 178, 50), V(-6, 142, 78) }, Look = { V(0, 40, -30), V(0, 16, -12) }, Mm = { 26, 30 }, Roll = { -10, 4 }, Hand = 0.25, Ease = "In" })
		-- 6: a held breath; the finished wings wake and stand up over the anvil
		sound(d[3] + 0.55, "Hush", { For = 0.85, To = 0.05 })
		shot({ At = d[3] + 0.55, Cam = { V(16, 3, 55), V(10, 3.4, 50) }, Look = { V(0, 15, -14), V(0, 47, -14) }, Mm = { 26, 28 }, Hand = 0.2, Ease = "InOut", Grade = { Tint = Color3.fromRGB(226, 230, 255):Lerp(w.Color, 0.15), Contrast = 0.1, Saturation = 0.05, In = 0.5 } })
		sound(K.rise + 0.1, "FeatherFlutter", { Over = true }) -- heard in the silence
		sound(K.rise + 0.35, "ChoirSwell", { Volume = 0.5 })
		cue(K.slam - 0.6, { Sfx = "WingFlapBig", Shake = { 0.5, 0.3 }, Do = function()
			FX.Dust({ At = w.P(0, 1, -4), N = 18, R = 16, Out = 70, S0 = 5, S1 = 18, Life = 1.2, Color = w.Smoke, Alpha = 0.55 })
		end })
		sound(K.slam - 0.42, "WhooshBig", { Land = 0.42 })
		-- 7 and 8: they dive onto his back and throw him up; open against the fire gate, slowly
		shot(slam)
		shot({ At = K.open - 0.14, Cam = { V(0, 58, 52), V(0, 61, 36) }, Look = V(0, 67.5, 8), Mm = { 44, 50 }, Ease = "Linear", Grade = { Tint = Sets.Warm(WHITE:Lerp(w.Hot, 0.1)), Contrast = 0.2, Saturation = 0.15, In = 0.15 } })
		-- 9 and 10: once round the giant, under his wing, up past his face
		cue(K.climb, { Sfx = "WhooshBy", Do = function()
			Sets.Look({ Light = { Brightness = 1.55 } }, 0.5)
		end })
		sound(K.climb + 0.45, "WhooshFast")
		sound(K.climb + 0.85, "WhooshBig", { Volume = 0.7 })
		shot({ At = K.climb, Cam = function()
			return world(round(math.max(roundU(K, T()) - 0.028, 0)) + V(0, 4, 0))
		end, Look = function()
			return world(round(math.min(roundU(K, T()) + 0.04, 1)))
		end, Mm = 22, Roll = { 0, -14 }, Hand = 0.5, Ease = "Linear", Blend = 0.16, Grade = { Tint = WHITE, Contrast = 0.1, Saturation = 0.14, In = 0.4 } })
		shot({ At = K.over, Cam = { V(26, 74, 6), V(20, 96, 18) }, Look = if w.Calm then at else { V(176, 118, -110), V(186, 176, -100) }, Mm = { 30, 26 }, Hand = 0.25 }) -- a still view (Reduced Motion) turns after him, he is out of it at once
		sound(K.top - 0.2, "ClothRush")
		-- 11: down from the giant's crest to the lens
		shot({ At = K.top + 0.12, Cam = { LANDED + V(-10, 1.7, 18), LANDED + V(-7, 2.4, 15) }, Look = at, Mm = { 36, 24 }, Hand = 0.6 })
		-- A to C: he looks at his new wings; a stat a look
		shot({ At = K.left, Cam = { LANDED + V(10.5, 4.6, 14), LANDED + V(12.5, 5.2, 9) }, Look = { LANDED + V(2.6, 4.8, 0.4), LANDED + V(3.4, 5.4, 0.8) }, Mm = { 34, 38 }, Hand = 0.25, Soft = 0.3, Grade = final.Grade })
		cue(K.left, { Do = function()
			me:Mode("idle")
		end })
		cue(K.left + 0.36, { Sfx = "WingFlap", Opts = { Volume = 0.3, Pitch = 0.85 }, Do = function()
			w.deck.follow(1, function()
				return me:Tip(true)
			end)
			w.deck.show(1)
			w.deck.streaks(1)
			w.deck.count(1, 0.65)
		end })
		sound(K.left + 0.36, "SpeedRush", { Volume = 0.5 })
		shot({ At = K.right, Cam = { LANDED + V(-10.5, 4.2, 14), LANDED + V(-12.5, 5, 9.5) }, Look = { LANDED + V(-2.6, 4.8, 0.4), LANDED + V(-3.4, 5.4, 0.8) }, Mm = { 34, 38 }, Hand = 0.25, Soft = 0.3 })
		cue(K.right, { Sfx = "ClothRush", Do = function()
			w.deck.dock(1, 0)
		end })
		cue(K.right + 0.36, { Sfx = "FeatherFlutter", Do = function()
			w.deck.follow(2, function()
				return me:Tip(false)
			end)
			w.deck.show(2)
			w.deck.count(2, 0.7)
		end })
		sound(K.right + 0.4, "RingChime", { Volume = 0.4 })
		shot({ At = K.power, Cam = { LANDED + V(5, 1.5, 17), LANDED + V(0, 2, 20) }, Look = { LANDED + V(0, 5, 0), LANDED + V(0, 7, 0) }, Mm = { 28, 25 }, Hand = 0.3 })
		cue(K.power, { Do = function()
			w.deck.dock(2, 1)
		end })
		sound(K.power + 0.25, "WhooshLow", { Land = 0.35 })
		cue(K.power + 0.6, { Sfx = "WingFlapBig", Shake = { 1.2, 0.4 }, Do = function()
			me:Flap(1.8)
			w.deck.slam(3, UDim2.fromScale(0.79, 0.57)) -- beside him, over the end of the wing and clear of the two that wait
			w.St.punch(66, 0.22)
			w.flash = 0.35
			w.Flash(w.Hot, 0.12)
			FX.Burst("ForgeShine", wingShine, at(), w.Hot, 1.2)
			FX.Ring({ At = world(LANDED), R0 = 3, R1 = 66, Sec = 0.6, H = 11, Color = w.Hot })
			FX.Dust({ At = world(LANDED), N = 14, R = 4, Out = 38, S0 = 3, S1 = 8, Life = 1.1, Color = w.Smoke, Alpha = 0.55, Clear = V(0, 0, 1) })
			FX.Chunks({ At = world(LANDED + V(0, 1, 6)), N = 18, R = 8, Dir = V(0, 0.5, 1), Spread = 0.7, Speed = 70, Size = { 0.4, 1.3 }, Life = 1.1, Colors = { w.Hot, SOOT, w.Color } })
		end })
		sound(K.power + 0.6, "LandingBoom", { Volume = 0.7 })
		cue(K.power + 0.9, { Do = function()
			me:Mode("flare")
			w.deck.column(0.06) -- on their way before the name comes
		end })
		shot({ At = K.hero, Cam = HERO.Cam, Look = HERO.Look, Mm = HERO.Mm, Ease = "Out", Hand = 0.12 })
	end

	for i, s in shots do -- real seconds a scene second takes in each: slowest where something is to be read
		s.Pace = (if w.Short then PACE_SHORT else PACE)[i]
	end

	-- the giant's blows make him jump, lean in to see, jump again and duck behind his arms; he opens them to the wings that rise, and at the end he
	-- pulls his fists in, or leaps for joy over a later pair (owner: "have more human expression")
	local track = if w.Short then { { 0, "shieldFace" }, { K.blows[3] + 0.3, "stand", 0.3 }, { K.rise + 0.3, "openArms", 0.4 }, { K.slam - 0.14, "brace", 0.1 }, { K.open - 0.1, "forgeOpen", 0.3 }, { K.top + 0.02, "flight", 0.12 },
		{ K.touch - 0.05, "filmLand", 0.07 }, { K.hero - 0.12, "stand", 0.2 }, { K.hero + 0.1, "jumpForJoy" }, { K.hero + 1.3, "heroHips", 0.35 } }
		else { { 0, "flight", 0.01 }, { K.land - 0.2, "brace", 0.14 }, { K.land - 0.02, "crouch", 0.08 }, { K.land + 0.22, "stand", 0.25 }, { K.burst, "startleJump" }, { K.hand + 0.25, "handsOnHead" }, { K.hand + 1.15, "stand", 0.4 },
			{ d[1] - 0.05, "startleJump" }, { d[2] - 0.42, "leanCurious" }, { d[2] - 0.03, "startleJump" }, { d[3] - 0.1, "shieldFace" }, { d[3] + 0.45, "leanCurious" }, { K.rise + 0.4, "openArms", 0.5 }, { K.slam - 0.3, "recoil", 0.14 }, { K.slam - 0.02, "belly", 0.06 },
			{ K.open - 0.12, "forgeOpen", 0.3 }, { K.climb + 0.02, "flight", 0.14 }, { K.touch - 0.05, "filmLand", 0.07 }, { K.left - 0.15, "stand", 0.3 }, { K.left + 0.1, "lookLeftWing", 0.4 }, { K.right + 0.06, "touchWing", 0.34 },
			{ K.power + 0.02, "lookOverShoulder", 0.4 }, { K.hero + 0.02, "stand", 0.18 }, { K.hero + 0.18, "fistPull" }, { K.hero + 1.2, "heroHips", 0.35 } }
	return {
		Length = K.Length, Settle = K.hero + 0.4, Track = track, Shots = shots, Cues = cues,
		Slow = { { At = K.open, Speed = 0.17, For = if w.Short then 0.85 else 1.35, In = 0.08, Out = 0.12 } },
		Look = { Sky = tier, Turn = 0, Haze = WHITE:Lerp(w.Hot, 0.2), Cloud = Color3.fromRGB(122, 134, 216):Lerp(w.Hot, 0.25), Light = { ClockTime = 16.9, Brightness = 2.3, ExposureCompensation = 0, FogEnd = 9000,
			Ambient = Sets.Warm(Color3.fromRGB(86, 82, 112):Lerp(w.Hot, 0.18)), OutdoorAmbient = Sets.Warm(Color3.fromRGB(104, 102, 136):Lerp(w.Hot, 0.16)), AtmosphereDensity = 0.2, AtmosphereColor = WHITE:Lerp(w.Hot, 0.22),
			AtmosphereDecay = Color3.fromRGB(60, 50, 96):Lerp(w.Hot, 0.28) } },
		Start = function()
			FX.Air({ tex = TX.ember, Box = V(170, 90, 170), rate = 46, life = NumberRange.new(2.4, 4), size = FXKit.seq({ 0.5, 0.8, 0 }, 0.4), alpha = FXKit.fade(0, 0.15, 0.6), speed = NumberRange.new(2, 9), accel = V(1.5, 5, 0),
				spread = Vector2.new(60, 60), color = FXKit.hot(w.Hot) })
			me:Wear(tier)
			me:ShowWings(false)
			me:Mode("lie")
		end,
	}
end

function Forge.Step(w, film, dt)
	local T, K, S, me = film.T, w.K, w.Set, w.Me
	w.Show(S.first, not w.Short and T < K.near)
	w.Show(S.sea, not w.Short and T >= K.climb and T < K.top + 0.12)
	w.Show(S.rest, w.Short or T >= K.near)
	-- the forge sleeps, wakes channel by channel as the arm comes, and flares with every hit
	w.flash = math.max(0, w.flash - dt * 3.2)
	for _, g in S.groups do
		local lit = smooth((T - K.hand - g.after) / 0.25)
		local v = lit + w.flash * 0.6 * lit
		if math.abs(v - g.lit) > 0.015 then
			g.lit = v
			Sets.Paint(g.parts, if g.rock then w.Dark:Lerp(w.Lava, (0.4 + 0.4 * w.flash) * lit) else w.Dark:Lerp(w.Gem, lit):Lerp(w.Hot, w.flash * 0.7 * lit))
		end
	end
	local deep = 0.55 + 0.45 * smooth((T - K.hand) / 1.2) + 0.06 * math.sin(T * 3)
	local fire = w.Dark:Lerp(w.Lava, 0.4 * math.min(deep, 1) + 0.4 * w.flash)
	for _, f in S.flows do
		local lit = if f.group then S.groups[f.group].lit else deep
		local on = lit > 0.05
		f.beam.Enabled = on
		if on then
			f.beam.Width0 = f.wide * math.min(lit, 1.4)
			f.beam.Width1 = f.beam.Width0 * (f.foot or 0.75)
		end
		if f.lick then
			f.lick.Enabled = on
		end
	end
	Sets.Paint(S.lake, fire)
	for i, b in S.high do
		b.Set(WHITE:Lerp(w.Hot, 0.2 + 0.1 * i), 0.7 - 0.15 * i)
	end
	S.curtain.Set(w.Hot:Lerp(w.Color, 0.35), 0.25 + 0.4 * smooth((T - K.hand) / 2.5)) -- it grows with the fire
	Sets.Paint(S.gate, fire)
	Sets.Paint(S.armGlow, w.Gem:Lerp(w.Hot, w.flash * 0.6))
	S.glow.Brightness = 0.9 * deep + 2.4 * w.flash
	S.face.Brightness = if T < K.slam then (0.5 + 0.5 * w.flash) * smooth((T - K.land) / 0.5) else 0
	S.face.Parent.Position = w.Space * (STAND + V(3, 7, -10))
	S.glow.Parent.Position = w.Space * (if T > K.touch then LANDED + V(0, 16, -22) else V(0, 36, 2))

	arm(w, T)
	for i, b in S.ingot do -- the heap on the anvil, until the first blow
		local on = i <= w.piled and T < K.blows[1]
		b.grow = if on then math.min((b.grow or 0) + dt * 5, 1) else 0
		b.p.Transparency = if on then 0 else 1
		if on then
			b.p.Size, b.p.CFrame = b.size * math.max(smooth(b.grow), 0.05), b.cf
			b.p.Color = if b.p.Name == "Melt" then w.Hot:Lerp(WHITE, 0.25 + 0.2 * math.sin(T * 7 + i)) else SOOT
		end
	end
	body(w, T)
	w.wake.Enabled = T >= (K.over or K.top) and T < K.touch
	w.meteor.Set(me.Torso.Position, T >= (K.over or K.top) + 0.12 and T < K.touch - 0.38, w.lastDir) -- out before he is close enough to be seen in it

	-- the wings on his back: the old ones until they burst, the new ones from the slam on
	me:ShowWings(T >= K.slam)
	if T >= K.slam and T < K.snap then
		-- folded round him on the way up; they open with the slow motion, so by hand: WingMotion beats in real seconds
		local u = smooth(span(T, K.open, K.snap - 0.04))
		me:Mode("lie")
		local wave = math.sin(math.pi * u)
		local b = { 14 * u + 10 * wave, 18 * (1 - u) - 10 * u, 12 * u - 18 * wave, 12 * (1 - u) - 12 * u } -- further round him left and right cross
		me:Bend(b, b)
	elseif K.left and T >= K.left and T < K.right then
		local t = T - K.left
		local e = smooth(t / 0.35) * (1 - smooth((t - 0.85) / 0.25))
		me:Bend({ e * (18 + 9 * math.sin(math.pi * 2 * t / 1.1)), e * -24, e * (12 + 13 * math.sin(math.pi * 2 * (t - 0.12) / 1.1)), e * -18 }, nil)
	elseif K.right and T >= K.right and T < K.power then
		local t = T - K.right
		local e = smooth(t / 0.2) * (1 - smooth((t - 0.9) / 0.2))
		me:Bend(nil, { e * 6, e * (28 * smooth(t / 0.45) - 53 * smooth((t - 0.45) / 0.35)), e * 4, e * (24 * smooth((t - 0.08) / 0.45) - 44 * smooth((t - 0.53) / 0.35)) })
	else
		me:Bend(nil, nil)
	end

	-- where he looks
	me.Look = if T >= K.land and T < K.hand + 0.2 then w.Space * ANVIL
		elseif T >= K.hand and T < K.blows[3] then w.Space * V(0, 90, -90)
		elseif T >= K.blows[3] and T < K.slam then w.Space * V(0, 46, -14)
		elseif T >= K.touch and not (K.left and T >= K.left and T < K.hero) then workspace.CurrentCamera.CFrame.Position
		else nil
	-- the head goes along the wing, from the shoulder to the tip and back
	NOD.Neck = V(0.12 * math.sin((T - (K.left or 0)) * 4.2), 0.1 * math.sin((T - (K.left or 0)) * 2.6), 0)
	me.Extra = if K.left and T >= K.left and T < K.hero then NOD else nil
end

-- after the bodies: what hangs on his back
function Forge.Late(w, film)
	local T, K, me = film.T, w.K, w.Me
	local on = T < K.burst
	w.old:Show(on)
	if on then
		local p = (T * 1.9) % 1
		local beat = if p < 0.38 then math.cos(math.pi * p / 0.38) else -math.cos(math.pi * (p - 0.38) / 0.62)
		local fly = 1 - smooth(span(T, K.land - 0.35, K.land))
		local f = fly * (30 * beat - 22) + (1 - fly) * 4
		w.old:Pose(me.Torso.CFrame * w.old.Attach, f, 6 * (1 - beat) * fly, f * 0.8 - 6 * fly, 10 * (1 - fly))
	end
	giantWings(w, T)
end

-- on the way up out of the hub he still wears the old pair, and before it the real one does
function Forge.Stand(w, char)
	local me, back = w.Me, char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso")
	if me.held then
		me:Vanish(me.held)
	end
	if back then
		w.old:Pose(back.CFrame * w.old.Attach, 12, 0, 6, 0)
	end
end
function Forge.Door(w)
	w.Me:ShowWings(false)
	w.old:Pose(w.Me.Torso.CFrame * w.old.Attach, 12, 0, 6, 0)
end

function Forge.Clean(w)
	for _, r in { w.old, w.giant } do
		r.Model:Destroy()
	end
	if w.deck then
		w.deck.hide()
	end
end

return Forge
