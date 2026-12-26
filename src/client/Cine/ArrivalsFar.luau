--!nocheck
-- Cine/ArrivalsFar (2026-12-23, docs/FILM_VARIETY.md section 3): the first arrival in the sections 7 to 16, a film of its own for each: what
-- only this land can do to him. How such a film is written and what k holds: OWN in Cine/HorizonFilm. Sections 2 to 6: Cine/ArrivalsNear.
--   7 Mars Magma Core: the ground blows up under him. He runs for it through the air, a wall of fire behind him, and it has him; out he
--     comes all the same, and only one wing burns a little: he pats it out.
--   8 Saturnian Ice Rings: a ring of ice builds itself under his feet. He skates it, left, right and on one leg, the lens low before him, spins, and is off its edge.
--   9 Cyber Mothership: a beam stops him. Hands up: a grid of light goes over him, the ship thinks, all is green, and it shoots him on like a ball.
--   10 Event Horizon: he is pulled backwards, the picture stretches. He rows against it, hangs still for a breath, and breaks free over the lens.
--   11 Mount Olympus: a hand of cloud as large as a house comes down. He lands on it, very small, and bows; a finger of the other hand flicks him on.
--   12 Astral Pantheon: time holds its breath. He glides through a pane of stars; behind him a second self of light opens its wings, and it is he.
--   13 Chrono Sanctum: here sand runs upward. It goes up through his fingers and builds a clock as high as a house round him; he pushes its hand
--     to twelve with all his strength, it tolls, and out he shoots through it.
--   14 World Tree: a leaf as large as a ship scoops him up. He rides it through the branches, ducks, and comes out over the crown among lanterns;
--     it tips up and throws him on.
--   15 Starsea Lagoon: a shadow full of stars grows below him: a manta of starlight. He skims its back, lies down on its head and pats it; it dives, he flies on.
--   16 First Light: the night shuts before him like a curtain. A slit opens in it: he peeps out, left, right, takes hold of both edges and throws the
--     night open. The first ray crosses the sky, and the blocks of the dark are the colours of the sections, spread behind him like a peacock's fan.
local Client = script.Parent.Parent
local BodyPose = require(Client:WaitForChild("Flight"):WaitForChild("BodyPose"))
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit"))
local CutsceneArt = require(Client:WaitForChild("Pets"):WaitForChild("CutsceneArt"))
local RevealDouble = require(Client:WaitForChild("Pets"):WaitForChild("RevealDouble"))
local Glow = require(Client:WaitForChild("Pets"):WaitForChild("BlockFx")).Glow
local ZonesConfig = require(game:GetService("ReplicatedStorage"):WaitForChild("Config"):WaitForChild("ZonesConfig"))

local Far = {}

local V, CF, rgb = Vector3.new, CFrame.new, Color3.fromRGB
local WHITE, NEON = Color3.new(1, 1, 1), Enum.Material.Neon
local AWAY = CF(0, 5000, 0)
local D = math.rad(1)
local T = FXKit.T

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
	-- 7: running through the air; bent to the wing that burns, one hand on it
	POSES.farRunA = P({ Root = V(0, 0, 4), Waist = V(-8, 16), Neck = V(20, -10), LArm = V(78, 0, 8), RArm = V(-58, 0, 14), LElbow = V(86), RElbow = V(78), LLeg = V(-34, 0, -4), RLeg = V(92, 0, 4), LKnee = V(-62), RKnee = V(-78) })
	POSES.farRunB = P({ Root = V(0, 0, -4), Waist = V(-8, -16), Neck = V(20, 10), LArm = V(-58, 0, -14), RArm = V(78, 0, -8), LElbow = V(78), RElbow = V(86), LLeg = V(92, 0, -4), RLeg = V(-34, 0, 4), LKnee = V(-78), RKnee = V(-62) })
	POSES.farPat = P({ Waist = V(-2, -30), Neck = V(4, -22), LArm = V(26, 0, -30), RArm = V(-4, 0, 60), LElbow = V(44), RElbow = V(12), LLeg = V(16, 0, -8), RLeg = V(-6, 0, 8), LKnee = V(-34), RKnee = V(-20) })
	ACTS.farRun = { Loop = 1, { "farRunA", 0.15 }, { "farRunB", 0.15 } }
	ACTS.farPatting = { Loop = 1, { "farPat", 0.09, "out" }, { "farPat", 0.08, Add = { RArm = V(6, 0, 44) * D, RElbow = V(16) * D } } }
	-- 8: feet down; pushing off, left and right; low on one leg, the other one stretched out over the ice; the spin on the toe
	POSES.farTouch = P({ Root = V(24), Waist = V(-12), Neck = V(-8), LArm = V(40, 0, -76), RArm = V(40, 0, 76), LElbow = V(20), RElbow = V(20), LLeg = V(34, 0, -8), RLeg = V(12, 0, 8), LKnee = V(-14), RKnee = V(-40) })
	POSES.farPushA = P({ Root = V(-24, 0, 7), Waist = V(-6, -14), Neck = V(20, 8), LArm = V(74, 0, 4), RArm = V(-56, 0, 26), LElbow = V(34), RElbow = V(8), LLeg = V(-22, 0, -30), RLeg = V(50, 0, 4), LKnee = V(-8), RKnee = V(-36) })
	POSES.farPushB = P({ Root = V(-24, 0, -7), Waist = V(-6, 14), Neck = V(20, -8), LArm = V(-56, 0, -26), RArm = V(74, 0, -4), LElbow = V(8), RElbow = V(34), LLeg = V(50, 0, -4), RLeg = V(-22, 0, 30), LKnee = V(-36), RKnee = V(-8) })
	POSES.farSkate = P({ Root = V(-30, 0, -10), RootDrop = V(0.24), Waist = V(4, 8), Neck = V(24, -4), LArm = V(112, 0, -30), RArm = V(-84, 0, 20), LElbow = V(12), RElbow = V(4), LLeg = V(68, 0, -4), RLeg = V(-26, 0, 40), LKnee = V(-70), RKnee = V(-4) })
	POSES.farSpin = P({ Waist = V(8), Neck = V(14), LArm = V(176, 0, 16), RArm = V(176, 0, -16), LElbow = V(14, 0, 10), RElbow = V(14, 0, -10), LLeg = V(76, 0, -26), RLeg = V(0), LKnee = V(-112), RKnee = V(-2) })
	ACTS.farGlide = { Loop = 4, { "farPushA", 0.24 }, { "farPushB", 0.3 }, { "farPushA", 0.3 }, { "farSkate", 0.3 }, { "farSkate", 0.3, Add = { LArm = V(12, 0, -10) * D, RArm = V(-8, 0, 8) * D, RLeg = V(-6, 0, 6) * D } } }
	-- 9: hands up, the knees knock; rolled into a ball, his arms round his knees
	POSES.farBall = P({ Waist = V(-34), Neck = V(-30), LArm = V(72, 0, 12), RArm = V(72, 0, -12), LElbow = V(52), RElbow = V(52), LLeg = V(114, 0, -4), RLeg = V(114, 0, 4), LKnee = V(-126), RKnee = V(-126) })
	POSES.farHandsUp = P({ Waist = V(4), Neck = V(10), LArm = V(24, 0, -116), RArm = V(24, 0, 116), LElbow = V(6, 0, -62), RElbow = V(6, 0, 62), LLeg = V(6, 0, -5), RLeg = V(6, 0, 5), LKnee = V(-14), RKnee = V(-14) })
	ACTS.farScared = { Loop = 1, { "farHandsUp", 0.07, Add = { LLeg = V(0, 0, 12) * D, RLeg = V(0, 0, -12) * D } }, { "farHandsUp", 0.07, Add = { LLeg = V(0, 0, -3) * D, RLeg = V(0, 0, 3) * D } } }
	-- 10: rowing with all his strength; both arms out, still
	POSES.farRowA = P({ Waist = V(-6, 22), Neck = V(34, -14), LArm = V(168, 0, -14), RArm = V(-34, 0, 26), LElbow = V(8), RElbow = V(40), LLeg = V(-28, 0, -10), RLeg = V(30, 0, 10), LKnee = V(-16), RKnee = V(-52) })
	POSES.farRowB = P({ Waist = V(-6, -22), Neck = V(34, 14), LArm = V(-34, 0, -26), RArm = V(168, 0, 14), LElbow = V(40), RElbow = V(8), LLeg = V(30, 0, -10), RLeg = V(-28, 0, 10), LKnee = V(-52), RKnee = V(-16) })
	POSES.farStrain = P({ Waist = V(-14), Neck = V(30), LArm = V(138, 0, -30), RArm = V(138, 0, 30), LElbow = V(34), RElbow = V(34), LLeg = V(-24, 0, -14), RLeg = V(-24, 0, 14), LKnee = V(-34), RKnee = V(-34) })
	ACTS.farRow = { Loop = 1, { "farRowA", 0.17, "out" }, { "farRowB", 0.17, "out" } }
	-- 11: a short bow
	ACTS.farBow = { { "chestOut", 0.12, "out" }, { "bowed", 0.24, Hold = 0.34 }, { "chestOut", 0.2, "over" } }
	-- 12: hanging in the air quite calm; the arms open as wide as the wings
	POSES.farFloat = P({ Root = V(10), Waist = V(8), Neck = V(12), LArm = V(16, 0, -46), RArm = V(16, 0, 46), LElbow = V(22), RElbow = V(22), LLeg = V(10, 0, -4), RLeg = V(-10, 0, 4), LKnee = V(-28), RKnee = V(-14) })
	POSES.farWide = P({ Root = V(2), Waist = V(8), Neck = V(-2), LArm = V(10, 0, -104), RArm = V(10, 0, 104), LElbow = V(10), RElbow = V(10), LLeg = V(6, 0, -10), RLeg = V(-12, 0, 10), LKnee = V(-22), RKnee = V(-10) })
	-- 13: a hand held into the sand that runs up through the fingers; both hands against the large clock's hand, kicking; it strikes twelve
	POSES.farSift = P({ Root = V(4), Waist = V(4), Neck = V(2), LArm = V(14, 0, -30), RArm = V(62, 0, 34), LElbow = V(26), RElbow = V(8), LLeg = V(12, 0, -6), RLeg = V(-12, 0, 6), LKnee = V(-34), RKnee = V(-18) })
	POSES.farHeaveA = P({ Waist = V(-4), Neck = V(20), LArm = V(160, 0, -8), RArm = V(160, 0, 8), LElbow = V(20), RElbow = V(20), LLeg = V(-26, 0, -8), RLeg = V(66, 0, 8), LKnee = V(-14), RKnee = V(-96) })
	POSES.farHeaveB = P({ Waist = V(-4), Neck = V(20), LArm = V(160, 0, -8), RArm = V(160, 0, 8), LElbow = V(20), RElbow = V(20), LLeg = V(66, 0, -8), RLeg = V(-26, 0, 8), LKnee = V(-96), RKnee = V(-14) })
	POSES.farNoon = P({ Root = V(4), Waist = V(18), Neck = V(6), LArm = V(166, 0, -40), RArm = V(166, 0, 40), LElbow = V(10), RElbow = V(10), LLeg = V(-12, 0, -16), RLeg = V(52, 0, 12), LKnee = V(-26), RKnee = V(-92) })
	ACTS.farHeaving = { Loop = 1, { "farHeaveA", 0.17 }, { "farHeaveB", 0.17 } }
	-- 14: balancing on the leaf, down under the branch, at the bow with an arm out over the crown
	POSES.farSurfA = P({ RootDrop = V(0.34), Waist = V(-14, 12), Neck = V(18, -10), LArm = V(26, 0, -88), RArm = V(30, 0, 62), LElbow = V(14), RElbow = V(26), LLeg = V(56, 0, -18), RLeg = V(-12, 0, 20), LKnee = V(-66), RKnee = V(-34) })
	POSES.farSurfB = P({ RootDrop = V(0.4), Waist = V(-14, 12, 10), Neck = V(18, -10, -8), LArm = V(34, 0, -56), RArm = V(18, 0, 104), LElbow = V(30), RElbow = V(8), LLeg = V(62, 0, -18), RLeg = V(-12, 0, 20), LKnee = V(-74), RKnee = V(-38) })
	POSES.farDucked = P({ RootDrop = V(1.15), Waist = V(-40), Neck = V(20), LArm = V(150, 0, 22), RArm = V(150, 0, -22), LElbow = V(88), RElbow = V(88), LLeg = V(104, 0, -14), RLeg = V(74, 0, 14), LKnee = V(-132), RKnee = V(-126) })
	POSES.farBowsprit = P({ RootDrop = V(0.12), Waist = V(8, -10), Neck = V(10, 4), LArm = V(-8, 0, -46), RArm = V(118, 0, 20), LElbow = V(14, 0, 86), RElbow = V(4), LLeg = V(-12, 0, -6), RLeg = V(48, 0, 8), LKnee = V(-6), RKnee = V(-58) })
	ACTS.farSurf = { Loop = 1, { "farSurfA", 0.26 }, { "farSurfB", 0.26 } }
	-- 15: flat over its back, one hand down on it; on his belly on its head, patting, his feet in the air
	POSES.farSkim = P({ Waist = V(10, -8), Neck = V(20, -10), LArm = V(166, 0, -12), RArm = V(82, 0, 24), LElbow = V(6), RElbow = V(4), LLeg = V(-10, 0, -6), RLeg = V(-4, 0, 6), LKnee = V(-6), RKnee = V(-22) })
	POSES.farLoungeA = P({ Waist = V(22), Neck = V(34, 8), LArm = V(96, 0, 10), RArm = V(110, 0, 26), LElbow = V(62), RElbow = V(8), LLeg = V(-6, 0, -8), RLeg = V(-6, 0, 8), LKnee = V(-84), RKnee = V(-28) })
	POSES.farLoungeB = P({ Waist = V(22), Neck = V(34, 8), LArm = V(96, 0, 10), RArm = V(88, 0, 26), LElbow = V(62), RElbow = V(12), LLeg = V(-6, 0, -8), RLeg = V(-6, 0, 8), LKnee = V(-34), RKnee = V(-86) })
	ACTS.farLounge = { Loop = 1, { "farLoungeA", 0.15 }, { "farLoungeB", 0.15 } }
	-- 16: his nose at the slit in the night, a hand at each edge, both arms thrown apart; everything open
	POSES.farPeep = P({ Waist = V(-14), Neck = V(4), LArm = V(-14, 0, -10), RArm = V(-14, 0, 10), LElbow = V(30), RElbow = V(30), LLeg = V(34, 0, -8), RLeg = V(18, 0, 8), LKnee = V(-72), RKnee = V(-48) })
	POSES.farGrip = P({ Waist = V(-10), Neck = V(6), LArm = V(66, 0, 20), RArm = V(66, 0, -20), LElbow = V(38), RElbow = V(38), LLeg = V(38, 0, -10), RLeg = V(22, 0, 10), LKnee = V(-84), RKnee = V(-60) })
	POSES.farFling = P({ Waist = V(2), Neck = V(-6), LArm = V(70, 0, -44), RArm = V(70, 0, 44), LElbow = V(12), RElbow = V(12), LLeg = V(14, 0, -16), RLeg = V(30, 0, 16), LKnee = V(-30), RKnee = V(-66) })
	POSES.farDawn = P({ Root = V(-2), Waist = V(-4), Neck = V(-10), LArm = V(8, 0, -132), RArm = V(8, 0, 132), LElbow = V(8), RElbow = V(8), LLeg = V(-8, 0, -10), RLeg = V(44, 0, 14), LKnee = V(-16), RKnee = V(-88) })
	ACTS.farParting = { { "farGrip", 0.12, "out", Hold = 0.12 }, { "farFling", 0.24, "in", Hold = 0.5 } }
end

------------------------------------------------------------------------------------------------ hands

local function rnd(i, j) -- 0..1, the same at every play
	return (math.sin(i * 12.9898 + (j or 0) * 78.233) * 43758.5453) % 1
end
local function span(i, j, a, b)
	return a + (b - a) * rnd(i, j)
end
local function mix(a, b, x)
	return a + (b - a) * x
end
local function pop(x) -- into its place, a little past it and back
	x = math.clamp(x, 0, 1) - 1
	return 1 + 2.7 * x * x * x + 1.7 * x * x
end
local function eyes()
	return workspace.CurrentCamera.CFrame.Position
end
local function at(k, way) -- a shot's Cam or Look out of a way over the seconds
	return function()
		return way(k.T())
	end
end
local function edge(him, color, fill) -- his thin bright edge in the land's own light; Rim(0) takes it back
	local e = him.Model:FindFirstChild("FilmEdge")
	if e then
		e.OutlineColor, e.OutlineTransparency, e.FillColor, e.FillTransparency = color, 0, color, 1 - fill
	end
end
local function fx(tex, n, size, life, speed, color, more)
	if not tex then
		return nil
	end
	local spec = { tex = tex, life = NumberRange.new(life * 0.7, life), size = FXKit.seq(size, 0.3), alpha = FXKit.fade(0.05, 0.12, 0.6), color = color, speed = NumberRange.new(speed * 0.5, speed), drag = 1, spread = Vector2.new(180, 180) }
	for name, v in more or {} do
		spec[name] = v
	end
	return { n = n, spec = spec }
end
local LOOP = { book = "loop" }
local function toward(p, d) -- a burst's place: it is thrown out along d
	return CFrame.lookAt(p, p + d) * CFrame.Angles(-math.pi / 2, 0, 0)
end
local function piece(k, name, color, neon) -- a cloud piece: { part, its size as a share of the longest side }
	local q = k.Cloud(name, 1, AWAY, color)
	if not q then
		return nil
	end
	if neon then
		q.Material = NEON
	end
	return { q, q.Size / math.max(q.Size.X, q.Size.Y, q.Size.Z) }
end
local function show(e, cf, size) -- size = its longest side in studs, or all three; nil = out of the picture
	if e then
		if size then
			e[1].Size = if type(size) == "number" then e[2] * math.max(size, 0.05) else size
		end
		e[1].CFrame = cf or AWAY
	end
end
local function pair(k, names, scale, color, glow) -- a block with light in its cracks: go(cf)
	local list = {}
	for i, name in names do
		local _, off = CutsceneArt.FilmCloud(name)
		local q = k.Cloud(name, scale, AWAY, if i == 1 then color else glow)
		if q then
			if i == 2 then
				q.Material = NEON
			end
			table.insert(list, { q, CF((off or Vector3.zero) * scale) })
		end
	end
	return function(cf)
		for _, e in list do
			e[1].CFrame = if cf then cf * e[2] else AWAY
		end
	end
