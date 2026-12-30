--!nocheck
-- Cine/PotionFilm (2026-12-24, docs/FROSTFALL.md): what the OLYMPUS POTION does to him, in the hub where he stands; 9 s.
--   The cork flies off on two wings of its own, and the lens with it. One gulp: nothing. He shakes the bottle and looks into it with
--   one eye: a hiccup, and a gold star flies out of his mouth. The second one lifts his shoes off the grass. The third turns him to
--   gold from the belly outward: his wings burst open as giants, the clouds over him part, the sun pours down, and the words say what
--   it was for. Down again he looks at his shining hands and grins at us, the cork comes home and sits down on his head, and the last
--   hiccup blows a small gold cloud and the cork away.
-- Cinematics.Offer starts it (a FrostBuy of the potion). Play({ Done = fn(why)? }) -> film?; nil = not now (in the air, no room at all).
-- The bottle goes its own way before him (hold) and his hands are laid on it (grasp), so the two always meet.
-- State.GodLit = the gold is on him; until then Flight/GodGlow holds his glow back.
-- Reduced Motion: the gulp, the gold and the grin, in still pictures and with his feet on the ground (cuts).
-- Studio: tools/film_lab.py <worker> potion
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local WingRig = require(Flight:WaitForChild("WingRig"))
local WorldConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WorldConfig"))
local EventsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("EventsConfig"))
local LuckMath = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("LuckMath"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))

local PotionFilm = {}

local V, RGB, UP = Vector3.new, Color3.fromRGB, Vector3.yAxis
local GOLD, WHITE, AWAY = RGB(255, 200, 74), Color3.new(1, 1, 1), CFrame.new(0, -90, 0)
-- the story's seconds. The cork; cut: he drinks; the gulp; cut: the empty bottle; it is at his eye; the first hiccup
local POP, SIP, GULP, PEEK, EYE, ONE = 0.35, 1.2, 1.65, 2.4, 2.75, 3.3
-- cut: in the grass; the second hiccup; cut: him under the whole sky; the third
local LOW, TWO, BIG, THREE = 4, 4.15, 5.1, 5.4
-- cut: his hands; he looks up at us; the last hiccup; cut: the player's own camera; the end
local DOWN, GRIN, LAST, HOME, LENGTH = 6.7, 7.35, 7.7, 8, 8.5

for name, p in {
	potionTip = { Waist = V(9), LLeg = V(3, 0, -5), RLeg = V(-6, 0, 6), RKnee = V(-14) },
	potionDrink = { Waist = V(13), LLeg = V(4, 0, -8), RLeg = V(4, 0, 8), LKnee = V(-10), RKnee = V(-10) },
	potionAsk = { Waist = V(-7, 0, -9), LLeg = V(6, 0, -9), RLeg = V(2, 0, 7), LKnee = V(-12), RKnee = V(-4) },
	potionLift = { Waist = V(-10), LArm = V(16, 0, -84), LElbow = V(16), RArm = V(20, 0, 34), RElbow = V(24), LLeg = V(66, 0, -7), RLeg = V(50, 0, 9), LKnee = V(-92), RKnee = V(-76) },
	potionSwell = { Waist = V(-30), LArm = V(40, 0, 10), RArm = V(40, 0, -10), LElbow = V(80), RElbow = V(80), LLeg = V(74, 0, -9), RLeg = V(66, 0, 9), LKnee = V(-108), RKnee = V(-98) },
	potionPower = { Waist = V(13), LArm = V(14, 0, -40), RArm = V(14, 0, 40), LElbow = V(64), RElbow = V(64), LLeg = V(4, 0, -17), RLeg = V(20, 0, 15), LKnee = V(-22), RKnee = V(-46) },
	potionTouch = { Waist = V(-12), LLeg = V(34, 0, -8), RLeg = V(26, 0, 8), LKnee = V(-56), RKnee = V(-44), RootDrop = V(0.08) },
} do
	for limb, v in p do
		p[limb] = if limb == "RootDrop" then v else v * math.rad(1)
	end
	BodyPose.POSES[name] = p
end

local function smooth(u)
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end
local function out(u)
	return 1 - (1 - math.clamp(u, 0, 1)) ^ 3
end
local function between(t, from, to, rise, fall) -- 0..1: there from `from` until `to`
	return smooth((t - from) / rise) * (1 - smooth((t - to) / fall))
end
local function jerk(x) -- a hiccup, x seconds on: at once, and it rings off
	return if x <= 0 then 0 else math.min(x / 0.05, 1) * math.exp(-6 * x)
end
local function flat(v, other)
	local f = v * V(1, 0, 1)
	return if f.Magnitude > 0.1 then f.Unit else other
end
local function frame(u, side)
	local z = u:Cross(side).Unit
	return CFrame.fromMatrix(Vector3.zero, u, z:Cross(u), z)
end

-- a limb's last part in his root's space as he holds it now (names: its joints from the root on)
local function limb(rig, names)
	local cf = CFrame.identity
	for _, kind in names do
		local i = table.find(rig.kinds, kind)
		if i then
			cf = cf * rig.c0[i] * rig.motors[i].Transform * rig.c1[i]
		end
	end
	return cf
end
local TRUNK, SKULL = { "Root", "Waist" }, { "Root", "Waist", "Neck" }

local function turnMore(rig, kind, x, y)
	local i = table.find(rig.kinds, kind)
	if i then
		rig.motors[i].Transform *= rig.qi[i] * CFrame.Angles(x, y or 0, 0) * rig.q[i]
	end
end

-- lays a hand at `at` (root space), or `radius` from there on the side nearest to its shoulder; w = how much of it.
-- The two bones and the way between make a triangle: the elbow bends until its third side is right, then the whole arm turns
local function grasp(rig, side, at, radius, w)
	local a, b = table.find(rig.kinds, side .. "Arm"), table.find(rig.kinds, side .. "Elbow")
	if not a or w <= 0 then
		return
	end
	local trunk = limb(rig, TRUNK)
	local from = trunk * rig.c0[a].Position
	local to = trunk:VectorToObjectSpace(at + (from - at).Unit * radius - from)
	local arm = rig.c0[a].Rotation * rig.c1[a]
	local hand, pole = arm * V(0, -rig.parts[a].Size.Y / 2, 0), Vector3.zAxis
	if b then
		local one, two = arm * rig.c0[b].Position, (rig.c0[b].Rotation * rig.c1[b]) * V(0, -rig.parts[b].Size.Y / 2 - 0.2, 0)
		local p, q = one.Magnitude, two.Magnitude
		local d = math.clamp(to.Magnitude, math.abs(p - q) + 0.1, p + q - 0.04)
		local bend = CFrame.Angles(math.pi - math.acos(math.clamp((p * p + q * q - d * d) / (2 * p * q), -1, 1)), 0, 0)
		hand, pole = one + arm.Rotation * (bend * two), one
		rig.motors[b].Transform = rig.motors[b].Transform:Lerp(rig.qi[b] * bend * rig.q[b], w)
	end
	local turn = frame(to.Unit, V(if side == "L" then -0.7 else 0.7, -1, 0.4)) * frame(hand.Unit, pole):Inverse()
	rig.motors[a].Transform = rig.motors[a].Transform:Lerp(rig.qi[a] * turn * rig.q[a], w)
