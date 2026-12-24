--!nocheck
-- Cine/ArrivalsNear (2026-12-23, docs/FILM_VARIETY.md section 3): the first arrival in the sections 2 to 6, a film of its own for each: what
-- only this land can do to him. How such a film is written and what k holds: OWN in Cine/HorizonFilm. Sections 7 to 12: Cine/ArrivalsFar.
--   2 Rainbow Cloudlands: he crashes into a white bank of cloud and comes out of it in every colour, looks down at himself and shakes himself
--     like a wet dog; two blobs hit the lens. Then he plays a rainbow of blocks with one hand, as on a harp.
--   3 Thunder Spire: the light goes out. Two eyes wander through the dark; each strike shows him somewhere else and nearer: he flies, he
--     sneaks, he shivers, and the last one finds him. Hair and wings on end, a cough of smoke, and over he goes like a plank.
--   4 Starlight Orbit: weight goes. He floats before the station and scratches his head, because all of it stands on its head; the picture
--     goes round, and it is he who does; he rows with both arms, and down is down again.
--   5 Lunar Crater: the lens lies in the dust of the moon. He comes out of the distance in giant slow leaps, before the Earth; every landing
--     leaves a crater and runs through the ground as a wave. The last one is right before us: the ground gives, holds its breath and throws
--     him up to the stars.
--   6 Zodiac Nebula: from far away and quiet. Star after star comes up round him, light runs from one to the next, the lens goes back and
--     back: he is the heart of a crab as large as the sky. It blinks at him, it reaches for him with both claws, and he shoots out of it as
--     they snap shut; the sign bursts into stars.
local Client = script.Parent.Parent
local BodyPose = require(Client:WaitForChild("Flight"):WaitForChild("BodyPose"))
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit"))

local Near = {}

local V, CF, rgb = Vector3.new, CFrame.new, Color3.fromRGB
local WHITE = Color3.new(1, 1, 1)
local D = math.rad(1)
local AWAY = CF(0, 5000, 0) -- where a thing waits for its moment

local function P(p) -- a pose in degrees
	for name, v in p do
		if name ~= "RootDrop" then
			p[name] = v * D
		end
	end
	return p
end

do -- poses and moves of these films
	local POSES, ACTS = BodyPose.POSES, BodyPose.REACTIONS
	-- 2: he looks at what has become of his hands; the shake goes through him from the hips, the arms fly after it; one hand down on the keys
	POSES.hueLook = P({ RootDrop = V(0.04), Waist = V(-8), Neck = V(-24), LArm = V(48, 0, -26), RArm = V(48, 0, 26), LElbow = V(38), RElbow = V(38), LLeg = V(18, 0, -10), RLeg = V(-6, 0, 12), LKnee = V(-30), RKnee = V(-16) })
	POSES.hueShakeA = P({ Root = V(0, 20), Waist = V(-6, 36, 6), Neck = V(6, -36, -18), LArm = V(8, 0, -92), RArm = V(-22, 0, 58), LElbow = V(12), RElbow = V(30), LLeg = V(18, 0, -20), RLeg = V(-10, 0, 20), LKnee = V(-30), RKnee = V(-22) })
	POSES.hueShakeB = P({ Root = V(0, -20), Waist = V(-6, -36, -6), Neck = V(6, 36, 18), LArm = V(-22, 0, -58), RArm = V(8, 0, 92), LElbow = V(30), RElbow = V(12), LLeg = V(-10, 0, -20), RLeg = V(18, 0, 20), LKnee = V(-22), RKnee = V(-30) })
	POSES.huePlay = P({ Waist = V(10, -10), Neck = V(36, -34), LArm = V(-34, 0, -52), RArm = V(58, 0, 12), LElbow = V(24), RElbow = V(6), LLeg = V(-12, 0, -10), RLeg = V(-4, 0, 12), LKnee = V(-20), RKnee = V(-44) })
	ACTS.hueShake = { Loop = 2, { "hueLook", 0.08 }, { "hueShakeA", 0.1 }, { "hueShakeB", 0.1 } }
	-- 3: every joint stretched by the strike
	POSES.zapped = P({ Waist = V(4), Neck = V(14), LArm = V(6, 0, -108), RArm = V(6, 0, 108), LElbow = V(2), RElbow = V(2), LLeg = V(2, 0, -34), RLeg = V(2, 0, 34), LKnee = V(-2), RKnee = V(-2) })
	-- swimming in nothing: one arm forward and down, the legs like a frog's
	POSES.orbitRowA = P({ Waist = V(-10, 14), Neck = V(14, -10), LArm = V(150, 0, -30), RArm = V(-20, 0, 60), LElbow = V(12), RElbow = V(30), LLeg = V(64, 0, -26), RLeg = V(-14, 0, 16), LKnee = V(-88), RKnee = V(-20) })
	POSES.orbitRowB = P({ Waist = V(-10, -14), Neck = V(14, 10), LArm = V(-20, 0, -60), RArm = V(150, 0, 30), LElbow = V(30), RElbow = V(12), LLeg = V(-14, 0, -16), RLeg = V(64, 0, 26), LKnee = V(-20), RKnee = V(-88) })
	ACTS.orbitRow = { Loop = 1, { "orbitRowA", 0.26 }, { "orbitRowB", 0.26 } }
	-- 5: striding through the air with nothing to weigh him down; down on the ground like a surfer; off and up, knees drawn in, his eyes still on us
	POSES.moonStrideL = P({ Waist = V(8, 12), Neck = V(6, -10), LArm = V(-46, 0, -44), RArm = V(84, 0, 40), LElbow = V(20), RElbow = V(24), LLeg = V(86, 0, -8), RLeg = V(-34, 0, 8), LKnee = V(-52), RKnee = V(-26) })
	POSES.moonStrideR = P({ Waist = V(8, -12), Neck = V(6, 10), LArm = V(84, 0, -40), RArm = V(-46, 0, 44), LElbow = V(24), RElbow = V(20), LLeg = V(-34, 0, -8), RLeg = V(86, 0, 8), LKnee = V(-26), RKnee = V(-52) })
	POSES.moonTouch = P({ RootDrop = V(0.42), Waist = V(-30), Neck = V(26), LArm = V(-20, 0, -72), RArm = V(-20, 0, 72), LElbow = V(20), RElbow = V(20), LLeg = V(74, 0, -20), RLeg = V(74, 0, 20), LKnee = V(-112), RKnee = V(-112) })
	POSES.moonOver = P({ Waist = V(-14), Neck = V(-34), LArm = V(34, 0, -96), RArm = V(34, 0, 96), LElbow = V(14), RElbow = V(14), LLeg = V(44, 0, -16), RLeg = V(6, 0, 16), LKnee = V(-86), RKnee = V(-40) })
	-- 6: hanging quite still, arms a little out
	POSES.signHang = P({ Waist = V(4), Neck = V(8), LArm = V(16, 0, -48), RArm = V(16, 0, 48), LElbow = V(28), RElbow = V(28), LLeg = V(14, 0, -8), RLeg = V(-8, 0, 10), LKnee = V(-36), RKnee = V(-22) })
end

local T = FXKit.T
-- one layer of a burst: the picture, how many, their sizes, life, speed, colour, and what else its emitter needs
local function fx(tex, n, size, life, speed, color, more)
	local spec = { tex = tex, life = NumberRange.new(life * 0.7, life), size = FXKit.seq(size, 0.3), alpha = FXKit.fade(0.05, 0.12, 0.6), color = color, speed = NumberRange.new(speed * 0.5, speed), drag = 1, spread = Vector2.new(180, 180) }
	for name, v in more or {} do
		spec[name] = v
	end
	return if tex then { n = n, spec = spec } else nil
end
local ONCE = { book = "once", light = 0, influence = 1 } -- a puff in the scene's own light

-- one of the films' soft-edged blocks
local function soft(k, size, color, glow)
	local p = k.Cloud("Bit", V(size.X, size.Y / 0.918, size.Z), AWAY, color) or k.Part({ Size = size, Color = color, CFrame = AWAY })
	p.Material = if glow then Enum.Material.Neon else Enum.Material.SmoothPlastic
	return p
end

-- a limb of his by its R15 name, on an R6 body the one that stands for it
local R6 = { UpperTorso = "Torso", LowerTorso = "Torso", LeftUpperArm = "Left Arm", LeftLowerArm = "Left Arm", RightUpperArm = "Right Arm", RightLowerArm = "Right Arm",
	LeftUpperLeg = "Left Leg", LeftLowerLeg = "Left Leg", RightUpperLeg = "Right Leg", RightLowerLeg = "Right Leg" }
local function limb(him, name)
	return him.Model:FindFirstChild(name) or him.Model:FindFirstChild(R6[name] or "")
end
-- the joints of his wings: { joint, its side, whether it is an outer one }
local function wingJoints(him)
	local list, wings = {}, him.Model:FindFirstChild("ConstellationWings")
	for _, j in if wings then wings:GetDescendants() else {} do
		local part = j:IsA("Motor6D") and (j.Name == "Seg" or j.Name == "Flap") and j.Part1
		if part then
			table.insert(list, { j, tonumber(part:GetAttribute("Side")) or (if j.C0.X >= 0 then 1 else -1), part:GetAttribute("Seg") == "Outer" })
		end
	end
	return list
