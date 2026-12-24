--!nocheck
-- Cine/TreeWays (2026-12-24, docs/FILM_VARIETY.md section 10): two more ways the Sky Tree greets a hero who walks up to it again. They
-- take turns with the short FILM.Arrive of Cine/TreeFilm (the night, the giant wings), which asks for them and hands over its tools:
--   2   the tree teases, one picture by day: a bough comes down behind his back and taps his shoulder; he turns round, nobody there; the
--       other one taps the other shoulder; he gives up: who was that? Over his head each leaf hand points at the other one
--   3   a leaf like a feather rocks down and stands on his nose, big in the picture; he draws breath and blows it up again, the lens flies
--       back, and the whole crown goes up after it: the tree stretches, its boughs lift, its leaves whirl into the sky
-- Each is fn(f, K) -> { Length, Shots, Cues, Pose, Wings, Hide, Step(t) -> his root } in TreeFilm's space (the lens looks to +Z, so +X, the
-- pens' side, is left in the picture). The rune stands on the mark of the picture and shines at the end: the window's heart opens there.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local HubAmbience = require(Flight:WaitForChild("HubAmbience"))
local CutsceneArt = require(script.Parent.Parent:WaitForChild("Pets"):WaitForChild("CutsceneArt"))

local TreeWays = {}

local V, C = Vector3.new, Color3.fromRGB
local WHITE, BLACK = Color3.new(1, 1, 1), Color3.new()
local AWAY = CFrame.new(0, -90, 0)
local DECK = 0.7 -- the top of the tree's floor
local D = math.rad(1)

for name, p in {
	-- 2: he looks out over the plaza; a tap; round to his left; a tap; round to his right; who was that?
	twWait = { Waist = V(3, 0, -3), Neck = V(8, 16, 4), LArm = V(-16, 0, -12), RArm = V(-16, 0, 12), LElbow = V(14), RElbow = V(14), LLeg = V(3, 0, -7), RLeg = V(-3, 0, 7), LKnee = V(-4), RKnee = V(-4) },
	twTapL = { RootDrop = V(0.06), Waist = V(1, 0, 6), Neck = V(12, 16, -6), LArm = V(-12, 0, -4), RArm = V(-16, 0, 16), LElbow = V(18), RElbow = V(16), LLeg = V(5, 0, -7), RLeg = V(-3, 0, 7), LKnee = V(-10), RKnee = V(-6) },
	twLeft = { RootDrop = V(0.03), Waist = V(4, 18, 4), Neck = V(2, 50, 6), LArm = V(22, 0, -34), RArm = V(-6, 0, 16), LElbow = V(50), RElbow = V(24), LLeg = V(8, 0, -8), RLeg = V(-8, 0, 8), LKnee = V(-14), RKnee = V(-8) },
	twTapR = { RootDrop = V(0.08), Waist = V(2, 18, -7), Neck = V(6, 46, 12), LArm = V(22, 0, -38), RArm = V(-4, 0, 6), LElbow = V(52), RElbow = V(26), LLeg = V(8, 0, -8), RLeg = V(-6, 0, 8), LKnee = V(-16), RKnee = V(-12) },
	twRight = { RootDrop = V(0.03), Waist = V(4, -20, -4), Neck = V(2, -48, -6), LArm = V(-6, 0, -16), RArm = V(22, 0, 34), LElbow = V(24), RElbow = V(50), LLeg = V(-8, 0, -8), RLeg = V(8, 0, 8), LKnee = V(-8), RKnee = V(-14) },
	twWho = { RootDrop = V(0.02), Waist = V(5, 4, 5), Neck = V(2, 18, -18), LArm = V(24, 62, -30), RArm = V(24, -62, 30), LElbow = V(92), RElbow = V(92), LLeg = V(4, 0, -9), RLeg = V(4, 0, 9), LKnee = V(-8), RKnee = V(-8) },
	-- 3: he looks up at the leaf; it stands on his nose, arms out to keep it there; the breath; the puff; the draught lifts him; his hands
	-- on his cheeks: what has he done?
	twSee = { Waist = V(8), Neck = V(24), LArm = V(-8, 0, -14), RArm = V(-8, 0, 14), LElbow = V(16), RElbow = V(16), LLeg = V(3, 0, -7), RLeg = V(-3, 0, 7), LKnee = V(-4), RKnee = V(-4) },
	twNose = { RootDrop = V(0.04), Waist = V(5, 0, 4), Neck = V(26, 0, -6), LArm = V(6, 0, -58), RArm = V(6, 0, 50), LElbow = V(12), RElbow = V(12), LLeg = V(6, 0, -10), RLeg = V(6, 0, 6), LKnee = V(-16), RKnee = V(-16) },
	twDraw = { RootDrop = V(0.06), Waist = V(20), Neck = V(14), LArm = V(-46, 0, -34), RArm = V(-46, 0, 34), LElbow = V(30), RElbow = V(30), LLeg = V(18, 0, -8), RLeg = V(-6, 0, 8), LKnee = V(-26), RKnee = V(-20) },
	twPuff = { Waist = V(-8), Neck = V(42), LArm = V(-62, 0, -26), RArm = V(-62, 0, 26), LElbow = V(8), RElbow = V(8), LLeg = V(-10, 0, -6), RLeg = V(14, 0, 6), LKnee = V(-6), RKnee = V(-20) },
	twGo = { Waist = V(8, 0, 8), Neck = V(24, 0, -6), LArm = V(150, 0, -40), RArm = V(74, 0, 66), LElbow = V(26), RElbow = V(16), LLeg = V(20, 0, -14), RLeg = V(-16, 0, 8), LKnee = V(-34), RKnee = V(-48) },
	twOh = { RootDrop = V(0.05), Waist = V(8, 0, 4), Neck = V(20, 0, -5), LArm = V(100, -20, -62), RArm = V(100, 20, 62), LElbow = V(118), RElbow = V(118), LLeg = V(6, 0, -9), RLeg = V(4, 0, 9), LKnee = V(-14), RKnee = V(-12) },
} do
	for k, v in p do
		p[k] = if k == "RootDrop" then v else v * D
	end
	BodyPose.POSES[name] = p