end

local function still(d, into)
	local p = d:Clone()
	p:ClearAllChildren()
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	p.LocalTransparencyModifier, p.CFrame, p.Parent = 0, AWAY, into
	return p
end

function PotionFilm.Play(o)
	o = o or {}
	local State, lp = FlightFilm.State, Players.LocalPlayer
	local char, root = lp.Character, FlightFilm.Root()
	local hum, head = char and char:FindFirstChildOfClass("Humanoid"), char and char:FindFirstChild("Head")
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local src = assets and assets:FindFirstChild("Props") and assets.Props:FindFirstChild("OlympusPotion")
	if not (root and hum and head and src) or hum.Health <= 0 or hum.Sit or hum.FloorMaterial == Enum.Material.Air or State.CineBusy or FlightFilm.Now() then
		return nil
	end
	local calm = State.Settings.ReducedMotion == true
	local cam = workspace.CurrentCamera
	local view, lens = cam.CFrame, 12 / math.tan(math.rad(cam.FieldOfView / 2)) -- the player's own camera: the film ends on it
	local P0 = root.Position

	------------------------------------------------------------------------------------------------ where: room for the lens and a free sky

	local others, skip = {}, { workspace:FindFirstChild("PetVisuals") }
	for _, p in Players:GetPlayers() do
		if p.Character then
			table.insert(skip, p.Character)
			if p ~= lp then
				table.insert(others, p.Character)
			end
		end
	end
	local rays = RaycastParams.new()
	rays.FilterDescendantsInstances, rays.RespectCanCollide = skip, true
	local function open(p, dir)
		local hit = workspace:Raycast(p + V(0, 1.2, 0), dir * 13, rays)
		return if hit then hit.Distance - 1 else 12
	end
	local function sideOf(p, first) -- which way from there the lens may stand: the first with room ahead and to both sides
		if workspace:Raycast(p + V(0, 1.5, 0), V(0, 16, 0), rays) then
			return nil
		end
		for _, a in { 0, 30, -30, 60, -60, 90, -90, 130, -130, 180 } do
			local d = CFrame.Angles(0, math.rad(a), 0) * first
			if open(p, d) >= 12 and open(p, CFrame.Angles(0, 0.45, 0) * d) >= 8 and open(p, CFrame.Angles(0, -0.45, 0) * d) >= 8 and open(p, CFrame.Angles(0, 1.05, 0) * d) >= 6.5 then -- the last: the gulp's lens
				return d
			end
		end
		return nil
	end
	local tall = hum.HipHeight + root.Size.Y / 2
	tall = if tall < 1.5 then 3 else tall
	local P, F = P0, sideOf(P0, flat(view.Position - P0, root.CFrame.LookVector))
	if not F then -- between walls: on the lawn before the sleigh, and back for the last picture
		local cf = WorldConfig.StationCFrame("FrostStall")
		P = V(0, WorldConfig.Hub.TopY + tall, 0) + (cf * V(0, 0, -11)) * V(1, 0, 1)
		F = sideOf(P, cf.LookVector)
	end
	if not F then
		return nil
	end
	local X, foot = F:Cross(UP), P - V(0, tall, 0) -- X = his right as he faces the lens
	local facing = CFrame.lookAt(Vector3.zero, F)
	local rest = root.CFrame:ToObjectSpace(head.CFrame)
	local hy, hs, k = rest.Position.Y, head.Size, math.clamp(head.Size.Y / 1.2, 0.7, 1.3) -- his head over his middle, its size, his size
	local s = (tall + hy) / 4.6
	local arm = char:FindFirstChild("RightLowerArm") or char:FindFirstChild("Right Arm")
	local wrist = if arm then arm.Size.X else 1
	local function at(x, y, z) -- from between his feet: to his right, up, toward the lens; a grown man's are 4.6 to the middle of his head
		return foot + X * (x * s) + V(0, y * s, 0) + F * (z * math.min(s, 1))
	end

	------------------------------------------------------------------------------------------------ the clock

	-- Reduced Motion leaves out what lives by moving: the cork's flight, the shaking, the floating
	local cuts = if calm then { { SIP, PEEK }, { BIG, LENGTH } } else { { 0, LENGTH } }
	local function filmAt(t) -- the film's second of a second of the story; nil = left out
		local sum = 0
		for i, c in cuts do
			if t < c[1] then
				return nil
			elseif t < c[2] or i == #cuts then
				return sum + t - c[1]
			end
			sum += c[2] - c[1]
		end
		return nil
	end
	local function storyAt(T)
		for i, c in cuts do
			local d = c[2] - c[1]
			if T < d or i == #cuts then
				return c[1] + T
			end
			T -= d
		end
		return T
	end
	local film = nil
	local function now()
		return storyAt(film.T)
	end

	------------------------------------------------------------------------------------------------ the set

	local kit = Instance.new("Folder")
	kit.Name, kit.Parent = "Potion", FlightFilm.Room()
	-- the bottle: every piece where it belongs from the middle of its foot, front to -Z
	local size, origin = 0.85 * k, src:GetPivot()
	local LIP, SEAT = 1.67 * size, 1.785 * size -- its mouth; the middle of the cork in it
	local pieces, bottle, corks, nectar = {}, {}, {}, nil
	local flask, glassLine = Instance.new("Model"), Instance.new("Highlight")
	flask.Name, flask.Parent = "Flask", kit
	glassLine.FillTransparency, glassLine.OutlineTransparency, glassLine.OutlineColor, glassLine.DepthMode, glassLine.Adornee, glassLine.Parent = 1, 0.25, RGB(226, 244, 255), Enum.HighlightDepthMode.Occluded, flask, kit
	for _, d in src:GetDescendants() do
		if d:IsA("BasePart") and d.Transparency < 1 then
			local p, r = still(d, kit), origin:ToObjectSpace(d.CFrame)
			p.Size = d.Size * size
			local e = { P = p, Rest = r.Rotation + r.Position * size, Side = if r.Position.X > 0 then 1 else -1, Wing = string.find(d.Name, "CorkWing") ~= nil }
			table.insert(if string.find(d.Name, "Cork") then corks else bottle, e)
			table.insert(pieces, p)
			if string.find(d.Name, "GlassGlow") then -- clear glass one can see: a breath of blue, a shine, and a light line round the whole bottle
				p.Color, p.Transparency, p.Reflectance = RGB(196, 226, 255), 0.62, 0.12
			elseif string.find(d.Name, "PotionGlow") then
				p.Color = RGB(255, 186, 40)
				nectar, e.Tall, e.Home = e, p.Size.Y, e.Rest
			end
			if not string.find(d.Name, "Cork") then
				p.Parent = flask
			end
		end
	end
	local spots = table.create(#pieces, AWAY)
	local place = {}
	for i, p in pieces do
		place[p] = i
	end
	local function putBottle(cf)
		for _, e in bottle do
			spots[place[e.P]] = if cf then cf * e.Rest else AWAY
		end
	end
	local function putCork(cf, flap) -- cf = its middle; flap = how far its wings are up, radians
		for _, e in corks do
			local at0 = AWAY
			if cf and e.Wing then
				local hinge = V(e.Side * 0.225, 1.89, 0) * size
				at0 = cf * CFrame.new(hinge - V(0, SEAT, 0)) * CFrame.Angles(0, 0, e.Side * flap) * CFrame.new(-hinge) * e.Rest
			elseif cf then
				at0 = cf * CFrame.new(0, -SEAT, 0) * e.Rest
			end
			spots[place[e.P]] = at0
		end
	end
	-- the clouds over him: they draw together after the first hiccup, and the third blows them to both sides
	local clouds, sky = {}, Instance.new("Model")
	sky.Name, sky.Parent = "PotionClouds", kit
	for i, c in if calm then {} else { { "T05", 0.85, -13, 36, -20 }, { "T07", 0.85, 13, 37, -21 }, { "T11", 0.9, -2, 43, -35 }, { "Puff1", 0.9, 1, 30, -9 }, { "T09", 0.8, -27, 34, -28 }, { "T10", 0.8, 27, 35, -27 },
		{ "Puff2", 1, -13, 29, 1 }, { "Puff2", 1, 14, 30, 2 } } do
		local p = FlightFilm.Cloud(c[1], c[2], AWAY, WHITE)
		if p then
			p.Parent = sky
			table.insert(clouds, { P = p, X = c[3], Y = c[4], Z = c[5], Way = if c[3] > 0 then 1 else -1, Turn = i * 1.3 })
		end
	end
	local cloudParts, cloudSpots = {}, {}
	for i, c in clouds do
		cloudParts[i], cloudSpots[i] = c.P, AWAY
	end
	-- the sun through the gap: behind him, so that his face stays his
	local post = Instance.new("Part")
	post.Name, post.Size, post.Transparency = "PotionSun", V(0.2, 0.2, 0.2), 1
	post.Anchored, post.CanCollide, post.CanQuery, post.CanTouch, post.CastShadow = true, false, false, false, false
	post.CFrame, post.Parent = CFrame.new(foot), kit
	local shafts = {}
	for i = -2, 2 do
		local a, b, beam = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
		a.Parent, b.Parent = post, post
		a.WorldPosition, b.WorldPosition = at(i * 3.6, 40, -17 + math.abs(i)), at(i * 2.6, 0.2, -2.4 - 0.7 * math.abs(i))
		beam.Attachment0, beam.Attachment1, beam.Texture = a, b, FXKit.T.godray or FXKit.T.beamSoft or ""
		beam.Color, beam.Transparency = ColorSequence.new(RGB(255, 246, 214), RGB(255, 214, 120)), NumberSequence.new(0.3, 0.72)
		beam.LightEmission, beam.LightInfluence, beam.FaceCamera, beam.Segments, beam.Enabled = 0.9, 0, true, 1, false
		beam.Parent = post
		table.insert(shafts, beam)
	end
	local lamp = Instance.new("PointLight")
	lamp.Color, lamp.Range, lamp.Brightness, lamp.Shadows = RGB(255, 222, 150), 15, 0, false
	local bulb = post:Clone()
	bulb:ClearAllChildren()
	bulb.Name, bulb.Parent, lamp.Parent = "PotionLamp", kit, bulb
	-- the gold: on his belly first, then on all of him
	local function gild(adornee)
		local h = Instance.new("Highlight")
		h.FillColor, h.FillTransparency, h.OutlineTransparency, h.DepthMode, h.Enabled = GOLD, 1, 1, Enum.HighlightDepthMode.Occluded, false
		h.Adornee, h.Parent = adornee, kit
		return h
	end
	local belly, sheen = gild(char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso")), gild(char)
	sheen.OutlineColor = RGB(255, 246, 204)
	local cheek = gild(head) -- his face is a picture on his skin: that much gold over it
	cheek.FillColor = RGB(240, 178, 52)
	local sparkle = post:Clone() -- glints that run over him
	sparkle:ClearAllChildren()
	sparkle.Name, sparkle.Size, sparkle.Parent = "PotionGlints", V(3.4, 5, 2) * k, kit
	local glints = FXKit.emitter(sparkle, { tex = FXKit.T.star4 or "", life = NumberRange.new(0.25, 0.5), size = FXKit.seq({ 0, 1.1, 0 }, 0.4), alpha = FXKit.fade(0, 0.1, 0.6), color = FXKit.cs(RGB(255, 252, 226)), speed = NumberRange.new(0), spin = NumberRange.new(-60, 60), zoff = 1.5,
		shape = Enum.ParticleEmitterShape.Box, rate = 13 * FXKit.DeviceScale })
	local haze = gild(sky) -- from the grass one sees only the clouds' dark blue undersides: it lifts them
	local function gold(h, much)
		h.Enabled, h.FillTransparency = much > 0.01, 1 - much
	end
	-- a colour laid over him is flat and pale: while the gold is on him he IS gold, all that he wears too, in metal that takes light and shade. His face stays drawn on it
	local plated, worn = nil, {}
	local LEAF = FXKit.tex("vfx_goldleaf") or ""
	local skin = ReplicatedStorage:FindFirstChild("Assets")
	skin = skin and skin:FindFirstChild("FilmSets")
	skin = skin and skin:FindFirstChild("GoldLeaf") -- what he wears takes the picture only as a surface: given as its texture it stayed white
	if skin then
		task.spawn(pcall, game:GetService("ContentProvider").PreloadAsync, game:GetService("ContentProvider"), { skin })
	end
	-- his face is drawn on his head's own picture, skin and all: a mask of the same mesh and picture, tinted, makes the skin gold and leaves the lines dark
	local mask = nil
	if head:IsA("MeshPart") and head.TextureID ~= "" then
		mask = Instance.new("Part")
		mask.Name, mask.Size, mask.Transparency, mask.Reflectance, mask.CFrame = "GoldFace", head.Size, 1, 0.08, head.CFrame
		mask.Anchored, mask.Massless, mask.CanCollide, mask.CanTouch, mask.CanQuery, mask.CastShadow = false, true, false, false, false, false
		local mesh = Instance.new("SpecialMesh")
		mesh.MeshType, mesh.MeshId, mesh.TextureId = Enum.MeshType.FileMesh, head.MeshId, head.TextureID
		mesh.Scale, mesh.VertexColor, mesh.Parent = head.Size / head.MeshSize, V(1, 0.7, 0.2), mask
		local weld = Instance.new("Weld")
		weld.Part0, weld.Part1, weld.Parent = head, mask, mask
		mask.Parent = kit
	end
	local function plate(on)
		if on == (plated ~= nil) then
			return
		elseif not on then
			for d, was in plated do
				for name, v in was do
					(d :: any)[name] = v
				end
			end
			for _, s in worn do
				s:Destroy()
			end
			table.clear(worn)
			plated = nil
			return
		end
		plated = {}
		local own = char:FindFirstChild("ConstellationWings")
		for _, d in char:GetDescendants() do
			if own and d:IsDescendantOf(own) then
				continue
			end
			local face = d.Name == "Head" or d.Parent and d.Parent.Name == "Head"
			if d:IsA("BasePart") and d.Transparency < 1 then
				plated[d] = { Color = d.Color, Material = d.Material, Reflectance = d.Reflectance }
				if d:IsA("MeshPart") and not face then
					plated[d].TextureID = d.TextureID
					if d.Parent:IsA("Accessory") then
						d.TextureID = ""
						if skin then
							table.insert(worn, d)
						end
					else
						d.TextureID = LEAF -- polished gold: bright bands, deep ones between them
					end
				end
				local hair, cloth = d.Parent:IsA("Accessory"), d:FindFirstChildWhichIsA("WrapLayer") ~= nil
				d.Color, d.Material, d.Reflectance = if cloth then RGB(202, 142, 34) elseif hair then RGB(230, 168, 54) else RGB(222, 162, 46), Enum.Material.Metal, 0.24 -- (deep: the light makes it bright, and only where it falls)
			elseif d:IsA("Clothing") or d:IsA("ShirtGraphic") or d:IsA("SurfaceAppearance") and not face then
				plated[d] = { Parent = d.Parent }
			elseif d:IsA("SpecialMesh") and not face then
				plated[d] = { TextureId = d.TextureId, VertexColor = d.VertexColor }
				d.TextureId, d.VertexColor = LEAF, V(1, 1, 1)
			end
		end
		for d, was in plated do
			if was.Parent then
				d.Parent = nil
			end
		end
		for i, d in worn do -- (their own surfaces are off by now)
			worn[i] = skin:Clone()
			worn[i].Parent = d
		end
	end
	-- his own wings once more, as giants: they do what his do, only larger, from the same place on his back
	local giants, wings = Instance.new("Model"), char:FindFirstChild("ConstellationWings")
	giants.Name, giants.Parent = "PotionWings", kit
	local big, real, bigSpots = {}, {}, {}
	for _, d in if wings then wings:GetDescendants() else {} do
		if d:IsA("BasePart") and d.Transparency < 1 then
			local p = still(d, giants)
			WingRig.Copy(p, d)
			p.Color = RGB(255, 206, 92)
			if p:IsA("MeshPart") then
				p.TextureID = "" -- a wing's own colours are in its picture
			end
			table.insert(big, p)
			table.insert(real, d)
			table.insert(bigSpots, AWAY)
		end
	end
	local shine = gild(giants)
	local wide = if wings then (if WingRig.Is(wings) then WingRig.Span(wings).Wide * wings:GetScale() else wings:GetExtentsSize().X) else 1
	local huge = if #big > 0 then math.clamp(26 / math.max(wide, 1), 1.3, 2.4) else 1
	local grown = 0 -- 0 = his own are to be seen
	local function putGiants(me, u)
		if u <= 0 and grown <= 0 then
			return
		end
		grown = u
		local much, back = 1 + (huge - 1) * u, V(0, 0.4, 0.55) * k
		for i, d in real do
			local r = root.CFrame:ToObjectSpace(d.CFrame)
			bigSpots[i] = if u > 0 then me * (r.Rotation + back + (r.Position - back) * much) else AWAY
			if u > 0 then
				big[i].Size = d.Size * much
				WingRig.Copy(big[i], d)
			end
			d.LocalTransparencyModifier = if u > 0 then 1 else 0
		end
		workspace:BulkMoveTo(big, bigSpots, Enum.BulkMoveMode.FireCFrameChanged)
	end

	------------------------------------------------------------------------------------------------ his way, the bottle's, the cork's

	local function height(t) -- how far his feet are off the grass
		if calm then
			return 0
		end
		local up = 1.25 * out((t - TWO) / 0.34) + 0.1 * math.sin(5 * (t - TWO)) * smooth((t - TWO) / 0.4)
		up += -0.35 * between(t, BIG, THREE, 0.24, 0.08) + 2.7 * out((t - THREE) / 0.8)
		if t >= DOWN then
			up = 1.5 * (1 - smooth((t - DOWN) / 0.36))
		end
		return up + 0.24 * (jerk(t - ONE) + jerk(t - LAST))
	end
	local function hero(t)
		return (if t >= HOME then P0 else P) + V(0, height(t), 0)
	end
	local mouth, eyeAt = V(0, -0.2 * hs.Y, -hs.Z / 2 - 0.1 * k), V(0.2 * k, 0.08 * hs.Y, -hs.Z / 2 - 0.1 * k)
	local function set(lip, up) -- the bottle with its mouth at `lip`; up = from its foot to its mouth
		up = up.Unit
		return CFrame.fromMatrix(lip - up * LIP, (V(1, 0, 0) - up * up.X).Unit, up)
	end
	local function hold(t, skull) -- the bottle in his root's space: before his chest, at his mouth, upside down, at his eye, at his side
		local turn, leave = smooth((t - PEEK + 0.12) / 0.2), smooth((t - ONE + 0.02) / 0.3)
		local cf = set(V(0, hy - k, -1.2 * k), V(0, 1, 0.08))
		cf = cf:Lerp(set(skull * mouth, skull:VectorToWorldSpace(V(0, -0.1, 1))), between(t, SIP + 0.08, GULP + 0.24, 0.3, 0.34))
		cf = cf:Lerp(set(V(0.95 * k, hy - 1.4 * k + 0.17 * math.sin(50 * t) * between(t, PEEK, EYE - 0.12, 0.1, 0.1), -1.5 * k), V(0.16, -1, 0)), turn)
		cf = cf:Lerp(set(skull * eyeAt, skull:VectorToWorldSpace(V(-0.34, -0.06, 0.93))), smooth((t - EYE + 0.14) / 0.2))
		cf = cf:Lerp(set(V(1.25 * k, hy - 0.5 * k, -1.45 * k), V(0.16, 1, -0.03)), leave) -- out beside him: free of his legs as he draws them up
		return CFrame.new(0, 0, -0.6 * k * (math.sin(math.pi * turn) + math.sin(math.pi * leave))) * cf -- it swings clear of his chest and his chin
	end
	local function twist(t) -- at his mouth and at his eye it is turned about its own axis: its wings stand over and under it and not in his cheeks
		return CFrame.Angles(0, math.rad(90) * between(t, SIP + 0.02, ONE + 0.02, 0.3, 0.3), 0)
	end
	local skull, held = rest, hold(0, rest) -- as the last frame's body left them
	local crown = hs.Y / 2 -- over the middle of his head: hair and hats too
	for _, d in char:GetDescendants() do
		if d.Name == "Handle" and d:IsA("BasePart") and d:FindFirstAncestorOfClass("Accessory") then
			local r = head.CFrame:PointToObjectSpace(d.Position)
			if (r * V(1, 0, 1)).Magnitude < 0.5 * k and r.Y > 0 then
				crown = math.clamp(r.Y + 0.35 * d.Size.Y, crown, 1.3 * k)
			end
		end
	end
	local seat = CFrame.new(P) * facing * held * V(0, SEAT, 0)
	local function corkAt(t) -- its middle in the world, and how far its wings are up
		local flap = math.rad(18) + math.rad(48) * math.sin(62 * t)
		if t < POP then
			local w = math.rad(7) * smooth(t / POP)
			return CFrame.new(P) * facing * held * CFrame.new(0, SEAT + 0.03 * math.abs(math.sin(40 * t)), 0) * CFrame.Angles(w * math.sin(47 * t), 0, w * math.sin(39 * t)), math.rad(-40)
		elseif t < DOWN then
			local x = t - POP
			local p = seat + V(0, 1.3 * out(x / 0.15) + 4.3 * smooth(x / 0.9) + 0.1 * math.sin(26 * x), 0) + X * (0.9 * smooth((x - 0.1) / 0.6)) + F * (1.9 * smooth((x - 0.05) / 0.8))
			return CFrame.new(p) * facing * CFrame.Angles(0.2 * math.sin(9 * x), 1.4 * x, 0.25 * math.sin(11 * x)), flap
		end
		local top = CFrame.new(hero(t)) * facing * skull * V(0, crown + 0.17 * size, 0)
		local u = smooth((t - DOWN) / 0.72)
		local gone = out((t - LAST) / 0.7)
		local p = top + (X * (2.4 * math.cos(4 * u)) + F * (1.9 * math.sin(4 * u))) * (1 - u) + V(0, 2 * (1 - u) + 5.5 * gone, 0) + X * (-1.6 * gone) + F * (1.6 * gone)
		return CFrame.new(p) * facing * CFrame.Angles(0, 6 * (1 - u) + 5 * gone, 0.2 * math.sin(20 * t) * (1 - u + gone)), if u >= 1 and gone <= 0 then math.rad(-46) else flap
	end

	------------------------------------------------------------------------------------------------ the lens

	local function headAt()
		return CFrame.new(hero(now())) * facing * skull.Position
	end
	local function corkEye()
		local t = now()
		return corkAt(t).Position + X * (0.75 * k) + F * (1.45 * k) + V(0, (0.1 + 1.2 * smooth((t - POP) / 0.8)) * k, 0)
	end
	local function corkLook()
		return corkAt(now()).Position:Lerp(headAt(), 0.3 + 0.15 * smooth((now() - POP) / 0.6))
	end
	local function gulpLook() -- the bottle over his face, then before his chest
		return at(0, 4.65 - (if calm then 0.2 else 0.75 * smooth((now() - GULP - 0.2) / 0.4)), 0.85)
	end
	local function lowLook()
		return hero(now()) + V(0, -1.7 + 1.5 * smooth((now() - TWO) / 0.8), 0) * s
	end
	local function bigLook()
		return hero(now()) + V(0, 0.2 * s, 0) -- in the upper half: the words stand under his feet
	end
	local function handsLook() -- his hands, then all of him up to the cork on his head
		return CFrame.new(hero(now())) * facing * V(0, hy + (-0.5 + 0.8 * smooth((now() - DOWN - 0.3) / 0.45)) * k, -0.4)
	end
	local eye = P0 + V(0, 1.5, 0) -- what the player's camera turns round: the last picture starts where that is, only lower
	local back = V(-view.LookVector.X, math.max(-view.LookVector.Y, 0), -view.LookVector.Z).Unit
	local far = math.clamp((view.Position - eye).Magnitude, 10, 18)
	local wall = workspace:Raycast(eye, back * far, rays)
	local low = eye + back * (if wall then math.max(wall.Distance - 0.5, 1) else far)
	low += V(0, math.max(P0.Y - tall + 1.2 - low.Y, -1.6), 0)
	local function homeLook()
		local t = now()
		return (hero(t) + V(0, 1, 0)):Lerp(view.Position + view.LookVector * 12, smooth((t - HOME + 0.1) / (LENGTH - HOME)))
	end
	local shots = {}
	local function shot(t, d)
		d.At = filmAt(t)
		if d.At then
			table.insert(shots, d)
		end
	end
	shot(0, { Cam = corkEye, Look = corkLook, Mm = { 27, 27 }, Hand = 0.2, Ease = "Linear" })
	shot(SIP, { Cam = { at(-5, 4.75, 2.9), at(-4.4, 4.65, 2.6) }, Look = gulpLook, Mm = { 34, 36 }, Hand = 0.2 })
	shot(PEEK, { Cam = { at(-1.7, 4.55, 6.9), at(-0.9, 4.5, 5.5) }, Look = headAt, Mm = { 42, 56 }, Hand = 0.25 })
	shot(LOW, { Cam = { at(1.6, 0.5, 5.1), at(1.1, 0.42, 4.5) }, Look = lowLook, Mm = { 22, 24 }, Roll = { 4, -3 }, Hand = 0.3 })
	shot(BIG, { Cam = { at(-2.6, 1.4, 9), at(-1.7, 0.9, 11.6) }, Look = bigLook, Mm = { 26, 20 }, Roll = { 3, 0 }, Hand = 0.3, Ease = "Out" })
	shot(DOWN, { Cam = { at(1.1, 4, 6.4), at(0.6, 4.8, 6.9) }, Look = handsLook, Mm = { 40, 33 }, Hand = 0.2 })
	shot(HOME, { Cam = { low, view.Position }, Look = homeLook, Mm = { 24, lens }, Ease = "InOut" })

	------------------------------------------------------------------------------------------------ light, effects, words, sound

	local function light(values, seconds) -- the hub's own light with these changes
		local t = table.clone(FlightFilm.Get("CorridorVFXClient").HubLight() or {})
		t.ExposureCompensation = 0
		for name, v in values do
			t[name] = v
		end
		FlightFilm.Light(t, seconds)
	end
	local T, R, seq, fade = FXKit.T, FXKit.recipe, FXKit.seq, FXKit.fade
	local none = Vector2.zero
	FlightFilm.Fx("PotionStar", FXKit.layers( -- with the star out of his mouth (the holder's front)
		if T.twinkle then { n = 4, spec = { tex = T.twinkle, book = "loop", color = FXKit.cs(RGB(255, 226, 130)), life = NumberRange.new(0.4, 0.8), size = seq({ 0.25, 0.5, 0.1 }, 0.3), alpha = fade(0, 0.1, 0.6),
			speed = NumberRange.new(2, 7), drag = 2, spread = Vector2.new(24, 24), dir = Enum.NormalId.Front } } else nil))
	FlightFilm.Fx("PotionPop", FXKit.layers(R.smoke(3, 0.9), R.twinkles(5)))
	FlightFilm.Fx("PotionTwinkle", FXKit.layers(R.twinkles(4)))
	FlightFilm.Fx("PotionBurst", FXKit.layers(R.embers(24, 44), R.twinkles(12),
		if T.feather then { n = 9, spec = { tex = T.feather, light = 0.2, influence = 0.5, color = FXKit.cs(RGB(255, 236, 178)), life = NumberRange.new(1.3, 2.1), size = seq({ 1, 0.9, 0.5 }, 0.3), alpha = fade(0, 0.05, 0.75),
			speed = NumberRange.new(14, 30), drag = 2.2, accel = V(0, -5, 0), spin = NumberRange.new(-200, 200) } } else nil))
	local fall = FlightFilm.Fx("PotionFall", FXKit.layers( -- gold drifting down in the light
		if T.star4 then { n = 34, spec = { tex = T.star4, color = FXKit.cs(RGB(255, 240, 190), GOLD), life = NumberRange.new(1.4, 2.6), size = seq({ 0.2, 0.75, 0.1 }, 0.4), alpha = fade(0, 0.15, 0.7), speed = NumberRange.new(3, 9),
			spread = Vector2.new(14, 14), dir = Enum.NormalId.Bottom, shape = Enum.ParticleEmitterShape.Box, spin = NumberRange.new(-90, 90) } } else nil))
	fall.part.Size = V(17, 9, 9)
	FlightFilm.GroundRing("PotionDust", 4, true)
	local fluff = FlightFilm.Cloud("Puff1", 1, AWAY, RGB(255, 214, 104)) -- the last hiccup's cloud
	local fluffSize, puff = fluff and fluff.Size / fluff.Size.X, nil
	local glint = fluff and gild(fluff) -- gold over the clouds' blue shade alone is khaki
	if fluff then
		fluff.Parent = kit
	end
	local function mouthAt(t)
		return CFrame.new(hero(t)) * facing * skull * mouth
	end
	-- stars of solid gold: the first is the hiccup's, the others fly apart round him at the third
	local stars, spit = {}, nil
	for i = 1, if calm then 0 elseif FXKit.DeviceScale < 1 then 6 else 9 do
		local p = FlightFilm.Cloud("Star", 1, AWAY, RGB(255, 244, 214))
		if p then
			p.Reflectance, p.Parent = 0.1, kit
			stars[i] = { P = p, Size = p.Size / p.Size.X, A = 2.399 * i, Fast = 8 + 2.3 * (i % 4), Big = (1.4 + 0.45 * (i % 3)) * k, I = i }
		end
	end
	local tail = if stars[1] and T.twinkle then FXKit.emitter(stars[1].P, { tex = T.twinkle, book = "loop", color = FXKit.cs(RGB(255, 240, 190), GOLD), life = NumberRange.new(0.3, 0.6), size = seq({ 0.14, 0.24, 0 }, 0.3), alpha = fade(0, 0.05, 0.5), speed = NumberRange.new(0.2, 0.8), rate = 26 * FXKit.DeviceScale }) else nil
	local function flyStars(t)
		for _, q in stars do
			local first = q.I == 1
			local x = t - (if first then ONE else THREE + 0.02)
			local on = x > 0 and x < (if first then 0.68 else 1.7) and (not first or spit ~= nil)
			q.P.Transparency = if on then 0 else 1
			if on and first then -- past his cheek and out of the picture beside the lens
				local u = x / 0.62
				local p = spit:Lerp(cam.CFrame * V(2.1, -0.62, -2.9), u) + V(0, 0.1 * math.sin(math.pi * u), 0)
				q.P.Size = q.Size * ((0.14 + 0.4 * out(u)) * k)
				q.P.CFrame = CFrame.lookAt(p, cam.CFrame.Position) * CFrame.Angles(0.3, 0.9 * math.sin(7 * x), -9 * x)
			elseif on then
				local r = 2.2 + q.Fast * out(x / 1.1)
				local p = hero(THREE) + X * (r * 1.25 * math.cos(q.A)) + V(0, 0.6 + r * 0.8 * math.sin(q.A) + 2 * x - 5 * x * x, 0) - F * (1.2 + 0.5 * (q.I % 3))
				q.P.Size = q.Size * (q.Big * math.min(8 * x, 1) * (1 - smooth((x - 1.2) / 0.5)) + 0.02)
				q.P.CFrame = CFrame.lookAt(p, cam.CFrame.Position) * CFrame.Angles(0.5 * math.sin(4 * x + q.I), 2.4 * x + q.I, 3 * x * (if q.I % 2 == 0 then 1 else -1))
			end
		end
		if tail then
			tail.Enabled = t > ONE and t < ONE + 0.6
		end
	end

	local gui = nil
	local function words() -- in the letters of the homecoming's money
		gui = UITheme.screenGui(lp:FindFirstChildOfClass("PlayerGui"), "PotionWords", 60)
		local l = UITheme.label(gui, { Name = "Luck", Text = "x" .. LuckMath.WholeOneIn(EventsConfig.Frost.LuckMult) .. " LUCK", Size = UDim2.fromScale(0.66, 0.18), Position = UDim2.fromScale(0.5, 0.79), ZIndex = 5, Stroke = 0.14 })
		l:SetAttribute("SculptPaint", "gold")
		l:SetAttribute("SculptGlint", true)
		UITheme.pop(l, if calm then 1 else 1.9, 0.3)
	end

	local power = 0 -- the last beat, still on him as light
	local cues = {}
	local function cue(t, c)
		c.At = filmAt(math.max(t, 0))
		if c.At then
			table.insert(cues, c)
		end
	end
	local function hiccup(t, pitch, beat)
		cue(t - 0.11, { Sfx = "Hiccup", Opts = { Pitch = pitch } }) -- its peak comes 0.11 s in
		cue(t, { Do = beat })
	end
	cue(0, { Sfx = "CorkSqueak" })
	cue(POP, { Sfx = "CorkPop", Do = function()
		FlightFilm.Emit("PotionPop", CFrame.new(seat), GOLD, 1)
	end })
	cue(POP + 0.05, { Sfx = "FeatherFlutter" })
	cue(GULP, { Sfx = "Gulp" })
	for i = 0, 2 do
		cue(PEEK + 0.06 + 0.11 * i, { Sfx = "GlassTap", Opts = { Volume = 0.35, Pitch = 1.3 + 0.1 * i } })
	end
	hiccup(ONE, 1, function()
		local m = mouthAt(ONE)
		spit = m
		FlightFilm.Emit("PotionStar", CFrame.lookAt(m, cam.CFrame * V(2.1, 0, 0)), nil, 1)
		State.PlaySfx("StarPing", { Volume = 0.6 })
		power = 0.7
	end)
	cue(ONE + 0.2, { Do = function() light({ Brightness = 1.5, OutdoorAmbient = RGB(118, 126, 158), Ambient = RGB(92, 98, 124) }, 1) end })
	hiccup(TWO, 1.08, function()
		FlightFilm.Emit("PotionDust", CFrame.lookAt(foot, foot - F) + V(0, 0.4, 0), nil, 0.8)
		State.PlaySfx("MoonBoing", { Volume = 0.55 })
		power = 1.1
	end)
	cue(math.max(BIG, THREE - 0.5), { Sfx = "WingUnfurl", Opts = { Land = math.min(0.5, THREE - BIG) } })
	hiccup(THREE, 1.18, function()
		local p = hero(THREE)
		State.GodLit = true
		power = 2.4
		FlightFilm.Emit("PotionBurst", CFrame.new(p), GOLD, 1)
		FlightFilm.Lines(0.5, RGB(255, 236, 180))
		light({ Brightness = 2.7, OutdoorAmbient = RGB(142, 122, 100), Ambient = RGB(104, 88, 76) }, 0.2)
		State.PlaySfx("ChoirSwell")
		State.PlaySfx("HitMagic", { Volume = 0.6 })
		words()
	end)
	cue(THREE, { Shake = { 1, 0.4 }, Sfx = "SparkleRise" })
	cue(THREE + 0.12, { Do = function() FlightFilm.Emit("PotionFall", CFrame.new(at(0, 14, -1)), nil, 1) end })
	cue(DOWN + 0.1, { Do = function() FlightFilm.Day(0, 1) end })
	cue(DOWN - 0.26, { Do = function()
		local l = gui and gui:FindFirstChild("Luck")
		if l then
			TweenService:Create(l, TweenInfo.new(0.26, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = UDim2.fromScale(0.5, 1.2) }):Play()
		end
	end })
	cue(DOWN + 0.05, { Sfx = "FeatherFlutter", Opts = { Volume = 0.4, Pitch = 1.3 } })
	cue(DOWN + 0.3, { Sfx = "MoonStep", Opts = { Volume = 0.5 } })
	cue(DOWN + 0.34, { Sfx = "GlideShimmer", Opts = { Volume = 0.6 } })
	local palms = { V(-0.62, hy - 1.3 * k, -1.2 * k), V(0.62, hy - 1.3 * k, -1.2 * k) }
	for i, p in palms do
		cue(DOWN + 0.22 + 0.14 * i, { Do = function() FlightFilm.Emit("PotionTwinkle", CFrame.new(P) * facing * CFrame.new(p), GOLD, 1) end })
	end
	cue(GRIN, { Sfx = "BoyGiggle" })
	hiccup(LAST, 1.05, function()
		puff = mouthAt(LAST)
		State.PlaySfx("BreathPuff", { Volume = 0.5 })
		State.PlaySfx("FeatherFlutter", { Volume = 0.4, Pitch = 1.3 })
		FlightFilm.Emit("PotionTwinkle", CFrame.new(mouthAt(LAST)), GOLD, 1)
		power = 0.7
	end)

	-- out of the way: whoever else stands close by, with their pets
	local away = { Parts = {}, Fx = {} }
	for _, c in others do
		local r = c:FindFirstChild("HumanoidRootPart")
		if r and (r.Position - P).Magnitude < 17 then
			FlightFilm.Cover(away, c)
		end
	end
	local vis = workspace:FindFirstChild("PetVisuals")
	for _, m in if vis and vis:FindFirstChild("Followers") then vis.Followers:GetChildren() else {} do
		if m:IsA("Model") and (m:GetPivot().Position - P).Magnitude < 17 then
			FlightFilm.Cover(away, m)
		end
	end

	------------------------------------------------------------------------------------------------ frame by frame

	local function put(cf) -- the film moves him, not the engine
		hum.PlatformStand = true
		root.CFrame = cf
		root.AssemblyLinearVelocity, root.AssemblyAngularVelocity = Vector3.zero, Vector3.zero
	end
	local function finish(why)
		plate(false)
		if mask then
			head.LocalTransparencyModifier = 0
		end
		kit:Destroy()
		if gui then
			gui:Destroy()
		end
		for _, d in real do
			d.LocalTransparencyModifier = 0
		end
		FlightFilm.Hide(away, false)
		ProximityPromptService.Enabled = true
		State.CineWings, State.GodLit = nil, nil
		if root.Parent and hum.Parent and hum.Health > 0 then
			put(CFrame.new(P0) * facing)
			hum.PlatformStand = false
			hum:ChangeState(Enum.HumanoidStateType.GettingUp)
		end
		if why and o.Done then
			o.Done(why)
		end
	end
	local gaze = nil
	local function watch(rig, at0, quick)
		local i = table.find(rig.kinds, "Neck")
		if i then
			local chest = CFrame.new(hero(now())) * facing * limb(rig, TRUNK)
			local d = chest:VectorToObjectSpace((at0 - chest * V(0, 1.4, 0)).Unit)
			local want = V(math.clamp(math.atan2(d.Y, math.max(-d.Z, 0.05)), -0.8, 1.05), math.asin(math.clamp(-d.X, -0.9, 0.9)), 0)
			gaze = if gaze then gaze:Lerp(want, 1 - math.exp(-quick)) else want
			rig.motors[i].Transform = rig.qi[i] * CFrame.Angles(gaze.X, gaze.Y, 0) * rig.q[i]
		end
	end
	local function lookPoint(t, me)
		if t < SIP then
			return corkAt(t).Position
		elseif t < ONE then
			return if t < GULP + 0.3 then P + F * 20 + V(0, hy, 0) else me * held.Position
		elseif t < LOW then
			return cam.CFrame * V(1.2, 0.6, 0) -- after the star
		elseif t < THREE then
			return me * V(0.1, if t < BIG then -3 else -1.2, -1.3) -- where has the grass gone; what is that in his belly
		elseif t < DOWN + 0.1 then
			return cam.CFrame.Position
		elseif t < GRIN - 0.05 then
			return me * palms[if t < DOWN + 0.38 then 1 else 2]
		elseif t > LAST - 0.12 and t < HOME then
			return me * V(-2, hy, -2.2) -- the last hiccup goes past us
		end
		return cam.CFrame.Position
	end

	ProximityPromptService.Enabled = false
	film = FlightFilm.Play({
		Name = "Potion", Mode = "Default", Hold = true, NoSigns = true, Alone = true, Busy = "Potion",
		Skip = filmAt(LENGTH) - 0.02,
		Film = { Length = filmAt(LENGTH), Shots = shots, Cues = cues, Slow = { { At = filmAt(THREE) + 0.12, Speed = 0.3, For = 0.95, In = 0.05, Out = 0.3 } } },
		Step = function(f, dt)
			local t = storyAt(f.T)
			local me = CFrame.new(hero(t)) * facing
			-- the wings first: they are measured where he was
			local spread = if t < THREE or t >= HOME then 0 else out((t - THREE) / 0.3) * (1 - smooth((t - DOWN - 0.05) / 0.4))
			putGiants(me, spread)
			put(me)
			State.CineWings = if t < TWO - 0.05 then nil elseif t < BIG then "hover" elseif t < THREE then "charge" elseif t < DOWN + 0.2 then "flare" else nil
			FlightFilm.Hide(away, t < HOME)
			putBottle(if t < THREE + 0.02 then me * held * twist(t) else nil)
			if nectar then -- it goes down by a third with his gulp, and what is left still glows
				local full, whole = 1 - 0.36 * smooth((t - SIP - 0.35) / 0.6), nectar.Tall
				nectar.P.Size = V(nectar.P.Size.X, whole * full, nectar.P.Size.Z)
				nectar.Rest = CFrame.new(nectar.Home.Position - V(0, whole * (1 - full) / 2, 0)) * nectar.Home.Rotation
			end
			if t < SIP or t >= DOWN and not calm then
				putCork(corkAt(t))
			else
				putCork(nil)
			end
			workspace:BulkMoveTo(pieces, spots, Enum.BulkMoveMode.FireCFrameChanged)
			if #clouds > 0 then
				local near, gone = smooth((t - ONE + 0.1) / 1), out((t - THREE - 0.03) / 1.1)
				local tint = RGB(178, 188, 222):Lerp(RGB(255, 238, 200), gone)
				haze.FillColor = RGB(214, 220, 240):Lerp(RGB(255, 240, 208), gone)
				gold(haze, 0.55 * near)
				for i, c in clouds do
					cloudSpots[i] = if near > 0 and t < HOME then CFrame.new(at(c.X + c.Way * (34 * (1 - near) + 30 * gone), c.Y + 7 * gone, c.Z)) * CFrame.Angles(0, c.Turn + 0.3 * gone * c.Way, 0) else AWAY
					c.P.Color = tint
				end
				workspace:BulkMoveTo(cloudParts, cloudSpots, Enum.BulkMoveMode.FireCFrameChanged)
			end
			local sun = between(t, THREE + 0.02, DOWN + 0.1, 0.4, 0.5)
			for i, b in shafts do
				b.Enabled = sun > 0.01
				b.Width0, b.Width1 = 3.4 * sun, (5.5 + i % 2 * 2.5) * sun
			end
			power = math.max(0, power - dt * f.Speed * 2.2)
			lamp.Brightness = (0.35 + 2.2 * power + 1.1 * sun) * (if t > THREE + 0.1 and t < GRIN + 0.35 then 0.45 else 1) -- (gold burns out in it)
			local aside = if t > THREE + 0.1 and t < GRIN then 1 else 0 -- on the gold the light comes from one side: a bright half, a dark one, folds
			bulb.CFrame = me * CFrame.new(3.6 * aside, hy * 0.7 + 1.6 * aside, -4 + 1.2 * aside)
			local all = between(t, THREE + 0.1, GRIN, 0.24, 0.7)
			gold(belly, 0.85 * between(t, BIG + 0.12, THREE + 0.12, 0.2, 0.16))
			local flash = math.max(1 - math.abs(t - THREE - 0.14) / 0.1, 1 - math.abs(t - GRIN - 0.35) / 0.35, 0) -- the gold comes and goes under a glare
			plate(t > THREE + 0.14 and t < GRIN + 0.35)
			gold(sheen, 0.85 * flash)
			sheen.Enabled = all > 0.01 or flash > 0
			local golden = t > THREE + 0.14 and t < GRIN + 0.35
			gold(cheek, if golden and not mask then 0.62 else 0)
			if mask then
				mask.Transparency, head.LocalTransparencyModifier = if golden then 0 else 1, if golden then 1 else 0
			end
			sheen.OutlineTransparency = 1 - 0.9 * all
			glints.Enabled = all > 0.5
			sparkle.CFrame = me * CFrame.new(0, 0.2, 0)
			flyStars(t)
			gold(shine, if spread > 0 then 0.2 else 0)
			if fluff then
				local x = t - LAST
				local much = 1.1 * k * out(x / 0.3) + 0.4 * math.max(x, 0)
				fluff.Size = fluffSize * math.max(much, 0.05)
				fluff.CFrame = if puff then CFrame.new(puff + (F * 0.66 - X * 0.75) * (0.5 + 2 * out(x / 0.7)) * k + V(0, 0.1 + 0.9 * x, 0)) * facing * CFrame.Angles(0, 0.8 * x, 0) else AWAY
				fluff.Transparency = smooth((x - 0.5) / 0.3)
				gold(glint, if puff then 0.6 * (1 - fluff.Transparency) else 0)
			end
		end,
		Body = function(f, dt, rig)
			local t = storyAt(f.T)
			local me = CFrame.new(hero(t)) * facing
			local function go(name, w)
				if w > 0 then
					BodyPose.Apply(rig, BodyPose.Get(name, rig), math.min(w, 1))
				end
			end
			go("stand", 1)
			go("potionTip", between(t, POP + 0.1, SIP, 0.3, 0.2))
			go("potionDrink", between(t, SIP + 0.08, GULP + 0.2, 0.3, 0.35))
			go("potionAsk", between(t, PEEK - 0.1, ONE, 0.2, 0.08))
			if not calm then
				go("potionLift", between(t, TWO, BIG, 0.16, 0.2))
				go("potionSwell", between(t, BIG, THREE, 0.2, 0.05))
			end
			go("potionPower", between(t, THREE, DOWN - 0.02, 0.09, 0.02))
			go("potionTouch", between(t, DOWN, DOWN + 0.42, 0.02, 0.26))
			local h = math.max(jerk(t - ONE), jerk(t - TWO), jerk(t - THREE), jerk(t - LAST))
			local laugh = math.sin(38 * (t - GRIN)) * between(t, GRIN, LAST - 0.12, 0.05, 0.1)
			turnMore(rig, "Waist", math.rad(15 * h + 3.5 * laugh))
			watch(rig, lookPoint(t, me), dt * 13)
			turnMore(rig, "Neck", math.rad(18 * h + 22 * between(t, SIP + 0.12, GULP + 0.2, 0.3, 0.3)))
			if height(t) < 0.05 then
				BodyPose.Ground(rig)
			end
			skull = limb(rig, SKULL)
			held = hold(t, skull)
			-- his hands: beside the glass, so that its neck and the cork stay free (at his mouth nearer to the neck, his arm is no longer; at his eye under the belly);
			-- the left one on his hip from the gulp on, then on his rumbling belly; both held out before him; on his hips
			local wide, under = 0.56 * size + 0.3 * wrist, between(t, EYE - 0.14, ONE, 0.2, 0.25)
			local drinks = between(t, SIP + 0.08, GULP + 0.24, 0.3, 0.34)
			local behind = smooth((t - ONE + 0.02) / 0.3) -- then his palm holds it from behind, and one sees the glass before his hand
			local grip = V(wide * (1 - 0.45 * drinks) * (1 - 0.8 * behind), (0.47 + 0.34 * drinks - 0.1 * behind) * size, wide * (0.8 * drinks + 0.95 * behind)) -- (as he drinks it lies under the belly of the glass)
			local hip = V(0.98 * k, hy - 2.25 * k, -0.05)
			grasp(rig, "R", held * grip:Lerp(V(0, 0.7 * size, 0), under), wide * under, if t < THREE then 1 else 0)
			grasp(rig, "L", if t < SIP then held * (grip * V(-1, 1, 1)) else hip * V(-1, 1, 1), 0, if t < TWO then 1 else 0)
			grasp(rig, "L", V(-0.2, hy - 1.95 * k, -0.7 * k), 0, between(t, BIG, THREE, 0.18, 0.04))
			local show, proud = smooth((t - DOWN - 0.08) / 0.2), smooth((t - GRIN) / 0.26)
			grasp(rig, "L", palms[1]:Lerp(hip * V(-1, 1, 1), proud), 0, show)
			grasp(rig, "R", palms[2]:Lerp(hip, proud), 0, show)
		end,
		Done = finish,
	})
	if not film then
		finish()
		return nil
	end
	return film
end

return PotionFilm