end

------------------------------------------------------------------------------------------------ 2 Rainbow Cloudlands

local HUES = { rgb(255, 84, 100), rgb(255, 156, 66), rgb(255, 220, 84), rgb(110, 220, 124), rgb(84, 184, 255), rgb(138, 112, 255), rgb(244, 124, 226) }
local function hue(u) -- 0 red .. 1 pink
	local x = math.clamp(u, 0, 1) * (#HUES - 1)
	local i = math.min(x // 1, #HUES - 2)
	return HUES[i + 1]:Lerp(HUES[i + 2], x - i)
end
-- where the colour sticks to him, a rainbow from his hair to his feet: the limb, the place on it in halves of its size, how big, its colour
local STAINS = {
	{ "Head", V(-0.4, 1.3, 0.4), 0.46, 1 }, { "RightUpperLeg", V(0.7, -0.4, -0.9), 0.6, 5 }, { "UpperTorso", V(-1.1, 0.75, 0), 0.5, 2 }, { "LeftLowerArm", V(-0.8, -0.3, -0.5), 0.52, 4 }, { "LeftLowerLeg", V(-0.5, -0.3, -0.9), 0.56, 7 },
	{ "UpperTorso", V(1.1, 0.7, 0.1), 0.52, 2 }, { "RightLowerArm", V(0.9, -0.4, -0.3), 0.54, 4 }, { "LeftUpperLeg", V(-0.7, -0.1, -0.9), 0.6, 6 }, { "RightUpperArm", V(1, -0.2, -0.2), 0.56, 3 }, { "Head", V(0.9, 0.9, 0.7), 0.38, 7 },
	{ "LeftUpperArm", V(-1, -0.2, -0.3), 0.54, 3 }, { "LowerTorso", V(-0.6, 0, -1), 0.5, 5 }, { "UpperTorso", V(0.5, -0.5, -1), 0.5, 3 }, { "RightLowerLeg", V(0.6, -0.1, -0.9), 0.54, 6 }, { "RightLowerLeg", V(-0.3, -1, -0.9), 0.44, 7 },
}

Near[2] = function(k)
	local him = k.him
	local OUT, STAND, SHAKE, KEYS, HOME, SWAP, LENGTH = 0.55, 1, 1.34, 2.3, 3.5, 4.1, 4.55
	local set = k.Set(0.85) -- the towers stand to its right, the sea of clouds to its left is free
	local inside, spot = set * V(6, -7, -34), set * V(2.4, -0.9, -12.5)
	local hit, way = k.Race(0.5)
	local into, back, look = k.Out("swing", HOME, SWAP, LENGTH, { From = V(13, 6, 0.5) })
	k.Fx("HueBurst", FXKit.layers(fx(T.smoke, 8, { 4, 8, 10 }, 0.75, 30, FXKit.cs(WHITE, rgb(255, 214, 240)), ONCE), fx(T.petal, 18, { 1.4, 1.6, 0.6 }, 1.5, 44, FXKit.cs(rgb(255, 120, 190), rgb(120, 200, 255)), { light = 0.1, influence = 0.6 })))
	k.Fx("HueNote", FXKit.layers(fx(T.star5, 3, { 0.7, 1.1, 0.2 }, 0.8, 11, FXKit.cs(WHITE, rgb(255, 236, 170)), { light = 0.3, accel = V(0, -6, 0) }), fx(T.twinkle, 2, { 0.6, 2, 0.3 }, 0.7, 6, FXKit.cs(WHITE), { book = "loop" })))

	-- the white bank: on his line first, then behind him where he comes out, then where the rainbow begins
	local bank = k.Cloud("Bank", 0.4, AWAY, rgb(255, 246, 252))
	local whole = bank and bank.Size
	-- what flies out with him: a crown of cloud in the rainbow's order
	local crown = {}
	local m = if k.Phone then 5 else 7
	for i = 1, m do
		table.insert(crown, { k.Cloud(if i % 2 == 0 then "Wad1" else "Wad2", 0.5, AWAY, hue((i - 1) / (m - 1))), math.pi * (1.04 - 1.08 * (i - 1) / (m - 1)), i })
	end
	-- the colour on him; Off = the second it lets go
	local stains, wings = {}, {}
	for i, s in STAINS do
		if (not k.Phone or i <= 7) and limb(him, s[1]) then
			table.insert(stains, { On = limb(him, s[1]), At = s[2], Size = s[3], Hue = s[4] })
		end
	end
	for i, j in wingJoints(him) do
		if #wings < (if k.Phone then 2 else 4) and j[3] then
			table.insert(wings, { On = j[1].Part1, At = V(0, 0, 0), Size = 0.75, Hue = ({ 3, 6, 4, 1 })[i % 4 + 1] })
		end
	end
	table.move(wings, 1, #wings, #stains + 1, stains)
	for i, s in stains do
		s.Off = SHAKE + 0.1 + 0.5 * ((i * 7) % #stains) / #stains
		s.Part = k.Cloud(if i % 2 == 0 then "Wad1" else "Wad2", s.Size * 0.27, AWAY, HUES[s.Hue]) -- a tuft of cloud
		s.Full = s.Part and s.Part.Size
		s.Lens = if i == 2 then V(-1.2, 0.36, -2.1) elseif i == 4 then V(1.36, -0.34, -2) else nil -- these two hit the lens
	end
	if stains[1] then
		stains[1].Off = 2.14 -- the one in his hair he does not notice
	end
	-- the rainbow he plays: a key a colour, over an arch
	local a0, a1 = set * V(-36, -9, -46), set * V(9, -8, -11)
	local keys, n = {}, if k.Phone then 10 else 24
	local function arch(u)
		return a0:Lerp(a1, u) + V(0, 8 * math.sin(math.pi * u), 0)
	end
	for i = 1, n do
		local u = (i - 0.5) / n
		local p, d = arch(u), (arch(u + 0.01) - arch(u - 0.01)).Unit
		local on = CFrame.lookAt(p, p + d)
		local size = V(5, 1.3, (a1 - a0).Magnitude * 1.06 / n)
		table.insert(keys, { soft(k, size, hue((i - 1) / (n - 1))), on, KEYS + (HOME - KEYS) * (u - 0.14) / 0.76, hue((i - 1) / (n - 1)) })
	end
	local function run(t) -- how far along the arch he is
		return 0.14 + 0.76 * (t - KEYS) / (HOME - KEYS)
	end
	local function player(t)
		local u = run(t)
		local d = (arch(u + 0.02) - arch(u - 0.02)).Unit
		return arch(u) + V(0, 2.35, 0) - d:Cross(V(0, 1, 0)).Unit * 1.3, d
	end
	local cues = {
		{ At = 0.02, Sfx = "CueWonder", Opts = { FadeIn = 0.4 } },
		{ At = 0, Sfx = "WhooshBig" },
		{ At = 0, Do = function() him.Wings("open") end },
		{ At = 0.22, Do = function() him.Act("startled", 0.12) end }, -- too late to brake
		{ At = 0.48, Sfx = "CloudHit" },
		{ At = 0.48, Shake = { 0.7, 0.3 }, Do = function() k.Emit("HueBurst", CF(hit), nil, 0.8) end },
		{ At = OUT, Do = function()
			him.Cut()
			k.Emit("HueBurst", set * CF(5, -3, -29), nil, 1)
		end },
		{ At = OUT, Sfx = "CloudShatter" },
		{ At = OUT + 0.03, Sfx = "HitMagic", Opts = { Volume = 0.7 } },
		{ At = OUT + 0.1, Sfx = "SparkleRise", Opts = { Volume = 0.7 } },
		{ At = STAND - 0.06, Do = function()
			him.Act("hueLook", 0.14)
			him.Gaze(him.HandAt)
		end },
		{ At = SHAKE, Do = function()
			him.Gaze(nil)
			him.Act("hueShake")
			him.Tremble(0.6)
		end },
		{ At = SHAKE, Sfx = "FeatherFlutter" },
		{ At = SHAKE + 0.1, Sfx = "Whirl", Opts = { Volume = 0.35 } },
		{ At = 2.02, Do = function()
			him.Tremble(0)
			him.Act("horizonHang", 0.16)
			him.Gaze(function() return him.HeadAt() + V(0, 6, 0) end)
		end },
		{ At = KEYS, Do = function()
			him.Cut()
			him.Gaze(nil)
			him.Act("huePlay", 0.01)
		end },
		{ At = KEYS - 0.02, Sfx = "HarpGliss" },
		{ At = KEYS, Sfx = "WhooshBy", Opts = { Volume = 0.5 } },
		{ At = HOME, Keep = true, Do = function()
			him.Cut()
			him.Gaze(nil)
			him.Tremble(0)
			him.Act("flight", 0.25)
			him.Wings("beat")
		end },
		{ At = HOME, Sfx = "WhooshBy" },
		{ At = HOME + 0.1, Sfx = "WingFlapBig" },
		{ At = HOME + 0.15, Sfx = "ChoirHit", Opts = { Volume = 0.6 } },
		{ At = HOME + 0.3, Do = function() k.Lines(0.6, WHITE) end },
	}
	for i, key in keys do -- a note from every third key
		if i % 3 == 2 then
			table.insert(cues, { At = key[3], Do = function() k.Emit("HueNote", key[2] * CF(0, 1.5, 0), key[4]:Lerp(WHITE, 0.3), 1) end })
		end
	end
	for _, s in stains do -- and a plop from each of the two that hit the lens
		if s.Lens and s.Part then
			table.insert(cues, { At = s.Off + 0.17, Sfx = "HueSplat" })
		end
	end
	return {
		Swap = SWAP, Length = LENGTH, Pace = 1.2,
		Shots = {
			{ At = 0, Cam = function() return k.RaceEye(k.T()) end, Look = function() return (k.Race(k.T())) end, Mm = { 18, 21 }, Hand = 0.2, Ease = "In" },
			{ At = OUT, Cam = { set * V(-0.8, 0.7, 1.4), set * V(0.2, 0, 0) }, Look = set * V(0.9, -0.2, -12.5), Mm = { 23, 27 }, Roll = { -3, 2 }, Hand = 0.3, Ease = "Out" },
			{ At = KEYS, Cam = function()
				local u = run(k.T())
				return a0:Lerp(a1, u) + V(0, 4.5 + 4 * math.sin(math.pi * u), 0) + set:VectorToWorldSpace(V(4.5, 1.5, 12))
			end, Look = function() local p, d = player(k.T()) return p + d * 1.5 - V(0, 0.1, 0) end, Mm = { 24, 27 }, Roll = { 5, -4 }, Hand = 0.2, Ease = "Linear" },
			{ At = HOME, Cam = function() return back(k.T()) end, Look = function() return look(k.T()) end, Mm = 17.1, Ease = "Linear" },
		},
		Him = function(t)
			if t < OUT then
				local p, d, roll = k.Race(t)
				return k.Flyer(p, d, roll, 55 - 30 * k.smooth((t - 0.2) / 0.25))
			elseif t < KEYS then
				local u = 1 - (1 - math.clamp((t - OUT - 0.04) / (STAND - OUT - 0.04), 0, 1)) ^ 3
				local x = t - STAND
				return CFrame.lookAt(spot, V(set.X, spot.Y, set.Z)) * CFrame.Angles(0.5 * (1 - u), (1 - u) * 2 * math.pi, (1 - u) * 0.6) + (inside - spot) * (1 - u) + V(0, 2.4 * math.sin(math.pi * u) + 0.22 * math.sin(3 * x), 0)
			elseif t < HOME then
				local p, d = player(t)
				return k.Flyer(p, d, -0.28 + 0.12 * math.sin(6 * t), 52)
			end
			return into(t)
		end,
		Step = function(t)
			local cam = workspace.CurrentCamera.CFrame
			if bank then
				local x = math.max(0, t - 0.48)
				bank.Size = whole * (if t < OUT then 1.5 + 0.9 * math.min(x, 0.07) else 1)
				bank.CFrame = if t < OUT then CFrame.lookAt(hit + way * 15 - V(0, 2, 0), hit) elseif t < KEYS then set * CF(12, -11.5, -37) elseif t < HOME then CF(arch(-0.04)) * set.Rotation * CF(-14, -6, -8) else AWAY
			end
			for _, c in crown do
				local x = (t - OUT - 0.06 - 0.02 * c[3]) / 0.45
				local u = 1 - (1 - math.clamp(x, 0, 1)) ^ 3
				local size = u * (1 - k.smooth((t - 1.9) / 0.4))
				if c[1] then
					c[1].CFrame = if x <= 0 or t >= KEYS then AWAY else set * CF(4 + math.cos(c[2]) * (19 * u + 2 * x), -5 + math.sin(c[2]) * (11.5 * u) - 0.25 * x * x, -27) * CFrame.Angles(0.3 * x, 0.4 * x + c[3], 0.2 * c[3])
					c[1].Size = V(5, 3.1, 4.3) * math.max(size, 0.02)
				end
			end
			for i, s in stains do
				local part = s.Part
				if not part or t < OUT then
					continue
				end
				if t < s.Off and not s.Weld then
					part.Anchored, part.Massless = false, true
					s.Weld = Instance.new("Weld")
					s.Weld.Part0, s.Weld.Part1 = s.On, part
					s.Weld.C0 = CF(s.At * s.On.Size / 2) * CFrame.Angles(i, i * 2, 0)
					s.Weld.Parent = part
				elseif t >= s.Off and s.Weld and not s.From then
					s.From = part.Position
					s.Side = if set:VectorToObjectSpace(s.From - spot).X < 0 then -1 else 1 -- outward, never across his face
					s.Weld:Destroy()
					part.Anchored = true
				end
				if s.From then
					local x = t - s.Off
					if t >= KEYS then
						part.CFrame = AWAY
					elseif s.Lens then
						local u = math.min(x / 0.17, 1)
						local on = cam * (s.Lens - V(0, 0.22 * math.max(0, x - 0.3) ^ 2, 0))
						part.CFrame = CF(s.From:Lerp(on, u * u)) * cam.Rotation * CFrame.Angles(0, 0, i)
						part.Size = if u < 1 then s.Full else s.Full * V(0.38, 0.5, 0.13) * (1 + 0.4 * math.exp(-9 * (x - 0.17)))
					else
						local a = i * 2.4
						local v = if i == 1 then V(3.5, 3, 1.5) else V(s.Side * (0.4 + 0.6 * math.abs(math.cos(a))), 0.55 + 0.45 * math.sin(a), 0.15 + 0.35 * math.sin(a * 1.7)) * (22 + i % 4 * 4)
						part.CFrame = CF(s.From + set:VectorToWorldSpace(v) * x - V(0, 16 * x * x, 0)) * CFrame.Angles(x * 7 + i, x * 5, 0)
					end
				end
			end
			for i, key in keys do
				local x = t - key[3]
				local y = -0.7 * math.exp(-(x / 0.05) ^ 2) + if x > 0 then 2.8 * math.exp(-4.5 * x) * math.sin(11 * x) else 0
				key[1].CFrame = if t < KEYS or t >= HOME then AWAY else key[2] * CF(0, y, 0) * CFrame.Angles(0, 0, 0.1 * y * (if i % 2 == 0 then 1 else -1))
				key[1].Color = key[4]:Lerp(WHITE, if x > 0 then 0.6 * math.exp(-7 * x) else 0)
			end
		end,
		Slow = { { At = SHAKE + 0.13, Speed = 0.28, For = 0.28, In = 0.05, Out = 0.12 } },
		Cues = cues,
	}
end

------------------------------------------------------------------------------------------------ 3 Thunder Spire

local DARK = { ExposureCompensation = -3.1, Brightness = 0.4, Ambient = rgb(16, 20, 44), OutdoorAmbient = rgb(16, 20, 44) }
local FLASH = { ExposureCompensation = 0.3, Brightness = 2.6, Ambient = rgb(150, 176, 226), OutdoorAmbient = rgb(160, 190, 240) }

Near[3] = function(k)
	local him = k.him
	local NIGHT, ZAP, HOME, SWAP, LENGTH = 0.5, 2.3, 3.65, 4.2, 4.65
	local STRIKES = { 0.64, 1.2, 1.76 } -- 0.67 real seconds apart: never three flashes in one
	local set = k.Set(0.85) * CFrame.Angles(0, -14 * D, 0) * CFrame.Angles(11 * D, 0, 0) -- past the foot of the spire into the whirl of the storm
	local up = V(0, 1, 0)
	local places = { set * V(9, 5.6, -33), set * V(-7.4, -1.6, -22), set * V(3.4, -1, -14.5), set * V(0.4, -1, -9.4) }
	local into, back, look = k.Out("rush", HOME, SWAP, LENGTH)
	k.Fx("SpireSpark", FXKit.layers(fx(T.lightning, 3, { 0.9, 1.9, 0.5 }, 0.3, 3, FXKit.cs(WHITE, rgb(110, 230, 255)), { book = "loop" })))
	k.Fx("SpireBlast", FXKit.layers(fx(T.spark, 22, { 0.5, 0.5, 0.1 }, 0.7, 34, FXKit.cs(WHITE, rgb(110, 230, 255)), { accel = V(0, -40, 0) })))

	-- in the dark there is nothing of him but his eyes
	local eyes = k.Keep(Instance.new("Model"))
	eyes.Name = "Eyes"
	local eye = {}
	for i = 1, 2 do
		eye[i] = k.Part({ Material = Enum.Material.Neon, Color = WHITE, CFrame = AWAY, Size = V(0.4, 0.62, 0.1), Parent = eyes })
	end
	local shine = Instance.new("Highlight") -- as bright as ever while the exposure is down
	shine.FillColor, shine.FillTransparency, shine.OutlineTransparency, shine.DepthMode = WHITE, 0, 1, Enum.HighlightDepthMode.Occluded
	shine.Parent = eyes
	local own = {} -- the light he brings along himself: his edge and his lamp
	for _, d in him.Model:GetDescendants() do
		if d:IsA("PointLight") or d:IsA("Highlight") then
			table.insert(own, d)
		end
	end
	local function dark(on)
		for _, d in own do
			d.Enabled = not on
		end
	end
	local puffs = {}
	for i = 1, if k.Phone then 5 else 9 do
		local p = k.Cloud("Wad" .. (i % 2 + 1), 0.24, AWAY, rgb(206, 210, 222):Lerp(WHITE, i % 4 / 3))
		puffs[i] = p and { p, p.Size }
	end

	-- hair and wings on end
	local joints, hair = wingJoints(him), {}
	for _, j in joints do
		j[4] = j[1].C0
	end
	for _, d in him.Model:GetChildren() do
		local handle = d:IsA("Accessory") and d.AccessoryType == Enum.AccessoryType.Hair and d:FindFirstChild("Handle")
		local weld = handle and handle:FindFirstChildWhichIsA("Weld")
		if weld then
			table.insert(hair, { handle, handle.Size, weld, weld.C0, handle:FindFirstChildOfClass("SpecialMesh") })
		end
	end
	local function onEnd(on)
		for _, j in joints do
			j[1].C0 = j[4] * CFrame.Angles(0, 0, if on and not j[3] then j[2] * 30 * D else 0)
		end
		for _, h in hair do
			local grow = h[2].Y * 0.55
			if h[5] then
				h[5].Scale = if on then h[5].Scale * V(1.1, 1.55, 1.1) else h[5].Scale / V(1.1, 1.55, 1.1)
			else
				h[1].Size = if on then h[2] * V(1.1, 1.55, 1.1) else h[2]
			end
			h[3].C0 = if on then CF(0, -grow / 2, 0) * h[4] else h[4]
		end
	end
	local standing = false
	local function strike(i, at, wide, near)
		return { At = STRIKES[i], Do = function()
			k.Light(FLASH, 0.03)
			dark(false)
			k.Bolt(at, k.Accent, wide, false, near)
		end }, { At = STRIKES[i] + 0.12, Do = function()
			k.Light(DARK, 0.22)
		end }, { At = STRIKES[i] + 0.2, Do = function()
			dark(true)
		end }
	end
	local function crackle(t, right, up) -- what is left of it runs over his hands, feet and hair
		return { At = t, Do = function() k.Emit("SpireSpark", CF(places[4] + set:VectorToWorldSpace(V(right, up, 0.6))), nil, 1) end }
	end
	local a1, b1, c1 = strike(1, set * V(-9, -30, -90), 9, 30)
	local a2, b2, c2 = strike(2, set * V(11, -24, -58), 6, 16)
	local a3, b3, c3 = strike(3, set * V(-13, -16, -36), 4, 9)
	return {
		Swap = SWAP, Length = LENGTH, Pace = 1.2,
		Shots = {
			{ At = 0, Cam = function() return k.RaceEye(k.T()) end, Look = function() return (k.Race(k.T())) end, Mm = { 18, 24 }, Hand = 0.25, Ease = "In" },
			{ At = NIGHT, Cam = { set * V(0, 0.4, 3.5), set * V(0, 0, 0) }, Look = set * V(0, 0.6, -20), Mm = { 23, 26 }, Hand = 0.3, Ease = "Linear" },
			{ At = ZAP, Cam = { set * V(-1.2, -0.6, 0.6), set * V(0.6, -0.9, -0.8) }, Look = set * V(0.3, 0, -9.4), Mm = { 21, 26 }, Roll = { -5, 3 }, Hand = 0.5, Ease = "Out" },
			{ At = HOME, Cam = function() return back(k.T()) end, Look = function() return look(k.T()) end, Mm = 17.1, Ease = "Linear" },
		},
		Him = function(t)
			if t < NIGHT then
				local p, way, roll = k.Race(t)
				return k.Flyer(p, way, roll, 55)
			elseif t < ZAP then
				local lens = set.Position
				if t < STRIKES[1] + 0.2 then -- he flies, and knows nothing
					local x = t - NIGHT
					return k.Flyer(places[1] - set.RightVector * 14 * (x - 0.15), (-set.RightVector + set.LookVector * -0.5 + V(0, 0.12, 0)).Unit, 0.2, 50)
				end
				local n = if t < STRIKES[2] + 0.2 then 2 else 3
				local u = k.smoother((t - STRIKES[n - 1] - 0.2) / 0.3)
				local p = places[n - 1]:Lerp(places[n], u) + V(0, 1.6 * math.sin(math.pi * u), 0)
				local turn = if n == 2 then -0.5 else 0.12 -- he sneaks across the picture with an eye on us, then stands before us
				return CFrame.lookAt(p, V(lens.X, p.Y, lens.Z)) * CFrame.Angles(0, turn, 0)
			elseif t < HOME then
				local x, fall = t - ZAP, math.max(0, t - 3.32)
				local p = places[4] + V(0, 1.1 * math.exp(-6 * x) * math.sin(16 * x) - 62 * fall * fall, 0)
				local lens = set.Position
				return CFrame.lookAt(p, V(lens.X, p.Y, lens.Z)) * CFrame.Angles(0, 0, -math.min(9 * fall * fall * 3, 1.5)) * CFrame.Angles(0.06, 0, 0)
			end
			return into(t)
		end,
		Step = function(t)
			local head = him.HeadAt()
			local lens = workspace.CurrentCamera.CFrame.Position
			local lit = false
			for _, s in STRIKES do
				lit = lit or t >= s and t < s + 0.17
			end
			local see = t > 0.32 and t < ZAP and not lit
			local blink = if (t % 0.62) > 0.54 or t < 0.36 then 0.12 else 1
			for i, e in eye do
				local face = CFrame.lookAt(head, lens)
				e.Size = V(0.4, 0.62 * blink, 0.1)
				e.CFrame = if see and t > NIGHT then face * CF((i - 1.5) * 0.66, 0.05, -0.85) else AWAY
			end
			for i, q in puffs do -- the first is his cough, the others rise from him
				local born = if i == 1 then 2.98 else ZAP + 0.24 + 0.1 * (i - 2)
				local x = (t - born) / (if i == 1 then 0.5 else 0.9)
				if x <= 0 or x >= 1 or t >= HOME then
					q[1].CFrame = AWAY
				else
					local face = CFrame.lookAt(head, lens)
					local side = if i % 2 == 0 then 1 else -1
					local from = if i == 1 then V(0.7 + 1.7 * x, -0.6 - 0.8 * x, -1 - 1.4 * (1 - (1 - x) ^ 2)) else V(side * (0.7 + i % 3 * 1.1 + 0.7 * x), 0.9 - i % 3 * 0.9 + 4.4 * x, 0.9)
					q[1].CFrame = face * CF(from) * CFrame.Angles(x * 2 + i, x + i, 0)
					q[1].Size = q[2] * ((if i == 1 then 0.75 else 0.8 + 0.25 * (i % 3)) * math.sin(math.pi * x ^ 0.6) + 0.02)
				end
			end
		end,
		Slow = { { At = ZAP + 0.05, Speed = 0.35, For = 0.24, In = 0.03, Out = 0.12 } },
		Cues = {
			{ At = 0.02, Sfx = "CueWonder", Opts = { FadeIn = 0.4 } },
			{ At = 0, Sfx = "WhooshBig" },
			{ At = 0, Do = function() him.Wings("open") end },
			{ At = 0.03, Do = function() k.Light(DARK, 0.3) end },
			{ At = 0.1, Sfx = "StormGust" },
			{ At = 0.3, Do = function() dark(true) end },
			{ At = NIGHT, Do = function()
				him.Cut()
				him.Rim(1) -- so that each strike draws his edge
			end },
			{ At = NIGHT, Sfx = "Hush", Opts = { For = 0.14, To = 0.1 } },
			a1, b1, c1, a2, b2, c2, a3, b3, c3,
			{ At = STRIKES[1], Sfx = "HitThunder2", Opts = { Volume = 0.55 } },
			{ At = STRIKES[1] + 0.2, Do = function()
				him.Act("tiptoe", 0.01)
				him.Gaze(function() return workspace.CurrentCamera.CFrame.Position end)
			end },
			{ At = STRIKES[2], Sfx = "HitThunder1", Opts = { Volume = 0.7 } },
			{ At = STRIKES[2] + 0.2, Do = function() him.Act("shiver", 0.01) end },
			{ At = STRIKES[3], Sfx = "HitThunder2", Opts = { Volume = 0.85 } },
			{ At = ZAP, Sfx = "HitThunder1" },
			{ At = ZAP, Shake = { 1.4, 0.5 }, Do = function()
				him.Cut()
				him.Gaze(nil)
				k.Light(FLASH, 0.03)
				dark(false)
				him.Act("zapped", 0.01)
				him.Tremble(1)
				standing = true
				onEnd(true)
				k.Bolt(places[4] + V(0, 3.4, 0), k.Accent, 2, false, 3)
				k.Emit("SpireBlast", CF(places[4]), nil, 1)
			end },
			{ At = ZAP + 0.05, Sfx = "HairFizz" },
			{ At = ZAP + 0.14, Do = function() k.Day(3, 0.4, -0.3) end },
			{ At = ZAP + 0.16, Sfx = "CloudCrackle" },
			crackle(ZAP + 0.12, 2.6, 2), crackle(ZAP + 0.24, -2.4, 1.6), crackle(ZAP + 0.36, 1.6, -2.4), crackle(ZAP + 0.5, -2, -2.2), crackle(ZAP + 0.7, 0.2, 3.4), crackle(ZAP + 0.88, 2.6, 1.8),
			{ At = ZAP + 0.5, Sfx = "CloudCrackle", Opts = { Volume = 0.6 } },
			{ At = ZAP + 0.5, Do = function() him.Tremble(0.15) end },
			{ At = 2.96, Do = function() him.Act("zapped", 0.06, { Waist = V(-0.3, 0, 0), Neck = V(-0.25, 0, 0) }) end }, -- the cough
			{ At = 2.98, Sfx = "StaminaSputter", Opts = { Volume = 0.7 } },
			{ At = 3.14, Do = function() him.Act("zapped", 0.12) end },
			{ At = 3.34, Sfx = "WhooshLow", Opts = { Volume = 0.7, Pitch = 1.2 } },
			{ At = HOME, Keep = true, Do = function()
				k.Day(3, 0.3)
				dark(false)
				if standing then
					onEnd(false)
				end
				him.Cut()
				him.Gaze(nil)
				him.Rim(0)
				him.Tremble(0)
				him.Act("flight", 0.05)
				him.Wings("beat")
			end },
			{ At = HOME, Sfx = "WhooshFast" },
			{ At = HOME + 0.25, Sfx = "WhooshBy" },
			{ At = HOME + 0.35, Sfx = "WingFlapBig" },
			{ At = HOME + 0.1, Do = function() k.Lines(0.8, WHITE) end },
			{ At = HOME + 0.4, Sfx = "ChoirHit", Opts = { Volume = 0.6 } },
		},
	}
end

------------------------------------------------------------------------------------------------ 4 Starlight Orbit

Near[4] = function(k)
	local him = k.him
	local FLOAT, FALL, SWAP, LENGTH = 0.7, 3.1, 4.05, 4.5
	local eye0 = k.View(0.8)
	local set = CFrame.lookAt(eye0, k.Look)
	local spot = set * V(1.6, -0.6, -15) -- where he floats
	local toLens = (eye0 - spot).Unit
	local into, back, look = k.Out("drop", FALL, SWAP, LENGTH, { Spin = 1 })
	-- what floats there with him: rounded blocks of the station's colours
	local bits = {}
	for i = 1, if k.Phone then 7 else 13 do
		local a, far = i * 2.4, 6 + (i * 37 % 11)
		local size = 0.5 + (i * 29 % 10) / 10 * 1.3
		local part = k.Part({ Name = "OrbitBit", Material = if i % 3 == 0 then Enum.Material.Neon else Enum.Material.SmoothPlastic, Color = ({ rgb(120, 210, 255), rgb(232, 238, 255), rgb(96, 104, 190) })[i % 3 + 1], Size = V(size, size, size), CFrame = CF(0, 5000, 0) })
		table.insert(bits, { part, V(math.cos(a) * far, math.sin(a) * far * 0.62, -15 - (i * 53 % 17)), i })
	end
	return {
		Swap = SWAP, Length = LENGTH, Pace = 1.2,
		Shots = {
			{ At = 0, Cam = function() return k.RaceEye(k.T()) end, Look = function() return (k.Race(k.T())) end, Mm = { 18, 26 }, Roll = { 0, -24 }, Hand = 0.15, Ease = "In" },
			-- upside down at first, so he looks upright and the land does not; then it goes round
			{ At = FLOAT, Cam = { set * V(0.4, 0.3, 1.5), set * V(0.8, 0, -0.6), set * V(0, -0.4, -2.4) }, Look = spot + V(0, 0.4, 0), Mm = { 27, 33 }, Roll = { 172, 0 }, Hand = 0.25, Ease = "InOut" },
			{ At = FALL, Cam = function() return back(k.T()) end, Look = function() return look(k.T()) end, Mm = 17.1, Ease = "Linear" },
		},
		Him = function(t)
			if t < FLOAT then
				local p, way, roll = k.Race(t)
				return k.Flyer(p, way, roll + 1.4 * k.smooth(t / FLOAT), 55)
			elseif t < FALL then
				local x = t - FLOAT
				local gone = math.max(0, t - (FALL - 0.22)) -- his weight is back
				local tip = math.sin(x * 1.7) * 0.22 + 0.9 * k.smoother((t - 2.2) / 0.9) -- the rowing begins to turn him
				return CFrame.lookAt(spot, spot + toLens) * CFrame.Angles(0, 0, math.pi) * CFrame.Angles(tip, 0.3 * math.sin(x * 1.1), 0.1 * math.sin(x * 2.3)) + V(0, 0.5 * math.sin(x * 1.9) - 190 * gone * gone, 0)
			end
			return into(t)
		end,
		Step = function(t)
			local x = t - FLOAT
			local gone = math.max(0, t - (FALL - 0.22))
			for _, b in bits do
				local at, i = b[2], b[3]
				b[1].CFrame = if x < 0 or t > FALL + 0.1 then CF(0, 5000, 0)
					else set * CF(at + V(math.sin(x * 0.7 + i) * 0.8, math.cos(x * 0.6 + i * 2) * 0.9, 0)) * CFrame.Angles(x * 0.8 + i, x * 0.6 + i * 2, i) - V(0, 120 * gone * gone, 0)
			end
		end,
		Slow = { { At = 0.16, Speed = 0.35, For = 0.25, In = 0.06, Out = 0.2 } },
		Cues = {
			{ At = 0.02, Sfx = "CueWonder", Opts = { FadeIn = 0.4 } },
			{ At = 0, Sfx = "WhooshBig" },
			{ At = 0, Do = function()
				him.Wings("open")
				him.Act("horizonAwe", 0.2)
			end },
			{ At = 0.45, Sfx = "WhooshLow", Opts = { Volume = 0.7 } },
			{ At = FLOAT - 0.05, Sfx = "Hush", Opts = { For = 1.6, To = 0.12 } },
			{ At = FLOAT, Do = function()
				him.Cut()
				him.Rim(0.7)
				him.Act("scratchHead", 0)
				him.Gaze(function() return workspace.CurrentCamera.CFrame.Position end)
			end },
			{ At = FLOAT + 0.35, Sfx = "SparkleRise", Opts = { Volume = 0.5 } },
			{ At = 1.75, Do = function() -- the picture has gone round: it is him
				him.Act("startleJump")
				him.Mark("shock")
				him.Face("awe")
			end },
			{ At = 1.75, Sfx = "HitMagic", Opts = { Volume = 0.6 } },
			{ At = 1.8, Do = function() k.Answer(1) end },
			{ At = 2.2, Do = function()
				him.Act("orbitRow")
				him.Mark("sweat")
			end },
			{ At = 2.25, Sfx = "FeatherFlutter", Opts = { Volume = 0.7 } },
			{ At = FALL - 0.24, Sfx = "DiveWhoosh" },
			{ At = FALL - 0.22, Do = function() him.Act("startled", 0.1) end },
			{ At = FALL, Do = function()
				him.Cut()
				him.Gaze(nil)
				him.Rim(0)
				him.Act("flight", 0.3)
				him.Wings("open")
			end },
			{ At = FALL + 0.5, Sfx = "WingFlapBig" },
			{ At = FALL + 0.5, Shake = { 0.6, 0.3 }, Do = function()
				him.Wings("beat")
				k.Lines(0.7, WHITE)
			end },
			{ At = FALL + 0.55, Sfx = "ChoirHit", Opts = { Volume = 0.7 } },
		},
	}
end

------------------------------------------------------------------------------------------------ 5 Lunar Crater

Near[5] = function(k)
	local him = k.him
	local OUT, SPRING, HOME, SWAP, LENGTH = 0.52, 3.04, 3.4, 4, 4.5
	-- high over the land: over the edge of this ground look only the sky and the tops of the hills. The Earth hangs in the painted sky, and
	-- that sways (Flight/SkyMotion): the stage turns with it, so that he always leaps before the Earth
	local painted = game:GetService("Lighting"):FindFirstChildOfClass("Sky")
	local sway = if painted then painted.SkyboxOrientation.Y else 0
	local set = CF(k.Set(0.85).Position + V(0, 48, 0)) * CFrame.Angles(0, (sway - 70) * D, 0)
	local into, back, look = k.Out("rise", HOME, SWAP, LENGTH)
	k.Fx("MoonDust", FXKit.layers(fx(T.smoke, 9, { 2, 5, 7 }, 1, 20, FXKit.cs(rgb(222, 224, 236), rgb(176, 180, 204)), ONCE)))
	k.Fx("MoonGrit", FXKit.layers(fx(T.dust, 14, { 0.4, 0.5, 0.1 }, 1.1, 26, FXKit.cs(WHITE), { accel = V(0, -16, 0) })))
	-- his leaps: from, to, off, down again, how high
	local LEAPS = { { V(-22, 0, -92), V(-7, 0, -53), 0.2, 1, 15 }, { V(-7, 0, -53), V(9, 0, -36), 1.08, 1.86, 15 }, { V(9, 0, -36), V(0, 0, -12.5), 1.94, 2.66, 8.5 } }
	local LAST = LEAPS[3]
	-- each landing runs through the ground as a wave: how far it has lifted p. Under his last one the ground stays down until it throws him
	local function wave(p, t)
		local y = 0
		for i, l in LEAPS do
			local far = (p - l[2]).Magnitude
			local x = t - l[4] - far / 80
			if x > 0 and i == 3 and far < 1 then
				y += if t < SPRING then -1.3 * k.smoother(x / 0.12) else -1.3 * math.exp(-6 * (t - SPRING)) * math.cos(14 * (t - SPRING))
			elseif x > 0 then
				y += (if far < 1 then -1 else 1) * (2.8 - 0.5 * i) / (1 + far / 24) * math.exp(-4.5 * x) * math.sin(13 * x)
			end
		end
		return y
	end

	-- the ground: rows of soft slabs, small before the lens and larger with the distance. { how far ahead, how deep, how many, how wide }
	local slabs, rng = {}, Random.new(5)
	for _, row in if k.Phone then { { -3, 8, 2, 13 }, { -12, 10, 3, 17 }, { -23.5, 13, 3, 28 }, { -38, 16, 3, 43 }, { -61, 30, 3, 70 } } else { { -3, 8, 3, 7.4 }, { -12, 10, 5, 9.4 }, { -23.5, 13, 5, 14.5 }, { -38, 16, 6, 18 }, { -61, 30, 6, 28 } } do
		for i = 1, row[3] do
			local size = V(row[4] * 1.03, 5 + row[4] * 0.16, row[2] * 1.05)
			local at = V((i - (row[3] + 1) / 2) * row[4], 0, row[1])
			local up, feel = rng:NextNumber(-0.012, 0.014) * (12 - row[1]), at -- the further off the rougher
			for _, l in LEAPS do
				if math.abs(l[2].X - at.X) <= row[4] / 2 and math.abs(l[2].Z - at.Z) <= row[2] / 2 then
					up, feel = 0, l[2] -- he stands on this one: it moves as he does
				end
			end
			table.insert(slabs, { soft(k, size, rgb(214, 216, 230):Lerp(rgb(166, 170, 198), rng:NextNumber())), at + V(0, up - size.Y / 2, 0), feel, CFrame.Angles(0, rng:NextNumber(-3, 3) * D, 0) })
		end
	end
	-- what lies on it: boulders, and pebbles that hop at each landing
	local stones = {}
	for i, q in { { V(-4.6, 0, -7.5), 0.9 }, { V(4.4, 0, -6.4), 0.7 }, { V(-25, 0, -33), 0.9, true }, { V(7.6, 0, -13), 1.2 }, { V(31, 0, -45), 1.3, true }, { V(-8.4, 0, -15), 1.1 }, { V(2.8, 0, -4.6), 0.42 }, { V(-47, 0, -63), 1.8, true } } do
		if not k.Phone or i <= 3 then
			local color = rgb(200, 203, 222):Lerp(rgb(160, 164, 194), i % 3 / 2)
			table.insert(stones, { if q[3] then k.Cloud("Wad" .. (i % 2 + 1), q[2], AWAY, color) else soft(k, V(1.1, 0.8, 1) * q[2], color), q[1], q[3] == true, i })
		end
	end
	local puffs = {}
	for i = 1, if k.Phone then 7 else 12 do
		local p = k.Cloud("Wad" .. (i % 2 + 1), 0.3, AWAY, rgb(238, 240, 248))
		table.insert(puffs, { p, p and p.Size })
	end
	-- and what he leaves behind: a crater
	local rims = {}
	for i = 1, if k.Phone then 0 else 14 do
		local l, a = LEAPS[(i - 1) // 7 + 1], (i % 7 + rng:NextNumber(-0.15, 0.15)) * 2 * math.pi / 7
		table.insert(rims, { soft(k, V(6.4, 2.6, 2.8) * rng:NextNumber(0.85, 1.1), rgb(222, 224, 238)), CF(l[2] + V(math.cos(a) * 6.6, 0, math.sin(a) * 6.6)) * CFrame.Angles(0, math.pi / 2 - a, 0), l })
	end

	local function place(t) -- where he is on his way, which way he looks, how far along the leap (0 = he stands)
		for i, l in LEAPS do
			if t < l[4] then
				local u = math.clamp((t - l[3]) / (l[4] - l[3]), 0, 1)
				return l[1]:Lerp(l[2], u) + V(0, 3 + 4 * l[5] * u * (1 - u) + (1 - u) * wave(l[1], math.min(t, l[3])), 0), ((l[2] - l[1]).Unit * 0.6 + V(0, 0, 1)).Unit, u
			end
		end
		return LAST[2] + V(0, 3 + wave(LAST[2], math.min(t, SPRING - 0.001)) + 58 * math.max(0, t - SPRING), 0), V(0, 0, 1), 0
	end
	local function lens(t)
		local at = V(0.7 - 0.25 * t, 0, 1.4 - 0.5 * t)
		return at + V(0, 1.9 + 0.7 * wave(at, t), 0)
	end
	local cues = {
		{ At = 0.02, Sfx = "CueWonder", Opts = { FadeIn = 0.4 } },
		{ At = 0, Sfx = "WhooshBig" },
		{ At = 0, Do = function() him.Wings("open") end },
		{ At = 0.1, Do = function() him.Act("moonStrideR", 0.2) end }, -- legs out, the ground is coming
		{ At = 0.3, Sfx = "Hush", Opts = { For = 2.5, To = 0.2 } }, -- no air up here
		{ At = OUT, Do = function()
			him.Cut()
			him.Rim(0.6)
			him.Face("laugh")
			him.Act("moonStrideL", 0.01)
		end },
		{ At = LAST[4] + 0.1, Do = function() him.Gaze(function() return workspace.CurrentCamera.CFrame.Position end) end },
		{ At = SPRING, Do = function()
			him.Rim(1)
			him.Act("moonOver", 0.1)
			him.Wings("beat")
			k.Emit("MoonDust", set * CF(LAST[2]), nil, 0.7)
		end },
		{ At = SPRING, Sfx = "HitSub" },
		{ At = SPRING, Sfx = "MoonBoing" },
		{ At = SPRING, Shake = { 0.6, 0.3 } },
		{ At = SPRING + 0.02, Sfx = "WhooshBig" },
		{ At = SPRING + 0.05, Sfx = "SparkleRise", Opts = { Volume = 0.6 } },
		{ At = HOME, Keep = true, Do = function()
			him.Cut()
			him.Gaze(nil)
			him.Rim(0)
			him.Tremble(0)
			him.Act("flight", 0.3)
			him.Wings("beat")
		end },
		{ At = HOME, Sfx = "WhooshBy" },
		{ At = HOME + 0.4, Sfx = "WingFlapBig" },
		{ At = HOME + 0.42, Do = function() k.Lines(0.7, WHITE) end },
		{ At = HOME + 0.45, Sfx = "ChoirHit", Opts = { Volume = 0.6 } },
	}
	for i, l in LEAPS do
		local down = CF(set * l[2])
		table.insert(cues, { At = l[4] - 0.13, Do = function() him.Act("moonTouch", 0.13) end })
		table.insert(cues, { At = l[4], Shake = { 0.3 * i, 0.35 }, Do = function()
			k.Emit("MoonGrit", down, nil, 1.5 - 0.3 * i)
			if i < 3 then -- the last one is too near for smoke: we want to see his face
				k.Emit("MoonDust", down, nil, 1.5 - 0.3 * i)
			end
		end })
		table.insert(cues, { At = l[4], Sfx = "LandingBoom", Opts = { Volume = 0.3 + 0.23 * i } })
		table.insert(cues, { At = l[4] + 0.05, Sfx = "RockDebris", Opts = { Volume = 0.12 * i } })
		if i > 1 then
			table.insert(cues, { At = l[3], Do = function() him.Act(if i == 2 then "moonStrideR" else "moonStrideL", 0.24) end })
			table.insert(cues, { At = l[3], Sfx = "WhooshLow", Opts = { Volume = 0.45 } })
		end
	end
	return {
		Swap = SWAP, Length = LENGTH, Pace = 1.2,
		Shots = {
			{ At = 0, Cam = function() return k.RaceEye(k.T()) end, Look = function() return (k.Race(k.T())) end, Mm = { 18, 23 }, Hand = 0.15, Ease = "In" },
			-- one look, down in the dust: it waits for him, and looks after him
			{ At = OUT, Cam = function() return set * lens(k.T()) end, Look = function()
				local t = k.T()
				local p = place(t)
				return set * V(p.X * 0.3, 2.2 + p.Y * 0.45, -34):Lerp(p, k.smoother((t - SPRING) / 0.16))
			end, Mm = { 20, 22 }, Roll = { -2, 1 }, Hand = 0.12, Ease = "Linear" },
			{ At = HOME, Cam = function() return back(k.T()) end, Look = function() return look(k.T()) end, Mm = 17.1, Ease = "Linear" },
		},
		Him = function(t)
			if t < OUT then
				local p, way, roll = k.Race(t)
				local x = math.max(0, t - 0.12)
				return k.Flyer(p - V(0, 34 * x * x, 0), way, roll, 55 - 43 * k.smooth(x / 0.25))
			elseif t < HOME then
				local p, way, u = place(t)
				return set * (CFrame.lookAt(p, p + way) * CFrame.Angles(if u > 0 then 0.55 * (u - 0.45) else 0, 0, if u > 0 then 0.1 * math.sin(9 * t) else 0))
			end
			return into(t)
		end,
		Step = function(t)
			local on = t >= OUT and t < HOME
			for _, q in slabs do
				q[1].CFrame = if on then set * CF(q[2] + V(0, wave(q[3], t), 0)) * q[4] else AWAY
			end
			for _, q in stones do
				local p, hop = q[2], 0
				for i, l in LEAPS do
					local x = (t - l[4] - (p - l[2]).Magnitude / 80) / 0.62
					if x > 0 and x < 1 and not q[3] then
						hop = (1.1 + 0.5 * i) * 4 * x * (1 - x)
					end
				end
				if q[1] then
					q[1].CFrame = if on then set * CF(p + V(0, wave(p, t) + hop + q[1].Size.Y * 0.32, 0)) * CFrame.Angles(hop * 0.9, q[4], hop * 0.5) else AWAY
				end
			end
			for _, q in rims do
				local x = t - q[3][4] - 0.04
				q[1].CFrame = if on and x > 0 then set * CF(0, 0.5 + wave(q[3][2], t) * -0.5 - 3 * math.exp(-9 * x) * math.cos(15 * x), 0) * q[2] else AWAY
			end
			local last, x = nil, 0
			for i, l in LEAPS do
				if t >= l[4] then
					last, x = i, (t - l[4]) / 0.74
				end
			end
			for i, q in puffs do
				if not q[1] then
					continue
				elseif not on or not last or x >= 1 then
					q[1].CFrame = AWAY
				else
					local at = LEAPS[last][2]
					local gap = if last == 3 then 1.1 else 0 -- none of them into the lens
					local a = math.pi / 2 + gap + (2 * math.pi - 2 * gap) * (i - 0.5) / #puffs
					local far = 1 - (1 - x) ^ 3
					local wide = if last == 3 then 9 else 15
					q[1].CFrame = set * CF(at + V(math.cos(a) * (2 + wide * far), 0.5 + 2.6 * math.sin(math.pi * x ^ 0.7), math.sin(a) * (2 + wide * far))) * CFrame.Angles(i, i * 2 + x, i)
					q[1].Size = q[2] * ((if last == 3 then 1 else 1 - at.Z / 30) * math.sin(math.pi * x ^ 0.55) + 0.02)
				end
			end
		end,
		Slow = { { At = LAST[4] + 0.06, Speed = 0.4, For = 0.2, In = 0.05, Out = 0.1 } },
		Cues = cues,
	}
end

------------------------------------------------------------------------------------------------ 6 Zodiac Nebula

-- the crab, its right half (the left one is the same): the star's place in studs, how large, the second it comes up, where the claws take it
-- when they shut; Phone = a small device has this star too
local CRAB = {
	top = { V(5.2, 6.6, 0), 0.42, 0.4 }, shoulder = { V(11.5, 3.2, 0), 0.55, 0.4 }, hip = { V(9.5, -5.2, 0), 0.42, 0.78 }, low = { V(3.6, -9, 0), 0.42, 0.9 },
	knee1 = { V(18.5, -6, 0), 0.42, 1.06 }, foot1 = { V(23.5, -12.4, 0), 0.42, 1.18 }, knee2 = { V(12.6, -9.8, 0), 0.36, 1.12 }, foot2 = { V(14.8, -14, 0), 0.42, 1.24 },
	elbow = { V(19.5, 1.2, 0), 0.42, 1.3, V(17.5, 3.6, 4) }, wrist = { V(22.5, 7, 0), 0.5, 1.4, V(12.6, 8.8, 6) }, claw1 = { V(28.4, 12.2, 0), 0.6, 1.52, V(5.4, 6.4, 7), Phone = true }, claw2 = { V(18.6, 13.4, 0), 0.6, 1.52, V(4.6, 1.2, 7), Phone = true },
	eye = { V(5.8, 12, 0), 1, 1.74, Phone = true },
}
local JOINS = { { "top", "shoulder" }, { "shoulder", "hip" }, { "wrist", "claw1" }, { "wrist", "claw2" }, { "top", "eye" },
	{ "hip", "low", Big = true }, { "hip", "knee1", Big = true }, { "knee1", "foot1", Big = true }, { "hip", "knee2", Big = true }, { "knee2", "foot2", Big = true }, { "shoulder", "elbow", Big = true }, { "elbow", "wrist", Big = true },
	{ "hip", "foot1", Small = true }, { "shoulder", "wrist", Small = true } }

Near[6] = function(k)
	local him = k.him
	local OUT, BLINK, REACH, DASH, SNAP, HOME, SWAP, LENGTH = 0.46, 2, 2.3, 2.54, 2.64, 3.06, 3.78, 4.6
	local FAR = 82 -- from here it fills the picture
	local set = k.Set(0.85) * CFrame.Angles(0, 60 * D, 0) * CFrame.Angles(10 * D, 0, 0) -- away from the towers, into the open nebula
	local sky = set * CF(0, 0, -FAR) -- the sign hangs in this plane, he in its middle
	local into, back, look = k.Out("over", HOME, SWAP, LENGTH)
	for _, side in { "R", "L" } do
		k.Fx("SignPop" .. side, FXKit.layers(fx(T.star4, 1, { 1, 6, 0.4 }, 0.5, 0, FXKit.cs(WHITE, rgb(255, 220, 130))), fx(T.twinkle, 4, { 0.6, 1.6, 0.2 }, 0.6, 9, FXKit.cs(rgb(255, 236, 170)), { book = "loop" })))
	end
	k.Fx("SignHeart", FXKit.layers(fx(T.glow, 1, { 9, 19, 13 }, 0.75, 0, FXKit.cs(rgb(255, 214, 160), rgb(255, 120, 200)), { alpha = FXKit.fade(0.35, 0.15, 0.4) })))
	k.Fx("SignBurst", FXKit.layers(fx(T.glow, 1, { 10, 30, 36 }, 0.4, 0, FXKit.cs(rgb(255, 226, 190), rgb(255, 150, 220)), { alpha = FXKit.fade(0.5, 0.05, 0.3) }), fx(T.spark, 24, { 0.9, 0.9, 0.2 }, 0.9, 80, FXKit.cs(WHITE, rgb(255, 214, 110)))))

	local function claw(t) -- 0 raised, below it drawn back, 1 shut round him
		return -0.22 * k.smooth((t - REACH) / 0.14) + 1.22 * k.smoother((t - REACH - 0.14) / (SNAP - REACH - 0.14))
	end
	-- where a star is, on the side m (1 right, -1 left)
	local function place(name, m, t)
		local s = CRAB[name]
		local p = s[1]
		if s[4] then
			p = p:Lerp(s[4], claw(t))
		elseif name == "foot1" or name == "foot2" then
			p += V(0, 0.9 * math.max(0, math.sin(20 * t + m * 1.5 + #name)), 0) * k.smooth((t - BLINK) / 0.1) -- it is on its toes now
		end
		local x = math.max(0, t - SNAP - 0.03) -- it has burst: outward, and at the lens
		return sky * (V(p.X * m, p.Y + 0.35 * math.sin(2.4 * t), p.Z - 2.5) * (1 + 1.9 * x) + V(0, 0, 150 * x * x + 40 * x * (0.5 + 0.5 * math.sin(p.X * 3 + m))))
	end
	local stars, joins = {}, {}
	local FIRST = if k.Phone then { claw1 = 1, claw2 = 2 } else { shoulder = 1, top = 2 } -- these come up round him while he is still flying in
	for name, s in CRAB do
		if not k.Phone or s.Phone then
			for _, m in { 1, -1 } do
				local star = if name == "eye" then soft(k, V(2.7, 3.1, 1.5), WHITE) else k.Cloud("Star", s[2], AWAY, rgb(255, 246, 220))
				if star then
					star.Material = Enum.Material.Neon
					table.insert(stars, { star, name, m, s[3], star.Size, #stars })
				end
			end
		end
	end
	local function join(a, b, m, n, born)
		table.insert(joins, { k.Part({ Material = Enum.Material.Neon, Color = rgb(255, 232, 176), CFrame = AWAY }), a, b, m, n, born })
	end
	for _, j in JOINS do
		if not (if k.Phone then j.Big else j.Small) then
			for _, m in { 1, -1 } do
				join(j[1], j[2], m, m, math.max(CRAB[j[1]][3], CRAB[j[2]][3] - 0.1))
			end
		end
	end
	join("top", "top", 1, -1, 0.6)
	join(if k.Phone then "hip" else "low", if k.Phone then "hip" else "low", 1, -1, 0.94)
	local pupils = { soft(k, V(1.05, 1.4, 0.6), rgb(38, 14, 74)), soft(k, V(1.05, 1.4, 0.6), rgb(38, 14, 74)) }

	local spot = sky * V(0, -1.2, 0)
	local function far(t)
		return 39 + (FAR - 39) * k.smoother((t - 0.84) / 0.95)
	end
	local newest = function() -- he looks from star to star, left and right in turn
		local t, best = k.T(), nil
		for _, s in stars do
			if s[4] <= t and (not best or s[4] >= best[4]) and s[3] == (if (t * 1.7) % 1 < 0.5 then 1 else -1) then
				best = s
			end
		end
		return if best then best[1].Position else set.Position
	end
	local cues = {
		{ At = 0.02, Sfx = "CueWonder", Opts = { FadeIn = 0.4 } },
		{ At = 0, Sfx = "WhooshBig" },
		{ At = 0, Do = function() him.Wings("open") end },
		{ At = 0.08, Do = function() k.Day(6, 0.5, -0.35) end },
		{ At = 0.3, Sfx = "Hush", Opts = { For = 1.7, To = 0.18 } },
		{ At = OUT, Do = function()
			him.Cut()
			him.Rim(1)
			him.Face("awe")
			him.Act("signHang", 0.01)
			him.Gaze(newest)
		end },
		{ At = 1, Sfx = "SparkleRise", Opts = { Volume = 0.5 } },
		{ At = BLINK, Sfx = "HitMagic", Opts = { Volume = 0.6 } },
		{ At = BLINK, Do = function()
			him.Gaze(function() return sky * V(0, 14, 6) end)
			him.Act("startled", 0.12)
			him.Mark("shock")
		end },
		{ At = REACH, Sfx = "WhooshLow", Opts = { Volume = 0.8 } },
		{ At = REACH + 0.1, Do = function() him.Act("crouch", 0.12) end },
		{ At = DASH - 0.02, Sfx = "WhooshFast" },
		{ At = DASH, Do = function()
			him.Gaze(nil)
			him.Act("flight", 0.12)
			him.Wings("beat")
		end },
		{ At = SNAP, Sfx = "Whack" },
		{ At = SNAP, Sfx = "CrabSnap" },
		{ At = SNAP, Sfx = "HitGlass", Opts = { Volume = 0.8 } },
		{ At = SNAP, Shake = { 0.9, 0.4 }, Do = function()
			k.Emit("SignBurst", sky, nil, 1.5)
			k.Day(6, 0.25, 0.1)
		end },
		{ At = SNAP + 0.24, Sfx = "WhooshBy" },
		{ At = HOME, Keep = true, Do = function()
			k.Day(6, 0.4)
			him.Cut()
			him.Gaze(nil)
			him.Rim(0)
			him.Tremble(0)
			him.Act("flight", 0.2)
			him.Wings("beat")
		end },
		{ At = HOME + 0.25, Sfx = "WhooshBig" },
		{ At = HOME + 0.45, Sfx = "WingFlapBig" },
		{ At = HOME + 0.5, Sfx = "ChoirHit", Opts = { Volume = 0.6 } },
		{ At = HOME + 0.4, Do = function() k.Lines(0.8, WHITE) end },
	}
	for name, s in CRAB do
		if s[3] >= OUT + 0.05 then
			table.insert(cues, { At = s[3], Sfx = "RingChime", Opts = { Volume = 0.45 } })
			table.insert(cues, { At = s[3], Do = function()
				for _, m in { 1, -1 } do
					k.Emit(if m > 0 then "SignPopR" else "SignPopL", CF(place(name, m, s[3])), nil, 0.6 + s[2])
				end
			end })
		end
	end
	for _, t in { 0.62, 1, 1.38, 1.76, 2.1 } do -- its heart beats behind him
		table.insert(cues, { At = t, Do = function() k.Emit("SignHeart", sky * CF(0, -0.6, -6), nil, 1) end })
	end
	for _, t in { 0.62, 1.38, 2.1 } do
		table.insert(cues, { At = t, Sfx = "Heartbeat", Opts = { Volume = 0.6 } })
	end
	for i = 1, 4 do
		table.insert(cues, { At = 0.08 * i, Sfx = "RingChime", Opts = { Volume = 0.4 } })
	end
	return {
		Swap = SWAP, Length = LENGTH, Pace = 1.2,
		Shots = {
			{ At = 0, Cam = function() return k.RaceEye(k.T()) end, Look = function() return (k.Race(k.T())) end, Mm = { 18, 22 }, Hand = 0.12, Ease = "In" },
			-- one look, back and back, until all of it is in the picture
			{ At = OUT, Cam = function()
				local t = k.T()
				return sky * V(2 * math.sin(t), 0.4, far(t))
			end, Look = function() return sky * V(0, 0.4, 0) end, Mm = 50, Roll = { -3, 2 }, Hand = 0.1, Ease = "InOut" },
			{ At = HOME, Cam = function() return back(k.T()) end, Look = function() return look(k.T()) end, Mm = 17.1, Ease = "Linear" },
		},
		Him = function(t)
			if t < OUT then
				local p, way, roll = k.Race(t)
				return k.Flyer(p, way, roll, 55)
			elseif t < HOME then
				local u = math.clamp((t - DASH) / (HOME - 0.1 - DASH), 0, 1)
				local x = t - OUT
				local lens = sky * V(1, 5, FAR + 6)
				local dir = (sky:VectorToWorldSpace(V(0.4 * math.sin(2.6 * x) * (1 - u), 0, 1))).Unit
				return k.Flyer((spot + V(0, 0.5 * math.sin(2.6 * x), 0)):Lerp(lens, u * u), dir, 2 * math.pi * k.smooth(u * 1.4), 4 + 56 * k.smooth(u * 4))
			end
			return into(t)
		end,
		Step = function(t)
			local x = t - HOME
			for i, s in stars do
				local part, name, m, born, size = s[1], s[2], s[3], s[4], s[5]
				if t < OUT then -- the first four come up round him in the air
					local n = FIRST[name] or 9
					n = if m > 0 then n else 5 - n
					local on = (t - 0.08 * n) / 0.1
					if on > 0 and FIRST[name] then
						local p, way = k.Race(t)
						local a = math.pi * (0.1 + 0.267 * (n - 1))
						part.CFrame = CFrame.lookAt(p, p + way) * CF(math.cos(a) * 8, 1 + math.sin(a) * 5, -3) * CFrame.Angles(0, 0, a)
						part.Size = size * 1.3 * math.min(1, on) * (1 + 0.5 * math.exp(-6 * on))
					else
						part.CFrame = AWAY
					end
				elseif t < HOME then
					local on = (t - born) / 0.16
					local shut = if name == "eye" and t < SNAP then math.exp(-((t - BLINK - 0.04) / 0.035) ^ 2) + math.exp(-((t - BLINK - 0.17) / 0.03) ^ 2) else 0 -- it blinks, twice
					part.CFrame = if on > 0 then CF(place(name, m, t)) * sky.Rotation * CFrame.Angles(0, 0, 0.12 * m * math.sin(3 * t + i) + math.max(0, t - SNAP) * 8 * m) else AWAY
					part.Size = size * V(1, 1 - 0.9 * math.min(shut, 1), 1) * math.clamp(on * 1.6, 0.02, 1) * (1 + 0.9 * math.exp(-5 * math.max(0, on)) * math.min(1, on * 3))
				elseif x < 1 and i <= 14 and name ~= "eye" then -- what is left of it flies with him a little way
					local a, r = i * 2.4, 8 + i % 5 * 3
					part.CFrame = CF(k.Me() + k.DIR * (22 + i * 5 - 95 * x) + k.RIGHT * math.cos(a) * r + k.UP * (math.sin(a) * r * 0.7 + 3)) * CFrame.Angles(x * 4 + i, x * 6, i)
					part.Size = size * 0.8 * (1 - k.smooth((x - 0.5) / 0.4)) + V(0.02, 0.02, 0.02)
				else
					part.CFrame = AWAY
				end
			end
			for i, p in pupils do -- they look at us, and then down at what hangs there in its middle
				local m = if i == 1 then 1 else -1
				local shut = math.exp(-((t - BLINK - 0.04) / 0.035) ^ 2) + math.exp(-((t - BLINK - 0.17) / 0.03) ^ 2)
				local down = k.smooth((t - BLINK - 0.2) / 0.12)
				p.CFrame = if t > 1.8 and t < HOME and shut < 0.4 then CF(place("eye", m, t)) * sky.Rotation * CF(-0.45 * m * down, -0.65 * down, 0.75) else AWAY
			end
			for _, j in joins do
				local grow = k.smooth((t - j[6]) / 0.14)
				local gone = k.smooth((t - SNAP - 0.03) / 0.16)
				if t < OUT or t >= HOME or grow <= 0 or gone >= 1 then
					j[1].CFrame = AWAY
				else
					local a, b = place(j[2], j[4], t), place(j[3], j[5], t)
					local way = (b - a) * grow
					j[1].CFrame = CFrame.lookAt(a + way / 2, a + way)
					local w = (0.3 + 0.2 * t / BLINK) * (1 - gone) * (1 + 0.35 * math.sin(9 * t + j[6] * 9))
					j[1].Size = V(w, w, math.max(way.Magnitude, 0.05))
				end
			end
		end,
		Slow = { { At = REACH + 0.16, Speed = 0.32, For = 0.3, In = 0.06, Out = 0.1 } },
		Cues = cues,
	}
end

return Near