end

------------------------------------------------------------------------------------------------ parts

-- the loose feather of the workshop's set, 3 studs long: its tip to -X, its flat side to Y, near white, so a colour tints it
local function plume()
	local at = ReplicatedStorage:FindFirstChild("Assets")
	for _, name in { "Props", "WorkshopBits", "WorkshopBitsFeather" } do
		at = at and at:FindFirstChild(name)
	end
	return at
end
local function leaf(K, k, color)
	local src = plume()
	local p = if src then src:Clone() else Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	p.Size, p.Color, p.CFrame = (if src then src.Size else V(3, 0.1, 1)) * k, color, K.S * AWAY
	p.Parent = K.Set
	return p
end
-- a piece of the films' block clouds, `size` studs
local function lump(K, name, size, color)
	local src = CutsceneArt.FilmCloud(name)
	local p = src and FlightFilm.Cloud(name, size / src.Size, K.S * AWAY, color)
	if not p then
		p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.Size, p.Color, p.CFrame = size, color, K.S * AWAY
	end
	p.Parent = K.Set
	return p
end
-- what they are made of, for TreeFilm.Load: a film of two seconds cannot wait for a mesh
function TreeWays.Pieces()
	return { plume(), (CutsceneArt.FilmCloud("Bit")), (CutsceneArt.FilmCloud("Wad1")), (CutsceneArt.FilmCloud("Wad2")) }
end

-- all that a film moves, moved in one go a frame
local function mover()
	local parts, now, M = {}, {}, {}
	function M.Add(p)
		table.insert(parts, p)
		table.insert(now, p.CFrame)
		return #parts
	end
	function M.Put(i, cf) -- in the world
		now[i] = cf
	end
	function M.Go()
		workspace:BulkMoveTo(parts, now, Enum.BulkMoveMode.FireCFrameChanged)
	end
	return M
end

