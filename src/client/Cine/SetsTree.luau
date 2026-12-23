--!nocheck
-- Cine/SetsTree (2026-12-22, docs/FILM_PLAN.md row 13): a level is bought on the Sky Tree. The window's own world, built: on an
-- island over the cloud sea a golden heart 44 studs tall beats, five rope boughs sweep out of it like the bones of a pair of
-- wings, each with the medal of its upgrade, and behind them stand the window's wings, 700 to 1260 studs wide. He lays the
-- upgrade's light into the heart; it beats once and throws him down the path; the lens rides the light along the bought upgrade's
-- bough to its medal; from there it leaps into the wings.
--   A group's first level: they throw themselves open and grow (UI/SkyTreeWings).
--   A next look, at every seventh of the levels: they swing forward and close round the island, him and the lens; they glow, and
-- everything holds its breath; then they fly open as the next look, and the world outside is another one: that
-- look's own sky, light, weather and floating landmarks. The blast carries him and the lens out over the cloud sea, where his own
-- wings catch him.
--   Data: Key (the ladder), Level, From and To (the levels owned before and after, as shares of all there are: what the wings show)
--   Short: the heart, the bough, the wings and the last picture, about 3 s: a group's first level right after another of these films
-- Its way in is its own (Enter): his hand on the rune of the hub's tree, and the lens goes into it. So is its way out (Leave):
-- none, the window opens on the last picture with the wings already in their new state. UI/SkyTreeScreen asks with Tree.Buy.
-- The models: tools/art/film_sets_tree.py. The lens stands on the +Z side; he looks to -Z, at the heart.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config")
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local Client = script.Parent.Parent
local BodyPose = require(Client:WaitForChild("Flight"):WaitForChild("BodyPose"))
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit"))
local Wings = require(Client:WaitForChild("UI"):WaitForChild("SkyTreeWings"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local Tree = { Slot = "Tree" }

local R, TX = FXKit.recipe, FXKit.T
local V, CF, rgb = Vector3.new, CFrame.new, Color3.fromRGB
local smooth, span = Sets.Smooth, Sets.Span
local UP, WHITE, BLACK, GOLD, EMBER = Vector3.yAxis, Color3.new(1, 1, 1), Color3.new(), rgb(255, 206, 92), rgb(104, 50, 12)

local UNIT, HUB, BACK, BIG = 13, V(0, 31, 0), -46, 1.8 -- studs a unit of the window; the window's heart; how far behind it the wings stand, and how much bigger than there: they are the farther ones
local HALF, SIDE = 25, 60 -- units: half the wings' room as the rig counts it, and the side of the panels they hang on
local TOUCH, STAND, LAST = V(0.2, 8.8, 2.9), V(-0.75, 4, 4.8), V(0, 0, 92) -- where his hand meets the heart, where he stands then, and where the beat throws him

local TONES = { -- an upgrade's colour, as in the window (UI/SkyTreeScreen): light, full, deep
	Space = { rgb(150, 255, 236), rgb(10, 164, 158), rgb(2, 78, 86) },
	Income = { rgb(165, 255, 150), rgb(36, 184, 70), rgb(12, 88, 34) },
	Training = { rgb(150, 240, 255), rgb(24, 146, 238), rgb(6, 60, 146) },
	Luck = { rgb(238, 210, 255), rgb(152, 86, 250), rgb(52, 12, 118) },
	Bag = { rgb(255, 210, 234), rgb(246, 62, 152), rgb(116, 8, 72) },
}
-- the boughs' middle lines from the heart to the place their medal hangs at (tools/art/film_sets_tree.py prints them), and the group
local BOUGHS = {
	Space = { "Pens", { -15.6, 38.8, -8, -23.2, 42.2, -4.2, -31.7, 43, -1.4, -40.5, 41.7, 0.7, -49.2, 39.9, 2.2, -58, 37.7, 3.6, -66.7, 35.6, 5.2, -75.5, 35.1, 7.2, -83.9, 37.4, 9.5, -91.4, 41.9, 12, -97.8, 47.8, 14.7 } },
	Income = { "Pens", { -15.6, 38.8, -10.7, -27.9, 47.2, -6.2, -38.1, 58.7, -3.7, -44.9, 72.3, -0.7, -49.3, 86.9, 2.9, -52.6, 101.5, 7.3, -55.7, 116.1, 11.8, -59.6, 130.6, 15.8, -65.4, 144.7, 19, -73.8, 157.7, 21.1, -84.6, 168.9, 22.5 } },
	Training = { "Wings", { 0, 44, -20, -0.5, 58.3, -15.3, -2.2, 72.4, -10.1, -2.8, 86.7, -5.6, 2.1, 100.4, -2.4, 10.6, 112.3, 1.6, 16.6, 125.8, 3.4, 16.6, 140.7, 2.5, 10.1, 153.8, -0.7, -0.9, 163.2, -4.4, -11.1, 173.8, -1.5 } },
	Luck = { "Pets", { 15.6, 38.8, -8.8, 26.9, 46.5, -1.4, 36.8, 57.7, 2.7, 43.4, 71.7, 4.4, 47.5, 86.8, 4.5, 50.8, 102, 4.5, 54.4, 117.1, 5.9, 59.3, 131.6, 9.1, 66.4, 144.5, 14, 75.8, 155.5, 19.8, 87, 164.8, 25.5 } },
	Bag = { "Pets", { 15.6, 38.8, -12.4, 24.9, 43.2, -5.4, 35.6, 44.9, 0.8, 46.9, 43.9, 6, 58.5, 41.6, 9.9, 70.4, 38.9, 12.6, 82.3, 35.9, 14.4, 94.5, 33.3, 15.7, 106.8, 33.6, 17.2, 118.4, 37.7, 19.2, 128.6, 44.4, 21.7 } },
}

-- the world of each look of the wings: Sky (a section's), the light, the colour of its clouds, of its air, of the lens, how dark the
-- sky goes behind the wings, the light on the meadow, and the colour its wings glow in when they are closed (a tint: near their own)
local function world(sky, clock, bright, expose, amb, out, air, density, cloud, tint, dusk, ground, heat)
	return { Sky = sky, Cloud = cloud, Tint = tint, Dusk = dusk, Ground = ground, Heat = heat, Light = { ClockTime = clock, Brightness = bright, ExposureCompensation = expose, FogEnd = 9000, Ambient = amb, OutdoorAmbient = out,
		AtmosphereDensity = density, AtmosphereColor = air, AtmosphereDecay = air:Lerp(amb, 0.55) } }
end
local WORLDS = {
	world(1, 9.4, 1.7, -0.1, rgb(100, 98, 124), rgb(126, 122, 144), rgb(255, 238, 212), 0.22, rgb(255, 248, 236), rgb(255, 248, 234), rgb(16, 84, 214), rgb(206, 210, 214), rgb(70, 205, 255)), -- morning
	world(2, 14.4, 1.8, -0.04, rgb(116, 98, 136), rgb(146, 124, 164), rgb(255, 222, 242), 0.22, rgb(255, 228, 246), rgb(255, 244, 250), rgb(86, 40, 168), rgb(255, 236, 255), rgb(255, 112, 192)), -- the rainbow's pastels
	world(4, 15, 1.2, 0, rgb(72, 74, 130), rgb(88, 90, 152), rgb(132, 140, 220), 0.24, rgb(150, 158, 228), rgb(230, 234, 255), rgb(22, 14, 84), rgb(180, 174, 255), rgb(160, 104, 255)), -- night, the northern lights
	world(3, 15.6, 1.25, 0, rgb(70, 80, 112), rgb(86, 98, 134), rgb(112, 128, 176), 0.28, rgb(122, 138, 188), rgb(224, 236, 255), rgb(12, 18, 58), rgb(170, 188, 220), rgb(40, 168, 255)), -- the storm
	world(7, 16.2, 1.6, -0.02, rgb(116, 66, 60), rgb(146, 86, 72), rgb(255, 150, 98), 0.26, rgb(240, 140, 104), rgb(255, 236, 222), rgb(66, 8, 14), rgb(255, 178, 142), rgb(255, 98, 22)), -- fire
	world(8, 11.5, 1.7, -0.04, rgb(92, 108, 148), rgb(118, 138, 180), rgb(190, 220, 255), 0.22, rgb(204, 226, 255), rgb(234, 244, 255), rgb(8, 34, 104), rgb(204, 232, 255), rgb(84, 188, 255)), -- ice
	world(6, 15, 1.2, 0, rgb(92, 68, 132), rgb(112, 84, 158), rgb(176, 122, 232), 0.24, rgb(188, 146, 242), rgb(246, 232, 255), rgb(34, 6, 78), rgb(208, 168, 255), rgb(180, 62, 255)), -- the galaxy
	world(11, 9.6, 1.8, -0.1, rgb(116, 100, 88), rgb(144, 126, 108), rgb(255, 232, 186), 0.22, rgb(255, 238, 206), rgb(255, 248, 228), rgb(134, 66, 20), rgb(222, 208, 178), rgb(255, 172, 34)), -- Olympus
}

-- what floats round the island, in every world at the same places: x, y, z, its size, the way it is turned
local CRUMBS = { { -186, -30, 110, 1.2, 0.3 }, { 206, 0, 60, 1.35, -0.4 }, { 104, -56, 262, 0.8, -0.3 }, { -316, 96, 10, 1.7, 0.5 }, { 330, 120, -10, 1.8, -0.5 }, { -98, -70, 300, 0.9, 0.4 } }
local UNDER = -640 -- how deep under the clouds another world's wait: loaded, and out of sight

do -- his poses here
	local function D(x, y, z)
		return V(math.rad(x), math.rad(y or 0), math.rad(z or 0))
	end
	local P = BodyPose.POSES
	P.treeWalkA = { Waist = D(-3, 5), Neck = D(8), LArm = D(-24, 0, -8), RArm = D(40, 0, 6), LElbow = D(14), RElbow = D(60), LLeg = D(30, 0, -2), RLeg = D(-24, 0, 2), LKnee = D(-12), RKnee = D(-30) }
	P.treeWalkB = { Waist = D(-3, -5), Neck = D(8), LArm = D(28, 0, -8), RArm = D(36, 0, 6), LElbow = D(26), RElbow = D(60), LLeg = D(-24, 0, -2), RLeg = D(30, 0, 2), LKnee = D(-30), RKnee = D(-12) }
	-- the upgrade's light floats over his open hand
	P.treePalm = { Waist = D(-2, -10), Neck = D(-6, -6), LArm = D(-6, 0, -16), RArm = D(34, 0, 16), LElbow = D(16), RElbow = D(66), LLeg = D(5, 0, -8), RLeg = D(-7, 0, 9), LKnee = D(-6), RKnee = D(-5) }
	-- he lays it in: the whole weight behind the hand
	P.treeReach = { Root = D(-6), RootDrop = V(0.1, 0, 0), Waist = D(-6, 16), Neck = D(14, -8), LArm = D(-16, 0, -18), RArm = D(112, 0, -4), LElbow = D(30), RElbow = D(24), LLeg = D(28, 0, -6), RLeg = D(-16, 0, 6), LKnee = D(-30), RKnee = D(-18) }
	P.treePress = { Root = D(-15), RootDrop = V(0.26, 0, 0), Waist = D(-10, 20), Neck = D(24, -12), LArm = D(-34, 0, -26), RArm = D(138, 0, -5), LElbow = D(54), RElbow = D(4), LLeg = D(52, 0, -7), RLeg = D(-28, 0, 7), LKnee = D(-56), RKnee = D(-16) }
	-- thrown back along the path: low, both forearms before the face
	P.treeSlide = { Root = D(-22), RootDrop = V(0.5, 0, 0), Waist = D(-18, -8), Neck = D(8, 4), LArm = D(98, 0, 30), RArm = D(92, 0, -24), LElbow = D(86), RElbow = D(78), LLeg = D(66, 0, -10), RLeg = D(-30, 0, 14), LKnee = D(-82), RKnee = D(-34) }
	-- one hand on the rune of the hub's tree, the head bent to it
	P.treeTouch = { Root = D(-9), RootDrop = V(0.16, 0, 0), Waist = D(-8, 14), Neck = D(-4, -10), LArm = D(-10, 0, -16), RArm = D(64, 0, -6), LElbow = D(24), RElbow = D(8), LLeg = D(34, 0, -5), RLeg = D(-10, 0, 5), LKnee = D(-40), RKnee = D(-20) }
	P.treeAwe = { Waist = D(6), Neck = D(22), LArm = D(14, 0, -30), RArm = D(14, 0, 30), LElbow = D(32), RElbow = D(32), LLeg = D(8, 0, -9), RLeg = D(-8, 0, 10), LKnee = D(-10), RKnee = D(-8) }
	-- blown off his feet, arms and legs behind the rest of him; then on his wings in the air, looking up
	P.treeBlown = { Root = D(6), Waist = D(-26, 6), Neck = D(16), LArm = D(96, 0, -26), RArm = D(82, 0, 30), LElbow = D(22), RElbow = D(34), LLeg = D(58, 0, -10), RLeg = D(38, 0, 12), LKnee = D(-16), RKnee = D(-34) }
	P.treeHover = { Waist = D(5), Neck = D(16), LArm = D(8, 0, -42), RArm = D(8, 0, 42), LElbow = D(26), RElbow = D(26), LLeg = D(16, 0, -7), RLeg = D(-10, 0, 9), LKnee = D(-38), RKnee = D(-24) }
	-- the last picture: gathered up for the stroke, then the chest out and the arms open as his wings would be
	P.treeGather = { Waist = D(-20, 4), Neck = D(-10), LArm = D(22, 0, -10), RArm = D(22, 0, 10), LElbow = D(52), RElbow = D(52), LLeg = D(46, 0, -5), RLeg = D(20, 0, 6), LKnee = D(-74), RKnee = D(-52) }
	P.treeSoar = { Waist = D(13), Neck = D(5), LArm = D(-16, 0, -48), RArm = D(-16, 0, 48), LElbow = D(16), RElbow = D(16), LLeg = D(26, 0, -5), RLeg = D(-8, 0, 7), LKnee = D(-56), RKnee = D(-12) }
end

local function dying(t, a, rate) -- 1 at second a, then gone at `rate` a second
	return if t < a then 0 else math.exp(-rate * (t - a))
end
local function gold(y) -- how far the heart's front stands out at that height (tools/art/film_sets_tree.py: deep and heart_front)
	local u = (y - HUB.Y) / 1.52
	local deep = if u < -15.5 then 0.3 + 0.2 * (u + 15.5) / 1.5 elseif u < -12 then 0.62 + 0.32 * (u + 12) / 3.5 else math.min(0.88 + 0.26 * (u + 7) / 5, 1)
	return 13.5 * math.max(deep, 0.1) * math.max(1 - (u / 17) ^ 2, 0) ^ 0.43
end
local function thrown(u) -- 0 to 1, a good way past it and back
	local x = math.clamp(u, 0, 1) - 1
	return 1 + 2.9 * x ^ 3 + 1.9 * x ^ 2
end

------------------------------------------------------------------------------------------------------------ the wings
-- The rig draws its pictures as it does in the window; each is then hung on an unseen panel of the set. All the panels of the pair
-- have their middle at the trunk, whatever way they turn, each a little before the one behind it: so the game draws them in the
-- window's order, and the feathers shift against each other as the lens goes by. A side's panels turn about the trunk, its outer
-- feathers farther than its arm.
local PANELS = { "Rays", "Aura", "Far", "Low", "Arm2", "In", "Mid", "Out", "Tip", "Arm", "Front" } -- from the back
local SWEEP = { Far = 3, Low = 6, Arm2 = 0, In = 2, Mid = 4, Out = 7, Tip = 10, Arm = 0 } -- degrees a piece trails behind its arm

local function hangs(name) -- which panel a picture of the rig belongs on
	local key = name:match("^Wing(.+)$")
	if not key then
		return if name == "Aura" then "Aura" else "Front"
	elseif key == "arm" or key == "down" then
		return "Arm"
	elseif key == "arm2" or key == "down2" then
		return "Arm2"
	end
	local i = tonumber(key)
	return if i <= 3 then "Tip" elseif i <= 6 then "Out" elseif i <= 9 then "Mid" elseif i <= 13 then "In" elseif i <= 17 then "Low" else "Far"
end

local function buildWings(w, S)
	local P = { parts = {}, cfs = {}, turn = {}, frames = {}, guis = {}, labels = {}, second = {}, shown = {}, hot = 0 }
	for order, name in PANELS do
		for side = -1, 1, 2 do
			if side == 1 and not SWEEP[name] then
				continue -- the ones in the middle hang once
			end
			local p, g = Instance.new("Part"), Instance.new("SurfaceGui")
			p.Name, p.Transparency = "Wings" .. name, 1
			p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
			g.Face, g.SizingMode, g.CanvasSize, g.ClipsDescendants = Enum.NormalId.Back, Enum.SurfaceGuiSizingMode.FixedSize, Vector2.new(4000, 4000), false
			g.LightInfluence, g.Brightness, g.MaxDistance = 0, 1.15, 6000
			g.Parent, p.Parent = p, w.Folder
			table.insert(P.parts, p)
			table.insert(P.turn, { side = if SWEEP[name] then side else 0, sweep = SWEEP[name] or 0, out = V(0, 0, (order - #PANELS) * 1.4) })
			P.frames[name .. side] = g
			table.insert(P.guis, g)
		end
	end
	-- the rig asks for places in the window's units, its heart in the panel's middle (6.5 units lower: the wings stand up from it)
	local home = Instance.new("Folder")
	local rays = Instance.new("ImageLabel")
	rays.AnchorPoint, rays.Position, rays.BackgroundTransparency, rays.Image = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5 + 1.5 / SIDE), 1, UITheme.image("ui_rays") or ""
	rays.ZIndex, rays.Parent = 2, P.frames["Rays-1"]
	local shade = rays:Clone()
	shade.Size, shade.Image, shade.ZIndex, shade.Parent = UDim2.fromScale(1, 1), TX.glow or "", 1, rays.Parent
	-- the next look's sheet, all but unseen behind the old one: it has to be drawn once before the burst, or the burst shows an empty sky
	local soon = rays:Clone()
	soon.Name, soon.Size, soon.ImageTransparency, soon.Image, soon.Parent = "Next", UDim2.fromScale(0.02, 0.02), 0.98, "", rays.Parent
	P.rays, P.shade, P.soon, P.burst = rays, shade, soon, nil
	P.Rig = Wings.Rig({
		Layer = {}, Frame = home, Half = HALF, Image = UITheme.image, Glow = TX.glow or "",
		At = function(x, y)
			return UDim2.fromScale(0.5 + x / SIDE, 0.5 + (y + 6.5) / SIDE)
		end,
		Sz = function(a, b)
			return UDim2.fromScale(a / SIDE, b / SIDE)
		end,
		Dusk = function() end,
		Rays = function(_, secs, color)
			P.burst = { t = 0, secs = secs, color = color }
		end,
		Shake = function()
			S.w.Shake(1.8, 0.7)
		end,
		Sfx = function(key, opts)
			S.w.Sfx(key, opts)
		end,
		Calm = function()
			return S.w == nil or S.w.Calm
		end,
	})
	function P.Hang() -- new pictures of the rig go where they belong
		for _, l in home:GetChildren() do
			local on = hangs(l.Name)
			local side = if SWEEP[on] and l.ImageRectSize.X > 0 then 1 else -1
			l.Parent = P.frames[on .. side]
			if on ~= "Aura" and l.Name:find("^Wing") then
				P.labels[l] = l.ImageColor3
				P.second[l] = l.Name == "Wingdown" or (tonumber(l.Name:match("%d+$")) or 0) % 2 == 1
			end
		end
	end
	-- where the wings' heart is (set space) and how big they are (1 = UNIT studs a unit)
	function P.Stand(at, k)
		if at ~= P.at or k ~= P.k then
			if k ~= P.k then
				for _, p in P.parts do
					p.Size = V(SIDE * UNIT * k, SIDE * UNIT * k, 0.05)
				end
			end
			P.at, P.k, P.back, P.middle = at, k, nil, w.Space * CF(at + V(0, 6.5 * UNIT * k, 0))
		end
	end
	-- back: degrees both wings are swung back about the trunk (0 = flat to the lens, below 0 forward, round whoever stands before
	-- them: then the outer feathers reach farther in than the arm)
	function P.Swing(back)
		if back ~= P.back then
			P.back = back
			for i, t in P.turn do
				local a = math.rad(back + t.sweep * (0.4 + back / 50))
				P.cfs[i] = P.middle * CF(t.out * P.k) * CFrame.Angles(0, t.side * a, 0)
			end
			workspace:BulkMoveTo(P.parts, P.cfs, Enum.BulkMoveMode.FireCFrameChanged)
		end
	end
	-- 0 as they are painted, 1 glowing in that colour, every second feather in a deeper one: so near the lens the plain ones would
	-- run together into one bright wall. Every frame while k is over 0: the rig paints them too
	function P.Hot(k, color, deep)
		if k <= 0 and P.hot == 0 then
			return
		end
		deep = deep and color:Lerp(deep, 0.45)
		for l, own in P.labels do
			if P.hot == 0 or l.ImageColor3 ~= P.shown[l] then
				own = l.ImageColor3 -- what the rig gave it
				P.labels[l] = own
			end
			local c = if k > 0 then own:Lerp(if P.second[l] then deep else color, 0.55 * k) else own
			l.ImageColor3 = c
			P.shown[l] = l.ImageColor3
		end
		P.hot = k
		for _, g in P.guis do
			g.Brightness = 1.15 + 0.3 * k
		end
	end
	return P
end

------------------------------------------------------------------------------------------------------------ the set

-- a set model whose parts are scaled and moved about its own middle, without ScaleTo's walk through the whole model
local function body(w, model, at)
	local b = { list = {}, cfs = {}, k = 1 }
	for i, p in Sets.Parts(model) do
		b.list[i] = { p = p, size = p.Size, rel = (w.Space * at):ToObjectSpace(p.CFrame) }
	end
	local parts = {}
	for i, e in b.list do
		parts[i] = e.p
	end
	function b.Set(cf, k)
		for i, e in b.list do
			if k ~= b.k then
				e.p.Size = e.size * k
			end
			b.cfs[i] = w.Space * cf * CF(e.rel.Position * k) * e.rel.Rotation
		end
		b.k = k
		workspace:BulkMoveTo(parts, b.cfs, Enum.BulkMoveMode.FireCFrameChanged)
	end
	return b
end

-- a medal's face with the upgrade's picture: a solid disc, or the game would draw the picture over the wings when they close before
-- it. Its middle hangs 20 studs under the medal's origin. Goes into the list of what takes the upgrade's colour
local function face(model, at, k, icon, list)
	local p, d = Instance.new("Part"), Instance.new("Decal")
	p.Name, p.Shape, p.Material, p.Size, p.CFrame = "Face", Enum.PartType.Cylinder, Enum.Material.SmoothPlastic, V(0.3, 22.4, 22.4) * k, at * CF(0, -20 * k, 5.4 * k) * CFrame.Angles(0, -math.pi / 2, 0)
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	d.Face, d.Texture, d.Parent = Enum.NormalId.Right, UITheme.image(icon) or "", p
	p.Parent = model
	table.insert(list, p)
	return d
end

function Tree.Build(w)
	local S = { bough = {}, clouds = {}, crumbs = {}, ground = {} }
	for _, p in Sets.Parts(w.Prop("TreeIsle", CFrame.identity)) do
		if p.Name == "TreeIsle_Meadow" then
			S.meadow = p
		end
		if p.Name ~= "TreeIsle_Roots" then
			table.insert(S.ground, p)
		end
	end
	local heart = w.Prop("TreeHeart", CF(HUB))
	S.heart, S.vein = body(w, heart, CF(HUB)), {}
	for _, p in Sets.Parts(heart) do
		if p.Name == "TreeHeart" then
			p.Reflectance = 0.05 -- the sky runs over its faces as the lens moves
		end
	end
	for i = 1, 4 do
		S.vein[i] = Sets.Parts(heart, "GlowVein" .. i)
	end
	for key, b in BOUGHS do
		local pts = {}
		for i = 1, #b[2], 3 do
			table.insert(pts, V(b[2][i], b[2][i + 1], b[2][i + 2]))
		end
		local at, long = Sets.Curve(pts)
		local m, e = w.Prop("TreeBough" .. key, CFrame.identity), { At = at, Long = long, End = pts[#pts], Colors = TONES[key], thread = {} }
		for i, p in Sets.Parts(m, "Glow") do
			e.thread[tonumber(p.Name:match("Glow(%d+)$")) or i] = p
		end
		e.medal = w.Prop("TreeMedal", CF(e.End))
		e.face = Sets.Parts(e.medal, "TintFace")
		face(e.medal, w.Space * CF(e.End), 1, ShopConfig.LadderByKey[key].Icon, e.face)
		S.bough[key] = e
	end
	S.small = w.Prop("TreeMedal", CF(0, -400, 0), 0.045) -- the same medal in his hand
	S.smallFace = Sets.Parts(S.small, "TintFace")
	S.smallIcon = face(S.small, w.Space * CF(0, -400, 0), 0.045, "icon_cash", S.smallFace)
	-- the landmarks of world n, built when a film first needs them
	function S.Crumbs(n)
		local list = S.crumbs[n]
		if not list then
			list = {}
			S.crumbs[n] = list
			for i, c in CRUMBS do
				if n ~= 7 or i % 3 > 0 then -- a planet is worth two of the others
					local m = w.Prop(if n == 1 then "TreeIslet" else "TreeCrumb" .. n, CF(c[1], UNDER, c[3]) * CFrame.Angles(0, c[5], 0), c[4])
					if n == 1 then
						local g = TONES[if i % 3 == 0 then "Training" elseif i % 3 == 1 then "Income" else "Luck"]
						Sets.Paint(Sets.Parts(m, "TintLeaf"), g[2]:Lerp(g[1], 0.35))
					elseif n == 4 or n == 5 then
						Sets.Paint(Sets.Parts(m, "Glow"), if n == 4 then rgb(170, 230, 255) else rgb(255, 122, 34))
					end
					table.insert(list, { m = m, c = c })
				end
			end
		end
		return list
	end
	-- how far those of world n have come up out of the cloud sea, 0 (gone) to 1, one a little after the other
	function S.Rise(n, u)
		for i, e in S.Crumbs(n) do
			local c = e.c
			local x = math.clamp(u * 1.3 - 0.05 * i, 0, 1)
			e.m:PivotTo(w.Space * CF(c[1], if x > 0 then c[2] - (c[2] + 230) * (1 - x) ^ 3 else UNDER, c[3]) * CFrame.Angles(0, c[5], 0))
		end
	end
	-- the films' block clouds: a sea far below, banks and towers standing in the distance
	S.clouds = w.Sea(-112, 3)
	for _, c in { { "Bank", 470, 10, 130, 1.9 }, { "Bank", -480, 60, 60, 2.1 }, { "Tower1", 640, 70, -470, 1.35 }, { "Tower2", -600, 90, -520, 1.3 } } do
		table.insert(S.clouds, w.Cloud(c[1], CF(c[2], c[3], c[4]) * CFrame.Angles(0, math.atan2(c[2], c[4]), 0), c[5]))
	end
	w.Drift(S.clouds, 0.4)
	for i, c in { { -98, 26, 480, 0.28 }, { 92, -26, 356, 0.32 }, { -84, -20, 236, 0.28 } } do -- these three stand still: the lens goes by them
		table.insert(S.clouds, w.Cloud("Puff1", CF(c[1], c[2], c[3]) * CFrame.Angles(0, i * 2, 0), 6.4 * c[4]))
	end
	S.high = w.Band({ At = V(0, 250, 0), R = 1050, H = 300, Tex = Sets.CLOUDS, Speed = 30, Glow = 0.2 })
	S.low = w.Band({ At = V(0, -60, 0), R = 820, H = 210, Lean = CFrame.Angles(0.04, 0, 0.03), Tex = Sets.CLOUDS, Speed = 44, Glow = 0.2 })
	S.curtain = w.Band({ At = V(0, 330, 0), R = 1100, H = 640, Tex = Sets.CURTAIN, Speed = 24, Glow = 1 })
	S.glow, S.lamp = w.Light(60), w.Light(46) -- the heart's own light, and the upgrade's
	S.wings = buildWings(w, S)
	return S
end

------------------------------------------------------------------------------------------------------------ the film

-- the weather of each world, all round the lens
local function air(n)
	local W = WORLDS[n]
	local L = Wings.LOOKS[n]
	local soft = { light = 0.4, influence = 0.2, spin = NumberRange.new(-70, 70), spread = Vector2.new(180, 180), alpha = FXKit.fade(0.05, 0.12, 0.7), Box = V(130, 80, 130), color = ColorSequence.new(WHITE:Lerp(L.Aura, 0.3)) }
	if n == 4 then
		return { tex = TX.rain or TX.streak, Box = V(120, 70, 120), rate = 130, life = NumberRange.new(0.5, 0.7), size = FXKit.seq({ 5, 5 }, 0.3), alpha = FXKit.fade(0.45, 0.1, 0.8), speed = NumberRange.new(120, 150), dir = Enum.NormalId.Bottom,
			spread = Vector2.new(5, 5), orient = Enum.ParticleOrientation.VelocityParallel, rot = NumberRange.new(0), light = 0.5, color = ColorSequence.new(rgb(190, 214, 255)) }
	elseif n == 5 then
		soft.tex, soft.rate, soft.life, soft.size, soft.speed, soft.accel, soft.light = TX.ember, 40, NumberRange.new(2, 3.6), FXKit.seq({ 0.5, 0.8, 0.2 }, 0.4), NumberRange.new(2, 8), V(0, 5, 0), 1
		soft.color = FXKit.cs(rgb(255, 226, 150), rgb(255, 130, 40), rgb(190, 40, 20))
	elseif n == 3 or n == 7 then
		soft.tex, soft.book, soft.rate, soft.life, soft.size, soft.speed, soft.light = TX.twinkle or TX.star4, if TX.twinkle then "loop" else nil, 22, NumberRange.new(1.6, 3), FXKit.seq({ 0.5, 1.5, 0.4 }, 0.4), NumberRange.new(0.5, 3), 1
	elseif n == 6 then
		soft.tex, soft.rate, soft.life, soft.size, soft.speed, soft.accel, soft.light = TX.snow or TX.twinkle, 34, NumberRange.new(3, 5), FXKit.seq({ 0.6, 0.8, 0.6 }, 0.4), NumberRange.new(1, 5), V(1, -2, 0), 0.7
	else
		soft.tex, soft.rate, soft.life, soft.size, soft.speed, soft.accel = if n == 2 then TX.petal or TX.feather else TX.feather or TX.twinkle, 18, NumberRange.new(3, 5), FXKit.seq({ 0.8, 1.1, 0.9 }, 0.35), NumberRange.new(1, 6), V(1.5, -1.6, 0)
		if n == 8 then
			soft.color, soft.accel, soft.light = ColorSequence.new(rgb(255, 224, 130)), V(0, 2.4, 0), 0.8
		end
	end
	soft.color = soft.color or ColorSequence.new(W.Cloud)
	return soft
end

-- what the wings of look n are made of, torn loose, in pieces twice as big as he is. chase: after the lens, as fast as it is blown
-- back, so they stay round it and overtake it when it slows down
local function torn(n, many, chase)
	local tex = if n >= 4 and n <= 7 then TX.shard else TX.feather
	return if tex then { n = many, tint = "soft", spec = { tex = tex, light = 0.3, life = NumberRange.new(0.9, 1.7), size = FXKit.seq({ 8, 12, 8 }, 0.5), alpha = FXKit.fade(0, 0.03, 0.75), speed = if chase then NumberRange.new(360, 720) else NumberRange.new(60, 340), drag = 0.9,
		dir = Enum.NormalId.Back, spread = if chase then Vector2.new(24, 24) else Vector2.new(180, 180), accel = V(0, -12, 0), spin = NumberRange.new(-200, 200) } } else nil
end
-- sparkles for the pictures close to him, half as large as the recipe's: one of those covers his whole head there
local function glints(many)
	local l = R.twinkles(many)
	if l then
		l.spec.size = FXKit.seq({ 0.25, 0.5, 0.15 }, 0.3)
	end
	return l
end
-- lines of light that shoot past the lens
local function lines(many)
	return if TX.line then { n = many, tint = "hot", flash = true, spec = { tex = TX.line, life = NumberRange.new(0.3, 0.7), size = FXKit.seq({ 12, 26, 16 }, 0.3), alpha = FXKit.fade(0.15, 0.1, 0.5), speed = NumberRange.new(200, 460), drag = 0.6,
		dir = Enum.NormalId.Back, spread = Vector2.new(75, 75), orient = Enum.ParticleOrientation.VelocityParallel } } else nil
end

-- what the burst of the next look throws about, besides light
local function element(n)
	local many = NumberRange.new(0.7, 1.4)
	if n == 4 and TX.lightning then
		return { n = 9, tint = "soft", spec = { tex = TX.lightning, book = "random", life = NumberRange.new(0.2, 0.55), size = FXKit.seq({ 60, 90 }, 0.4), alpha = FXKit.fade(0, 0.05, 0.6), speed = NumberRange.new(60, 160), drag = 2, zoff = 4 } }
	elseif n == 5 and TX.flame then
		return { n = 26, tint = "hot", spec = { tex = TX.flame, book = "loop", light = 0.7, life = many, size = FXKit.seqT({ 0, 10, 0.4, 34, 1, 8 }), alpha = FXKit.fade(0.05, 0.08, 0.5), speed = NumberRange.new(60, 190), drag = 1.6, accel = V(0, 30, 0) } }
	elseif n == 6 and TX.shard then
		return { n = 40, tint = "soft", spec = { tex = TX.shard, light = 0.5, life = many, size = FXKit.seq({ 9, 7, 2 }, 0.5), alpha = FXKit.fade(0, 0.04, 0.7), speed = NumberRange.new(90, 260), drag = 1.4, spin = NumberRange.new(-240, 240) } }
	elseif n == 7 and TX.nebula then
		return { n = 12, tint = "soft", spec = { tex = TX.nebula, light = 0.8, life = NumberRange.new(1.2, 2), size = FXKit.seqT({ 0, 30, 1, 100 }), alpha = FXKit.fade(0.35, 0.15, 0.4), speed = NumberRange.new(30, 90), drag = 1.2, spin = NumberRange.new(-40, 40) } }
	elseif TX.feather then
		return { n = 34, tint = if n == 8 then "flat" else "soft", spec = { tex = TX.feather, light = 0.3, life = NumberRange.new(1.1, 2.1), size = FXKit.seq({ 7, 9, 6 }, 0.4), alpha = FXKit.fade(0, 0.05, 0.7), speed = NumberRange.new(50, 170), drag = 1.7, accel = V(0, -14, 0), spin = NumberRange.new(-160, 160) } }
	end
	return nil
end

-- the seconds of a film: whole, or its short cut, with an evolution or without. His pose changes with the cuts at press and hero and is
-- set a frame ahead of them: they lie half way between two frames of a 60 Hz screen, so it is always the same frame
local function clock(short, evolves)
	local K = if short then { walk = 0, light = 0, press = 0, sink = 0.02, hush = 0.1, beat = 0.34, ride = 0.86, gong = 1.62, wings = 1.92 }
		else { walk = 0, light = 1.9, press = 3.058, sink = 3.42, hush = 3.98, beat = 4.42, ride = 5.12, gong = 6.3, wings = 6.72 }
	K.open = K.wings + 0.24 -- the light is in the wings: they fly open and grow, or
	K.close = if evolves then K.open + 1.3 else K.open -- close round him, glow and hold their breath
	K.burst = if evolves then K.close + 0.62 else K.open + 0.12
	K.hero = K.burst + (if short then 0.895 elseif evolves then 1.9 else 1.595)
	K.Length = K.hero + (if short then 0.9 else 1.6)
	return K
end

-- the faces of a section's sky: the stage keeps them to itself, so it puts that sky up for a moment, behind the closed cloud
local function loadSky(n, back)
	Sets.Look({ Sky = n })
	local sky, ids = Lighting:FindFirstChild("FilmSky"), {}
	for _, f in { "Bk", "Dn", "Ft", "Lf", "Rt", "Up" } do
		table.insert(ids, sky and sky["Skybox" .. f] or nil)
	end
	Sets.Look({ Sky = back })
	task.spawn(FXKit.load, ids)
end

function Tree.Film(w)
	local S, me, FX, d, short = w.Set, w.Me, w.FX, w.Data, w.Short
	S.w = w
	local key = if BOUGHS[d.Key] then d.Key else "Income"
	local from = math.clamp(tonumber(d.From) or 0, 0, 1)
	local to = math.clamp(tonumber(d.To) or from + 1 / 49, from, 1)
	local old, new = Wings.LookAt(from), Wings.LookAt(to)
	local evolves = new > old
	local K = clock(short, evolves)
	local bough = S.bough[key]
	local light, full, deep = bough.Colors[1], bough.Colors[2], bough.Colors[3]
	local W0, W1 = WORLDS[old], WORLDS[new]
	local aura = Wings.LOOKS[new].Aura
	w.K, w.bough, w.key, w.from, w.to, w.evolves, w.look0, w.look1 = K, bough, key, from, to, evolves, old, new
	w.grown, w.shone, w.tone, w.lit, w.pulse, w.world, w.fire, w.skid, w.risen, w.lean = false, not evolves, -1, -1, 0, old, false, K.beat + 0.2, 0, 0
	w.flame = FX.Fire(1, { Size = 5.5, Color = light:Lerp(full, 0.7), Wake = 0.7 })
	w.wide = Wings.Size(Wings.LOOKS[new], to, HALF) * Wings.Reach(Wings.LOOKS[new]) * UNIT -- studs from the trunk to a wing's tip at the end
	w.shut = math.clamp(315 / (Wings.Size(Wings.LOOKS[old], Wings.STEPS[old], HALF) * Wings.Reach(Wings.LOOKS[old]) * UNIT), 0.5, BIG) -- how big they are once they have closed: small enough that the lens has whole feathers before it
	w.ran = false
	w.far = math.clamp(w.wide * BIG * 0.86, 240, 470) -- how far the blast carries the lens: the bigger they are, the farther
	w.air = V(0, 14, w.far - 40) -- where his own wings have caught him
	for n in S.crumbs do
		S.Rise(n, 0)
	end
	if evolves then
		S.Rise(new, 0)
	end
	S.Rise(old, 1)
	Sets.Paint(S.ground, W0.Ground)
	S.smallIcon.Texture = UITheme.image(ShopConfig.LadderByKey[key].Icon) or ""
	Sets.Paint(S.smallFace, full)
	for _, e in S.bough do
		Sets.Paint(e.face, e.Colors[2]:Lerp(e.Colors[3], 0.25))
		Sets.Paint(e.thread, e.Colors[2]:Lerp(BLACK, 0.25))
	end
	for i, p in bough.thread do
		p.Color = deep
	end
	for i = 1, 4 do
		Sets.Paint(S.vein[i], EMBER)
	end
	-- by its last level a look wears most of the next one's feathers: the film shows it as it was, or the change would hardly be seen
	S.wings.Rig.Set(if evolves then Wings.STEPS[old] else from)
	S.wings.Hang()
	S.wings.soon.Image = UITheme.image("tree_wings_" .. new) or ""
	S.wings.burst = nil
	S.wings.Hot(0, WHITE)

	local cues, shots = {}, {}
	local colour = { Tint = W0.Tint, Contrast = 0.12, Saturation = 0.12, In = 0.3 } -- the colour of the wings' long shot: the burst turns it to the new world's
	local function shot(o)
		table.insert(shots, o)
	end
	local function cue(t, o)
		o.At = t
		table.insert(cues, o)
	end
	local function sound(t, k, opts)
		cue(t, { Sfx = k, Opts = opts })
	end
	local function gale(t, color) -- the gust of the wings: over the meadow at him and the lens, and down on the cloud sea
		cue(t, { Do = function()
			FX.Dust({ At = w.P(0, 3, 40), N = 16, R = 20, Out = 60, S0 = 3, S1 = 11, Life = 1.2, Color = WHITE:Lerp(color, 0.4), Alpha = 0.6, Dir = V(0, 0.1, 1), Spread = 0.7 })
			FX.Puffs({ At = w.P(0, -60, 0), N = if w.Calm then 3 else 5, R = 130, Out = 300, S0 = 0.5, S1 = 1.8, Life = 1.2, Color = W1.Cloud, Flat = true }) -- 750 triangles each, in the widest picture
			for side = -1, 1, 2 do -- torn cloud beside the way he is blown
				FX.Puffs({ At = w.P(side * 62, -14, 170), N = 1, R = 20, Vel = V(side * 14, 6, 120), S0 = 0.25, S1 = 0.6, Life = 1.3, Color = W1.Cloud, Alpha = 0.3 })
			end
		end })
	end
	local function turn(n, secs, o) -- the light of world n, a share of it
		local L = table.clone(WORLDS[n].Light)
		L.Brightness, L.ExposureCompensation = L.Brightness * (o or 1), L.ExposureCompensation - 0.5 * (1 - (o or 1))
		Sets.Look({ Light = L }, secs)
	end

	------------------------------------------------ what happens
	sound(0, if old == 4 then "BedStorm" elseif old == 5 then "BedForge" elseif old == 7 then "BedVoid" else "BedSky")
	sound(0, if evolves then (if new >= 6 then "CueLegendary" else "CueEpic") else "CueWonder", { Land = K.burst })
	if not short then
		sound(0.1, "WhooshBig", { Volume = 0.6, Land = 0.45 })
		sound(0.55, "WhooshBy", { Land = 0.3 })
		for _, t in { 0.7, 1.62, 2.55 } do
			cue(t, { Sfx = "Heartbeat", Opts = { Volume = if t < K.light then 0.85 else 0.4, Pitch = 0.6 }, Do = function()
				w.pulse = math.max(w.pulse, 0.5)
			end })
		end
		sound(K.light, "CrystalRing", { Volume = 0.4 })
		sound(K.light + 0.05, "SparkleRise", { Volume = 0.4 })
		sound(K.light + 0.5, "BreathIn", { Volume = 0.7 })
		sound(K.press, "ClothRush", { Volume = 0.7 })
		sound(K.sink, "RiserShort", { Land = K.hush - K.sink })
	end
	cue(K.sink, { Sfx = "HitMagic", Opts = { Volume = 0.5 }, Shake = { 0.35, 0.3 }, Do = function()
		FX.Burst("TreeSink", function()
			return FXKit.layers(glints(20), R.embers(34, 26))
		end, w.Space * (TOUCH + V(0, 0, 0.8)), light, 1)
	end })
	sound(K.hush, "Hush", { For = K.beat - K.hush, To = 0.03 })
	cue(K.hush - 0.05, { Do = function()
		turn(old, 0.3, 0.55)
	end })
	cue(K.beat, { Sfx = "HitBoom", Shake = { 1.7, 0.6 }, Do = function()
		w.pulse = 1.5
		turn(old, 0.16, 1)
		w.Flash(rgb(255, 170, 60), 0.1)
		FX.Ring({ At = w.P(0, 0.5, 2), R0 = 22, R1 = 170, Sec = 0.85, H = 9, Color = GOLD:Lerp(full, 0.35) }) -- over the meadow
		FX.Burst("TreeBeat", function()
			return FXKit.layers(R.twinkles(24), R.embers(60, 90))
		end, w.P(0, 24, 14), GOLD:Lerp(full, 0.25), 1)
		FX.Dust({ At = w.P(0, 4.5, 12), N = 18, R = 9, Out = 76, S0 = 2, S1 = 9, Life = 1, Color = rgb(226, 200, 156):Lerp(full, 0.15), Alpha = 0.66 })
		FX.Chunks({ At = w.P(0, 5, 15), N = 26, R = 9, Dir = V(0, 0.55, 1), Spread = 0.8, Speed = 96, Size = { 0.5, 1.7 }, Life = 1.4, G = 70, Colors = { GOLD, WHITE, light, rgb(104, 204, 84) } })
		FX.Puffs({ At = w.P(0, -70, 0), N = 7, R = 120, Out = 190, S0 = 0.5, S1 = 1.5, Life = 1.7, Color = W0.Cloud, Flat = true })
	end })
	sound(K.beat, "HitSub")
	sound(K.beat, "Heartbeat", { Volume = 1.4, Pitch = 0.5 })
	sound(K.beat + 0.04, "WhooshBig", { Volume = 0.8 })
	sound(K.beat + 0.1, "RockDebris", { Volume = 0.4 })
	sound(K.ride - 0.05, "WhooshFast")
	sound(K.ride, "HarpGliss", { Volume = 0.8 })
	cue(K.gong, { Sfx = "BellToll", Opts = { Volume = 0.9, Pitch = 1.15 }, Shake = { 1.1, 0.35 }, Do = function()
		w.Flash(full, 0.08)
		FX.Burst("TreeGong", function()
			return FXKit.layers(R.embers(50, 90), R.twinkles(24))
		end, w.Space * (bough.End + V(0, -20, 8)), light, 1)
		FX.Chunks({ At = w.Space * (bough.End + V(0, -4, 4)), N = 14, R = 9, Dir = V(0, 0.5, 0.8), Spread = 1.1, Speed = 46, Size = { 0.7, 2.4 }, Life = 1.3, G = 46, Colors = { full, light, GOLD } }) -- what the blow shakes off the bough
	end })
	sound(K.gong, "HitMetal", { Volume = 0.7 })
	sound(K.gong + 0.02, "CrystalRing", { Volume = 0.6 })
	sound(K.wings, "WhooshBy", { Land = 0.24 })
	if evolves then
		-- they rear back, sweep round everything and close; what is loose is drawn in with them
		sound(K.open, "ClothRush", { Volume = 0.8 })
		sound(K.open + 0.1, "RiserShort", { Land = K.close + 0.12 - K.open - 0.1 })
		sound(K.open + 0.35, "WhooshLow", { Volume = 0.9 })
		sound(K.open + 0.55, "WhooshBig", { Land = 0.5 })
		cue(K.open + 0.3, { Do = function()
			turn(old, 0.8, 0.45)
			FX.Stream({ From = function()
				return w.P(0, 26, 170)
			end, To = function()
				return w.P(0, 30, 14)
			end, R = 74, N = 34, Sec = 0.75, Over = 0.75, Arc = 26, Size = { 0.5, 1.6 }, Colors = { aura, WHITE, aura:Lerp(GOLD, 0.4) }, Glow = true })
		end })
		cue(K.open + 0.62, { Do = function()
			FX.Dust({ At = w.P(0, 2, 112), N = 14, R = 16, Out = 44, S0 = 2, S1 = 7, Life = 0.9, Color = WHITE, Alpha = 0.55, Dir = V(0, 0.12, -1), Spread = 0.5 })
		end })
		cue(K.close, { Sfx = "WingSlam", Shake = { 1.2, 0.4 }, Do = function()
			w.Flash(aura, 0.14)
			FX.Burst("TreeShut", function()
				return FXKit.layers(R.twinkles(30), R.embers(50, 40))
			end, w.P(0, 30, 30), aura, 1)
		end })
		sound(K.close, "HitSub", { Volume = 0.8 })
		sound(K.close + 0.14, "Hush", { For = K.burst - K.close - 0.14, To = 0.03 })
		sound(K.close + 0.26, "Heartbeat", { Volume = 0.45, Pitch = 0.55 }) -- soft: louder, it filled the silence it is heard in
	else
		sound(K.burst - 0.24, "Hush", { For = 0.22, To = 0.12 }) -- the air is drawn in before they throw themselves open
	end
	cue(K.burst, { Sfx = if evolves then "HitBraam" else "HitBoom", Opts = { Volume = if evolves then 0.8 else 0.6 }, Shake = { if evolves then 2.4 else 1.3, 0.9 }, Do = function()
		w.pulse, colour.Tint = 1.2, W1.Tint
		w.Flash((if evolves then aura else light):Lerp(WHITE, if evolves then 0.4 else 0.65), if evolves then 0.3 else 0.18)
		local root = w.Space * (HUB + V(0, 60, BACK + 12))
		if evolves then
			S.wings.burst = { t = 0, secs = 1.6, color = aura }
			FX.Burst("TreeEvolve" .. new, function()
				return FXKit.layers(R.twinkles(30), R.embers(60, 220), element(new))
			end, root, aura, 1)
			FX.Chunks({ At = root, N = 34, R = 30, Dir = V(0, 0.35, 1), Spread = 1.3, Speed = 190, Size = { 2, 7 }, Life = 2, G = 50, Colors = { aura, aura:Lerp(WHITE, 0.4), aura:Lerp(GOLD, 0.4) }, Glow = true, Cool = aura })
			-- the old ones fly to pieces all round the lens; it is blown back through them, and those before it overtake it
			local was, hot = Wings.LOOKS[old].Aura, W0.Heat
			for side = -1, 1, 2 do
				FX.Burst("TreeTorn" .. old .. side, function()
					return FXKit.layers(torn(old, 14), torn(old, 26, true), lines(12))
				end, w.Space * CF(side * 34, 32, 62), was:Lerp(hot, 0.5), 1)
			end
			FX.Chunks({ At = w.P(0, 26, 92), N = 34, R = 52, Dir = V(0, 0.1, 1), Spread = 0.4, Speed = 680, Size = { 1.2, 4 }, Life = 1.6, G = 24, Colors = { hot, hot:Lerp(was, 0.4), hot:Lerp(BLACK, 0.2) }, Near = 6 })
		else
			S.wings.burst = { t = 0, secs = 1, color = light }
			FX.Burst("TreeGrow", function()
				return FXKit.layers(R.twinkles(24), R.embers(36, 160), element(1))
			end, root, light, 1)
			for side = -1, 1, 2 do -- and down flies out of them, over him and past the lens
				FX.Burst("TreeDown" .. new .. side, function()
					return FXKit.layers(torn(new, 8), torn(new, 16, true), lines(7))
				end, w.Space * CF(side * 34, 32, 58), full, 1) -- in the upgrade's colour: white down is lost before white wings
			end
			FX.Chunks({ At = w.P(0, 22, 90), N = 26, R = 48, Dir = V(0, 0.1, 1), Spread = 0.4, Speed = 640, Size = { 1, 3.4 }, Life = 1.4, G = 24, Colors = { light, full, full:Lerp(light, 0.5) }, Near = 5 })
		end
	end })
	gale(K.burst, if evolves then aura else light:Lerp(WHITE, 0.5))
	sound(K.burst, "WingUnfurl")
	sound(K.burst + 0.02, "ChoirHit", { Volume = if evolves then 1 else 0.6 })
	sound(K.burst + 0.1, "WhooshLow")
	if evolves then
		sound(K.burst, "HitBoom")
		sound(K.burst + 0.02, if new == 4 then "HitThunder1" elseif new == 5 then "FireWings" elseif new == 6 then "HitGlass" else "HitMagic")
		sound(K.burst + 0.3, "StoneRise", { Volume = 0.5 })
		if new == 4 then
			sound(K.burst + 1, "HitThunder2", { Volume = 0.6 })
		end
	end
	if evolves then -- and what the new ones are made of follows the lens out over the clouds
		cue(K.burst + 0.28, { Do = function()
			FX.Burst("TreeRush" .. new, function()
				return FXKit.layers(torn(new, 12), torn(new, 20, true), lines(14))
			end, w.Space * CF(0, 40, 150), aura, 1)
		end })
	end
	-- his own wings catch him in the air
	cue(K.burst + 0.62, { Sfx = "WingFlapBig", Do = function()
		me:Flap(1.5)
		FX.Dust({ At = me.Root.Position + V(0, -1, 2), N = 10, R = 3, Out = 26, S0 = 1.5, S1 = 5, Life = 0.7, Color = W1.Cloud, Alpha = 0.5 })
	end })
	cue(K.burst + 1.05, { Do = function()
		me:Mode("hover")
	end })
	sound(K.hero + 0.06, "BreathIn", { Volume = 0.5 })
	sound(K.hero + 0.28, "WingFlapBig")
	sound(K.hero + 0.3, "ChoirSwell", { Volume = 0.6 })
	cue(K.hero + 0.42, { Do = function() -- what the stroke of the giant ones stirs up
		FX.Burst("TreeStroke", function()
			return FXKit.layers(R.twinkles(18), R.embers(30, 26))
		end, me.Root.Position + V(0, 0, -6), aura, 1)
	end })

	------------------------------------------------ the lens
	local warm = { Tint = W0.Tint, Contrast = 0.1, Saturation = 0.1, In = 0.2 }
	if not short then
		-- 1: over the cloud sea: the heart, the wings, and him, a dot on the path
		shot({ At = 0, Cam = { V(-150, 96, 760), V(-34, 28, 420), V(-11, 15, 138) }, Look = { V(0, 50, 0), V(0, 45, 0) }, Mm = { 26, 21 }, Roll = { -7, 0 }, Hand = 0.2, Ease = "Out", Grade = warm })
		-- 2: the light over his hand
		shot({ At = K.light, Cam = { V(6.6, 4.4, 23.4), V(5.4, 3.7, 24.8) }, Look = { function()
			return (me.Hand.Position + S.lamp.Parent.Position) / 2 + V(-0.5, 0.1, 0)
		end, function()
			return (me.Head.Position + S.lamp.Parent.Position) / 2
		end }, Mm = { 50, 58 }, Hand = 0.3, Soft = 0.25, Ease = "InOut" })
		-- 3: he lays it in: from his side, closer and closer
		shot({ At = K.press, Cam = { V(-14, 7.2, 7.4), V(-11, 7.4, 2.8), V(-8.6, 8, -0.4) }, Look = { V(-0.5, 8.4, 4), V(0, 9, 4.2) }, Mm = { 34, 42 }, Hand = 0.3, Ease = "InOut", Grade = { Tint = W0.Tint, Contrast = 0.14, Saturation = 0.12, In = 0.3 } })
	end
	-- 4: it beats; he is thrown down the path, past the lens, which is swept along and round to his face
	shot({ At = if short then 0 else K.beat - 0.12, Cam = function()
		local u = smooth(span(w.Film.T, K.beat, K.ride))
		return w.P(6 + 7 * u, 2.6 + 0.9 * u, 36 + 45 * u)
	end, Look = function()
		return w.P(0, 16, 0):Lerp(me.Root.Position + V(0, 0.4, 0), smooth(span(w.Film.T, K.beat + 0.1, K.beat + 0.42)))
	end, Mm = { 21, 27 }, Hand = 0.5, Ease = "Linear", Grade = if short then warm else nil })
	-- 5: with the light along the bough to its medal, the wings all the way behind it, seen from their front
	local ends = w.Space * (bough.End + V(0, -20, 0))
	local side = if bough.End.X < -20 then 1 elseif bough.End.X > 20 then -1 else 1
	local function ride()
		return smooth(span(w.Film.T, K.ride, K.gong)) * 0.35 + span(w.Film.T, K.ride, K.gong) * 0.65
	end
	shot({ At = K.ride, Ease = "Linear", Mm = { 20, 30 }, Roll = { side * 10, 0 }, Hand = 0.35, Cam = if w.Calm then bough.End + V(side * 20, -22, 74) else function() -- a still one stands before the medal the light comes to
		local u = ride()
		return (w.Space * (bough.At(u) + V(side * 11, -5, 36 + 20 * smooth(span(u, 0, 0.45))))):Lerp(ends + V(side * 15, -5, 50), smooth(span(u, 0.6, 1)))
	end, Look = if w.Calm then bough.End + V(0, -20, 0) else function()
		local u = ride()
		return (w.Space * (bough.At(math.min(u + 0.09, 1)))):Lerp(ends, smooth(span(u, 0.55, 0.9)))
	end })
	-- 6: the wings, from low behind him: the lens is drawn in with everything else as they close, and blown out over the cloud sea
	-- with him as they open
	local function drawn(T)
		return if evolves then smooth(span(T, K.wings, K.close)) else 1
	end
	local function blown(T)
		return 1 - (1 - span(T, K.burst, K.burst + 1.15)) ^ 2.3
	end
	function w.Lens(T) -- set space: he flies before it
		return V(10, 13, 158):Lerp(V(4, 2.7, 111), drawn(T)):Lerp(V(7, 10, w.far), blown(T))
	end
	local function lens()
		return w.Space * w.Lens(w.Film.T)
	end
	local whole = V(0, 10 + 0.33 * (w.far + 30), -30) -- the middle of the wings from out there
	local function gaze()
		return w.Space * V(0, 32, -30):Lerp(whole, blown(w.Film.T))
	end
	shot({ At = K.wings, Cam = if w.Calm then V(7, 10, w.far) else lens, Look = if w.Calm then whole else gaze, Mm = { 22, 17 }, Hand = 0.4, Ease = "InOut", Grade = colour })
	-- 7: low before him: they stand at his back as if they were his
	local at = w.air
	shot({ At = K.hero, Cam = { at + V(1.2, 1.1, 8), at + V(0, 0.9, 12) }, Look = { at + V(0, 4.2, 0), at + V(0, 7, 0) }, Mm = { 25, 17 }, Hand = 0.25, Ease = "Out", Grade = { Tint = W1.Tint, Contrast = 0.08, Saturation = 0.12, In = 0.15 } })

	------------------------------------------------ him
	local track = {}
	if short then
		track = { { 0, "treePress", 0.01 } }
	else
		for i = 0, math.ceil(K.light / 0.27) do
			table.insert(track, { i * 0.27, if i % 2 == 0 then "treeWalkA" else "treeWalkB", if i == 0 then 0.01 else 0.27 })
		end
		table.insert(track, { K.light - 0.1, "treePalm", 0.01 }) -- he is a dot in the picture before
		table.insert(track, { K.press, "treeReach", 0.01, Cut = true })
		table.insert(track, { K.sink - 0.1, "treePress", 0.18 })
	end
	table.insert(track, { K.beat, "treeSlide", 0.07 })
	table.insert(track, { K.wings - 0.1, "treeAwe", 0.01 })
	if evolves then
		table.insert(track, { K.open + 0.5, "treeSlide", 0.3 }) -- against the pull
		table.insert(track, { K.close + 0.08, "treeAwe", 0.3 })
	end
	table.insert(track, { K.burst + 0.02, "treeBlown", 0.1 })
	table.insert(track, { K.burst + 0.6, "treeHover", 0.35 })
	table.insert(track, { K.hero, "treeGather", 0.01, Cut = true })
	table.insert(track, { K.hero + 0.26, "treeSoar", 0.5 })

	return {
		Length = K.Length, Settle = K.hero + 0.75, Shots = shots, Cues = cues, Track = track,
		Slow = if evolves then { { At = K.burst + 0.05, Speed = 0.2, For = 1, In = 0.05, Out = 0.25 } } else nil,
		Look = { Sky = W0.Sky, Turn = 0, Haze = W0.Cloud, Cloud = GOLD:Lerp(WHITE, 0.55), Light = W0.Light },
		Start = function()
			FX.Air(air(old))
			if evolves then
				loadSky(W1.Sky, W0.Sky)
			end
			me:Mode("idle")
		end,
	}
end

-- the way in: his hand lies on the rune of the tree in the hub, its light runs up his arm, and the lens goes into it
function Tree.Enter(w, _, _, veil, cloud)
	local S, me, FX = w.Set, w.Me, w.FX
	local at = WorldConfig.StationCFrame("SkyTree")
	local rune, L = V(-0.14, 3, 4.27), if w.Short then 0.55 else 1.05
	me.Track = { { 0, "treeTouch", 0.01 } }
	me.Feet, me.Look = at * CF(1.05, 0.7, 2.35) * CFrame.Angles(0, math.pi + 0.12, 0), at * rune
	me:Mode("idle")
	-- the hub's own sparkles rise right where he stands, as big as his head for a lens this near: they are out until the film is over
	local hub = workspace:FindFirstChild("HubAmbience")
	w.stars = {}
	for _, name in { "Motes", "Station_SkyTree" } do
		for _, e in if hub and hub:FindFirstChild(name) then hub[name]:GetChildren() else {} do
			if e:IsA("ParticleEmitter") and e.Enabled then
				e.Enabled = false
				e:Clear()
				table.insert(w.stars, e)
			end
		end
	end
	local spark = FX.Fire(2, { Size = 0.55, Color = GOLD, Wake = 0.4 })
	S.lamp.Color, S.small.Parent = GOLD:Lerp(WHITE, 0.4), nil
	return {
		Length = L, Space = at,
		Shots = {
			{ At = 0, Cam = { V(-12.8, 2.9, 4.9), V(-10, 3.1, 4.8) }, Look = { V(0.5, 4.3, 2.9), V(0.4, 4.3, 3.1) }, Mm = { 27, 31 }, Hand = 0.3, Ease = "InOut" },
			{ At = L * 0.52, Blend = 0.12, Cam = { V(-10, 3.1, 4.8), V(-1.6, 3.2, 4.3) }, Look = { V(0.4, 4.3, 3.1), V(0.4, 3.1, 4.1) }, Mm = { 31, 19 }, Roll = { 0, 24 }, Ease = "In" },
		},
		Cues = {
			{ At = 0, Sfx = "HitMagic", Opts = { Volume = 0.5 } }, { At = 0.02, Sfx = "SparkleRise", Opts = { Volume = 0.5 } },
			{ At = 0.03, Do = function()
				FX.Burst("TreeRune", function()
					return FXKit.layers(glints(12), R.embers(16, 9))
				end, at * (rune + V(0, 0, -0.4)), GOLD, 1)
			end },
			{ At = L * 0.45, Sfx = "DiveWhoosh" },
		},
		Step = function(film)
			local T = film.T
			local hand, chest = me.Hand.Position, me.Torso.Position
			local u = smooth(span(T, 0.08, L * 0.6))
			local p = hand:Lerp(chest + V(0, 0.9, 0), u)
			spark.Set(p, T > 0.04 and u < 1, if u > 0 then (chest - hand).Unit else UP)
			S.lamp.Parent.Position, S.lamp.Brightness, S.lamp.Range = p + at.LookVector * 0.8, 0.4, 10
			veil(smooth(span(T, L - 0.3, L - 0.04)), cloud)
		end,
	}
end

-- and no way out: the window opens on the last picture
function Tree.Leave(_, cam0, fov0, veil, cloud)
	return {
		Length = 0.01, Space = CFrame.identity, Shots = { { At = 0, Cam = cam0.Position, Look = cam0.Position + cam0.LookVector * 10, Mm = 12 / math.tan(math.rad(fov0) / 2) } }, Cues = {},
		Step = function()
			veil(1, cloud)
		end,
	}
end

local STILL = { Neck = Vector3.zero, Waist = Vector3.zero } -- what the slide shakes

function Tree.Step(w, film, dt)
	local S, me, K, T, B = w.Set, w.Me, w.K, film.T, w.bough
	local light, full = B.Colors[1], B.Colors[2]
	local late = T > K.hero + 0.5 -- a skip lands behind everything

	---- the world goes over with the burst
	if w.evolves and w.world ~= w.look1 and T >= K.burst then
		w.world = w.look1
		local W = WORLDS[w.look1]
		Sets.Look({ Sky = W.Sky, Turn = 0, Haze = W.Cloud }, 0)
		Sets.Look({ Light = W.Light }, 0.5)
		w.FX.Air(air(w.look1))
		Sets.Paint(S.ground, W.Ground)
		S.Rise(w.look0, 0)
	end
	if w.evolves and w.risen < 1 and T >= K.burst then -- its landmarks come up out of the cloud sea
		w.risen = if w.Calm or late then 1 else span(T, K.burst, K.burst + 1.5)
		S.Rise(w.look1, w.risen)
	end
	local tone = if w.evolves then math.floor(24 * smooth(span(T, K.burst, K.burst + 0.5)) + 0.5) / 24 else 1
	if tone ~= w.tone then
		w.tone = tone
		local a, b = WORLDS[w.look0], WORLDS[w.look1]
		local c = a.Cloud:Lerp(b.Cloud, tone)
		Sets.Paint(S.clouds, c)
		S.high.Set(c:Lerp(WHITE, 0.3), 0.5)
		S.low.Set(c, 0.6)
		S.dusk = a.Dusk:Lerp(b.Dusk, tone)
		S.curtain.Set(Wings.LOOKS[w.look0].Aura:Lerp(Wings.LOOKS[w.look1].Aura, tone), 0.34)
	end

	S.meadow.Transparency = if T > K.burst + 0.45 then 1 else 0 -- too far off to be seen, and 1600 triangles less in the widest picture

	---- the heart: two soft knocks a beat; before the big one it draws in on itself
	w.pulse = math.max(0, w.pulse - dt * 2.6)
	local hush = smooth(span(T, K.hush, K.beat)) * (if T < K.beat then 1 else 0)
	local k = 1 + 0.018 * math.sin(T * 2.2) + 0.085 * w.pulse * math.sin(math.min(w.pulse, 1) * math.pi * 0.5) - 0.07 * hush
	if T >= K.beat then
		k += 0.17 * dying(T, K.beat, 5.5) * math.cos((T - K.beat) * 15)
	end
	S.heart.Set(CF(HUB.X, HUB.Y + 22 * (k - 1), HUB.Z), k)
	-- the light climbs its veins
	for i = 1, 4 do
		local on = span(T, K.sink + 0.1 * i, K.sink + 0.1 * i + 0.12)
		local gone = smooth(span(T, K.ride + 0.2, K.ride + 0.9))
		Sets.Paint(S.vein[i], EMBER:Lerp(light, on * (1 - 0.75 * gone)):Lerp(GOLD, 0.5 * math.min(w.pulse, 1) * (1 - on)):Lerp(WHITE, 0.6 * dying(T, K.beat, 3)))
	end
	S.glow.Color = GOLD:Lerp(light, 0.3 * span(T, K.sink, K.beat))
	-- by day it needs little light of its own: more, and its faces run together to one yellow
	S.glow.Brightness = (2.3 - WORLDS[w.world].Light.Brightness) * (1 + 0.5 * w.pulse) * (1 - 0.7 * hush)
	S.glow.Parent.Position = w.P(0, 24, 32)

	---- the medals sway in the wind; the bought one is struck
	for key, e in S.bough do
		local a = 0.035 * math.sin(T * 1.3 + #key)
		if e == B then
			a += 0.62 * dying(T, K.gong, 1.5) * math.sin((T - K.gong) * 9)
		end
		e.medal:PivotTo(w.Space * CF(e.End) * CFrame.Angles(-a, 0, 0.6 * a))
	end
	local rung = dying(T, K.gong, 2.2)
	Sets.Paint(B.face, B.Colors[2]:Lerp(B.Colors[3], 0.25 * (1 - span(T, K.gong, K.gong + 0.05))):Lerp(light, 0.8 * rung))

	---- the upgrade's light: over his hand, in the heart, along the bough, into the wings
	local lamp, power = nil, 0
	local fire = w.fire
	if T < K.sink then
		lamp, power = me.Hand.Position, 0.25 -- Late puts it right over the hand
	elseif T < K.ride then
		local y = TOUCH.Y + 1 + 16 * span(T, K.sink, K.hush) -- up along the gold, a little before it
		lamp, power = w.P(-4, y, gold(y) + 5), if T < K.beat then 1.1 * (1 - 0.8 * hush) else 0.4
	elseif T < K.gong then
		local u = smooth(span(T, K.ride, K.gong)) * 0.35 + span(T, K.ride, K.gong) * 0.65
		local p, way = B.At(math.min(u * 1.06, 1))
		local e = smooth(span(u, 0.86, 1))
		p = (p + V(0, 2, 8)):Lerp(B.End + V(0, -20, 8), e)
		lamp, power = w.Space * p, 0.25 + 1.15 * smooth(span(u, 0.1, 0.38)) -- it starts on the heart's shoulder
		w.flame.Set(lamp, true, way)
		fire = true
		-- the thread in the rope burns behind it
		local n = #B.thread
		for i, t in B.thread do
			t.Color = B.Colors[3]:Lerp(light, span(u * B.Long, (i - 1) * 42, (i - 1) * 42 + 24)):Lerp(WHITE, 0.4 * math.exp(-(((u * B.Long) / 42 - i + 0.5) ^ 2) * 2))
		end
		w.lit = n
	elseif T < K.open then
		local u = span(T, K.gong + 0.3, K.open)
		local a, b = B.End + V(0, -20, 10), HUB + V(0, 6, BACK + 6)
		local p = a:Lerp(b, u) + V(0, 46 * math.sin(math.pi * u), 26 * math.sin(math.pi * u))
		lamp, power = w.Space * p, 1.4 * (if u > 0 then 1 else rung)
		w.flame.Set(lamp, u > 0 and u < 1, (b - a).Unit)
		fire = true
	else
		if w.fire then
			w.flame.Set(w.Space * HUB, false)
			fire = false
		end
		lamp, power = me.Root.Position + V(1.5, 5, if T < K.hero then -7 else 8), 1.5 * dying(T, K.burst, 1) + (if T < K.hero then 0 else 0.9)
	end
	w.fire = fire
	if T >= K.gong and w.lit ~= 0 then
		w.lit = 0
		for _, t in B.thread do
			t.Color = light
		end
	end
	S.lamp.Color = Sets.Warm(if T >= K.hero then GOLD:Lerp(WHITE, 0.5) else full:Lerp(WHITE, 0.2))
	S.lamp.Brightness, S.lamp.Range, S.lamp.Parent.Position = power, if T < K.sink then 12 else 46, lamp

	---- the wings
	local P = S.wings
	if not w.grown and T >= (if w.evolves then K.burst else K.open) then
		w.grown = true
		if w.evolves or late then
			P.Rig.Set(w.to)
		else
			P.Rig.To(w.to, light)
		end
	elseif not w.shone and T >= K.burst + 0.75 then -- a light runs out along the new ones
		w.shone = true
		P.Rig.To(w.to, Wings.LOOKS[w.look1].Aura:Lerp(WHITE, 0.25))
	elseif w.evolves and not w.ran and T >= K.close - 0.3 and T < K.burst then -- shut, a last light runs out along the old ones
		w.ran = true
		P.Rig.To(Wings.STEPS[w.look0], WORLDS[w.look0].Heat:Lerp(WHITE, 0.4))
	elseif late and P.Rig.Busy() then
		P.Rig.Finish()
	end
	P.Rig.Step(dt)
	P.Hang()
	local back
	local idle = 3 * math.sin(T * 1.75) + 7 * w.pulse
	local rest = 42 + idle -- half shut, as a bird rests
	if T >= K.beat and T < K.wings then -- the beat wakes them: they turn to the lens, and it sees their front as it rides by
		back = rest + (12 - rest) * smooth(span(T, K.beat, K.ride))
	elseif T < K.open or (not w.evolves and T < K.burst) then
		back = rest
	elseif T < K.burst then
		-- they rear back, sweep forward and shut, tips first; shut, they tremble
		back = rest + 12 * smooth(span(T, K.open, K.open + 0.34))
		back += (-63 - back) * smooth(span(T, K.open + 0.3, K.close)) ^ 1.3
		back -= 4 * span(T, K.close, K.burst) + 0.5 * math.sin(T * 57) * span(T, K.close - 0.2, K.close + 0.2)
	else -- wide open they stand nearly flat to the lens: swung back, their tips would be farther away and the whole pair smaller
		local a = if w.evolves then -67 else 42
		back = a + (2 - a) * thrown(span(T, K.burst, K.burst + (if w.evolves then 1 else 0.75))) + idle * span(T, K.burst + 0.7, K.burst + 1.3)
		back += 24 * math.sin(math.pi * span(T, K.hero + 0.18, K.hero + 0.86) ^ 0.7) -- one slow stroke, as if he had given it
	end
	local hot = WORLDS[if T < K.burst then w.look0 else w.look1]
	P.Hot(if not w.evolves then 0 elseif T < K.burst then smooth(span(T, K.close - 0.5, K.close + 0.3)) else 1 - smooth(span(T, K.burst + 0.01, K.burst + 0.22)), hot.Heat, hot.Dusk)
	-- in the last picture he hangs in the air before them, and rises with their stroke
	local soar = V(0, w.air.Y + 2.6 * smooth(span(T, K.hero + 0.26, K.hero + 0.95)) + 0.3 * math.sin(T * 2.1), w.air.Z)
	if T < K.hero then
		local k = BIG
		if w.evolves and T > K.open and not w.Calm then
			k += (w.shut - BIG) * (if T < K.burst then smooth(span(T, K.open + 0.2, K.close)) else (1 - span(T, K.burst, K.burst + 0.5)) ^ 3)
		end
		P.Stand(HUB + V(0, 0, BACK), k)
	else -- they stand at his back, before the tree, as big in the picture as they are behind it
		P.Stand(soar + V(0, 3.4, -22), 50 / w.wide)
	end
	P.Swing(if w.Calm then (if T < K.ride then 40 elseif T < K.burst then 12 else 2) else back)
	-- the rays behind them turn slowly; a burst throws them wide
	local b = P.burst
	local size, alpha, tint = 40, 0.26, Wings.LOOKS[w.world].Aura
	if b then
		b.t += dt / b.secs
		size, alpha, tint = 40 + 34 * (1 - (1 - math.min(b.t, 1)) ^ 3), 0.26 + 0.6 * (1 - math.min(b.t, 1)) ^ 1.5, b.color:Lerp(tint, math.min(b.t, 1))
		if b.t >= 1 then
			P.burst = nil
		end
	end
	P.shade.ImageColor3, P.shade.ImageTransparency = S.dusk, 0.42
	P.rays.Size, P.rays.Rotation, P.rays.ImageTransparency, P.rays.ImageColor3 = UDim2.fromScale(size / SIDE, size / SIDE), T * 5, 1 - alpha * (1 - 0.7 * hush), tint

	---- him
	for _, k in me.Track do -- a pose shows a frame after it is set: one that comes with a cut is set, whole, the frame before
		if k.Cut and T + dt >= k[1] then
			k[1], k.Cut = T - 0.1, nil
		end
	end
	me:ShowWings(T < K.hero) -- in the last picture he has the big ones
	me.Flying, me.Grounded, me.Roll = false, true, 0
	local extra = nil
	if T < K.light then
		me.Feet = w.Space * CF(0, 0, 33 + 9.5 * (K.light - T)) -- to where the next picture finds him
		me.Look = w.P(0, 34, 0)
	elseif T < K.press then
		me.Feet = w.Space * CF(0, 0, 33)
		me.Look = if T < K.light + 0.55 then S.lamp.Parent.Position else w.P(0, 40, 0)
	elseif T < K.beat then
		me.Feet = w.Space * CF(STAND + V(0, 0, w.lean))
		me.Look = w.Space * (TOUCH + V(0, 1 + 16 * span(T, K.sink, K.hush), 0))
	elseif T < K.burst and not (w.Calm and T >= K.wings) then
		-- the beat throws him off his feet and down the path; he comes to a stop at its end
		local u = 1 - (1 - span(T, K.beat, K.beat + 0.95)) ^ 2.4
		local p = STAND:Lerp(LAST, u)
		local ground = if p.Z < 20 then 4 elseif p.Z < 28 then 2 else 0
		local y = math.max(ground, 4 - 12 * u + 11 * math.sin(math.pi * math.min(u * 1.7, 1)))
		local pull = if w.evolves then smooth(span(T, K.open + 0.45, K.close)) else 0 -- and is drawn back a little as they close
		me.Grounded = y <= ground + 0.05
		me.Feet = w.Space * CF(p.X, y, p.Z - 5 * pull)
		me.Look = w.P(if w.evolves then 60 * math.sin(3 * (T - K.open)) * pull * (1 - span(T, K.close, K.close + 0.2)) else 0, if T < K.wings then 30 else 105 - 60 * pull, 0)
		local gust = dying(T, K.beat, 1.6) + 0.7 * pull
		STILL.Neck, STILL.Waist = V(0.05 * math.sin(T * 41) * gust, 0, 0), V(0, 0, 0.05 * math.sin(T * 33) * gust)
		extra = STILL
		if me.Grounded and T > w.skid and (T < K.beat + 0.8 or pull > 0.1 and T < K.close) then -- his heels plough the path
			w.skid = T + 0.1
			w.FX.Dust({ At = me.Feet.Position + V(0, 0.4, 0), N = 9, R = 1.2, Out = 22, S0 = 1.4, S1 = 5, Life = 0.9, Color = WHITE:Lerp(light, 0.1), Alpha = 0.4, Dir = V(0, 0.4, -1), Spread = 0.7 })
			w.FX.Chunks({ At = me.Feet.Position + V(0, 0.5, 0), N = 4, R = 1, Dir = V(0, 0.8, -0.6), Spread = 0.8, Speed = 26, Size = { 0.25, 0.6 }, Life = 0.8, G = 60, Colors = { rgb(104, 204, 84), rgb(236, 226, 206) } })
		end
	elseif T < K.hero then
		-- the burst carries him off the island and over the clouds, until his wings catch him
		local t = if w.Calm then 1 else span(T, K.burst, K.burst + 1.15)
		local u = smooth(t)
		local at = w.Lens(if w.Calm then K.hero else T) + V(-4, -2.7, -24):Lerp(V(-13, 0.5, -34), u)
		at += V(0, 5 * math.sin(math.pi * math.min(t * 1.6, 1)) - 1.4 * math.sin(math.pi * span(t, 0.6, 1)) + 0.5 * math.sin(T * 2.1) * t, 0)
		me.Grounded = false
		me.Feet = w.Space * CF(at) * CFrame.Angles(math.rad(26) * math.sin(math.pi * math.min(t * 1.35, 1)), 0, math.rad(9) * math.sin(math.pi * 2 * t) * (1 - t))
		me.Look = w.P(0, 150, 0)
	else
		me.Grounded = false
		me.Feet = w.Space * CF(soar) * CFrame.Angles(0, math.pi, 0)
		me.Look = if T < K.hero + 0.3 then nil else w.Space * (soar + V(2, 13, 60))
	end
	me.Extra = if w.Calm then nil else extra
	if T < K.burst then
		me:Mode(if T >= K.beat and T < K.wings then "shake" else "idle")
	elseif T < K.burst + 0.6 then
		me:Mode("flare")
	end
end

-- after the bodies: the small medal turns over his open hand, then goes under it into the heart
function Tree.Late(w, film)
	local S, me, K, T = w.Set, w.Me, w.K, film.T
	if T > K.sink - 0.1 and T < K.beat and not w.Calm then -- arms are not all of one length: he steps up until his palm lies on the gold
		local p = w.Space:PointToObjectSpace(me.Hand.Position)
		w.lean = math.clamp(w.lean + 0.3 * (gold(p.Y) + 0.15 - p.Z), -1.5, 1.5)
	end
	local shows = T < K.sink + 0.12
	if shows then
		local palm = me.Hand.Position
		local float = V(0, 1.4 + 0.1 * math.sin(T * 3), 0)
		local p = w.Space:PointToObjectSpace(palm)
		local lay = smooth(span(T, K.press, K.sink)) -- between his palm and the gold, flat
		local at = (palm + float):Lerp(w.P(p.X, p.Y + 0.25, math.max(gold(p.Y) + 0.1, p.Z - 0.5)), lay)
		local k = 1 - smooth(span(T, K.sink - 0.05, K.sink + 0.12))
		local spin = if T < K.press then 2.6 * math.sin(T * 1.7) * 0.25 else 0
		local lens = (if T < K.light then workspace.CurrentCamera.CFrame.Position else w.P(6, 4, 24)) - at -- not the camera's place: in the frame of the cut it is still in the shot before
		S.small:PivotTo(CF(at) * CFrame.Angles(0, (math.atan2(lens.X, lens.Z) + spin) * (1 - lay), 0) * CF(0, 20 * 0.045, 0))
		S.lamp.Parent.Position = at + V(0, 0.2, 0)
		S.lamp.Brightness = 0.25 * math.max(k, 0.4)
	elseif S.small.Parent then
		S.small.Parent = nil
	end
	if shows and not S.small.Parent then
		S.small.Parent = w.Folder
	end
end

function Tree.Clean(w)
	local S = w.Set
	S.wings.Rig.Finish()
	S.wings.Hot(0, WHITE)
	S.small.Parent = nil
	S.lamp.Brightness, S.glow.Brightness = 0, 0
	for _, e in w.stars or {} do
		e.Enabled = true
	end
end

------------------------------------------------------------------------------------------------------------ what the window asks for

-- A group's first level and every next look of the wings, each of them a kind of its own: a kind comes once in a player's life, so
-- Cinematics never takes it for a quick repeat. A first level this soon after another of these films gets the short cut
local REPEAT = 90
local cine, last, asked = nil, -1000, nil
function Tree.Install()
	if not cine then
		cine = require(Client:WaitForChild("Cinematics"))
		local def = { Weight = "Scene", SkipAfter = 1, Film = Tree }
		function def.Seconds(_, full)
			return if full then 26 else 1
		end
		function def.Short(d)
			return d.Repeat == true
		end
		for n = 2, #Wings.LOOKS do
			cine.Register("SkyTree" .. n, def)
		end
		for _, b in BOUGHS do
			cine.Register("SkyTree" .. b[1], def)
		end
		cine.Finished:Connect(function(kind, how)
			local d = asked
			if d and d.Kind == kind then
				asked, last = nil, if how == "drop" then last else os.clock()
				d.Done(how)
			end
		end)
	end
	return cine
end

-- a level was bought: d = { Key, Level, From, To } as above and Done(how). True: the film plays, closes the open window as it starts and
-- calls Done in the hub once everything is given back ("end", "skip"; "abort": a flight or a death took over; "drop": it could not
-- start after all, the window is still open). False: it does not play, and Done is never called
function Tree.Buy(d)
	local auto = game:GetService("Players").LocalPlayer:GetAttribute("AutoTest")
	if asked or not BOUGHS[d.Key] or (type(auto) == "string" and auto ~= "") or not Sets.Ready() or Tree.Install().IsPlaying() then
		return false
	end
	if not ReplicatedStorage.Assets.FilmSets:FindFirstChild("TreeHeart") then -- its own models come as one pack: one of them stands for all
		return false
	end
	local new = Wings.LookAt(d.To)
	local evolves = new > Wings.LookAt(d.From)
	d.Kind, d.Repeat = "SkyTree" .. (if evolves then new else BOUGHS[d.Key][1]), not evolves and os.clock() - last < REPEAT
	asked = d
	if not cine.Request(d.Kind, d, { Ttl = 1 }) then
		asked = nil
	end
	return asked ~= nil
end

return Tree