end
local function prop(k, name, scale) -- a prop moved by its middle: go(cf)
	local m = k.Prop(name, scale)
	if not m then
		return function() end
	end
	local off = m:GetBoundingBox():ToObjectSpace(m:GetPivot())
	return function(cf)
		m:PivotTo(if cf then cf * off else AWAY)
	end
end
local function hoop(k) -- the bright ring of a LensRing alone, its hole along Z: { part, size }
	local m = k.Prop("LensRing")
	local g = m and m:FindFirstChild("LensRingGlow", true)
	if not g then
		return nil
	end
	g.Parent = k.Room()
	m:Destroy()
	k.Keep(g)
	return { g, g.Size / g.Size.X }
end
local function shaft(k, color, wide0, wide1, thin) -- a soft shaft of light: go(a, b, share)
	local h = k.Part({ Name = "Shaft", Transparency = 1, Size = Vector3.one, CFrame = AWAY })
	local a0, a1, b = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
	b.Attachment0, b.Attachment1, b.Width0, b.Width1, b.FaceCamera = a0, a1, wide0, wide1, true
	b.Texture, b.TextureMode, b.TextureSpeed, b.LightEmission, b.LightInfluence, b.Segments = T.beamSoft or "", Enum.TextureMode.Stretch, 0.8, 1, 0, 2
	b.Color, b.Enabled = ColorSequence.new(color), false
	a0.Parent, a1.Parent, b.Parent = h, h, h
	return function(p, q, share, tint)
		b.Enabled = p ~= nil and share > 0.01
		if b.Enabled then
			h.CFrame = CF(p)
			a0.WorldPosition, a1.WorldPosition = p, q
			b.Transparency = FXKit.seqT({ 0, 1, 0.12, 1 - (1 - thin) * share, 0.7, 1 - (1 - thin) * share, 1, 1 })
			if tint then
				b.Color = ColorSequence.new(tint)
			end
		end
	end
end
-- the last cue of every film: he flies as in the game, whatever was before it. Keep: a tap jumps over everything else
local function home(him, t, seconds)
	return { At = t, Keep = true, Do = function()
		him.Cut()
		him.Gaze(nil)
		him.Rim(0)
		him.Tremble(0)
		him.Face("calm")
		him.Act("flight", seconds or 0.3)
		him.Wings("open")
	end }
end

------------------------------------------------------------------------------------------------ 7 Mars Magma Core

Far[7] = function(k)
	local him, smooth, UP = k.him, k.smooth, k.UP
	local RUN, OUT, SWAP, LENGTH = 0.5, 1.95, 4.02, 4.4
	local STOP, HOLD = SWAP - 0.47, 1.05 -- "turn" has him at the lens at STOP; here he is there HOLD seconds sooner and waits
	local into, back, look = k.Out("turn", OUT, SWAP, LENGTH)
	local function w(t)
		return if t < STOP then math.min(t + HOLD, STOP) else t
	end
	local function run(t) -- his place, his way, its right side
		local p, way = k.Race(t)
		local side = way:Cross(UP).Unit
		return p + side * 2.4 * math.sin((t - RUN) * 5), way, side
	end
	-- the wall of fire: puffs in rows, the hottest lowest, smoke on top, each of them rolling over itself towards him
	local HEAT = { rgb(255, 232, 128), Glow(rgb(255, 156, 44)), Glow(rgb(236, 78, 26)), rgb(84, 56, 62) }
	local cols, rows = if k.Phone then 4 else 7, if k.Phone then 3 else 4
	local wide = 120 / cols
	local fire = {}
	for i = 0, cols * rows - 1 do
		local row = i // cols
		local hot = math.min(math.floor(row * 4 / rows) + (if rnd(i, 3) > 0.72 then 2 else 1), 4)
		local e = piece(k, "Boom" .. i % 3 + 1, HEAT[hot], hot < 4)
		if e then
			table.insert(fire, { e, V((i % cols - (cols - 1) / 2 + (row % 2) * 0.5 - 0.25) * wide, -16 + row * 56 / rows, 0), i * 2.4, wide * span(i, 4, 1.3, 1.65) })
		end
	end
	local function wall(t, cf, size, curl) -- its front to cf's -Z, its crest hanging over by curl
		for _, f in fire do
			local a = f[3] + 6.5 * t
			show(f[1], cf and cf * CF(f[2].X * size, f[2].Y * size + 4.5 * math.cos(a), -5 * math.sin(a) - curl * (math.max(f[2].Y, 0) / 40) ^ 2) * CFrame.Angles(-a, f[3], 0), f[4] * size)
		end
	end
	local lamp, light = k.Part({ Name = "FireLight", Transparency = 1, Size = Vector3.one, CFrame = AWAY }), Instance.new("PointLight")
	light.Color, light.Range, light.Brightness, light.Shadows, light.Parent = rgb(255, 130, 50), 60, 3, false, lamp
	-- what blows up beside him: three puffs shot out of the ground, and a rock with them
	local spouts = {}
	for j = 1, if k.Phone then 2 else 4 do
		local s = { Side = if j % 2 == 0 then 1 else -1, Rock = pair(k, { "Rock" .. j % 2 + 1, "Magma" .. j % 2 + 1 }, span(j, 1, 0.55, 0.8), rgb(120, 74, 74), HEAT[2]) }
		for n = 1, 3 do
			s[n] = piece(k, "Boom" .. n, HEAT[n], true)
		end
		spouts[j] = s
	end
	local function spout(j, t)
		local s, first = spouts[j], t < RUN
		local from = if first then 0.02 + (j - 1) * 0.1 else RUN + 0.1 + (j - 1) * 0.3
		local age = t - from
		local on = age > 0 and age < 0.6 and t < OUT
		local p, way = k.Race(if first then from + 0.17 else from)
		local side = way:Cross(UP).Unit
		local foot = p + side * s.Side * (if first then 15 else 17) - UP * 22
		for n = 1, 3 do
			local h = 46 * (1 - (1 - math.min(age / 0.3, 1)) ^ 2) * n / 3
			show(s[n], on and CF(foot + UP * h) * CFrame.Angles(n + 5 * age, j, 0) or nil, (18 - 3 * n) * smooth(age / 0.1) * (1 - smooth((age - 0.32) / 0.26)))
		end
		if not on then
			s.Rock(nil)
		elseif first then
			s.Rock(CF(foot + UP * (100 * age - 90 * age * age) + way * 50 * age - side * s.Side * 4 * age) * CFrame.Angles(7 * age, 4 * age, j))
		else -- it overtakes him and the lens
			local x, q, qway, qside = age / 0.6, run(t)
			s.Rock(CF(q + qway * mix(-60, 60, x) + qside * s.Side * span(j, 5, 11, 15) + UP * (4 + 11 * math.sin(math.pi * x))) * CFrame.Angles(9 * age, 5 * age, j))
		end
	end
	-- where his wing burns: the place on it that his right hand can reach
	local feather, spot = nil, Vector3.zero
	local function burns()
		if not feather then
			local want, near = him.Root.CFrame * V(3.7, 0.1, 1.7), math.huge
			for _, d in him.Model:GetDescendants() do
				if d:IsA("BasePart") and d:GetAttribute("Seg") then
					local p, h = d.CFrame:PointToObjectSpace(want), d.Size * 0.4
					local q = V(math.clamp(p.X, -h.X, h.X), math.clamp(p.Y, -h.Y, h.Y), math.clamp(p.Z, -h.Z, h.Z))
					if (q - p).Magnitude < near then
						near, feather, spot = (q - p).Magnitude, d, q
					end
				end
			end
		end
		return if feather then feather.CFrame * spot else him.HandAt()
	end
	local flames = {}
	for i = 1, 2 do
		flames[i] = piece(k, "Boom" .. i, HEAT[3 - i], true)
	end
	local last = 0
	k.Fx("farSmoke", FXKit.layers(fx(T.smoke, 1, { 0.7, 1.9, 2.8 }, 0.8, 3, FXKit.cs(rgb(150, 138, 146), rgb(214, 204, 208)), { book = "once", light = 0, influence = 0.5, alpha = FXKit.fade(0.3, 0.1, 0.5), accel = V(0, 9, 0) })))
	k.Fx("farBurning", FXKit.layers(fx(T.flame, 2, { 1.6, 2.4, 0.5 }, 0.3, 5, FXKit.cs(rgb(255, 236, 150), rgb(255, 120, 40)), { book = "loop", accel = V(0, 14, 0) })))
	k.Fx("farSparks", FXKit.layers(fx(T.ember, 4, { 0.7, 1.1, 0.2 }, 0.9, 110, FXKit.cs(rgb(255, 240, 170), rgb(255, 110, 40)), { spread = Vector2.new(34, 34), drag = 0 })))
	k.Fx("farEmbers", FXKit.layers(fx(T.ember, 26, { 1.2, 1.6, 0.2 }, 1.1, 46, FXKit.cs(rgb(255, 240, 160), rgb(255, 90, 30)), { accel = V(0, 6, 0) }), fx(T.spark, 12, { 1.6, 0.8, 0.1 }, 0.6, 70, FXKit.cs(WHITE, rgb(255, 180, 80)))))
	k.Fx("farOut", FXKit.layers(fx(T.smoke, 5, { 0.7, 1.7, 2.4 }, 0.6, 6, FXKit.cs(rgb(206, 190, 190), rgb(120, 104, 112)), { book = "once", light = 0.1, influence = 0.6 })))
	local PAT, DEAD = 2.78, 3.28 -- he pats at it; it is out
	return {
		Swap = SWAP, Length = LENGTH,
		Shots = {
			{ At = 0, Cam = at(k, k.RaceEye), Look = function() return (k.Race(k.T())) end, Mm = { 18, 21 }, Roll = { 0, 7 }, Hand = 0.5, Ease = "Linear" },
			{ At = RUN, Cam = function() -- it flees before him
				local t = k.T()
				local x, p, way = (t - RUN) / (OUT - RUN), k.Race(t)
				return p + way * (24 - 6 * x) + way:Cross(UP).Unit * (4 - 6 * x) - UP * (1.4 + 1.8 * x)
			end, Look = function()
				local t = k.T()
				return (run(t)) + UP * (1.6 + 1.1 * (t - RUN) / (OUT - RUN))
			end, Mm = { 36, 42 }, Roll = { -4, 5 }, Hand = 0.7, Ease = "Linear" },
			{ At = OUT, Cam = function() return back(w(k.T())) end, Look = function() return look(w(k.T())) end, Mm = { 17, 20 }, Roll = { -5, 0 }, Hand = 0.3, Ease = "Out" },
			{ At = STOP, Cam = at(k, back), Look = at(k, look), Mm = { 20, 17.1 }, Ease = "InOut" },
		},
		Him = function(t)
			if t < RUN then
				local p, way, roll = k.Race(t)
				return k.Flyer(p, way, roll + 0.35 * math.sin(t * 13), 55)
			elseif t < OUT then
				local p, way = run(t)
				return k.Flyer(p + UP * 0.5 * math.abs(math.sin((t - RUN) * math.pi / 0.15)), way, 0.16 * math.cos((t - RUN) * 5), 24)
			end
			return into(w(t)) * CF(0, if t < STOP then 0.25 * math.sin(6 * t) else 0, 0)
		end,
		Step = function(t)
			for j in spouts do
				spout(j, t)
			end
			if t < RUN then
				wall(t, nil, 1, 0)
			elseif t < OUT then -- nearer and nearer, and at the end it has him
				local x, p, way = (t - RUN) / (OUT - RUN), run(t)
				local gap = mix(105, 13, x ^ 1.25) - 16 * smooth((x - 0.92) / 0.08)
				local cf = CFrame.lookAt(p - way * gap, p)
				wall(t, cf, 1, 6 + 20 * x)
				lamp.CFrame = cf * CF(0, 4, -14)
			else
				local here = into(w(t)).Position
				local out = (into(OUT + HOLD).Position - k.Me()).Unit
				local die = smooth((t - OUT - 0.3) / 0.75)
				local cf = CFrame.lookAt(here + out * (0.7 * wide + 16 * smooth((t - OUT) / 0.4)) - UP * 10 * die, here)
				wall(t, if die < 1 then cf else nil, 0.72 * (1 - die), 0)
				lamp.CFrame = if die < 1 then cf * CF(0, 0, -4) else AWAY
			end
			local on = t > OUT + 0.02 and t < LENGTH - 0.05
			local place = if on then burns() else Vector3.zero
			local n = t // 0.05
			if n ~= last then
				last = n
				if on and t < STOP - 0.1 then
					if t < DEAD - 0.05 then
						k.Emit("farBurning", CF(place + V(0, 0.4, 0)))
					end
					if n % 2 == 0 then
						k.Emit("farSmoke", CF(place + V(0, 1.6, 0)))
					end
				elseif t > RUN and t < OUT then -- sparks fly past him to the lens
					local p, way, side = run(t)
					k.Emit("farSparks", toward(p - way * 26 + side * 34 * (rnd(n, 1) - 0.5) + UP * 22 * (rnd(n, 2) - 0.4), way))
				end
			end
			for i, e in flames do
				show(e, on and t < DEAD and CF(place + V(0, 0.35 * i, 0)) * CFrame.Angles(20 * t, 13 * t, i) or nil, (2.5 - 0.7 * i) * (0.85 + 0.2 * math.sin(34 * t + 2 * i)) * (1 - 0.6 * smooth((t - PAT) / (DEAD - PAT))))
			end
		end,
		Slow = { { At = 0.12, Speed = 0.4, For = 0.22, In = 0.06, Out = 0.16 }, { At = OUT + 0.06, Speed = 0.35, For = 0.24, In = 0.05, Out = 0.2 } },
		Cues = {
			{ At = 0.01, Sfx = "CueChase", Opts = { FadeIn = 0.1 } },
			{ At = 0.02, Sfx = "HitCrater" },
			{ At = 0.02, Shake = { 1, 0.5 } },
			{ At = 0.14, Sfx = "RockDebris" },
			{ At = 0.24, Sfx = "HitBoom", Opts = { Volume = 0.45 } },
			{ At = RUN, Do = function()
				him.Cut()
				edge(him, rgb(255, 176, 84), 0.1)
				him.Act("farRun", 0)
				him.Wings("beat")
				him.Gaze(function() -- back over his shoulder: is it still there?
					local p, way = k.Race(k.T())
					return p - way * 60 + way:Cross(UP) * 60 + UP * 14
				end)
				k.Lines(0.7, rgb(255, 196, 120))
			end },
			{ At = RUN + 0.02, Sfx = "FireWings" },
			{ At = RUN + 0.1, Shake = { 0.5, 1.3 } },
			{ At = RUN + 0.45, Do = function()
				him.Gaze(eyes)
				him.Mark("shock")
				him.Face("awe")
			end },
			{ At = RUN + 0.42, Sfx = "HitBoom", Opts = { Volume = 0.4 } },
			{ At = RUN + 0.75, Sfx = "RiserShort", Opts = { Land = OUT - RUN - 0.75, Volume = 0.6 } },
			{ At = RUN + 0.95, Do = function() him.Mark("sweat") end },
			{ At = OUT, Sfx = "ForgeWhoomph" },
			{ At = OUT, Sfx = "WhooshBy" },
			{ At = OUT, Shake = { 1.1, 0.45 }, Do = function() -- out!
				him.Cut()
				him.Wings("open")
				him.Act("horizonAwe", 0)
				him.Gaze(eyes)
				k.Emit("farEmbers", into(w(OUT)))
			end },
			{ At = 2.42, Do = function()
				him.Act("chestOut", 0.12)
				him.Face("laugh")
				him.Rim(0.15)
			end },
			{ At = 2.6, Do = function() -- something smells
				him.Gaze(burns)
				him.Mark("shock")
				him.Face("awe")
			end },
			{ At = 2.6, Sfx = "SaluteClink", Opts = { Volume = 0.5 } },
			{ At = PAT, Do = function() him.Act("farPatting", 0.08) end },
			{ At = PAT + 0.04, Sfx = "ClothRush", Opts = { Volume = 0.5 } },
			{ At = PAT + 0.1, Sfx = "FeatherPat", Opts = { Volume = 0.8 } },
			{ At = PAT + 0.28, Sfx = "FeatherPat", Opts = { Volume = 0.9 } },
			{ At = DEAD, Sfx = "FeatherPat" },
			{ At = DEAD, Do = function()
				k.Emit("farOut", CF(burns()))
				him.Gaze(eyes)
				him.Act("shrug", 0.1)
			end },
			home(him, STOP),
			{ At = STOP + 0.04, Sfx = "WingFlapBig" },
			{ At = STOP + 0.06, Sfx = "WhooshBig", Opts = { Volume = 0.35 } },
		},
	}
end

------------------------------------------------------------------------------------------------ 8 Saturnian Ice Rings