-- an arm of the tree: a bough of blocks along a curve out of the crown with three sprigs on it, a tuft of leaves for a palm and five
-- feathers for fingers; to point it has a longer one and a thumb
local WOOD, LONG, FINGER, INDEX = 12, 3.05, 0.46, 0.68 -- LONG: the feather's length at its own size
local SPRIG = { [5] = V(1, 0.3, 0.4), [8] = V(-1, 0.3, -0.5), [10] = V(1, 0.3, 0.4) }
local function arm(K, M, color)
	local dark, light = color:Lerp(BLACK, 0.32), color:Lerp(BLACK, 0.12) -- the daylight here bleaches anything paler
	local wood, sprigs, fingers = {}, {}, {}
	for i = 1, WOOD do
		local w = 0.79 - 0.028 * i
		wood[i] = M.Add(lump(K, "Bit", V(w, w, 0.92), if i % 2 == 0 then C(232, 184, 136) else C(212, 158, 112)))
		sprigs[i] = SPRIG[i] and M.Add(leaf(K, 0.36, dark))
	end
	local palm = M.Add(lump(K, "Wad1", V(1.15, 0.8, 0.95), color:Lerp(BLACK, 0.25)))
	for i = 1, 5 do
		fingers[i] = M.Add(leaf(K, FINGER * (1 - 0.1 * math.abs(i - 3)), if i % 2 == 0 then dark else light))
	end
	local long = leaf(K, INDEX, dark)
	long.Size *= V(1, 1.4, 1.4)
	local index, thumb = M.Add(long), M.Add(leaf(K, 0.4, dark))
	local function feather(n, root, d, flat, k) -- from its quill at `root` along d, its flat side to `flat`
		M.Put(n, K.S * CFrame.fromMatrix(root + d * (LONG / 2 * k), -d, (flat - d * flat:Dot(d)).Unit))
	end
	-- from: where it leaves the crown; tip: where the middle finger ends; way: where the fingers point; back: where the back of the hand
	-- looks; curl: how far the fingers bend, in radians; points: it points (all in the tree's space)
	return function(from, tip, way, back, curl, points)
		local f = way.Unit
		local n = (back - f * back:Dot(f)).Unit
		local s = f:Cross(n)
		local hand = tip - 0.15 * f - (f * math.cos(curl) - n * math.sin(curl)) * (LONG * (if points then INDEX else FINGER))
		local far = (hand - from).Magnitude
		local b, c, e = from + V(0, 0.22 * far, -0.4 * far), hand - 0.2 * far * f + V(0, 0.2 * far, 0.06 * far), hand - 0.3 * f
		local p = from
		for i = 1, WOOD do
			local u = i / WOOD
			local v = 1 - u
			local q = from * (v * v * v) + b * (3 * v * v * u) + c * (3 * v * u * u) + e * (u * u * u)
			M.Put(wood[i], K.S * CFrame.lookAt((p + q) / 2, q + V(0, 0, -1e-3), Vector3.xAxis))
			if sprigs[i] then
				local d = (q - p).Unit
				local out = ((SPRIG[i] - d * SPRIG[i]:Dot(d)).Unit + 0.7 * d).Unit
				feather(sprigs[i], p + 0.2 * out, out, V(0, 0, -1), 0.36)
			end
			p = q
		end
		M.Put(palm, K.S * CFrame.fromMatrix(hand - 0.05 * f, s, n))
		for i = 1, 5 do
			local off = math.abs(i - 3)
			local a, bend = (i - 3) * 20 * D, curl * (1 - 0.12 * off)
			local d = (f * math.cos(a) + s * math.sin(a)) * math.cos(bend) - n * math.sin(bend)
			if points then
				M.Put(fingers[i], K.S * AWAY)
			else
				feather(fingers[i], hand + 0.15 * f + n * (0.03 * (2 - off)), d, n, FINGER * (1 - 0.1 * off))
			end
		end
		if points then
			feather(index, hand + 0.15 * f, f, n, INDEX)
			feather(thumb, hand + V(0, 0.2, 0), (Vector3.yAxis + 0.35 * f).Unit, n, 0.4)
		else
			M.Put(index, K.S * AWAY)
			M.Put(thumb, K.S * AWAY)
		end
	end
end

-- a part of him in the tree's space: a point given as shares of the part's half size from its middle
local function on(K, names, share)
	local char = Players.LocalPlayer.Character
	for _, name in names do
		local p = char and char:FindFirstChild(name)
		if p then
			return K.S:ToObjectSpace(p.CFrame * CFrame.new(p.Size / 2 * share))
		end
	end
	return CFrame.new(-2.5, 5, 0)
end

-- where an upright lens at `from` looks so that `at` (both in the tree's space) stands on the mark of the picture, to the pixel
local function aim(K, from, at, mm, mark)
	local v = workspace.CurrentCamera.ViewportSize
	local half = 12 / mm
	local d = V((2 * mark.X - 1) * half * v.X / math.max(v.Y, 1), (1 - 2 * mark.Y) * half, -1).Unit -- the way to the mark, seen from the lens
	local to = at - from
	local w = to.Unit
	local pitch = math.asin(math.clamp(w.Y / math.sqrt(d.Y * d.Y + d.Z * d.Z), -1, 1)) - math.atan2(d.Y, -d.Z)
	local yaw = math.atan2(w.X, w.Z) - math.atan2(d.X, d.Y * math.sin(pitch) + d.Z * math.cos(pitch))
	return K.S * (from + (CFrame.Angles(0, yaw, 0) * CFrame.Angles(pitch, 0, 0)).LookVector * to.Magnitude)
end

------------------------------------------------------------------------------------------------ 2: tap, tap

TreeWays[2] = function(f, K)
	local E, O = K.E, K.O
	local T = { A1 = 0.32, A2 = 0.46, B1 = 0.98, B2 = 1.12, Who = 1.46, End = 2.1 }
	local cues, sfx, act = K.Cueing(f)
	local spot, lens = V(-2.9, DECK + f.Stand, 0.3), V(1, 3.2, -7.6)
	local M, heart = mover(), K.Traveller(K.GOLD)
	local left, right = arm(K, M, f.Colors.Pets), arm(K, M, f.Colors.Pens)
	local out = { Length = T.End, Cues = cues, Wings = { { 0, "ride" } } }
	out.Shots = { { At = 0, Cam = lens, Look = { function()
		return aim(K, lens, K.RUNE, 32 - 4 * math.clamp(f.T / T.End, 0, 1), f.Mark)
	end }, Mm = { 32, 28 }, Ease = "Linear", Hand = 0.12 } }
	out.Pose = { { 0, "twWait" }, { T.A1 - 0.03, "twTapL", 0.05 }, { T.A1 + 0.04, "twWait", 0.05 }, { T.A2 - 0.03, "twTapL", 0.05 }, { T.A2 + 0.05, "twLeft", 0.17 },
		{ T.B1 - 0.03, "twTapR", 0.05 }, { T.B1 + 0.04, "twLeft", 0.05 }, { T.B2 - 0.03, "twTapR", 0.05 }, { T.B2 + 0.05, "twRight", 0.18 }, { T.Who, "twWho", 0.2 } }
	act(0, function() FlightFilm.Day(0, 0.01, -0.25, 0.2) end) -- by the hub's own daylight his shirt and the rune burn out
	sfx(0, "FeatherFlutter", { Volume = 0.3 })
	for _, at in { T.A1, T.A2, T.B1, T.B2 } do
		sfx(at, "LeafPat")
	end
	sfx(0, "WoodCreak")
	sfx(0.6, "WoodCreak", { Pitch = 1.15 })
	sfx(T.A2 + 0.05, "WhooshFast", { Volume = 0.25 })
	sfx(T.B2 + 0.05, "WhooshFast", { Volume = 0.3 })
	sfx(T.Who, "FeatherFlutter", { Volume = 0.5 })
	sfx(T.Who, "SparkleRise", { Volume = 0.35 })
	sfx(T.Who, "LeafGiggle")

	-- one leaf hand (s: 1 over his right shoulder, -1 his left): it sneaks down, taps twice and is gone; at the end it points at the other
	local function tease(put, s, t, a1, a2, t0)
		local from, home = V(3.05 * s, 10.9, 5.7), if s > 0 then V(0.2, 11.5, 1.6) else V(-3.6, 11.5, 1.6)
		local gone = home + V(0, 2, 1)
		if t < T.Who then
			local down = math.exp(-((t - a1) / 0.042) ^ 2) + math.exp(-((t - a2) / 0.042) ^ 2)
			local top = on(K, if s > 0 then { "RightUpperArm", "Right Arm" } else { "LeftUpperArm", "Left Arm" }, V(-0.35 * s, 0.7, 0)).Position -- a sleeve slopes: its corner stands clear of it
			local body = on(K, { "UpperTorso", "Torso" }, Vector3.zero)
			local tip = home:Lerp(top + V(0, 0.5 * (1 - down), 0), E(t, t0, a1 - 0.06)):Lerp(gone, O(t, a2 + 0.06, a2 + 0.26))
			put(from, tip, 0.45 * body.LookVector - 0.4 * s * body.RightVector - V(0, 0.8, 0), 0.6 * body.LookVector + V(0, 0.5, 0), 0.25 + 0.2 * down)
		else
			local tip = gone:Lerp(spot + V((0.42 - 0.18 * math.sin(19 * t + s)) * s, 3.3, -0.5), O(t, T.Who + 0.02, T.Who + 0.24))
			put(from, tip, V(-s, -0.1, -0.1), V(0, 0.3, -1), 0, true)
		end
	end
	function out.Step(t)
		tease(left, -1, t, T.A1, T.A2, -0.14)
		tease(right, 1, t, T.B1, T.B2, 0.6)
		M.Go()
		heart(K.RUNE, t > T.End - 0.9, 0.35 * E(t, T.End - 0.9, T.End - 0.3))
		HubAmbience.Act.HubSkyTree = 3.5 * math.sin(27 * t) * E(t, T.Who, T.Who + 0.15) * (1 - E(t, T.End - 0.25, T.End)) -- it giggles
		local yaw = -34 + 14 * E(t, T.A2 + 0.1, T.A2 + 0.3) - 24 * E(t, T.B2 + 0.06, T.B2 + 0.26) + 18 * E(t, T.Who, T.Who + 0.2)
		return CFrame.new(spot) * CFrame.Angles(0, yaw * D, 0)
	end
	return out
end

------------------------------------------------------------------------------------------------ 3: the leaf on his nose

-- the five tufts of the crown: where, how wide, whose
local TUFTS = { { V(5.3, 8, 5.7), 1.35, "Pens" }, { V(3.05, 10.8, 5.75), 1.2, "Pens" }, { V(0, 11.8, 5.65), 1.45, "Wings" }, { V(-3.05, 10.8, 5.75), 1.2, "Pets" }, { V(-5.3, 8, 5.7), 1.35, "Pets" } }

TreeWays[3] = function(f, K)
	local R, E, rnd = K.R, K.E, K.rnd
	local T = { Land = 0.42, In = 0.54, Puff = 0.84, Wide = 1, Crown = 1.14, End = 2.1 }
	local cues, sfx, act, burst = K.Cueing(f)
	local spot = V(-3.2, DECK + f.Stand, 0.7)
	local M, heart = mover(), K.Traveller(K.GOLD)
	local out = { Length = T.End, Cues = cues, Wings = { { 0, "ride" } }, Hide = {} }
	local function wide()
		return V(1.1, 1.5, -10):Lerp(V(1.6, 1.3, -12), 1 - (1 - R(f.T, T.Wide, T.End)) ^ 2)
	end
	out.Shots = {
		-- his face, and the crown soft behind it
		{ At = 0, Cam = { spot + V(2.9, 0.8, -4.3), spot + V(2.65, 0.85, -3.9) }, Look = { spot + V(0.25, 1.75, 0), spot + V(0.2, 1.9, 0) }, Mm = { 41, 45 }, Hand = 0.1, Soft = 0.4 },
		-- with the puff the lens flies back and down: he, the tree, and the sky the leaves go into
		{ At = T.Wide, Blend = 0.24, Cam = { function()
			return K.S * wide()
		end }, Look = { function()
			return aim(K, wide(), K.RUNE, 19, f.Mark)
		end }, Mm = 19, Hand = 0.2 },
	}
	out.Pose = { { 0, "twSee" }, { T.Land - 0.02, "twNose", 0.1 }, { T.In, "twDraw", 0.24 }, { T.Puff - 0.04, "twPuff", 0.09 }, { T.Puff + 0.18, "twGo", 0.2 },
		{ T.Crown + 0.42, "twOh", 0.17 } }
	-- so near to him the hub's daylight burns out on a pale face and white wings
	act(0, function() FlightFilm.Day(0, 0.01, -0.5, 0.2) end)
	act(T.Wide, function() FlightFilm.Day(0, 0.25, -0.1, 0.2) end, true)
	local HEAD = { "Head" }
	burst(T.Crown + 0.03, "TfLeaves", V(0, 12, 5), 1.5)
	sfx(0, "FeatherFlutter", { Volume = 0.3 })
	sfx(T.In, "BreathIn", { Volume = 0.55 })
	sfx(T.Puff, "Pfff")
	sfx(T.Crown, "WhooshBig", { Volume = 0.45 })
	sfx(T.Crown, "FeatherFlutter", { Volume = 0.6 })
	sfx(T.Crown + 0.05, "HarpGliss", { Volume = 0.4 })

	-- the tree jumps after the leaf: copies of its parts do it, the tree itself stands unseen meanwhile
	local tree, copies = nil, {}
	local island = workspace:FindFirstChild("HubIsland")
	tree = island and island:FindFirstChild("SkyTree")
	for _, d in if tree then tree:GetDescendants() else {} do
		if d:IsA("MeshPart") and string.find(d.Name, "^HubSkyTree") and d.Transparency < 1 then
			local c = d:Clone()
			for _, x in c:GetDescendants() do
				if not (x:IsA("SurfaceAppearance") or x:IsA("Decal")) then
					x:Destroy()
				end
			end
			for _, x in d:GetDescendants() do
				if x:IsA("Decal") then
					table.insert(out.Hide, x)
				end
			end
			c.Anchored, c.CanCollide, c.CanTouch, c.CanQuery, c.LocalTransparencyModifier = true, false, false, false, 0
			c.Parent = K.Set
			table.insert(copies, { Of = d, Part = c, N = M.Add(c) })
			table.insert(out.Hide, d)
		end
	end
	local tall = 1
	local function stretch(k)
		for _, c in copies do
			local at = K.S:PointToObjectSpace(c.Of.Position)
			M.Put(c.N, c.Of.CFrame.Rotation + K.S * V(at.X, DECK + (at.Y - DECK) * k, at.Z))
			if k ~= tall then
				c.Part.Size = c.Of.Size * V(1, k, 1)
			end
		end
		tall = k
	end

	-- the leaf, and those that go up after it
	local NEAR = 0.36
	local first = leaf(K, NEAR, C(255, 150, 40))
	local size, one = first.Size, M.Add(first)
	local grown = 1
	local puffs = {}
	for i = 1, 7 do
		puffs[i] = M.Add(lump(K, if i % 2 == 0 then "Wad1" else "Wad2", V(1, 0.64, 0.9) * (0.2 + 0.2 * rnd(i, 1)), C(232, 242, 255)))
	end
	local many = {}
	for i = 1, if FXKit.DeviceScale < 1 then 44 else 84 do
		local tuft = TUFTS[i % 5 + 1]
		local r, a = tuft[2] * 0.9, 2 * math.pi * rnd(i, 2)
		many[i] = { From = tuft[1] + V(math.cos(a) * r, r * (0.1 + 0.8 * rnd(i, 3)), math.sin(a) * r), A = a, At = T.Crown + 0.2 * rnd(i, 1),
			N = M.Add(leaf(K, 0.6 + 0.5 * rnd(i, 7), if i % 4 == 0 then C(255, 240, 190) else f.Colors[tuft[3]]:Lerp(WHITE, 0.3 * rnd(i, 8)))) }
	end
	local lift = { { T.Puff, 0 }, { T.Crown, -8 }, { T.Crown + 0.2, 30 }, { T.Crown + 0.42, 12 }, { T.Crown + 0.62, 18 } }
	local high = { { T.Puff, 1 }, { T.Crown, 0.91 }, { T.Crown + 0.16, 1.2 }, { T.Crown + 0.36, 0.95 }, { T.Crown + 0.54, 1.03 }, { T.Crown + 0.7, 1 } }
	function out.Step(t)
		local face = on(K, HEAD, V(0, 0.03, -1))
		local nose = face.Position + face.LookVector * 0.06
		if t < T.Puff then -- it comes down rocking and stands on his nose
			local x, y = 1 - R(t, -0.5, T.Land), t - T.Land
			local lean = if y < 0 then 1.25 * math.cos(6.2 * x) * x ^ 0.6 else 0.3 * math.sin(13 * y) * math.exp(-3 * y)
			local tip = V(math.sin(lean), math.cos(lean), 0.12 + 0.1 * E(t, T.In, T.Puff)).Unit
			local flat = V(0.6, -0.2, -1)
			M.Put(one, K.S * CFrame.fromMatrix(nose + V(1.2 * math.sin(6.2 * x) * x, 1.5 * x, -0.3 * x) + tip * (LONG / 2 * NEAR), -tip, (flat - tip * flat:Dot(tip)).Unit))
		else
			local x = t - T.Puff
			local u = math.min(x / 0.5, 1)
			local at = (nose + V(0, LONG / 2 * NEAR, 0)):Lerp(V(0, 5.3, 5), u) + V(1.2 * math.sin(7 * x) * math.min(3 * x, 1), 24 * (1 - (1 - math.min(x / 1.5, 1)) ^ 2), 0)
			M.Put(one, K.S * CFrame.new(at) * CFrame.Angles(7 * x, 11 * x, 0.5 * u - math.pi / 2 * (1 - u)))
			local k = 1 + 3 * math.min(math.max(x - 0.15, 0) * 4, 1) -- far off it has to stay the one that leads
			if k ~= grown then
				grown = k
				first.Size = size * k
			end
		end
		local blown, mouth = t - T.Puff, (face * CFrame.new(0, -0.2, 0)).Position
		for i, n in puffs do -- his breath
			local a = i * 2.4
			local way = V(0.5 * math.cos(a), 1, -0.45 + 0.35 * math.sin(a)) * (1.2 + 1.1 * rnd(i, 2)) * (1 - math.exp(-8 * math.max(blown, 0)))
			M.Put(n, K.S * (if blown < 0 or blown > 0.26 + 0.12 * rnd(i, 3) then AWAY else CFrame.new(mouth + way) * CFrame.Angles(a, 3 * blown + a, 0)))
		end
		local k = if t < T.Puff then 1 else K.keys(t, high)
		HubAmbience.Act.HubSkyTree = K.keys(t, lift)
		stretch(k)
		for i, l in many do
			local x = t - l.At
			if x < 0 then
				M.Put(l.N, K.S * AWAY)
			else
				local u = math.min(x / 1.1, 1)
				local out2 = V(l.From.X, 0, l.From.Z - 5.6)
				local r, want = out2.Magnitude, 1.2 + 4.5 * rnd(i, 6)
				local turn = (2.6 + 1.4 * rnd(i, 4)) * x
				local at = CFrame.Angles(0, turn, 0) * (out2 * ((r + (want - r) * u) / math.max(r, 0.1)))
				M.Put(l.N, K.S * CFrame.new(at.X, DECK + (l.From.Y - DECK) * k + (4 + 13 * rnd(i, 5)) * (1 - (1 - u) ^ 2), 5.6 + at.Z) * CFrame.Angles(0, turn + l.A + 3 * x, 0) * CFrame.Angles(0, 0, 1.1 + 0.5 * math.sin(4 * x + i)) * CFrame.Angles(5 * x * (rnd(i, 6) - 0.5), 0, 0))
			end
		end
		M.Go()
		heart(V(K.RUNE.X, DECK + (K.RUNE.Y - DECK) * k, K.RUNE.Z), t > T.End - 0.9, 0.45 * E(t, T.End - 0.9, T.End - 0.3))
		-- the draught all but takes him along
		return CFrame.new(spot + V(0, 0.7 * math.sin(math.pi * R(t, T.Crown + 0.04, T.Crown + 0.52)), 0)) * CFrame.Angles(0, -14 * D, 0)
	end
	return out
end

return TreeWays