Far[8] = function(k)
	local him, smooth, UP = k.him, k.smooth, k.UP
	local SKATE, SPIN, EDGE, FROM, SWAP, LENGTH = 0.5, 2.0, 2.5, 2.7, 3.7, 4.6
	local into, back, look = k.Out("swing", FROM, SWAP, LENGTH, { From = V(-4, -14, 1) })
	local set = k.Set(0.85)
	local R, ICE, TURN = 21, -3.6, math.rad(76) -- his curve round the lens' place, how high the ice lies there, and how fast he goes round
	local function angle(t) -- where he is on it: 0 = before the landmark, minus = to the left
		local y = math.max(0, t - SPIN)
		return math.rad(9) + TURN * (math.min(t, SPIN) - SPIN) + TURN * 0.15 * (1 - math.exp(-y / 0.15)) + math.rad(13) * smooth((y - 0.12) / 0.4) + 1.4 * math.max(0, t - EDGE)
	end
	local function on(a, r, y)
		return set * V(r * math.sin(a), y, -r * math.cos(a))
	end
	local function skater(t)
		local a, hop = angle(t), math.max(0, t - EDGE)
		local foot = on(a, R, ICE + 26 * hop - 30 * hop * hop)
		local lean = 0.34 * (1 - smooth((t - SPIN + 0.12) / 0.2))
		return CFrame.lookAt(foot, foot + set:VectorToWorldSpace(V(math.cos(a), 0, math.sin(a)))) * CFrame.Angles(0, -4 * math.pi * k.smoother((t - SPIN - 0.02) / 0.52), 0) * CFrame.Angles(0, 0, -lean) * CF(0, 3.05, 0), foot
	end
	local function eye(t)
		local x = math.clamp((t - SKATE) / (EDGE - SKATE), 0, 1)
		return on(angle(math.min(t, EDGE)) + math.rad(mix(52, 34, x * x)), 14.5, ICE + mix(2.1, 3, x))
	end
	-- the ring: rounded blocks of ice that come up before him and sink away behind him
	local ICES = { rgb(246, 251, 255), rgb(186, 222, 255), rgb(112, 172, 250) }
	local two = not k.Phone
	local ring, STEP = {}, math.rad(if two then 11.25 else 22.5) -- the angle from one block to the next
	for i = 0, if two then 15 else 7 do
		local e = piece(k, "Wad" .. i % 2 + 1, ICES[i * 2 % 3 + 1])
		if e then
			local r = if not two then R else if i % 2 == 0 then 17.4 else 24.6
			table.insert(ring, { E = e, I = i, A = math.rad(-133) + i * STEP, Rad = r, Size = V(2 * r * math.tan(math.rad(11.25)) + 0.8, 3.4, if two then 7.7 else 14), Low = 0.3 * rnd(i, 1) })
		end
	end
	-- loose bits along both its edges, and what his skate throws at the lens
	local loose, chips = {}, {}
	for i = 1, if k.Phone then 4 else 11 do
		loose[i] = piece(k, "Hail", ICES[i % 3 + 1])
	end
	for i = 1, if k.Phone then 5 else 10 do
		chips[i] = piece(k, "Bit", ICES[i % 2 + 1])
	end
	k.Fx("farIce", FXKit.layers(fx(T.snow, 5, { 0.5, 0.9, 0.2 }, 0.7, 26, FXKit.cs(WHITE, rgb(160, 225, 255)), { spread = Vector2.new(26, 26), accel = V(0, -30, 0) }), fx(T.wisp, 2, { 1.4, 3.4, 4 }, 0.5, 18, FXKit.cs(WHITE, rgb(200, 236, 255)), { spread = Vector2.new(22, 22), alpha = FXKit.fade(0.55, 0.1, 0.6) }), fx(T.spark, 4, { 0.9, 0.6, 0.1 }, 0.4, 40, FXKit.cs(WHITE, rgb(130, 220, 255)), { spread = Vector2.new(20, 20) })))
	k.Fx("farRing", FXKit.layers(fx(T.snow, 16, { 0.5, 0.9, 0.2 }, 0.9, 34, FXKit.cs(WHITE, rgb(150, 225, 255)), { spread = Vector2.new(84, 84), accel = V(0, -22, 0) }), fx(T.shard, 10, { 1, 1.6, 0.4 }, 0.8, 38, FXKit.cs(WHITE, rgb(120, 225, 255)), { spread = Vector2.new(70, 70) })))
	local CHIP, last = 1.2, 0
	return {
		Swap = SWAP, Length = LENGTH,
		Shots = {
			{ At = 0, Cam = at(k, k.RaceEye), Look = function() return (k.Race(k.T())) - UP * 2 * smooth(k.T() / 0.4) end, Mm = { 18, 24 }, Roll = { 0, -6 }, Hand = 0.2, Ease = "Linear" },
			{ At = SKATE, Cam = at(k, eye), Look = function()
				local cf, foot = skater(math.min(k.T(), EDGE + 0.1))
				return foot + UP * 4.3 + cf.LookVector * (if k.T() < SPIN then 1.5 else 0)
			end, Mm = { 21, 23 }, Roll = { -7, 3 }, Hand = 0.25, Ease = "InOut" },
			{ At = FROM, Cam = at(k, back), Look = at(k, look), Mm = { 30, 17.1 }, Ease = "InOut" },
		},
		Him = function(t)
			if t < SKATE then
				local p, way, roll = k.Race(t)
				return k.Flyer(p, way, roll * (1 - smooth(t / 0.3)), mix(55, 6, smooth((t - 0.06) / 0.26)))
			elseif t < FROM then
				return (skater(t))
			end
			return into(t)
		end,
		Step = function(t)
			for _, b in ring do
				if t < SKATE then -- the same blocks under his way in: they come up just before him
					local s = 0.12 + b.I * (if two then 0.045 else 0.09)
					local p, way = k.Race(s)
					local rise = pop((t - s + 0.3) / 0.22)
					show(b.E, CFrame.lookAt(p, p + way, UP) * CF(if two then (b.I % 2 - 0.5) * 9 else 0, -5.9 - 30 * (1 - rise), 0) * CFrame.Angles(0.5 * (1 - rise), math.pi / 2, 0), if two then V(26, 5, 11) else V(30, 5, 20))
				elseif t < FROM then
					local since = angle(t) - b.A -- how far he is past it
					local rise, sink = pop((since + math.rad(84)) / math.rad(24)), smooth((since - math.rad(34)) / math.rad(60))
					show(b.E, CFrame.lookAt(on(b.A, b.Rad, ICE - 1.7 - b.Low - 13 * (1 - rise) - 9 * sink), set.Position) * CFrame.Angles(0.6 * sink, 0, 0.4 * sink * (b.I % 2 * 2 - 1)), b.Size)
				else
					show(b.E, nil)
				end
			end
			local skating = t >= SKATE and t < FROM
			for i, e in loose do
				local a = math.rad(-125 + 165 * i / #loose)
				show(e, skating and CF(on(a, 30 + 5 * rnd(i, 4), ICE + 0.5 * math.sin(3 * t + i) + span(i, 6, 0, 7))) * CFrame.Angles(t + i, 0.8 * t, i) or nil, span(i, 2, 0.7, 1.9))
			end
			local x = (t - CHIP) / 0.42
			local cf, foot = skater(CHIP)
			for i, e in chips do
				local to = eye(CHIP + 0.3) + UP * span(i, 1, -0.8, 3.4) + cf.LookVector * span(i, 2, -4, 4)
				local u = x - 0.25 * rnd(i, 3)
				show(e, u > 0 and u < 1.25 and CF(foot:Lerp(to, u) + UP * 3 * math.sin(math.pi * math.min(u, 1))) * CFrame.Angles(9 * u + i, 7 * u, i) or nil, span(i, 5, 0.3, 0.85))
			end
			local n = t // 0.045
			if n ~= last then -- spray off his skate, away from the curve's middle and a little back
				last = n
				if skating and t < SPIN then
					local here, ice = skater(t)
					k.Emit("farIce", toward(ice, (set.Position - ice).Unit * 0.5 + UP * 0.9 - here.LookVector))
				elseif t > 0.16 and t < SKATE then
					local p, way = k.Race(t)
					k.Emit("farIce", toward(p - UP * 3, UP * 0.6 - way))
				end
			end
		end,
		Slow = { { At = CHIP + 0.22, Speed = 0.35, For = 0.22, In = 0.06, Out = 0.16 } },
		Cues = {
			{ At = 0.02, Sfx = "CueWonder", Opts = { FadeIn = 0.3 } },
			{ At = 0, Sfx = "WhooshBig", Opts = { Volume = 0.35 } },
			{ At = 0.06, Do = function() him.Act("farTouch", 0.16) end },
			{ At = 0.08, Sfx = "CrystalRing", Opts = { Volume = 0.5 } },
			{ At = 0.2, Sfx = "HitGlass", Opts = { Volume = 0.35 } },
			{ At = 0.2, Shake = { 0.4, 0.2 } },
			{ At = SKATE, Do = function()
				him.Cut()
				him.Act("farGlide", 0.1) -- not 0: that would leave the pushes out
				him.Wings("open", true)
				him.Rim(0.25)
				him.Face("laugh")
			end },
			{ At = SKATE, Sfx = "IceSkate" },
			{ At = SKATE + 0.1, Sfx = "GlideShimmer" },
			{ At = CHIP, Sfx = "CloudShatter", Opts = { Volume = 0.6 } },
			{ At = SPIN - 0.04, Do = function()
				him.Act("farSpin", 0.12)
				him.Gaze(nil)
			end },
			{ At = SPIN, Sfx = "Whirl", Opts = { Volume = 0.5 } },
			{ At = SPIN + 0.06, Sfx = "HarpGliss", Opts = { Volume = 0.6 } },
			{ At = SPIN + 0.1, Do = function() k.Emit("farRing", CF((select(2, skater(SPIN + 0.1))) + UP)) end },
			{ At = SPIN + 0.28, Do = function() k.Emit("farRing", CF((select(2, skater(SPIN + 0.28))) + UP)) end },
			{ At = SPIN + 0.1, Do = function() k.Answer(1) end },
			{ At = EDGE - 0.04, Do = function()
				him.Act("star", 0.12)
				him.Wings("beat")
			end },
			{ At = EDGE, Sfx = "WingFlapBig" },
			home(him, FROM, 0.35),
			{ At = FROM + 0.02, Sfx = "WhooshLow" },
			{ At = FROM + 0.75, Sfx = "WingFlapBig", Opts = { Volume = 0.3 } },
		},
	}
end

------------------------------------------------------------------------------------------------ 9 Cyber Mothership

Far[9] = function(k)
	local him, smooth, UP, DIR = k.him, k.smooth, k.UP, k.DIR
	local SCAN, DOWN, GREEN, BALL, SHOOT, SWAP, LENGTH = 0.55, 1.35, 1.95, 2.3, 2.6, 3.75, 4.5
	local _, back, look = k.Out("rush", SHOOT, SWAP, LENGTH)
	local set = k.Set(0.85)
	local spot = set * V(0, 1.5, -15)
	local ASK, SURE = rgb(196, 120, 255), rgb(90, 255, 150)
	local function held(t) -- the second of his way in he is at: the beam stops him
		return if t < 0.2 then t else 0.2 + 0.08 * (1 - math.exp(-(t - 0.2) / 0.08))
	end
	local function hang(t) -- where he hangs in it
		return spot + V(0, 0.35 * math.sin(3 * t) + 1.2 * smooth((t - BALL) / 0.2), 0)
	end
	local ship = prop(k, "Mothership", 0.55)
	local beam = shaft(k, ASK, 11, 17, 0.45)
	local hoops = {}
	for i = 1, if k.Phone then 2 else 4 do
		hoops[i] = hoop(k)
	end
	local rods, N = {}, if k.Phone then 3 else 4 -- the grid: N rods each way
	for i = 1, 2 * N do
		rods[i] = k.Part({ Name = "ScanRod", Material = NEON, Color = Glow(rgb(120, 235, 255)), Shape = Enum.PartType.Cylinder, Size = V(12, 0.32, 0.32), CFrame = AWAY })
	end
	local tick = {} -- three lights think; then they are the first blocks of a green tick
	for i = 1, 6 do
		tick[i] = piece(k, "Bit", Glow(rgb(255, 196, 70)), true)
	end
	local TICK = { V(-2, 0, 0), V(-1, -1, 0), V(0, 0, 0), V(1, 1, 0), V(2, 2, 0), V(3, 3, 0) } -- in blocks
	local lamp, light = k.Part({ Name = "ShipLight", Transparency = 1, Size = Vector3.one, CFrame = AWAY }), Instance.new("PointLight")
	light.Color, light.Range, light.Brightness, light.Shadows, light.Parent = ASK, 40, 3, false, lamp
	k.Fx("farScan", FXKit.layers(fx(T.twinkle, 16, { 0.8, 2.2, 0.2 }, 0.8, 16, FXKit.cs(WHITE, SURE), LOOP), fx(T.ring, 1, { 4, 17, 22 }, 0.5, 0, FXKit.cs(SURE), { alpha = FXKit.fade(0.3, 0.05, 0.6) })))
	local function grid(t) -- how high over him the grid is
		return mix(10.5, -4.2, smooth((t - SCAN - 0.08) / (DOWN - SCAN - 0.08)))
	end
	local green = nil
	local function path(q) -- the line he is shot along, from the ship's mouth (q = 1) to his own place (0): the lens comes after him on it
		return k.Me() + (DIR * -160 + UP * 32) * q
	end
	return {
		Swap = SWAP, Length = LENGTH,
		Shots = {
			{ At = 0, Cam = function() return k.RaceEye(held(k.T())) end, Look = function() return (k.Race(held(k.T()))) + UP * 3 * smooth((k.T() - 0.15) / 0.3) end, Mm = { 18, 24 }, Roll = { 0, 4 }, Hand = 0.3, Ease = "InOut" },
			{ At = SCAN, Cam = { set * V(-3.5, -3, 0.5), set * V(2.5, -3.8, -1) }, Look = { spot + V(0, 3.2, 0), spot + V(0, 3.8, 0) }, Mm = { 18, 21 }, Roll = { 5, -3 }, Hand = 0.2, Ease = "InOut" },
			{ At = SHOOT, Cam = at(k, back), Look = at(k, look), Mm = { 34, 17.1 }, Ease = "Out" },
		},
		Him = function(t)
			if t < SCAN then
				local s = held(t)
				local p, way, roll = k.Race(s)
				local stop = smooth((t - 0.16) / 0.2)
				return k.Flyer(p + UP * 2 * stop, way, roll * (1 - stop), mix(55, 2, stop))
			elseif t < SHOOT then
				local p = hang(t)
				local eye = set.Position
				return CFrame.lookAt(p, V(eye.X, p.Y, eye.Z)) * CFrame.Angles(-1.2 * smooth((t - BALL) / 0.25), 0.12 * math.sin(2 * t), 0.05 * math.sin(3.1 * t))
			end
			local x = math.clamp((t - SHOOT) / 0.9, 0, 1)
			return k.Flyer(path((1 - x) ^ 2.6 * 0.935), DIR, 0, 55 + 360 * 4 * (1 - x) ^ 1.6)
		end,
		Step = function(t)
			if green ~= (t >= GREEN) then
				green = t >= GREEN
				local c = if green then SURE else ASK
				light.Color = c
				for _, h in hoops do
					h[1].Color = Glow(c)
				end
				for _, r in rods do
					r.Color = Glow(if green then SURE else rgb(120, 235, 255))
				end
				for _, e in tick do
					e[1].Color = Glow(if green then SURE else rgb(255, 196, 70))
				end
			end
			local tint = if green then SURE else ASK
			local mid = if t < SCAN then (k.Race(held(t))) + UP * 2 else hang(t)
			local under = t < SHOOT and t > 0.1
			ship(if t >= SCAN and t < SHOOT then CF(spot + V(0, 27 + 1.6 * smooth((t - BALL) / 0.22) - 2.6 * smooth((t - SHOOT + 0.06) / 0.06), 0)) * CFrame.Angles(0, 0.5 * t, 0) else nil)
			beam(under and mid + V(0, 60, 0) or nil, mid - V(0, 13, 0), smooth((t - 0.1) / 0.1) * (0.8 + 0.2 * math.sin(40 * t)), tint)
			lamp.CFrame = if under then CF(mid + V(0, 9, 0)) else AWAY
			for i, h in hoops do
				if under then -- rings of light come down round him; at the end they close on him
					local u = (t * 1.5 + i / #hoops) % 1
					local close = smooth((t - BALL - 0.06) / 0.2)
					h[1].Size = h[2] * mix(mix(13, 9.5, u), 6.5, close)
					h[1].CFrame = CF(mid + V(0, mix(mix(16, -7, u), (i - 2.5) * 1.6, close), 0)) * CFrame.Angles(math.pi / 2, 0, 0)
				elseif t >= SHOOT and t < SHOOT + 0.7 then -- he flies through them: the ship's mouth
					local p = path(0.86 - 0.17 * i)
					h[1].Size = h[2] * (13 + 26 * (t - SHOOT)) * (1 - smooth((t - SHOOT - 0.45) / 0.2))
					h[1].CFrame = CFrame.lookAt(p, p + DIR * 160 - UP * 32)
				else
					h[1].CFrame = AWAY
				end
			end
			local seen = t > SCAN + 0.04 and t < DOWN + 0.05
			for i, r in rods do
				local far = ((i - 1) % N - (N - 1) / 2) * 10 / (N - 1)
				local cf = CF(mid + V(0, grid(t), 0)) * set.Rotation * CFrame.Angles(0, 0.35 + (if i > N then math.pi / 2 else 0), 0)
				r.CFrame = if seen then cf * CF(0, if i > N then 0.02 else 0, far) else AWAY
			end
			local beside = mid + set:VectorToWorldSpace(V(9.4, 2.2, 2))
			local board = CFrame.lookAt(beside, set * V(1.5, -3.6, 0)) * CFrame.Angles(0, math.pi, 0) -- beside him, turned to the lens
			for i, e in tick do
				local cf, size = nil, 1.5
				if t > DOWN and t < GREEN and i <= 3 then
					local lit = math.floor((t - DOWN) / 0.1) % 3 + 1 == i
					cf, size = board * CF((i - 2) * 2.2, if lit then 0.7 else 0, 0), if lit then 1.9 else 1.2
				elseif t >= GREEN and t < SHOOT then
					local x = pop((t - GREEN - 0.025 * i) / 0.16)
					cf, size = board * CF((if i <= 3 then V((i - 2) * 2.2, 0, 0) else V(-0.5, -1, 0)):Lerp((TICK[i] - V(0.5, 1, 0)) * 1.15, x)), if i <= 3 then 1.6 else 1.6 * math.max(x, 0.05)
				end
				show(e, cf, size)
			end
		end,
		Slow = { { At = SHOOT + 0.05, Speed = 0.4, For = 0.2, In = 0.05, Out = 0.18 } },
		Cues = {
			{ At = 0.02, Sfx = "CueGift", Opts = { FadeIn = 0.3 } },
			{ At = 0.1, Sfx = "Charge" },
			{ At = 0.12, Do = function()
				him.Act("farHandsUp", 0.14)
				him.Mark("shock")
				him.Rim(0.6)
			end },
			{ At = 0.16, Shake = { 0.5, 0.25 } },
			{ At = 0.2, Sfx = "HitSub", Opts = { Volume = 0.3 } },
			{ At = SCAN, Do = function()
				him.Cut()
				edge(him, ASK, 0.12)
				him.Act("farScared", 0)
				him.Wings("open", true)
				him.Face("awe")
				him.Gaze(function() return spot + V(0, grid(k.T()), 0) + set.LookVector * -6 end) -- his eyes go with the grid
			end },
			{ At = SCAN + 0.05, Sfx = "ScanSweep" },
			{ At = SCAN + 0.3, Do = function() him.Mark("sweat") end },
			{ At = DOWN, Do = function() -- and?
				him.Gaze(eyes)
				him.Face("wince")
			end },
			{ At = DOWN + 0.02, Sfx = "TimingTick" },
			{ At = DOWN + 0.12, Sfx = "TimingTick" },
			{ At = DOWN + 0.22, Sfx = "TimingTick" },
			{ At = DOWN + 0.32, Sfx = "TimingTick" },
			{ At = DOWN + 0.42, Sfx = "TimingTick" },
			{ At = GREEN, Sfx = "TimingPerfect" },
			{ At = GREEN, Do = function() -- good: nothing to be afraid of
				edge(him, SURE, 0.16)
				him.Act("chestOut", 0.16)
				him.Gaze(eyes)
				him.Face("laugh")
				k.Emit("farScan", CF(spot + V(0, 1, 0)))
			end },
			{ At = BALL, Do = function() -- or so he thought
				him.Act("farBall", 0.16)
				him.Wings("fold")
				him.Mark("shock")
			end },
			{ At = BALL, Sfx = "RiserShort", Opts = { Land = SHOOT - BALL, Volume = 0.7 } },
			{ At = SHOOT, Sfx = "HitBraam", Opts = { Volume = 0.45 } },
			{ At = SHOOT, Sfx = "WhooshFast" },
			{ At = SHOOT, Shake = { 1, 0.4 }, Do = function()
				him.Cut()
				him.Rim(0.3)
				k.Lines(0.9, SURE)
			end },
			{ At = SHOOT + 0.12, Sfx = "SpeedRush" },
			home(him, SHOOT + 0.52, 0.2),
			{ At = SHOOT + 0.56, Sfx = "WingUnfurl", Opts = { Volume = 0.5 } },
		},
	}
end

------------------------------------------------------------------------------------------------ 10 Event Horizon

Far[10] = function(k)
	local him, smooth, UP = k.him, k.smooth, k.UP
	local PULL, HANG, FREE, FROM, SWAP, LENGTH = 0.5, 1.9, 2.3, 2.46, 3.85, 4.45
	local into, back, look = k.Out("over", FROM - 0.3, SWAP, LENGTH, { Spin = 2 }) -- on his way before the cut: he comes over the lens right after it
	local set = k.Set(0.85)
	local function drawn(t) -- 0 = the long lens far before him .. 1 = the wide one at his hands; as the shot's own InOut, so that he keeps his size
		return smooth((t - PULL) / (HANG - PULL))
	end
	local function hisZ(t)
		local free = math.max(0, t - FREE)
		return -18 - 6 * drawn(t) + 160 * free * free + 60 * free
	end
	local function hole(t) -- the middle of it: he is drawn to it
		local x = drawn(t)
		return set * V(-2 * x, mix(14, 19, x), -18 - 6 * x - mix(112, 40, x))
	end
	local maw = prop(k, "BlackHoleMega", 1.3)
	-- what is drawn in past him: the land's own blocks with light in their cracks, rock, and stone already pulled long
	local DARK, GOLD = rgb(86, 62, 150), Glow(rgb(255, 196, 70))
	local drift = {}
	local function add(go, r, size)
		table.insert(drift, { Go = go, R = r, A = #drift * 2.4, U = rnd(#drift, 1), Long = size })
	end
	for i = 1, if k.Phone then 3 else 9 do
		add(pair(k, { "Cube", "CubeGlow" }, span(i, 2, 0.5, 0.95), DARK, GOLD), span(i, 3, 13, 24))
	end
	for i = 1, if k.Phone then 5 else 11 do
		local e, size = piece(k, "Rock" .. i % 2 + 1, DARK:Lerp(rgb(150, 100, 190), rnd(i, 6))), span(i, 7, 1.8, 4.6)
		add(function(cf) show(e, cf, size) end, span(i, 8, 12.5, 22))
	end
	for i = 1, if k.Phone then 2 else 4 do
		add(prop(k, "StretchRock", span(i, 9, 0.25, 0.38)), span(i, 10, 21, 27), true)
	end
	local lines = k.Fx("farDrawn", FXKit.layers(fx(T.line, 26, { 3, 4, 0.5 }, 0.5, 200, FXKit.cs(rgb(255, 206, 120), rgb(170, 100, 255)), { orient = Enum.ParticleOrientation.VelocityParallel, drag = 0, spread = Vector2.new(4, 4), shape = Enum.ParticleEmitterShape.Box })))
	lines.part.Size = V(46, 1, 30)
	k.Fx("farFree", FXKit.layers(fx(T.shock, 1, { 6, 22, 30 }, 0.45, 0, FXKit.cs(WHITE, rgb(170, 110, 255)), { book = "once", alpha = FXKit.fade(0.45, 0.05, 0.5) }), fx(T.spark, 26, { 2, 1.4, 0.2 }, 0.6, 90, FXKit.cs(rgb(255, 226, 150), rgb(190, 110, 255))), fx(T.star4, 1, { 6, 15, 3 }, 0.4, 0, FXKit.cs(WHITE, rgb(255, 206, 120)))))
	local last = 0
	return {
		Swap = SWAP, Length = LENGTH,
		Shots = {
			{ At = 0, Cam = function() return k.RaceEye(0.17 * (1 - (1 - math.min(k.T() / 0.34, 1)) ^ 2)) end, Look = function() return (k.Race(0.17 * (1 - (1 - math.min(k.T() / 0.34, 1)) ^ 2))) end, Mm = { 18, 22 }, Roll = { 0, -7 }, Hand = 0.6, Ease = "In" },
			{ At = PULL, Cam = function() -- it comes closer as fast as it grows wide: he stays as large as he is, and everything behind him runs away
				return set * V(0.7, -1, 7 - 23 * drawn(k.T()))
			end, Look = function() return set * V(0, 1.6, hisZ(math.min(k.T(), FREE)) - 4) end, Mm = { 50, 16 }, Roll = { 3, -8 }, Hand = 0.4, Ease = "InOut" },
			{ At = HANG, Cam = { set * V(0.7, -1, -16), set * V(0.5, -1.3, -16.8) }, Look = function() return set * V(0, 1.6, -28) end, Mm = { 16, 15 }, Roll = { -8, 4 }, Hand = 0.6, Ease = "Linear" },
			{ At = FROM, Cam = at(k, back), Look = at(k, look), Mm = 17.1, Ease = "Linear" },
		},
		Him = function(t)
			if t < PULL then -- on, slower, and back again
				local on = 0.17 * (1 - (1 - math.min(t / 0.34, 1)) ^ 2)
				local p, way, roll = k.Race(on)
				return k.Flyer(p - way * 15 * smooth((t - 0.16) / 0.34), way, roll + 0.2 * math.sin(22 * t) * smooth(t / 0.2), mix(55, 40, smooth(t / 0.3)))
			elseif t < FROM then
				local free = math.max(0, t - FREE)
				local p = set * V(0.5 * math.sin(7 * t) * (1 - smooth((t - HANG) / 0.1)), 0.35 * math.sin(9 * t) + 260 * free * free, hisZ(t))
				return CFrame.lookAt(p, p - set.LookVector) * CFrame.Angles(-0.35 - 0.5 * smooth(free / 0.08), 0, 0.12 * math.sin(6 * t))
			end
			return into(t)
		end,
		Step = function(t)
			local inside = t >= PULL and t < FROM
			local mid = hole(t)
			maw(inside and CF(mid) * set.Rotation * CFrame.Angles(0.72, 0, -0.22) * CFrame.Angles(0, -1.6 * t, 0) or nil)
			for i, b in drift do
				local u, cf = (t * 1.15 + b.U) % 1, nil
				if inside then -- from beside the lens into the hole, faster and faster, closer and closer to the middle
					local s = u ^ 1.7
					local a = b.A + 1.6 * s
					local r = b.R * (1 - s) ^ 0.7
					local p = set * V(mix(0, -2, s) + r * math.cos(a), 0, 0) + V(0, set:PointToObjectSpace(mid).Y * s + r * math.sin(a) * 0.8, 0) + set.LookVector * mix(-16, -set:PointToObjectSpace(mid).Z, s)
					cf = if u < 0.93 then (if b.Long then CFrame.lookAt(p, mid) * CFrame.Angles(0, -math.pi / 2, 0) else CF(p) * CFrame.Angles(5 * t + i, 4 * t, i)) else nil
				elseif t < PULL then -- in the game's own view it all comes at us: the hole lies behind
					local p, way = k.Race(0.17)
					local side = way:Cross(UP).Unit
					p += way * mix(150, -60, u) + side * b.R * 1.1 * math.cos(b.A) + UP * b.R * math.sin(b.A)
					cf = if b.Long then CFrame.lookAt(p, p + side) else CF(p) * CFrame.Angles(5 * t + i, 4 * t, i)
				end
				b.Go(cf)
			end
			local n = t // 0.06
			if n ~= last then
				last = n
				if inside and t < HANG + 0.05 then
					k.Emit("farDrawn", toward(set * V(0, 2, 6), set.LookVector), nil, 0.5)
				end
			end
		end,
		Slow = { { At = HANG + 0.1, Speed = 0.22, For = 0.42, In = 0.1, Out = 0.06 } },
		Cues = {
			{ At = 0.02, Sfx = "CueDread", Opts = { FadeIn = 0.1 } },
			{ At = 0.02, Sfx = "RiserReverse", Opts = { Volume = 0.6 } },
			{ At = 0.06, Do = function()
				him.Act("farRow", 0.1)
				him.Wings("beat")
				him.Rim(0.5)
			end },
			{ At = 0.1, Shake = { 0.5, 0.5 } },
			{ At = PULL, Do = function()
				him.Cut()
				edge(him, rgb(255, 196, 110), 0.12)
				him.Act("farRow", 0)
				him.Gaze(eyes)
				him.Tremble(0.5)
				him.Face("wince")
				him.Mark("sweat")
			end },
			{ At = PULL, Sfx = "TornadoLoop", Opts = { For = HANG - PULL, Volume = 0.5 } },
			{ At = PULL + 0.2, Sfx = "WingFlapBig" },
			{ At = PULL + 0.55, Sfx = "WingFlapBig" },
			{ At = PULL + 0.9, Sfx = "WingFlapBig" },
			{ At = PULL + 0.3, Shake = { 0.35, 1 } },
			{ At = PULL + 0.7, Do = function() him.Mark("sweat") end },
			{ At = HANG, Do = function() -- not on, not back
				him.Act("farStrain", 0.1)
				him.Tremble(1)
				him.Wings("open")
			end },
			{ At = HANG, Sfx = "Hush", Opts = { For = FREE - HANG, To = 0.1 } },
			{ At = HANG + 0.1, Sfx = "Heartbeat" },
			{ At = FREE - 0.1, Do = function()
				him.Tremble(0)
				him.Wings("beat")
			end },
			{ At = FREE, Do = function()
				him.Act("flight", 0.06)
				him.Face("laugh")
				k.Emit("farFree", CF(set * V(0, 0, -24)))
			end },
			{ At = FREE, Sfx = "HitBoom" },
			{ At = FREE, Shake = { 1.3, 0.5 } },
			{ At = FREE + 0.04, Sfx = "WingSlam" },
			home(him, FROM, 0.2),
			{ At = FROM + 0.02, Sfx = "WhooshBy" },
			{ At = FROM + 0.1, Do = function() k.Lines(0.8, rgb(255, 206, 130)) end },
			{ At = SWAP - 0.5, Sfx = "WingFlapBig", Opts = { Volume = 0.3 } },
		},
	}
end

------------------------------------------------------------------------------------------------ 11 Mount Olympus

Far[11] = function(k)
	local him, smooth, UP = k.him, k.smooth, k.UP
	local HAND, LAND, ABOVE, FLICK, DROP, SWAP, LENGTH = 0.55, 1, 1.8, 2.62, 2.78, 3.8, 4.45
	local into, back, look = k.Out("drop", DROP, SWAP, LENGTH, { Spin = 2 })
	local near = k.View(0.85)
	local on = ((near - k.View(0.66)) * V(1, 0, 1)).Unit
	local right = on:Cross(Vector3.yAxis).Unit
	-- the hand lies open before the lens: its fingers to the left and towards us, its arm up into the sky behind. +X is the thumb's side, +Z the arm's
	local palm = CFrame.lookAt(near - V(0, 3, 0), near - V(0, 3, 0) - right * 0.8 - on * 0.6)
	local CLOUD, WARM, SHADE = rgb(255, 251, 242), rgb(255, 236, 214), rgb(196, 196, 232)
	local long = if k.Phone then { 8.6, 7.6 } else { 6.4, 5.5, 4.7 } -- a finger's bones
	local FINGERS = { { 7, 0.95 }, { 2.4, 1.1 }, { -2.3, 1 }, { -6.9, 0.8 } } -- how far to the side, how long; the first is beside the thumb
	local fingers = {}
	for f = 1, 5 do -- the fifth is the other hand's
		fingers[f] = {}
		for s in long do
			fingers[f][s] = piece(k, "Wad" .. (f + s) % 2 + 1, if f == 5 then WARM else CLOUD)
		end
	end
	local fist = piece(k, "Wad2", WARM) -- and the hand behind that finger
	local thumb = { piece(k, "Wad1", CLOUD), piece(k, "Wad2", CLOUD) }
	local BED = if k.Phone then { { V(0, -2.7, -3.4), V(18.4, 5.4, 10) }, { V(0, -2.8, 5), V(17, 5.6, 10.4) } }
		else { { V(-4.5, -2.7, -3.6), V(9.8, 5.4, 9.6) }, { V(4.5, -2.7, -3.4), V(9.8, 5.4, 9.8) }, { V(-4.3, -2.8, 4.4), V(9.6, 5.5, 9.4) }, { V(4.6, -2.6, 4.6), V(9.8, 5.8, 9.6) }, { V(0, -2.9, 10), V(13, 6.4, 8) } }
	local bed, arm = {}, {}
	for i in BED do
		bed[i] = piece(k, "Wad" .. i % 2 + 1, CLOUD)
	end
	for i = 1, if k.Phone then 4 else 7 do
		arm[i] = piece(k, "Wad" .. i % 2 + 1, CLOUD:Lerp(WARM, i / 7))
	end
	-- each hand with one thin line of evening light round all of it
	local whole = {}
	for i = 1, 2 do
		local m, rim = Instance.new("Model"), Instance.new("Highlight")
		m.Name, m.Parent = "CloudHand", k.Room()
		rim.FillTransparency, rim.OutlineColor, rim.OutlineTransparency = 1, rgb(255, 206, 112), 0.1
		rim.DepthMode, rim.Adornee, rim.Parent = Enum.HighlightDepthMode.Occluded, m, m
		whole[i] = k.Keep(m)
	end
	local lit = {} -- its pieces and their own colour
	for _, list in { bed, arm, thumb, fingers[1], fingers[2], fingers[3], fingers[4] } do
		for _, e in list do
			e[1].Parent = whole[1]
			table.insert(lit, { e[1], e[1].Color })
		end
	end
	for _, e in { fist, unpack(fingers[5]) } do
		e[1].Parent = whole[2]
	end
	local shaded = nil
	local function finger(list, cf, share, curl, wide, size)
		for s, e in list do
			cf *= CFrame.Angles(curl, 0, 0)
			local l = long[s] * share * size
			show(e, cf * CF(0, 0, -l / 2), V(wide * (1.04 - 0.05 * s) * size, (wide - 0.4) * (1.04 - 0.05 * s) * size, l * 1.5))
			cf *= CF(0, 0, -l)
		end
	end
	local function hand(cf, size, curl) -- palm up, its middle at cf; nil = out of the picture
		for i, e in bed do
			show(e, cf and cf * CF(BED[i][1] * size), BED[i][2] * size)
		end
		for f, def in FINGERS do
			if cf then
				finger(fingers[f], cf * CF(def[1] * size, -2.4 * size, -7.6 * size) * CFrame.Angles(0, -0.05 * def[1], 0), def[2], curl * (1 + 0.12 * f), 4.4, size)
			else
				finger(fingers[f], AWAY, 1, 0, 4.4, 1)
			end
		end
		finger(thumb, if cf then cf * CF(8.2 * size, -1.6 * size, 4.5 * size) * CFrame.Angles(0, -1.05, 0) * CFrame.Angles(0.3, 0, 0) else AWAY, 0.95, 0.2, 5, size)
		for i, e in arm do
			local far, w = (if k.Phone then 15 else 8.6) * i - 1, 11.5 + (if k.Phone then 2.6 else 1.5) * i
			show(e, cf and cf * CF(V(0.8 * math.sin(i * 2), -1 + 0.74 * far, 12 + 0.67 * far) * size) * CFrame.Angles(-0.8, i * 0.5, 0), V(w, w * (if k.Phone then 1.5 else 1.05), w) * size)
		end
	end
	local ray = shaft(k, rgb(255, 224, 150), 42, 13, 0.55)
	k.Fx("farDust", FXKit.layers(fx(T.smoke, 8, { 1, 2.2, 3 }, 0.55, 12, FXKit.cs(rgb(255, 250, 240), rgb(255, 226, 200)), { book = "once", light = 0.15, influence = 0.7, spread = Vector2.new(86, 86) }), fx(T.star4, 8, { 0.6, 1.8, 0.1 }, 0.8, 16, FXKit.cs(WHITE, rgb(255, 214, 110)))))
	k.Fx("farFlick", FXKit.layers(fx(T.star5, 12, { 1.4, 2, 0.4 }, 0.8, 40, FXKit.cs(rgb(255, 226, 120)), { light = 0.3 }), fx(T.smoke, 8, { 2, 5, 6 }, 0.7, 24, FXKit.cs(rgb(255, 250, 240)), { book = "once", light = 0.2, influence = 0.6 }), fx(T.star4, 1, { 6, 15, 3 }, 0.3, 0, FXKit.cs(WHITE, rgb(255, 220, 140)))))
	k.Fx("farDivine", FXKit.layers(fx(T.glow, 2, { 70, 150, 150 }, 0.7, 0, FXKit.cs(rgb(255, 236, 180), rgb(255, 206, 120)), { alpha = FXKit.fade(0.35, 0.3, 0.8) })))
	local function stand(t) -- on the palm; before it on his way down to it, after it flicked away
		local x = math.clamp((t - HAND) / (LAND - HAND), 0, 1)
		local away = math.max(0, t - FLICK) / 0.16
		local p = V(4 * (1 - x) ^ 2, 3.15 + 30 * (1 - x) ^ 1.7, -40 * (1 - x) ^ 1.5) + V(-1, 13, -62) * away
		return palm * CF(p + V(0, -0.35 * math.sin(math.pi * math.clamp((t - LAND) / 0.25, 0, 1)), 0)) * CFrame.Angles(0, math.pi, 0) * CFrame.Angles(-0.85 * (1 - smooth((x - 0.35) / 0.6)) + 5 * away, 0, 0) -- his face to the arm's side
	end
	local lens = palm * V(-12, 18.5, 10) -- where whoever it is looks down from
	local lamp, light = k.Part({ Name = "EveningLight", Transparency = 1, Size = Vector3.one, CFrame = AWAY }), Instance.new("PointLight")
	light.Color, light.Range, light.Brightness, light.Shadows, light.Parent = rgb(255, 206, 140), 48, 1.6, false, lamp
	return {
		Swap = SWAP, Length = LENGTH,
		Shots = {
			{ At = 0, Cam = at(k, k.RaceEye), Look = function() return (k.Race(k.T())) + UP * 6.5 * smooth((k.T() - 0.06) / 0.26) end, Mm = { 18, 20 }, Roll = { 0, 3 }, Hand = 0.2, Ease = "InOut", Grade = { Brightness = -0.07, Tint = rgb(255, 236, 214), In = 0.4 } },
			{ At = HAND, Cam = { near - on * 48 + V(0, 29, 0), near - on * 42 + right * 3 + V(0, 27, 0) }, Look = { palm * V(0, 5, 0), palm * V(0, 1, -1) }, Mm = { 26, 33 }, Hand = 0.12, Ease = "Out", Grade = { Brightness = 0, Tint = rgb(255, 244, 226), In = 0.3 } },
			{ At = ABOVE, Cam = { lens + (lens - palm.Position) * 0.45, lens }, Look = function() return palm * V(0, 3.6 + 9 * smooth((k.T() - FLICK) / 0.2), -2 - 14 * smooth((k.T() - FLICK) / 0.2)) end, Mm = { 20, 28 }, Roll = { 5, 0 }, Hand = 0.15, Ease = "InOut" },
			{ At = DROP, Cam = at(k, back), Look = at(k, look), Mm = 17.1, Ease = "Linear", Grade = { Brightness = 0, Tint = WHITE, In = 0.5 } },
		},
		Him = function(t)
			if t < HAND then
				local p, way, roll = k.Race(t)
				return k.Flyer(p, way, roll, 55 - 12 * smooth(t / 0.4))
			elseif t < DROP then
				return stand(t)
			end
			return into(t)
		end,
		Step = function(t)
			if shaded ~= (t < HAND) then -- coming down it has the sun behind it
				shaded = t < HAND
				for _, e in lit do
					e[1].Color = if shaded then SHADE else e[2]
				end
			end
			if t < HAND then -- out of the sky, its palm to us, right in his way
				local p, way = k.Race(0.74)
				local down = 1 - (1 - math.min(t / 0.42, 1)) ^ 2
				hand(CFrame.lookAt(p, p - UP, -way) + UP * mix(170, 60, down), 2.4, 0.08 + 0.2 * smooth((t - 0.3) / 0.25))
			elseif t < DROP then
				local catch = smooth((t - LAND + 0.08) / 0.16) * (1 - smooth((t - LAND - 0.1) / 0.4))
				hand(palm * CF(0, 2.2 * (1 - smooth((t - HAND) / 0.5)) - 0.7 * catch, 0), 1, 0.13 + 0.14 * catch + 0.02 * math.sin(3 * t))
			else
				hand(nil, 1, 0)
			end
			if t >= ABOVE and t < DROP then -- the other hand's finger: in beside the lens, drawn back, and...
				local come, draw, flick = k.smoother((t - 1.98) / 0.28), smooth((t - 2.32) / 0.2), smooth((t - FLICK + 0.05) / 0.06)
				local base = palm * V(11.5 + 16 * (1 - come) + 1.5 * draw * (1 - flick) - 2.4 * flick, 8 + 7 * (1 - come), 17 + 10 * (1 - come) + 2 * draw * (1 - flick) - 3.4 * flick)
				local cf = CFrame.lookAt(base, palm * V(0, 3.4, 0))
				finger(fingers[5], cf, 1.05, mix(0.1 + 0.62 * draw, -0.05, flick), 5.2, 1)
				show(fist, cf * CF(1.5, -2.5, 5.5), V(13, 11, 12))
			else
				finger(fingers[5], AWAY, 1, 0, 5, 1)
				show(fist, nil)
			end
			lamp.CFrame = if t < HAND or t >= ABOVE then AWAY else palm * CF(-13, 17, 2)
			local share = if t < HAND or t >= DROP then 0 else 0.75 * smooth((t - HAND) / 0.3)
			ray(palm * V(-6, 62, 30), palm * V(0, -1, 0), share)
		end,
		Slow = { { At = FLICK - 0.02, Speed = 0.3, For = 0.24, In = 0.08, Out = 0.12 } },
		Cues = {
			{ At = 0.02, Sfx = "CueLegendary", Opts = { FadeIn = 0.3 } },
			{ At = 0.03, Sfx = "WhooshLow" },
			{ At = 0.16, Sfx = "HitSub", Opts = { Volume = 0.35 } },
			{ At = 0.1, Do = function() -- light behind it, so that it stands out from the pale sky
				local p, way = k.Race(0.74)
				k.Emit("farDivine", CF(p + way * 45 + UP * 54))
			end },
			{ At = 0.2, Shake = { 0.6, 0.35 } },
			{ At = 0.3, Do = function() him.Act("horizonAwe", 0.2) end },
			{ At = HAND, Do = function()
				him.Cut()
				him.Act("farTouch", 0)
				him.Wings("open", true)
				him.Rim(0.1)
			end },
			{ At = HAND, Sfx = "ClothRush", Opts = { Volume = 0.5 } },
			{ At = LAND, Do = function()
				him.Act("sagged", 0.1)
				k.Emit("farDust", palm * CF(0, 0.6, 0))
			end },
			{ At = LAND, Sfx = "CloudHit" },
			{ At = LAND, Shake = { 0.3, 0.2 } },
			{ At = LAND + 0.16, Do = function() -- how do you do
				him.Act("farBow")
				him.Wings("fold")
			end },
			{ At = LAND + 0.15, Sfx = "HarpGliss", Opts = { Volume = 0.5 } },
			{ At = LAND + 0.3, Sfx = "BellToll", Opts = { Volume = 0.45 } },
			{ At = ABOVE, Do = function()
				him.Cut()
				him.Act("horizonAwe", 0)
				him.Gaze(eyes)
				him.Wings("open")
				him.Face("laugh")
			end },
			{ At = 2.2, Do = function() -- what is that?
				him.Gaze(function() return palm * V(9, 8, 14) end)
				him.Act("chestOut", 0.12)
				him.Face("awe")
			end },
			{ At = 2.32, Do = function() him.Mark("shock") end },
			{ At = 2.34, Sfx = "WingGrow", Opts = { Volume = 0.3 } },
			{ At = FLICK, Do = function()
				him.Act("star", 0.05)
				k.Emit("farFlick", palm * CF(0, 3.5, 0))
			end },
			{ At = FLICK, Sfx = "FingerFlick" },
			{ At = FLICK, Sfx = "Whack" },
			{ At = FLICK + 0.01, Sfx = "WhooshFast" },
			{ At = FLICK, Shake = { 0.8, 0.3 } },
			home(him, DROP),
			{ At = DROP + 0.02, Sfx = "DiveWhoosh" },
			{ At = DROP + 0.5, Do = function() k.Lines(0.7, rgb(255, 230, 170)) end },
			{ At = DROP + 0.55, Sfx = "WingFlapBig" },
			{ At = DROP + 0.6, Sfx = "ChoirHit", Opts = { Volume = 0.5 } },
		},
	}
end

------------------------------------------------------------------------------------------------ 12 Astral Pantheon

Far[12] = function(k)
	local him, smooth, UP = k.him, k.smooth, k.UP
	local PANE, SELF, ONE, RISE, SWAP, LENGTH = 0.65, 1.55, 2.72, 3.05, 4, 4.6
	local into, back, look = k.Out("rise", RISE, SWAP, LENGTH)
	local set = k.Set(0.85)
	local GOLD, TEAL, PEARL = rgb(255, 226, 160), rgb(176, 246, 255), rgb(255, 246, 226)
	local function still(t) -- the second of his way in he is at: at his own pace first, then time stands
		return 0.19 * (1 - math.exp(-t / 0.19)) + 0.02 * t
	end
	-- the pane: stars in rings
	local stars = {}
	for ring = 0, if k.Phone then 1 else 3 do
		local n = if ring == 0 then 1 elseif ring == 1 then 6 else 10
		for i = 1, n do
			local e = piece(k, "Star", if (ring + i) % 2 == 0 then GOLD else TEAL, true)
			table.insert(stars, { E = e, R = (if k.Phone then 5.5 else 3.3) * ring, A = (i + ring * 0.5) * 2 * math.pi / n, Size = if ring == 0 then 2.4 else span(#stars, 1, 1, 1.9), I = #stars })
		end
	end
	local function pane(cf, t, born, open, share) -- born = the second it comes out of nothing; open = 0..1 it makes way; share = its size
		for _, s in stars do
			local x = pop((t - born - 0.012 * s.I) / 0.2)
			local r = math.sqrt(s.R * s.R + (10 * open) ^ 2) + 6 * math.max(0, open - 1)
			local wave = 1.7 * math.sin(math.clamp(9 * open - 0.42 * s.R, 0, 2 * math.pi)) -- it runs outward through them
			show(s.E, cf and cf * CF(r * math.cos(s.A), r * math.sin(s.A), wave) * CFrame.Angles(0, 0.5 * math.sin(1.3 * t + s.I) + wave, 0.3 * math.sin(s.I)) or nil, s.Size * math.max(x, 0.03) * share)
		end
	end
	-- his second self: a copy of him, made of light
	local folder, BIG = k.Keep(Instance.new("Folder")), 7.6
	folder.Name = "SecondSelf"
	local self = RevealDouble.New(CFrame.identity, folder, false)
	local feet = CFrame.identity
	if self then
		self.At(CFrame.identity)
		self.Step(0)
		feet = CF(0, -self.Root.Position.Y, 0)
		for _, d in self.Model:GetDescendants() do
			if d:IsA("BasePart") then
				if d.Transparency < 0.9 then
					d.Material, d.Transparency = NEON, if d:GetAttribute("Seg") then 0.15 else 0.45
					if d:IsA("MeshPart") and d.Name ~= "Head" then -- the head keeps its face
						d.TextureID = ""
					end
				end
			elseif d:IsA("CharacterAppearance") or d:IsA("SurfaceAppearance") or d:IsA("ParticleEmitter") or d:IsA("Trail") or d:IsA("Light") or d:IsA("Highlight") then
				d:Destroy()
			elseif d:IsA("SpecialMesh") then
				d.TextureId = ""
			end
		end
		for _, d in self.Model:GetDescendants() do -- after its clothes are off: they carry colours of their own
			if d:IsA("BasePart") then
				d.Color = if d:GetAttribute("Seg") then WHITE else Glow(if d.Name == "Head" then rgb(255, 244, 222) else rgb(255, 226, 172))
			end
		end
		self.Act("farFloat", 0)
		self.Wings("fold", true)
		self.Pose(0.01)
		self.Model:ScaleTo(BIG)
		local rim = Instance.new("Highlight") -- one light over all of it
		rim.FillColor, rim.FillTransparency, rim.OutlineColor, rim.OutlineTransparency = GOLD, 0.62, rgb(255, 252, 240), 0
		rim.DepthMode, rim.Adornee, rim.Parent = Enum.HighlightDepthMode.Occluded, self.Model, folder
	end
	local lamp, light = k.Part({ Name = "SelfLight", Transparency = 1, Size = Vector3.one, CFrame = AWAY }), Instance.new("PointLight")
	light.Color, light.Range, light.Brightness, light.Shadows, light.Parent = GOLD, 60, 2.5, false, lamp
	k.Fx("farAura", FXKit.layers(fx(T.glow, 1, { 60, 84, 84 }, 2, 0, FXKit.cs(GOLD, TEAL), { alpha = FXKit.fade(0.55, 0.25, 0.7), zoff = -12 }), fx(T.feather, 12, { 1.6, 2.6, 2 }, 2.2, 16, FXKit.cs(PEARL, GOLD), { accel = V(0, -6, 0) })))
	k.Fx("farStarlight", FXKit.layers(fx(T.star4, 1, { 0.2, 3.4, 0.2 }, 0.45, 0, FXKit.cs(WHITE, GOLD))))
	local last = 0
	k.Fx("farOne", FXKit.layers(fx(T.glow, 1, { 10, 26, 24 }, 1, 0, FXKit.cs(rgb(255, 232, 170), GOLD), { alpha = FXKit.fade(0.3, 0.08, 0.6), zoff = -6 }), fx(T.star4, 1, { 6, 17, 3 }, 0.55, 0, FXKit.cs(WHITE, GOLD), { alpha = FXKit.fade(0.25, 0.05, 0.4), zoff = -5 }), fx(T.ring, 1, { 5, 26, 44 }, 0.7, 0, FXKit.cs(rgb(255, 236, 190), TEAL), { alpha = FXKit.fade(0.5, 0.05, 0.5), zoff = -5 }), fx(T.feather, 16, { 1.2, 2, 1.4 }, 1.6, 26, FXKit.cs(rgb(255, 246, 220), GOLD)), fx(T.twinkle, 26, { 1, 3, 0.2 }, 1.2, 38, FXKit.cs(WHITE, TEAL), LOOP)))
	local spot, there = set * V(0, -1.6, -24), set * V(0, 9.5, -74) -- where he hangs, and it
	local function glide(t) -- through the pane, slowly
		return set * V(0.3 * math.sin(t), 0.6 + 0.3 * math.sin(2 * t), mix(-25, -9.5, (t - PANE) / (SELF - PANE)))
	end
	return {
		Swap = SWAP, Length = LENGTH,
		Shots = {
			{ At = 0, Cam = function() return k.RaceEye(still(k.T())) end, Look = function() return (k.Race(still(k.T()))) end, Mm = { 18, 23 }, Ease = "InOut", Grade = { Saturation = -0.6, Contrast = 0.08, Tint = rgb(214, 230, 255), In = 0.28 } },
			{ At = PANE, Cam = { set * V(-8.5, -2.4, 1), set * V(-6, -3, 1.5) }, Look = function() return glide(k.T()):Lerp(set * V(0, 1, -16), 0.35) + V(0, 1.4, 0) end, Mm = { 25, 29 }, Roll = { -4, 0 }, Ease = "InOut" },
			{ At = SELF, Cam = { set * V(-3, -6, 15), set * V(0, -6.5, 8) }, Look = { set * V(0, 9, -50), set * V(0, 13.5, -50) }, Mm = { 18, 20 }, Ease = "InOut", Grade = { Saturation = -0.2, Contrast = 0.06, Tint = rgb(255, 246, 232), In = 0.6 } },
			{ At = ONE - 0.36, Cam = { set * V(0, -6.5, 8), set * V(3, 0.6, -10.5) }, Look = { set * V(0, 13.5, -50), spot + V(0, 1.4, 0) }, Mm = { 20, 23 }, Ease = "InOut", Grade = { Saturation = 0.08, Contrast = 0, Tint = WHITE, In = 0.5 } },
			{ At = RISE, Cam = at(k, back), Look = at(k, look), Mm = 17.1, Ease = "Linear", Grade = { Saturation = 0, Contrast = 0, Tint = WHITE, In = 0.4 } },
		},
		Him = function(t)
			if t < PANE then
				local p, way, roll = k.Race(still(t))
				return k.Flyer(p, way, roll, mix(55, 34, smooth(t / 0.4)))
			elseif t < SELF then
				local p = glide(t)
				return CFrame.lookAt(p, p - set.LookVector) * CFrame.Angles(-0.5, 0, 0.08 * math.sin(2 * t))
			elseif t < RISE then
				local p = spot + V(0, 0.4 * math.sin(2.4 * t) + 26 * math.max(0, t - RISE + 0.14) ^ 1.5, 0)
				return CFrame.lookAt(p, p - set.LookVector)
			end
			return into(t)
		end,
		Step = function(t, dt)
			if t < PANE then
				local p, way = k.Race(still(PANE) + 0.055)
				pane(CFrame.lookAt(p, p - way, UP), t, 0.08, 0, 1.25)
			elseif t < SELF then
				pane(set * CF(0, 0.8, -16.5), t, 0, 1.05 * smooth((t - PANE - 0.12) / 0.55), 1)
			elseif t < RISE then
				pane(set * CF(0, 3, -31) * CFrame.Angles(0, 0, 0.25 * (t - SELF)), t, 0, 1.15 + 0.1 * (t - SELF) + 3.5 * smooth((t - ONE) / 0.4), 1.2 * (1 - smooth((t - ONE - 0.05) / 0.32)))
			else
				pane(nil, t, 0, 0, 1)
			end
			local n = t // 0.07
			if n ~= last and t < RISE then -- now one star, now another
				last = n
				local s = stars[1 + math.floor(rnd(n, 9) * #stars)]
				if s.E then
					k.Emit("farStarlight", s.E[1].CFrame)
				end
			end
			lamp.CFrame = if t >= SELF and t < RISE then CF(there:Lerp(spot, smooth((t - ONE + 0.3) / 0.3)) + set.LookVector * -9) else AWAY
			if self then
				local on = t >= SELF and t < ONE
				local x = math.clamp((t - ONE + 0.34) / 0.34, 0, 1) ^ 2 -- into him
				if on then
					local p = (there + V(0, 1.5 * math.sin(1.4 * t), 0)):Lerp(spot, x)
					self.Model:ScaleTo(mix(BIG, 1, x))
					self.At(CFrame.lookAt(p, p - set.LookVector) * feet)
				else
					self.At(AWAY)
				end
				self.Step(0)
				self.Pose(dt * 0.5) -- as large as it is, it moves slower
			end
		end,
		Slow = { { At = ONE + 0.03, Speed = 0.3, For = 0.3, In = 0.04, Out = 0.2 } },
		Cues = {
			{ At = 0.03, Sfx = "TimeStop" },
			{ At = 0.1, Sfx = "Hush", Opts = { For = 1.1, To = 0.1 } },
			{ At = 0.1, Do = function()
				him.Act("farFloat", 0.4)
				him.Wings("open")
				him.Rim(0.5)
			end },
			{ At = 0.32, Sfx = "SparkleRise", Opts = { Volume = 0.4 } },
			{ At = PANE, Do = function()
				him.Cut()
				him.Act("farFloat", 0)
				him.Face("awe")
				him.Rim(0.55)
			end },
			{ At = PANE + 0.2, Sfx = "CrystalRing" },
			{ At = PANE + 0.3, Sfx = "HarpGliss", Opts = { Volume = 0.5 } },
			{ At = SELF - 0.1, Sfx = "CueCalm", Opts = { FadeIn = 0.3 } },
			{ At = SELF, Do = function()
				him.Cut()
				him.Rim(0.2)
				edge(him, rgb(255, 232, 180), 0.05)
				him.Wings("fold", true)
				k.Emit("farAura", CF(there + V(0, 9, 0)))
			end },
			{ At = SELF + 0.02, Sfx = "ChoirSwell" },
			{ At = SELF + 0.12, Do = function() -- only the large one: his own wings stay shut until it is in him
				if self then
					self.Wings("open")
				end
			end },
			{ At = SELF + 0.15, Sfx = "WingGrow", Opts = { Volume = 0.6 } },
			{ At = SELF + 0.4, Do = function()
				him.Act("farWide", 0.45)
				him.Face("laugh")
				if self then
					self.Act("farWide", 0.3)
				end
			end },
			{ At = ONE - 0.75, Sfx = "RiserReverse", Opts = { Land = 0.75, Volume = 0.6 } },
			{ At = ONE, Do = function()
				edge(him, rgb(255, 226, 150), 0)
				k.Emit("farOne", CF(spot + V(0, 1, 0) + set.LookVector * 2))
				him.Wings("open")
				him.Gaze(eyes)
			end },
			{ At = ONE, Sfx = "ChoirHit" },
			{ At = ONE, Sfx = "TimeResume", Opts = { Volume = 0.6 } },
			{ At = ONE, Shake = { 0.5, 0.4 } },
			home(him, RISE),
			{ At = RISE + 0.02, Sfx = "WhooshBig", Opts = { Volume = 0.35 } },
			{ At = RISE + 0.35, Sfx = "WingFlapBig" },
		},
	}
end

------------------------------------------------------------------------------------------------ 13 Chrono Sanctum

Far[13] = function(k)
	local him, smooth, UP = k.him, k.smooth, k.UP
	local SIFT, GATE, PUSH, NOON, SWING, SWAP, LENGTH = 0.56, 1.36, 1.8, 2.66, 2.98, 3.9, 4.45
	local into, back, look = k.Out("swing", SWING, SWAP, LENGTH, { From = V(17, -6, -2) })
	local set = k.Set(0.85)
	local SAND = { rgb(255, 230, 172), rgb(246, 206, 136), rgb(230, 178, 108) }
	local LIGHT = Glow(rgb(64, 224, 200))
	local mid = set * CF(0, 1, -31) -- the middle of the clock, its face to the lens
	local R = 10.4
	-- the blocks: streams that run upward, then the ring of the clock, laid from its foot up both sides
	local N, blocks = if k.Phone then 12 else 24, {}
	for i = 1, N do
		local a = (i - 0.5) * 2 * math.pi / N
		blocks[i] = { P = k.Part({ Name = "Sand", Color = SAND[i % 3 + 1], Material = Enum.Material.SmoothPlastic, CFrame = AWAY }), A = a, H = (1 + math.sin(a)) / 2, Size = V(span(i, 1, 2.7, 3.7), 65.4 / N + 0.1 * (i % 2), span(i, 2, 2.6, 3.4)), Lit = false }
	end
	local cog = prop(k, "CogRing", 0.635) -- what the sand turns into when it strikes twelve
	-- its hand, from the middle out: the shaft with a light in it, the point, the knob he turns it round
	local hand = {}
	for _, q in { { "Hand", V(1.3, 8.6, 1.3), rgb(214, 150, 70), 4.3, 0 }, { "HandLight", V(0.5, 7.4, 1.6), LIGHT, 4.4, 0 }, { "HandPoint", V(2.5, 2.5, 1.2), rgb(236, 180, 92), 8.2, math.pi / 4 }, { "Knob", V(3.2, 3.2, 2.1), rgb(180, 110, 60), 0, math.pi / 4 } } do
		table.insert(hand, { k.Part({ Name = q[1], Size = q[2], Color = q[3], Material = if q[1] == "HandLight" then NEON else Enum.Material.SmoothPlastic, CFrame = AWAY }), CF(0, q[4], 0) * CFrame.Angles(0, 0, q[5]) })
	end
	k.Fx("farSandUp", FXKit.layers(fx(T.dust, 12, { 0.7, 1.2, 0.3 }, 0.8, 46, FXKit.cs(rgb(255, 236, 186), rgb(232, 180, 104)), { spread = Vector2.new(7, 7), accel = V(0, 26, 0), drag = 0, light = 0.2, influence = 0.6 }), fx(T.twinkle, 3, { 0.5, 1.3, 0.1 }, 0.7, 40, FXKit.cs(WHITE, rgb(140, 255, 234)), { book = "loop", spread = Vector2.new(9, 9) })))
	k.Fx("farNoon", FXKit.layers(fx(T.glow, 1, { 16, 36, 30 }, 0.9, 0, FXKit.cs(rgb(190, 255, 240), rgb(64, 224, 200)), { alpha = FXKit.fade(0.45, 0.08, 0.6), zoff = -5 }), fx(T.star4, 12, { 1, 3.4, 0.2 }, 0.9, 44, FXKit.cs(WHITE, rgb(140, 255, 234))), fx(T.dust, 26, { 1.4, 2.4, 0.8 }, 1.2, 40, FXKit.cs(rgb(255, 230, 170), rgb(226, 164, 90)), { accel = V(0, -44, 0), light = 0.1, influence = 0.7 })))
	local last, palm = 0, set.Position
	local function lit(b, i, on)
		if b.Lit ~= on then
			b.Lit = on
			b.P.Material, b.P.Color = if on then NEON else Enum.Material.SmoothPlastic, if on then LIGHT else SAND[i % 3 + 1]
		end
	end
	local function angle(t) -- the hand: from six o'clock over nine to twelve, hard at first
		local x = math.clamp((t - PUSH - 0.12) / (NOON - PUSH - 0.12), 0, 1)
		return -math.pi / 2 - math.pi * (0.55 * x * x + 0.45 * x ^ 4)
	end
	local function hang(t) -- beside the stream; then in the middle of the ring
		local x = smooth((t - GATE + 0.1) / 0.3)
		return (set * V(1.4, 0.3 * math.sin(2.6 * t), -13.5)):Lerp(mid * V(0, 0.3 * math.sin(2.6 * t), 3), x)
	end
	local function heave(t) -- behind the hand, head first against it, his face to us
		local a = angle(t)
		local way, out = mid:VectorToWorldSpace(V(math.sin(a), -math.cos(a), 0)), mid:VectorToWorldSpace(V(math.cos(a), math.sin(a), 0))
		local front = (mid.ZVector + out * 0.3).Unit
		return CFrame.fromMatrix(mid.Position + out * 5.6 - way * 4 + mid.ZVector * 0.6, front:Cross(way), way)
	end
	local function flow(t, i) -- where a block of a stream is: a column, always upward, over and over
		return ((i * 0.618 + 1.5 * t) % 1)
	end
	return {
		Swap = SWAP, Length = LENGTH,
		Shots = {
			{ At = 0, Cam = at(k, k.RaceEye), Look = function() return (k.Race(k.T())) + UP * 2 * smooth(k.T() / 0.3) end, Mm = { 18, 21 }, Roll = { 0, -4 }, Hand = 0.3, Ease = "Linear" },
			{ At = SIFT, Cam = { set * V(0.4, -2.2, -2.6), set * V(1.2, -0.6, -3.8) }, Look = function() return hang(math.min(k.T(), GATE - 0.12)) + V(0, 0.5 + 0.9 * smooth((k.T() - SIFT - 0.2) / 0.5), 0) - set.RightVector * 0.7 end, Mm = { 27, 31 }, Roll = { 3, 0 }, Hand = 0.15, Ease = "InOut", Grade = { Tint = rgb(255, 244, 222), Contrast = 0.05, In = 0.3 } },
			{ At = GATE, Cam = { set * V(5, -7, -4), set * V(-3, -4, -7), set * V(-1, 0.5, 2) }, Look = { mid * V(0, 0.4, 0), mid * V(-1.5, -0.8, 0), mid * V(0, 0.4, 0) }, Mm = { 24, 26 }, Hand = 0.2, Ease = "InOut" },
			{ At = SWING, Cam = at(k, back), Look = at(k, look), Mm = { 20, 17.1 }, Ease = "InOut", Grade = { Tint = WHITE, Contrast = 0, In = 0.5 } },
		},
		Him = function(t)
			if t < SIFT then
				local p, way, roll = k.Race(t)
				return k.Flyer(p, way, roll, 55 - 14 * smooth(t / 0.4))
			elseif t < SWING then
				local p = hang(t)
				local stand = CFrame.lookAt(p, p - set.LookVector)
				if t < PUSH then
					return stand
				elseif t < NOON then
					return stand:Lerp(heave(t), smooth((t - PUSH) / 0.2))
				end
				local up = mid * V(0, 0.6, 3.4) -- up into the middle of it
				return heave(NOON):Lerp(CFrame.lookAt(up, up - set.LookVector), smooth((t - NOON) / 0.12))
			end
			return into(t)
		end,
		Step = function(t)
			local noon = t >= NOON
			if t < GATE then
				palm = him.HandAt()
			end
			for i, b in blocks do
				local cf, size, w = nil, b.Size, flow(t, i)
				if t < SIFT then -- it falls up past him on both sides
					local p, way = k.Race(t)
					cf = CF(p + way * span(i, 3, -5, 26) + way:Cross(UP).Unit * (if i % 2 == 0 then 1 else -1) * span(i, 4, 8, 19) + V(0, 56 * w - 28, 0)) * CFrame.Angles(4 * w + i, 3 * w, i)
					size = V(1, 1, 1) * span(i, 5, 0.8, 2.2) * smooth(t / 0.12)
					lit(b, i, i % 3 == 0)
				elseif t < SWING then
					local place = mid * CF(R * math.cos(b.A), R * math.sin(b.A), 0.3 * (i % 2)) * CFrame.Angles(0, 0, b.A)
					local from = SIFT + 0.42 + 0.72 * b.H + 0.02 * (i % 3)
					local x = math.clamp((t - from) / 0.34, 0, 1)
					-- the stream beside him, its crumbs going up through his fingers
					local y = -10 + 24 * w
					local wide = 0.3 + 0.75 * math.exp(-y * y / 3)
					local s = CF(palm + V(wide * math.sin(i * 2.4), y, wide * math.cos(i * 2.4))) * CFrame.Angles(5 * w + i, 4 * w, i)
					if x <= 0 then
						cf, size = s, V(0.62, 0.62, 0.62) * (0.7 + 0.6 * rnd(i, 7)) * math.sin(math.pi * w)
					elseif not noon then
						local low = CF(place.Position - V(0, 46 * (1 - x) ^ 2, 0) + mid.ZVector * 5 * (1 - x)) * place.Rotation * CFrame.Angles(5 * (1 - x), 7 * (1 - x), 0)
						cf, size = low, size * mix(0.4, 1, x)
						lit(b, i, t > PUSH + 0.1 and math.cos(b.A) < 0.05 and b.A - 2 * math.pi > angle(t)) -- the hours behind the hand have their light
					else -- twelve: what it was made of falls down again, as sand should
						local y = t - NOON
						local out = V(math.cos(b.A), math.sin(b.A), 0.8 * math.sin(i * 5))
						cf = place + mid:VectorToWorldSpace(out * 26 * y) - V(0, 90 * y * y, 0)
						cf *= CFrame.Angles(7 * y, 5 * y, 0)
						size *= 0.62 * (1 - smooth((y - 0.16) / 0.2))
						lit(b, i, false)
					end
				end
				b.P.CFrame, b.P.Size = cf or AWAY, size
			end
			local wheel, share = nil, smooth((t - GATE - 0.12) / 0.25)
			if t >= SWING then -- he shoots out through it
				local x = (t - SWING) / (SWAP - SWING)
				wheel = if x < 1 then CFrame.lookAt(k.Me() - k.DIR * (3 + 90 * x * x), k.Me() + k.DIR * 999, UP) * CFrame.Angles(0, 0, 1.5 * x) else nil
				share = 0
			elseif noon then
				wheel = mid * CFrame.Angles(0, 0, -0.5 * (1 - math.exp(-6 * (t - NOON))))
			end
			cog(wheel)
			local turn = if share > 0 then mid * CFrame.Angles(0, 0, angle(t) - math.pi / 2 - (if t < PUSH + 0.12 then 0.05 * math.sin(40 * t) * smooth((t - PUSH) / 0.1) else 0)) * CF(0, 0, -0.5) else nil
			for _, h in hand do
				h[1].CFrame = if turn then turn * CF(0, 14 * (1 - share), 0) * h[2] else AWAY
			end
			local n = t // 0.1
			if n ~= last and t < NOON then
				last = n
				if t < SIFT then
					local p, way = k.Race(t + 0.06)
					k.Emit("farSandUp", CF(p + way:Cross(UP).Unit * (12 - 24 * (n % 2)) - UP * 12), nil, 1.2)
				elseif t < GATE then
					k.Emit("farSandUp", CF(palm - V(0, 8, 0)), nil, 0.7)
				else
					k.Emit("farSandUp", CF(mid * V((if n % 2 == 0 then 1 else -1) * span(n, 5, 6, 10), -13, 0)), nil, 0.7)
				end
			end
		end,
		Slow = { { At = NOON + 0.03, Speed = 0.3, For = 0.26, In = 0.04, Out = 0.2 } },
		Cues = {
			{ At = 0.03, Sfx = "RiserReverse", Opts = { Volume = 0.6 } },
			{ At = 0.05, Sfx = "StoneRise", Opts = { For = 0.9, FadeOut = 0.8, Volume = 0.7 } },
			{ At = 0.12, Do = function()
				him.Act("horizonHang", 0.25)
				him.Wings("open")
			end },
			{ At = SIFT, Do = function()
				him.Cut()
				him.Act("farSift", 0)
				him.Wings("open", true)
				him.Face("awe")
				him.Gaze(function() return palm + set.ZVector * 3 + V(0, 5 * smooth((k.T() - SIFT - 0.3) / 0.4), 0) end)
			end },
			{ At = SIFT + 0.02, Sfx = "SparkleRise" },
			{ At = SIFT + 0.42, Sfx = "StoneTurn", Opts = { For = 0.8, Volume = 0.6 } },
			{ At = GATE, Do = function()
				him.Cut()
				him.Gaze(function() return mid * V(6, 9, 0) end)
			end },
			{ At = GATE + 0.24, Sfx = "ClampLock" },
			{ At = PUSH, Do = function()
				him.Gaze(nil)
				him.Act("farHeaving", 0.16)
				him.Wings("beat")
				him.Face("wince")
			end },
			{ At = PUSH + 0.05, Sfx = "StoneTurn", Opts = { For = 0.85 } },
			{ At = PUSH + 0.3, Do = function() him.Mark("sweat") end },
			{ At = PUSH + 0.42, Sfx = "WingFlapBig", Opts = { Volume = 0.5 } },
			{ At = NOON, Do = function()
				him.Act("farNoon", 0.1)
				him.Wings("open")
				him.Face("laugh")
				him.Gaze(eyes)
				k.Emit("farNoon", mid)
			end },
			{ At = NOON, Sfx = "BellToll" },
			{ At = NOON, Sfx = "ChoirHit", Opts = { Volume = 0.6 } },
			{ At = NOON, Shake = { 0.7, 0.4 } },
			{ At = NOON + 0.12, Sfx = "RockDebris", Opts = { Volume = 0.35 } },
			home(him, SWING),
			{ At = SWING + 0.02, Sfx = "WhooshBig" },
			{ At = SWING + 0.35, Sfx = "WingFlapBig" },
		},
	}
end

------------------------------------------------------------------------------------------------ 14 World Tree

Far[14] = function(k)
	local him, smooth, UP = k.him, k.smooth, k.UP
	local CATCH, BOUGHS, DUCK, CROWN, TIP, RISE, SWAP, LENGTH = 0.36, 0.74, 1.36, 1.72, 2.72, 2.98, 3.88, 4.42
	local into, back, look = k.Out("rise", RISE, SWAP, LENGTH, { Spin = 1 })
	local set, top = k.Set(0.6), k.Set(1)
	-- the ship: a leaf 44 studs long, its tip ahead, and he stands on the tip
	local leaf = prop(k, "LeafIsle", 1)
	local DECK = V(0, 5.25, -19.4)
	local up1 = (set.ZVector * 0.8 + UP * 0.5 + set.RightVector * 0.15).Unit
	local function lookTo(p, way, roll)
		return CFrame.lookAt(p, p + way, UP) * CFrame.Angles(0, 0, roll)
	end
	local function below(t)
		return 30 * (1 - math.min(t / CATCH, 1)) ^ 1.7
	end
	local function boat(t)
		local sway = 0.07 * math.sin(5 * t)
		if t < BOUGHS then -- up from below, until his feet are on it
			local p, way = k.Race(t)
			local x = math.min(t / CATCH, 1)
			local dip = 5 * math.sin(math.pi * math.clamp((t - CATCH) / 0.3, 0, 1))
			local cf = lookTo(p, (V(way.X, 0, way.Z).Unit + UP * (0.34 + 0.1 * (1 - x))).Unit, sway)
			return cf - cf:VectorToWorldSpace(DECK) - UP * (4 + below(t) + dip)
		elseif t < CROWN then -- through the boughs
			return lookTo(set * V(-3, -34, -84) + up1 * 80 * (t - BOUGHS), up1, sway * 1.4 - 0.05)
		elseif t < RISE then -- out over the crown, in a bend; at last its tip goes up
			local x = (t - CROWN) / (RISE - CROWN)
			local e, y = 1 - (1 - x) ^ 2.2, smooth((t - TIP) / (RISE - TIP))
			local cf = lookTo(top * V(mix(13, 1, e), mix(-38, -5, 1 - (1 - x) ^ 4), mix(-46, -24, e)), (top:VectorToWorldSpace(V(-0.78, 0, mix(0.4, 0.62, e))).Unit + UP * mix(0.9, 0.05, e)).Unit, mix(-0.3, 0.05, e))
			return (cf - cf:VectorToWorldSpace(DECK)) * CFrame.Angles(0.5 * y * y, 0, 0)
		end
		local x = t - RISE -- without him it sails away under him
		return lookTo(k.Me() + k.DIR * (52 - 24 * x) - UP * (10 + 26 * x) + k.RIGHT * (8 + 14 * x), (k.DIR + UP * 0.5 + k.RIGHT * 0.6).Unit, -0.5 - 1.3 * x)
	end
	-- what it sails through: a hoop of vines, then a bough so low that he has to duck
	local gate, bough = prop(k, "VineHoop", 1.35), prop(k, "BranchBridge", 0.7)
	local gateAt = boat(BOUGHS + 0.24) * CF(0, 5, -18)
	local boughAt = boat(DUCK) * CF(13, 14, -19.4)
	-- lanterns that come up with him over the crown, and tufts of the leaves he breaks through
	local fruit, tufts = {}, {}
	for i = 1, if k.Phone then 3 else 6 do
		fruit[i] = prop(k, "LanternFruit", span(i, 1, 0.26, 0.42))
	end
	for i = 1, if k.Phone then 6 else 14 do
		tufts[i] = piece(k, "Tuft" .. i % 2 + 1, ({ rgb(120, 214, 96), rgb(74, 178, 92), rgb(170, 232, 110) })[i % 3 + 1])
	end
	k.Fx("farLeaves", FXKit.layers(fx(T.petal, 9, { 0.9, 1.3, 0.8 }, 1.1, 26, FXKit.cs(rgb(190, 246, 130), rgb(72, 184, 96)), { light = 0.1, influence = 0.7, accel = V(0, -14, 0) }), fx(T.twinkle, 2, { 0.5, 1.4, 0.1 }, 0.9, 12, FXKit.cs(WHITE, rgb(255, 224, 130)), LOOP)))
	k.Fx("farCanopy", FXKit.layers(fx(T.petal, 60, { 1.2, 2.2, 1.2 }, 1.7, 70, FXKit.cs(rgb(196, 248, 132), rgb(66, 176, 92)), { light = 0.12, influence = 0.7, accel = V(0, -26, 0), spread = Vector2.new(48, 48) }), fx(T.glow, 1, { 20, 46, 40 }, 0.8, 0, FXKit.cs(rgb(255, 246, 190), rgb(255, 206, 110)), { alpha = FXKit.fade(0.5, 0.06, 0.5), zoff = -6 })))
	local last = 0
	local function stand(t)
		return boat(t) * CF(DECK + V(0, 3.05, 0))
	end
	return {
		Swap = SWAP, Length = LENGTH,
		Shots = {
			{ At = 0, Cam = at(k, k.RaceEye), Look = function() return (k.Race(k.T())) - UP * 2 * smooth(k.T() / 0.3) end, Mm = { 18, 20 }, Roll = { 0, 4 }, Hand = 0.35, Ease = "Linear" },
			{ At = BOUGHS, Cam = function() return boat(k.T()) * V(mix(-11.5, -9, smooth((k.T() - BOUGHS) / 0.9)), mix(8.5, 10.5, smooth((k.T() - BOUGHS) / 0.9)), -30) end, Look = function() return stand(k.T()) * V(1, 0, 1) end, Mm = { 20, 24 }, Roll = { -5, 3 }, Hand = 0.4, Ease = "InOut" },
			{ At = CROWN, Cam = { top * V(-6, -14, -2), top * V(2, -3, 0), top * V(5, 0, -4) }, Look = function() return stand(math.min(k.T(), TIP + 0.1)) * V(1, 0.8, 1.5) end, Mm = { 20, 25 }, Hand = 0.25, Ease = "InOut", Grade = { Tint = rgb(255, 250, 226), Contrast = 0.05, Saturation = 0.08, In = 0.4 } },
			{ At = RISE, Cam = at(k, back), Look = at(k, look), Mm = { 19, 17.1 }, Ease = "InOut", Grade = { Tint = WHITE, Contrast = 0, Saturation = 0, In = 0.5 } },
		},
		Him = function(t)
			if t < CATCH then
				local p, way, roll = k.Race(t)
				local x = smooth((t - 0.16) / (CATCH - 0.16))
				return k.Flyer(p, way, roll, 55 * (1 - x)):Lerp(stand(t) + UP * below(t), x)
			elseif t < BOUGHS then
				return stand(t)
			elseif t < CROWN then
				return stand(t) * CFrame.Angles(0, 0.45, 0)
			elseif t < RISE then
				local x = math.max(0, t - TIP - 0.12) -- off it goes with him
				return stand(t) * CFrame.Angles(0, 0.7, 0) + UP * 190 * x * x
			end
			return into(t)
		end,
		Step = function(t)
			local b = boat(t)
			leaf(b * CFrame.Angles(0, -math.pi / 2, 0))
			local boughs = t >= BOUGHS and t < CROWN
			gate(if boughs then gateAt else nil)
			bough(if boughs then boughAt else nil)
			local over = t >= CROWN and t < RISE
			for i, go in fruit do
				local y = t - CROWN
				go(if over then CF(top * V(span(i, 2, -30, 26), -34 + span(i, 3, 6, 26) * (1 - math.exp(-2.6 * y)) + 7 * y + (i % 3) * 5, -span(i, 4, 44, 84))) * CFrame.Angles(0.15 * math.sin(3 * t + i), i + 0.5 * t, 0.15 * math.cos(3 * t + i)) else nil)
			end
			for i, e in tufts do
				if over then -- the leaves it broke through fly off before it
					local y = t - CROWN
					local a = i * 2.4
					show(e, CF(top * V(10 + (5 + 40 * y) * math.cos(a), -26 + span(i, 5, 30, 62) * y - 46 * y * y, -40 + (5 + 26 * y) * math.sin(a))) * CFrame.Angles(5 * y + i, 4 * y, i), span(i, 6, 2.6, 5) * (1 - smooth((y - 0.5) / 0.4)))
				elseif boughs then -- twigs on both sides, left behind
					local w = (i * 0.618 + 1.35 * t) % 1
					local side = if i % 2 == 0 then 1 else -1
					show(e, b * CF(side * span(i, 7, 13, 24), span(i, 8, -8, 20), mix(-46, 60, w)) * CFrame.Angles(i, i * 2, 0), span(i, 9, 5, 9) * math.sin(math.pi * w))
				else
					show(e, nil)
				end
			end
			local n = t // 0.09
			if n ~= last and t < SWAP then
				last = n
				if t < TIP then
					k.Emit("farLeaves", b * CF(if n % 2 == 0 then 7 else -7, 8, -27), nil, if t < CROWN then 1 else 0.6)
				end
			end
		end,
		Slow = { { At = CROWN + 0.36, Speed = 0.45, For = 0.5, In = 0.12, Out = 0.2 } },
		Cues = {
			{ At = 0.02, Sfx = "WoodCreak" },
			{ At = 0.05, Sfx = "WhooshLow" },
			{ At = 0.14, Do = function() him.Gaze(function() return boat(k.T()).Position end) end },
			{ At = CATCH - 0.03, Do = function()
				him.Act("farDucked", 0.08)
				him.Wings("fold")
				him.Mark("shock")
			end },
			{ At = CATCH, Sfx = "LeafPat" },
			{ At = CATCH, Shake = { 0.5, 0.3 } },
			{ At = CATCH + 0.12, Do = function()
				him.Gaze(nil)
				him.Act("farSurf", 0.18)
			end },
			{ At = BOUGHS, Do = function()
				him.Cut()
				him.Act("farSurf", 0)
				him.Wings("fold", true)
				him.Face("laugh")
			end },
			{ At = BOUGHS + 0.02, Sfx = "SurfRide", Opts = { For = 0.95, FadeOut = 0.9, Volume = 0.7 } },
			{ At = BOUGHS + 0.2, Sfx = "WhooshBy" },
			{ At = DUCK - 0.3, Do = function()
				him.Gaze(function() return boughAt.Position end)
				him.Face("awe")
			end },
			{ At = DUCK - 0.13, Do = function()
				him.Act("farDucked", 0.1)
				him.Face("wince")
			end },
			{ At = DUCK - 0.02, Sfx = "WhooshBig" },
			{ At = DUCK + 0.15, Do = function()
				him.Gaze(nil)
				him.Act("farSurf", 0.16)
				him.Face("laugh")
			end },
			{ At = CROWN, Do = function()
				him.Cut()
				him.Act("farBowsprit", 0)
				him.Wings("open")
				him.Face("awe")
				him.Gaze(k.Look)
				k.Emit("farCanopy", CF(top * V(11, -24, -40)))
			end },
			{ At = CROWN, Sfx = "LeafGiggle" },
			{ At = CROWN + 0.02, Sfx = "HarpGliss" },
			{ At = CROWN, Shake = { 0.4, 0.3 } },
			{ At = CROWN + 0.4, Sfx = "ChoirSwell", Opts = { Volume = 0.6 } },
			{ At = CROWN + 0.66, Do = function()
				him.Gaze(eyes)
				him.Face("laugh")
			end },
			{ At = TIP, Sfx = "WoodCreak" },
			{ At = TIP, Do = function()
				him.Gaze(nil)
				him.Act("farDucked", 0.12)
				him.Wings("fold")
			end },
			{ At = TIP + 0.13, Do = function()
				him.Act("star", 0.1)
				him.Wings("open")
			end },
			{ At = TIP + 0.13, Sfx = "WingFlapBig" },
			home(him, RISE),
			{ At = RISE + 0.03, Sfx = "WhooshBig" },
		},
	}
end

------------------------------------------------------------------------------------------------ 15 Starsea Lagoon

Far[15] = function(k)
	local him, smooth, UP = k.him, k.smooth, k.UP
	local RISE, BACK, HEAD, DIVE, SWAP, LENGTH = 0.16, 0.7, 1.66, 2.98, 3.9, 4.45
	local into, back, look = k.Out("rush", DIVE, SWAP, LENGTH, { Far = 120, Up = 26 })
	local set, top = k.Set(0.65), k.Set(0.8)
	-- the manta, as large as a whale, its nose to -Z: the body, the wings in segments that swing one after the other, the tail
	local NIGHT = { rgb(72, 82, 178), rgb(60, 68, 156), rgb(88, 104, 204), rgb(104, 128, 224) }
	local RIM, STAR, BELLY = Glow(rgb(84, 220, 255)), Glow(rgb(255, 236, 170)), rgb(190, 214, 250)
	local list = {} -- { part, joint 0 = body, 1.. = wing or tail segment, offset, side }
	local function box(name, size, color, joint, off, side, neon)
		local e = { k.Part({ Name = name, Size = size, Color = color, Material = if neon then NEON else Enum.Material.SmoothPlastic, CFrame = AWAY }), joint, off, side or 0, size }
		table.insert(list, e)
		return e
	end
	box("Body", V(13, 6, 31), NIGHT[2], 0, CF(0, 0, 0))
	box("Body", V(20, 4.4, 23), NIGHT[1], 0, CF(0, -0.2, 0.6))
	box("Head", V(11, 4.4, 9), NIGHT[1], 0, CF(0, -0.3, -18.4))
	box("Belly", V(11, 1.6, 26), BELLY, 0, CF(0, -3.4, -2))
	local segments = if k.Phone then 3 else 5
	local w = 36 / segments
	local function seg(i)
		local x = (i - 0.5) / segments
		return mix(23, 3, x), mix(3.8, 0.9, x), mix(0.5, 11, x) -- how long, how thick, how far back
	end
	for side = -1, 1, 2 do
		box("Horn", V(2.2, 2.4, 8), NIGHT[1], 0, CF(4.2 * side, -0.6, -25) * CFrame.Angles(0, 0.12 * side, 0))
		box("Eye", V(0.7, 1.5, 2), STAR, 0, CF(5.6 * side, 0.3, -20), 0, true)
		for i = 1, segments do
			local long, thick, far = seg(i)
			box("Wing", V(w + 0.9, thick, long), NIGHT[i % 2 + if i > segments / 2 then 3 else 1], i, CF(side * w / 2, 0, far), side)
			if not k.Phone and i > 1 then
				box("WingRim", V(w + 0.5, thick * 0.4, 0.9), RIM, i, CF(side * w / 2, 0, far - long / 2 - 0.3), side, true)
			end
		end
	end
	for i = 1, if k.Phone then 2 else 4 do
		box("Tail", V(3.4 - 0.65 * i, 2.8 - 0.5 * i, if k.Phone then 14.5 else 8), NIGHT[i % 2 + 1], i, CF(0, 0, if k.Phone then 7 else 3.8), 0)
	end
	-- the stars on its back light up under his hand, those in the wings are lit
	local touch = {}
	for i = 1, if k.Phone then 3 else 9 do
		local n = if k.Phone then 3 else 9
		local z = mix(12, -12, (i - 1) / (n - 1))
		touch[i] = { box("Star", V(1, 1, 1), STAR, 0, CF(1.9 + 1.2 * math.sin(i * 2.2), 3.1, z) * CFrame.Angles(0, math.pi / 4, 0), 0, true), z }
	end
	if not k.Phone then
		for i = 1, 8 do
			local n = i % 4 + 1
			local long, thick, far = seg(n)
			local side = if i > 4 then 1 else -1
			box("Star", V(1, 0.8, 1) * span(i, 1, 0.8, 1.5), STAR, n, CF(side * w * span(i, 2, 0.2, 0.8), thick / 2, far + long * span(i, 3, -0.35, 0.35)) * CFrame.Angles(0, math.pi / 4, 0), side, true)
		end
	end
	local WING = { [-1] = V(-9.4, 0, -1), [1] = V(9.4, 0, -1) }
	local function manta(cf, t, power) -- puts all of it to cf; the joints are walked out once for each side
		local joints = { [-1] = {}, [0] = {}, [1] = {} }
		if cf then
			for side = -1, 1, 2 do
				local j = CF(WING[side])
				for i = 1, segments do
					j *= CFrame.Angles(0, 0, side * power * (0.8 / segments) * (math.sin(5.4 * t - 2.6 * i / segments) + 0.25))
					joints[side][i] = j
					j *= CF(side * w, 0, 0)
				end
			end
			local j = CF(0, 0, 14.6)
			for i = 1, 4 do
				j *= CFrame.Angles(0.1 * math.sin(4 * t - i), 0.16 * math.sin(3.2 * t - 0.9 * i), 0)
				joints[0][i] = j
				j *= CF(0, 0, if k.Phone then 14 else 7.6)
			end
		end
		for _, e in list do
			e[1].CFrame = if cf == nil then AWAY elseif e[2] == 0 then cf * e[3] else cf * joints[e[4]][e[2]] * e[3]
		end
	end
	local function lookTo(p, way, roll)
		return CFrame.lookAt(p, p + way, UP) * CFrame.Angles(0, 0, roll)
	end
	local along = (set.RightVector + UP * 0.06 + set.ZVector * 0.12).Unit
	local home3 = (top.ZVector - top.RightVector * 0.16).Unit
	local function swim(t)
		if t < BACK then -- a shadow full of stars under him, then out of the water it comes
			local p, way = k.Race(t)
			local x = math.clamp((t - RISE) / 0.42, 0, 1)
			local flat = V(way.X, 0, way.Z).Unit
			return lookTo(p + flat * mix(30, 14, x) - UP * mix(58, 10.5, 1 - (1 - x) ^ 2.4), (flat + UP * 0.5 * math.sin(math.pi * x)).Unit, 0.12 * math.sin(6 * t))
		elseif t < HEAD then -- along with him, across the picture
			return lookTo(set * V(-40, -10, -46) + along * 74 * (t - BACK), along, 0.1 * math.sin(4 * t))
		elseif t < DIVE then -- at the lens
			local x = (t - HEAD) / (DIVE - HEAD)
			return lookTo(top * V(6, -11, -88) + home3 * 46 * x + UP * 2.5 * math.sin(math.pi * x), home3, 0.08 * math.sin(3.4 * t))
		end
		local x = t - DIVE -- down again before him
		return if x > 1.05 then nil else lookTo(k.Me() + k.DIR * (34 + 26 * x) + UP * (4 - 14 * x - 62 * x * x) - k.RIGHT * 9 * x, (k.DIR * 0.8 - UP * (0.1 + 1.6 * x)).Unit, -0.5 * x)
	end
	local function ride(t) -- his place on it
		if t < HEAD then
			local x = (t - BACK) / (HEAD - BACK)
			return CF(0, 5.7 + 0.25 * math.sin(7 * t), mix(12, -9, smooth(x) * 0.5 + x * 0.5)) * CFrame.Angles(0, 0, 0.1 * math.sin(4 * t)) * CFrame.Angles(-math.rad(82), 0, 0)
		end
		return CF(0, 3.75, -11.5) * CFrame.Angles(-math.rad(87), 0, 0)
	end
	k.Fx("farBreach", FXKit.layers(fx(T.smoke_fb or T.smoke, 18, { 7, 15, 19 }, 1, 52, FXKit.cs(WHITE, rgb(150, 236, 240)), { accel = V(0, -46, 0), spread = Vector2.new(60, 60), light = 0.2, influence = 0.6, alpha = FXKit.fade(0.1, 0.06, 0.5) }), fx(T.bubble, 26, { 1.4, 2.6, 2 }, 1.1, 74, FXKit.cs(WHITE, rgb(150, 240, 245)), { accel = V(0, -70, 0), spread = Vector2.new(50, 50) }), fx(T.twinkle, 14, { 1, 3, 0.2 }, 1.1, 60, FXKit.cs(WHITE, rgb(255, 236, 160)), LOOP)))
	k.Fx("farTouch", FXKit.layers(fx(T.star4, 3, { 0.7, 2.2, 0.1 }, 0.5, 14, FXKit.cs(WHITE, rgb(255, 226, 130))), fx(T.twinkle, 4, { 0.5, 1.3, 0.1 }, 0.9, 16, FXKit.cs(WHITE, rgb(130, 236, 255)), LOOP)))
	k.Fx("farDrops", FXKit.layers(fx(T.bubble, 3, { 0.7, 1.2, 0.7 }, 0.9, 18, FXKit.cs(WHITE, rgb(140, 238, 245)), { accel = V(0, -34, 0) }), fx(T.twinkle, 3, { 0.6, 1.8, 0.1 }, 1, 10, FXKit.cs(WHITE, rgb(255, 236, 170)), LOOP)))
	local last, lit = 0, 0
	local function place(t)
		return swim(math.min(t, DIVE - 1e-3)) * ride(t)
	end
	return {
		Swap = SWAP, Length = LENGTH,
		Shots = {
			{ At = 0, Cam = at(k, k.RaceEye), Look = function() return (k.Race(k.T())) - UP * 5 * smooth(k.T() / 0.35) end, Mm = { 18, 19 }, Roll = { 0, -5 }, Hand = 0.35, Ease = "Linear" },
			{ At = BACK, Cam = function() return swim(k.T()) * (ride(k.T()).Position + V(mix(8.5, 6, smooth((k.T() - BACK) / 0.8)), mix(1.2, 3, smooth((k.T() - BACK) / 0.8)), -12)) end, Look = function() return place(k.T()).Position + UP * 0.3 end, Mm = { 22, 27 }, Roll = { 4, -2 }, Hand = 0.3, Ease = "InOut" },
			{ At = HEAD, Cam = { top * V(15, 7, -6), top * V(8, 2, -8), top * V(0, -2, -11.5) }, Look = function() return place(k.T()).Position + UP * mix(1, 0.6, smooth((k.T() - HEAD) / 0.8)) end, Mm = { 19, 29 }, Hand = 0.25, Ease = "InOut", Grade = { Tint = rgb(236, 250, 255), Contrast = 0.06, Saturation = 0.08, In = 0.4 } },
			{ At = DIVE, Cam = at(k, back), Look = at(k, look), Mm = { 21, 17.1 }, Ease = "InOut", Grade = { Tint = WHITE, Contrast = 0, Saturation = 0, In = 0.5 } },
		},
		Him = function(t)
			if t < BACK then
				local p, way, roll = k.Race(t)
				return k.Flyer(p, way, roll, 55 + 15 * smooth(t / 0.5))
			elseif t < DIVE then
				return place(t)
			end
			return into(t)
		end,
		Step = function(t)
			local cf = swim(t)
			manta(if t < SWAP then cf else nil, t, if t < BACK then 1.2 else 1)
			local n = 0
			for i, s in touch do -- each one as his hand is over it
				local e = s[1]
				local on = if t < BACK then 0 elseif t >= HEAD then 1 else math.clamp(((ride(t).Position.Z - 1) - s[2]) / -2 + 1, 0, 1)
				e[1].Size = e[5] * (0.5 + 0.45 * on + (if on == 1 and t < HEAD then 0.5 * math.exp(-0.3 * math.max(0, s[2] - ride(t).Position.Z + 1)) else 0))
				n += if on > 0.5 then 1 else 0
				if n > lit and i == n and t > BACK and t < HEAD and cf then
					lit = n
					k.Emit("farTouch", e[1].CFrame)
				end
			end
			local f = t // 0.12
			if f ~= last and cf and t > RISE + 0.2 and t < SWAP then
				last = f
				k.Emit("farDrops", cf * CF(if f % 2 == 0 then 30 else -30, 0, 8))
			end
		end,
		Slow = { { At = HEAD + 0.42, Speed = 0.5, For = 0.5, In = 0.12, Out = 0.2 } },
		Cues = {
			{ At = 0.04, Sfx = "WhooshLow" },
			{ At = 0.1, Do = function() him.Gaze(function() return (swim(k.T()) or CF(k.Me())).Position end) end },
			{ At = 0.2, Do = function()
				him.Mark("shock")
				him.Face("awe")
			end },
			{ At = RISE + 0.16, Do = function()
				local p, way = k.Race(k.T() + 0.05)
				k.Emit("farBreach", CF(p + way * 14 - UP * 24), nil, 1.3)
			end },
			{ At = RISE + 0.14, Sfx = "WaterSplash" },
			{ At = RISE + 0.16, Sfx = "SwellRush" },
			{ At = RISE + 0.18, Shake = { 0.6, 0.4 } },
			{ At = BACK, Do = function()
				him.Cut()
				him.Act("farSkim", 0)
				him.Wings("open", true)
				him.Gaze(function() return him.HandAt() + along * 3 end)
			end },
			{ At = BACK + 0.04, Sfx = "HarpGliss" },
			{ At = BACK + 0.1, Sfx = "SurfRide", Opts = { For = 0.8, FadeOut = 0.9, Volume = 0.5 } },
			{ At = BACK + 0.55, Do = function()
				him.Gaze(eyes)
				him.Face("laugh")
			end },
			{ At = HEAD, Do = function()
				him.Cut()
				him.Act("farLounge", 0)
				him.Wings("fold", true)
				him.Gaze(eyes)
			end },
			{ At = HEAD + 0.03, Sfx = "SpiritCall" },
			{ At = HEAD + 0.3, Sfx = "WingFlapBig", Opts = { Volume = 0.6 } },
			{ At = HEAD + 0.6, Do = function() k.Emit("farTouch", CF(him.HandAt()), nil, 1.6) end },
			{ At = HEAD + 0.62, Sfx = "SparkleRise", Opts = { Volume = 0.6 } },
			home(him, DIVE),
			{ At = DIVE + 0.02, Sfx = "WhooshBig" },
			{ At = DIVE + 0.42, Sfx = "WaterSplash", Opts = { Volume = 0.7 } },
			{ At = DIVE + 0.42, Do = function() k.Emit("farBreach", CF(k.Me() + k.DIR * 52 - UP * 24)) end },
		},
	}
end

------------------------------------------------------------------------------------------------ 16 First Light

Far[16] = function(k)
	local him, smooth, UP = k.him, k.smooth, k.UP
	local SHUT, SLIT, GRIP, FLING, RAY, OVER, SWAP, LENGTH = 0.44, 0.56, 1.14, 1.4, 1.66, 3, 3.95, 4.5
	local DARK = { Brightness = 0.3, Ambient = rgb(30, 27, 54), OutdoorAmbient = rgb(34, 30, 60), ExposureCompensation = -1.5, AtmosphereColor = rgb(18, 15, 36), AtmosphereDecay = rgb(10, 8, 22), Bloom = 0.5 }
	local into, back, look = k.Out("over", OVER, SWAP, LENGTH, { Spin = 1 })
	local set = k.Set(0.85)
	-- the dark: sixteen blocks, one for each section; when the light comes they are its colours, spread behind him like a peacock's fan
	local NIGHT = { rgb(20, 17, 38), rgb(24, 21, 46), rgb(17, 15, 33) }
	local N = #ZonesConfig.List
	local blocks = {}
	for i = 1, N do
		blocks[i] = { P = k.Part({ Name = "Dark", Color = NIGHT[i % 3 + 1], Material = Enum.Material.SmoothPlastic, CFrame = AWAY }), A = math.rad(mix(104, -104, (i - 1) / (N - 1))), Glow = Glow(ZonesConfig.List[i].Colors.Accent), On = false,
			At = RAY + (if i == 1 or i == N then 0 else 0.08 + 0.034 * i), X = (i - 1) % 4 - 1.5, Y = (i - 1) // 4 - (N / 4 - 1) / 2 }
	end
	local function light(b, i, on)
		if b.On ~= on then
			b.On = on
			b.P.Color = if on then b.Soft else NIGHT[i % 3 + 1]
		end
	end
	for _, b in blocks do -- lit, each is a feather: a pointed end and a bright quill
		b.Soft = b.Glow:Lerp(rgb(255, 236, 214), 0.3)
		b.Tip = k.Part({ Name = "Tip", Color = b.Soft, Material = Enum.Material.SmoothPlastic, CFrame = AWAY })
		b.Quill = k.Part({ Name = "Quill", Color = rgb(255, 240, 206), Material = NEON, CFrame = AWAY })
	end
	-- the first and the last of them are the curtain: he stands behind it, the light that comes in through the slit is on his face
	local hems = { k.Part({ Name = "Hem", Color = rgb(255, 214, 130), Material = NEON, CFrame = AWAY }), k.Part({ Name = "Hem", Color = rgb(255, 214, 130), Material = NEON, CFrame = AWAY }) }
	local lamp, glow = k.Part({ Name = "SlitLight", Transparency = 1, Size = Vector3.one, CFrame = AWAY }), Instance.new("PointLight")
	glow.Color, glow.Range, glow.Brightness, glow.Shadows, glow.Parent = rgb(255, 222, 160), 14, 0, false, lamp
	local rays = { shaft(k, rgb(255, 244, 206), 4, 20, 0.15), shaft(k, rgb(255, 244, 206), 4, 20, 0.15) }
	k.Fx("farFirst", FXKit.layers(fx(T.star4, 1, { 10, 58, 34 }, 1.1, 0, FXKit.cs(WHITE, rgb(255, 232, 166)), { alpha = FXKit.fade(0.05, 0.05, 0.5) }), fx(T.star4, 22, { 1, 3.6, 0.2 }, 1.1, 74, FXKit.cs(WHITE, rgb(255, 226, 150))), fx(T.ring, 1, { 6, 90, 120 }, 0.7, 0, FXKit.cs(WHITE, rgb(255, 226, 150)), { alpha = FXKit.fade(0.45, 0.05, 0.3) })))
	local gap, deep = 0, -1.4 -- half the slit; how far before him the curtain hangs
	local STAR = set * V(0, 15.5, -23) -- the first star
	local function hang(t)
		local p = set * V(0, 0.12 * math.sin(2.4 * t) + 2 * smooth((t - RAY - 0.1) / 0.7), -13)
		return CFrame.lookAt(p, p - set.LookVector)
	end
	return {
		Swap = SWAP, Length = LENGTH,
		Shots = {
			{ At = 0, Cam = at(k, k.RaceEye), Look = function() return (k.Race(k.T())) end, Mm = { 18, 22 }, Hand = 0.3, Ease = "Linear" },
			{ At = SLIT, Cam = { set * V(0.3, 1.5, -6.4), set * V(-0.2, 1.9, -4.6) }, Look = function() return hang(k.T()).Position + UP * 1.45 end, Mm = { 33, 27 }, Hand = 0.12, Ease = "In", Grade = { Tint = rgb(255, 240, 216), Contrast = 0.12, Saturation = 0.05, In = 0.02 } },
			{ At = RAY, Cam = { set * V(-5, -5, 5), set * V(-1, 0, 10), set * V(2, 3, 13) }, Look = { set * V(0, 4, -16), set * V(0, 8, -16) }, Mm = { 20, 20 }, Hand = 0.2, Ease = "InOut", Grade = { Tint = rgb(255, 250, 232), Contrast = 0.04, Saturation = 0.12, In = 0.3 } },
			{ At = OVER, Cam = at(k, back), Look = at(k, look), Mm = { 20, 17.1 }, Ease = "InOut", Grade = { Tint = WHITE, Contrast = 0, Saturation = 0, In = 0.5 } },
		},
		Him = function(t)
			if t < SLIT then
				local p, way, roll = k.Race(t)
				return k.Flyer(p, way, roll, 55 - 40 * smooth((t - 0.12) / 0.3))
			elseif t < OVER then
				return hang(t)
			end
			return into(t)
		end,
		Step = function(t)
			if t >= SLIT and t < RAY then -- it opens a hand's breadth by itself; then his hands have it
				local h = hang(t):PointToObjectSpace(him.HandAt())
				gap = mix(0.42 * smooth((t - SLIT - 0.03) / 0.16), math.abs(h.X) + 0.45, smooth((t - GRIP) / 0.1))
				deep = mix(math.min(-1.4, h.Z - 0.9), h.Z, smooth((t - GRIP - 0.1) / 0.1)) -- it stays before his hands until they are in the slit
			end
			for i, b in blocks do
				local cf, size = nil, nil
				if t < SLIT then -- it shuts before him from all sides
					local p, way = k.Race(t)
					local x = smooth((t - 0.02 - 0.012 * i) / (SHUT - 0.2))
					local wide = 1 + 2.2 * (1 - x)
					cf = CFrame.lookAt(p, p + way) * CF(b.X * 44 * wide, b.Y * 27 * wide, -44 - 0.5 * (i % 4) - 0.9 * (i // 4)) * CFrame.Angles(0, 0, 1.4 * (1 - x) * (if i % 2 == 0 then 1 else -1))
					size = V(46, 29, 5) * mix(0.3, 1, x)
				elseif t < OVER then
					local curtain = if i == 1 then -1 elseif i == N then 1 else nil
					local wall = if curtain then hang(math.min(t, RAY)) * CF(curtain * (gap + 9), 1.5, deep) else set * CF(b.X * 32, b.Y * 20 + 3, -36 - 0.4 * (i % 4) - 0.7 * (i // 4)) * CFrame.Angles(0, math.pi, 0)
					local x = math.clamp((t - b.At) / 0.3, 0, 1)
					local e = 1 + 2.4 * (x - 1) ^ 3 + 1.4 * (x - 1) ^ 2
					local open = b.A * (1 + 0.03 * math.sin(3 * t + i))
					local fan = hang(t) * CF(0, 1.5, 6.5 + 0.17 * i) * CFrame.Angles(0, 0, -open) * CF(0, 13, 0)
					cf, size = wall:Lerp(fan, e), (if curtain then V(18, 18, 0.7) else V(33.5, 21.5, 4)):Lerp(V(3, 13.5, 1.4), math.min(e, 1))
					light(b, i, x > 0.35)
				elseif t < SWAP then -- they fly on before him, a ring of colours that opens
					local x = (t - OVER) / (SWAP - OVER)
					local a = i * 2 * math.pi / N + 1.6 * x
					local r = 8 + 40 * x * x
					cf = CFrame.lookAt(k.Me(), k.Me() + k.DIR, UP) * CF(r * math.cos(a), r * math.sin(a) + 3, 22 - 130 * x) * CFrame.Angles(0, 0, a)
					size = V(2.4, 2.4, 11) * (1 - 0.98 * smooth((x - 0.6) / 0.4))
				end
				b.P.CFrame, b.P.Size = cf or AWAY, size or Vector3.one
				local feather = cf ~= nil and t >= SLIT and t < OVER and t > b.At + 0.12
				b.Tip.CFrame = if feather then cf * CF(0, size.Y / 2, 0) * CFrame.Angles(0, 0, math.pi / 4) else AWAY
				b.Tip.Size = if feather then V(size.X * 0.707, size.X * 0.707, size.Z * 0.98) else Vector3.one
				b.Quill.CFrame = if feather then cf * CF(0, 0.2, -size.Z / 2) else AWAY
				b.Quill.Size = if feather then V(0.4, size.Y * 0.94, 0.24) else Vector3.one
			end
			local on = t >= SLIT and t < RAY and gap > 0.02
			for i, p in hems do
				p.Size = V(0.07, 18, 0.74)
				p.CFrame = if on then hang(t) * CF((if i == 1 then -1 else 1) * (gap + 0.03), 1.5, deep) else AWAY
			end
			lamp.CFrame = if on then hang(t) * CF(0, 1.9, deep - 0.6) else AWAY
			glow.Brightness = 2 + 1.5 * gap
			local y = math.clamp((t - RAY - 0.1) / 0.24, 0, 1)
			for i, go in rays do
				local side = if i == 1 then 1 else -1
				go(if t > RAY + 0.1 and t < OVER then STAR else nil, STAR + set:VectorToWorldSpace(V(170 * side, 34 * side, -30)) * y, 1 - 0.65 * smooth((t - RAY - 0.6) / 0.6))
			end
		end,
		Slow = { { At = RAY + 0.62, Speed = 0.42, For = 0.42, In = 0.12, Out = 0.2 } },
		Cues = {
			{ At = 0.02, Do = function() k.Light(DARK, 0.32) end },
			{ At = 0.03, Sfx = "RiserReverse", Opts = { Volume = 0.7 } },
			{ At = 0.12, Do = function()
				him.Act("horizonHang", 0.2)
				him.Face("awe")
				him.Mark("shock")
			end },
			{ At = SHUT - 0.06, Sfx = "HitSub" },
			{ At = SLIT, Do = function()
				him.Cut()
				him.Act("farPeep", 0)
				him.Wings("fold", true)
				him.Face("awe")
				him.Gaze(function() -- left, right, and there you are
					local t = k.T() - SLIT
					return hang(k.T()) * V(if t < 0.18 then 0 elseif t < 0.33 then -9 elseif t < 0.48 then 9 else 0, 1.6, -9)
				end)
			end },
			{ At = SLIT + 0.03, Sfx = "HarpNote" },
			{ At = SLIT + 0.2, Sfx = "Heartbeat", Opts = { Volume = 0.6 } },
			{ At = GRIP - 0.06, Do = function()
				him.Act("farParting", 0.08)
				him.Face("wince")
			end },
			{ At = GRIP + 0.02, Sfx = "BreathIn" },
			{ At = FLING, Sfx = "WhooshBig" },
			{ At = RAY, Do = function()
				him.Cut()
				him.Act("farFling", 0)
			end },
			{ At = RAY + 0.1, Keep = true, Do = function() k.Day(16, 0.45, -0.45) end },
			{ At = RAY + 0.11, Do = function() k.Emit("farFirst", CF(STAR)) end },
			{ At = RAY + 0.1, Sfx = "ChoirHit" },
			{ At = RAY + 0.1, Shake = { 0.5, 0.4 } },
			{ At = RAY + 0.16, Sfx = "SparkleRise" },
			{ At = RAY + 0.24, Do = function()
				him.Rim(0)
				him.Act("farDawn", 0.28)
				him.Wings("open")
				him.Face("laugh")
				him.Gaze(eyes)
			end },
			{ At = RAY + 0.3, Sfx = "CueWonder", Opts = { Volume = 0.7 } },
			{ At = RAY + 0.4, Sfx = "WingGrow", Opts = { Volume = 0.6 } },
			home(him, OVER),
			{ At = OVER + 0.02, Sfx = "WhooshBig" },
			{ At = OVER + 0.4, Sfx = "WingFlapBig" },
		},
	}
end

return Far
