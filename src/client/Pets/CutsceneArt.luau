--!strict
-- CutsceneArt (2026-12-19, the after-fall remake): the ONE loader of the scene's three models. Each comes from
-- ReplicatedStorage.Assets.Cutscene.<Name> once tools/cutscene_swap.py has installed the art (tools/art/aeolus.py,
-- storm_cloud.py, crash_site.py: anchored parts with JointParent attributes and a "Joint" attachment at each hinge, the
-- pet contract), and until then from a simple stand-in built here with the same part names and joints, so swapping the
-- art changes nothing else.
--   Aeolus()          the storm god on his cloud: { model, real, Place(cf), Pose(name, secs), Step(dt), Anchor(name), Destroy() }
--   StormCloud()      a little storm cloud (2026-12-20, storyboards v3; it took the wind jar's place): { model, real,
--                     puffs = { { p, rest, size, joint } }, core, anchors = { Socket, Core, Mouth, Top }, tall, wide,
--                     window = Vector3(width, height, height seen over the lips), Destroy() } (pivot = bottom centre)
--   CrashSite(zone)   the crash site, pivot = its Root (the ground under the pile): (model, real). The art is the whole
--                     island, dressed for the section; the stand-in is a ring of broken marble columns (WakeSets adds the
--                     pile and keeps the Day 9 isle under it).
--   SiteAnchors(real) the site's anchors from its Root: Jar1..3, PlayerLand, CamPick, PickAim, CamWide, WideAim
-- The install contract (tools/cutscene_swap.py): Assets.Cutscene.<Name> is a Model of anchored parts named as the art's
-- JSON "parts"; it may carry the JSON's tables as JSON string attributes "Anchors", "Dressing", "Roles" and "Poses". The
-- built-in copies below are the 2026-12-19 exports and serve when an attribute is missing.
-- Poses (Aeolus): the JSON "poses" table of tools/art/aeolus.py, degrees about each bone's Joint in model axes, parent
-- first (tools/art/cutkit.py): T[bone] = T[parent] * CFrame.new(J + d) * CFrame.Angles(rx, ry, rz) * CFrame.new(-J);
-- a pose names the eyes and mouth it shows, puff scales the cheeks, wobble shakes some joints. An installed model may
-- carry its own table as a JSON string attribute "Poses"; the copy below is the 2026-12-19 export.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local HttpService = game:GetService("HttpService")

local M = {}

-- the art's meshes and textures load at join, not at the first landing (a 2026-12-19 capture's first landing hitched
-- about half a second when the site first showed, which held every later beat back)
task.spawn(function()
	local assets = ReplicatedStorage:WaitForChild("Assets", 30)
	local art = assets and assets:FindFirstChild("Cutscene")
	if art then
		pcall(function()
			game:GetService("ContentProvider"):PreloadAsync({ art })
		end)
	end
end)

local rad, sin, PI = math.rad, math.sin, math.pi
local RGB = Color3.fromRGB

local POSES: any = {
	Glare = { joints = { Head = { -6, 0, 0 } }, eyes = "Eyes", mouth = "Mouth", puff = 1.0 },
	Puff = { joints = { Torso = { 5, 0, 0 }, Head = { 10, 0, 0 }, BrowL = { 0, 0, -10 }, BrowR = { 0, 0, 10 }, UpperArmL = { -10.2, 8.8, -17.9 }, UpperArmR = { -9.5, -10.1, 19.7 } },
		eyes = "Eyes", mouth = "MouthPuff", puff = 1.55 },
	Blow = { joints = { Torso = { -9, 0, 0 }, Head = { -12, 0, 0 }, Beard = { -5, 0, 0 }, BrowL = { 0, 0, -12 }, BrowR = { 0, 0, 12 }, UpperArmL = { -16.3, 16.8, -11.6 }, UpperArmR = { -16.5, -19.4, 13.6 } },
		eyes = "Eyes", mouth = "MouthBlow", puff = 1.4 },
	FistShake = { joints = { Head = { -4, -10, 0 }, BrowL = { 0, 0, -14 }, BrowR = { 0, 0, 14 }, UpperArmL = { -13.9, -21.5, -87.7 }, LowerArmL = { 74.1, 40.0, -121.1 } },
		eyes = "Eyes", mouth = "MouthGrit", puff = 1.0, wobble = { LowerArmL = { 14, 0, 0 }, hz = 7 } },
	Laugh = { joints = { Torso = { 7, 0, 0 }, Head = { 18, 0, 0 }, Beard = { -12, 0, 0, 0, -1.1, 0 }, BrowL = { 0, 0, 22, 0, 0.3, 0 }, BrowR = { 0, 0, -22, 0, 0.3, 0 }, UpperArmL = { 26.2, -17.0, 18.0 }, LowerArmL = { 8.9, -1.3, 9.7 } },
		eyes = "EyesShut", mouth = "MouthLaugh", puff = 1.0, wobble = { Torso = { 3, 0, 0 }, Head = { 5, 0, 0 }, hz = 9 } },
}
local ALT_EYES = { "Eyes", "EyesShut" }
local ALT_MOUTH = { "Mouth", "MouthPuff", "MouthBlow", "MouthLaugh", "MouthGrit" }
-- model space anchors (bottom centre origin, front -Z), as the art's JSON gives them
local ANCHORS: { [string]: Vector3 } = {
	Face = Vector3.new(0.32, 31.1, -8.8), Mouth = Vector3.new(0.32, 27.1, -11), Jar1 = Vector3.new(-16.4, 11.5, -8.4),
	Jar2 = Vector3.new(-20.3, 11.5, -6.2), Jar3 = Vector3.new(-23.8, 10.9, -3.2),
}

local function art(name: string): Model?
	local a = ReplicatedStorage:FindFirstChild("Assets")
	local c = a and a:FindFirstChild("Cutscene")
	local m = c and c:FindFirstChild(name)
	return if m and m:IsA("Model") then m:Clone() else nil
end

local function quiet(p: BasePart)
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
end

-- a stand-in piece of bone `bone` (model space, front -Z)
local function piece(m: Model, bone: string, size: Vector3, cf: CFrame, color: Color3, shape: Enum.PartType?, material: Enum.Material?): Part
	local p = Instance.new("Part")
	p.Name = bone
	p.Size, p.CFrame, p.Color = size, cf, color
	p.Shape = shape or Enum.PartType.Block
	p.Material = material or Enum.Material.SmoothPlastic
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	quiet(p)
	p:SetAttribute("Bone", bone)
	p.Parent = m
	return p
end
-- the bone's hinge (model space) and its parent bone, on the bone's first piece
local function joint(m: Model, bone: string, at: Vector3, parent: string?)
	for _, c in m:GetChildren() do
		if c:IsA("BasePart") and c:GetAttribute("Bone") == bone and not c:FindFirstChild("Joint") then
			local a = Instance.new("Attachment")
			a.Name = "Joint"
			a.CFrame = c.CFrame:ToObjectSpace(CFrame.new(at))
			a.Parent = c
			if parent then
				c:SetAttribute("JointParent", parent)
			end
			return
		end
	end
end

-- Aeolus stand-in: about 39 studs from the cloud's foot to the hair, the art's size; a grumpy blocky face that reads far off
local function standInAeolus(): Model
	local m = Instance.new("Model")
	m.Name = "Aeolus"
	local cloudD, cloud, cloudL = RGB(42, 12, 102), RGB(79, 33, 168), RGB(140, 102, 230) -- UITheme.Looks.slab Edge, Wall, Tray
	local skin, robe, gold, hair, beard = RGB(241, 201, 165), RGB(84, 104, 178), RGB(255, 192, 36), RGB(178, 186, 206), RGB(222, 228, 240)
	for i, b in { { -16, 6, 0, 16 }, { -6, 8, 2, 18 }, { 6, 8, 1, 18 }, { 16, 6, -1, 15 }, { -24, 4, 2, 11 }, { 24, 4, 1, 11 }, { 0, 4, -6, 14 }, { -10, 3, 7, 12 }, { 10, 3, 7, 12 } } do
		piece(m, "Cloud", Vector3.one * b[4], CFrame.new(b[1], b[2] + b[4] * 0.25, b[3]), if i % 3 == 0 then cloudL elseif i % 2 == 0 then cloud else cloudD, Enum.PartType.Ball)
	end
	joint(m, "Cloud", Vector3.new(0.3, 8.3, -1.9))
	local bolt = piece(m, "Lightning", Vector3.new(1.2, 9, 0.6), CFrame.new(-8, 2, -8) * CFrame.Angles(0, 0, rad(18)), RGB(255, 250, 170), nil, Enum.Material.Neon)
	joint(m, "Lightning", Vector3.new(0.3, 8.3, -1.9), "Cloud")
	bolt.Name = "Lightning"
	piece(m, "Torso", Vector3.new(14, 13, 8), CFrame.new(0.3, 17, -1), robe)
	piece(m, "Torso", Vector3.new(14.4, 2, 8.4), CFrame.new(0.3, 15, -1) * CFrame.Angles(0, 0, rad(-12)), RGB(150, 170, 226)) -- the sash
	joint(m, "Torso", Vector3.new(0.3, 10.9, -1.1), "Cloud")
	piece(m, "Head", Vector3.new(9, 8.5, 8), CFrame.new(0.3, 28, -3), skin)
	for _, h in { { -4, 33, 0, 6 }, { 4, 33, 0, 6 }, { 0, 34.5, -1, 7 }, { -5.5, 30, 1.5, 5 }, { 5.5, 30, 1.5, 5 }, { 0, 31, 3, 7 } } do -- storm-cloud hair
		piece(m, "Head", Vector3.one * h[4], CFrame.new(h[1] + 0.3, h[2], h[3]), hair, Enum.PartType.Ball)
	end
	for i = 0, 6 do -- the gold laurel round the brow
		local a = rad(-70 + i * 23)
		piece(m, "Head", Vector3.new(1.6, 0.8, 2.6), CFrame.new(0.3 + 5 * sin(a), 32.4, -3 - 4.6 * math.cos(a)) * CFrame.Angles(0, -a, rad(25)), gold)
	end
	piece(m, "Head", Vector3.new(1.6, 2.2, 1.4), CFrame.new(0.3, 27.6, -7.4), RGB(232, 160, 128)) -- the nose
	joint(m, "Head", Vector3.new(0.3, 24.4, -2.4), "Torso")
	for _, s in { -1, 1 } do
		piece(m, "Eyes", Vector3.new(1.9, 1.5, 0.4), CFrame.new(0.3 + s * 2.1, 29.6, -7.1), RGB(250, 250, 252))
		piece(m, "Eyes", Vector3.new(0.9, 1.1, 0.3), CFrame.new(0.3 + s * 1.95, 29.5, -7.35), RGB(24, 26, 38))
		piece(m, "EyesShut", Vector3.new(2, 0.4, 0.4), CFrame.new(0.3 + s * 2.1, 29.4, -7.2) * CFrame.Angles(0, 0, rad(-s * 12)), RGB(58, 62, 86))
	end
	joint(m, "Eyes", Vector3.new(0.3, 24.4, -2.4), "Head")
	joint(m, "EyesShut", Vector3.new(0.3, 24.4, -2.4), "Head")
	-- grumpy V brows, low over the eyes on the inside
	piece(m, "BrowL", Vector3.new(3, 0.9, 0.8), CFrame.new(-1.8, 31.2, -7.2) * CFrame.Angles(0, 0, rad(-24)), RGB(58, 62, 86))
	joint(m, "BrowL", Vector3.new(-2.1, 31.2, -7.2), "Head")
	piece(m, "BrowR", Vector3.new(3, 0.9, 0.8), CFrame.new(2.4, 31.2, -7.2) * CFrame.Angles(0, 0, rad(24)), RGB(58, 62, 86))
	joint(m, "BrowR", Vector3.new(2.7, 31.2, -7.2), "Head")
	for _, s in { -1, 1 } do
		piece(m, "Cheeks", Vector3.new(2.6, 2.2, 1.6), CFrame.new(0.3 + s * 3.2, 26.8, -6.6), RGB(240, 160, 146), Enum.PartType.Ball)
	end
	joint(m, "Cheeks", Vector3.new(0.3, 27.4, -6.8), "Head")
	piece(m, "Mouth", Vector3.new(2.6, 0.5, 0.4), CFrame.new(0.3, 25.6, -7.1) * CFrame.Angles(0, 0, rad(4)), RGB(86, 30, 36))
	piece(m, "MouthPuff", Vector3.new(1.4, 0.7, 0.4), CFrame.new(0.3, 25.6, -7.2), RGB(200, 80, 86))
	piece(m, "MouthBlow", Vector3.new(1.8, 1.8, 0.6), CFrame.new(0.3, 25.5, -7.2), RGB(86, 30, 36), Enum.PartType.Ball)
	piece(m, "MouthLaugh", Vector3.new(3.2, 1.4, 0.4), CFrame.new(0.3, 25.4, -7.1), RGB(86, 30, 36))
	piece(m, "MouthGrit", Vector3.new(3, 0.9, 0.4), CFrame.new(0.3, 25.6, -7.1), RGB(250, 248, 240))
	for _, n in ALT_MOUTH do
		joint(m, n, Vector3.new(0.3, 24.4, -2.4), "Head")
	end
	for i, b in { { 0, 22.6, -5.6, 6.5 }, { -3, 23.6, -5, 4.5 }, { 3.6, 23.6, -5, 4.5 }, { 0.3, 20.4, -4.6, 4.6 } } do -- the cloud beard
		piece(m, "Beard", Vector3.one * b[4], CFrame.new(b[1] + 0.3, b[2], b[3]), if i == 1 then beard else RGB(194, 202, 222), Enum.PartType.Ball)
	end
	joint(m, "Beard", Vector3.new(0.3, 26.4, -6.2), "Head")
	-- arms: his left (-X here, the art's) akimbo, his right forward round the wind bag's neck
	for _, side in { { "L", -1 }, { "R", 1 } } do
		local n, s = side[1], side[2]
		piece(m, "UpperArm" .. n, Vector3.new(4, 7, 4), CFrame.new(s * 9.6, 19.6, -0.4) * CFrame.Angles(0, 0, rad(s * 35)), robe)
		joint(m, "UpperArm" .. n, Vector3.new(s * 9.6, 22.1, -0.9), "Torso")
		piece(m, "LowerArm" .. n, Vector3.new(3.4, 6, 3.4), CFrame.new(s * 13.6, 16, -1.6) * CFrame.Angles(rad(-20), 0, rad(-s * 25)), skin)
		piece(m, "LowerArm" .. n, Vector3.new(3.8, 1.4, 3.8), CFrame.new(s * 14.6, 14.6, -2) * CFrame.Angles(rad(-20), 0, rad(-s * 25)), gold) -- bracer
		joint(m, "LowerArm" .. n, Vector3.new(s * 14.5, 17.1, 0.4), "UpperArm" .. n)
		piece(m, "Hand" .. n, Vector3.new(3, 3, 3), CFrame.new(s * 12, 13.6, -3), skin)
		joint(m, "Hand" .. n, Vector3.new(s * 11.5, 13.9, -3), "LowerArm" .. n)
	end
	piece(m, "WindBag", Vector3.new(5.5, 6, 5.5), CFrame.new(15.5, 10.6, -5.2), RGB(150, 96, 52), Enum.PartType.Ball)
	piece(m, "WindBag", Vector3.new(1.6, 1.4, 1.6), CFrame.new(13.6, 13.2, -4), RGB(112, 68, 36)) -- its tied neck
	joint(m, "WindBag", Vector3.new(13.4, 13.6, -4), "HandR")
	m.WorldPivot = CFrame.new()
	return m
end

-- the poser: bones parent first, each with its pieces' rest CFrames (pivot space) and its hinge
type Bone = { name: string, parent: string?, J: Vector3, pieces: { { p: BasePart, rest: CFrame, size: Vector3, tr: number } } }
local function bonesOf(m: Model): { Bone }
	local pivot = m:GetPivot()
	local by: { [string]: Bone } = {}
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			local name = tostring(d:GetAttribute("Bone") or d.Name)
			local b = by[name]
			if not b then
				b = { name = name, J = pivot:PointToObjectSpace(d.Position), pieces = {} }
				by[name] = b
			end
			local j = d:FindFirstChild("Joint")
			if j and j:IsA("Attachment") then
				b.J = pivot:PointToObjectSpace(j.WorldPosition)
				local jp = d:GetAttribute("JointParent")
				b.parent = if type(jp) == "string" and jp ~= "" then jp else nil
			end
			-- a part hidden at rest (the other eyes and mouths, the lightning) shows solid when a pose names it
			table.insert(b.pieces, { p = d, rest = pivot:ToObjectSpace(d.CFrame), size = d.Size, tr = if d.Transparency >= 0.99 then 0 else d.Transparency })
		end
	end
	local out: { Bone } = {}
	local depth: { [string]: number } = {}
	local function depthOf(b: Bone, n: number): number
		if n > 20 or not b.parent or not by[b.parent] then
			return 0
		end
		depth[b.name] = depth[b.name] or 1 + depthOf(by[b.parent], n + 1)
		return depth[b.name]
	end
	for _, b in by do
		depthOf(b, 0)
		table.insert(out, b)
	end
	table.sort(out, function(a, b)
		return (depth[a.name] or 0) < (depth[b.name] or 0)
	end)
	return out
end

local function anglesOf(pose: any, bone: string): { number }
	local j = pose and pose.joints and pose.joints[bone]
	return if type(j) == "table" then j else { 0, 0, 0 }
end

function M.Aeolus(): any
	local m = art("Aeolus")
	local real = m ~= nil
	local poses = POSES
	if m then
		local js = m:GetAttribute("Poses")
		if type(js) == "string" then
			local ok, t = pcall(HttpService.JSONDecode, HttpService, js)
			if ok and type(t) == "table" then
				poses = t
			end
		end
	else
		m = standInAeolus()
	end
	local model = m :: Model
	model.Name = "CutsceneAeolus"
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			quiet(d)
		end
	end
	local bones = bonesOf(model)
	local A: any = { model = model, real = real }
	local place = model:GetPivot()
	-- the installed art's anchors: Attachments on its Root, in the model's space
	local anchors = table.clone(ANCHORS)
	local root = if real then model.PrimaryPart or model:FindFirstChild("Root") else nil
	if root and root:IsA("BasePart") then
		for _, a in root:GetChildren() do
			if a:IsA("Attachment") and ANCHORS[a.Name] then
				anchors[a.Name] = place:PointToObjectSpace(a.WorldPosition)
			end
		end
	end
	local from, to, u, dur, clock = poses.Glare, poses.Glare, 1, 1, 0
	local hiddenAtRest: { [string]: boolean } = { EyesShut = true, MouthPuff = true, MouthBlow = true, MouthLaugh = true, MouthGrit = true, Lightning = true }
	local flash = 0 -- seconds of lightning left
	local function show(bone: Bone, on: boolean)
		for _, q in bone.pieces do
			q.p.Transparency = if on then q.tr else 1
		end
	end
	local function apply()
		local e = u * u * (3 - 2 * u)
		local T: { [string]: CFrame } = {}
		local wob = to.wobble
		for _, b in bones do
			local a, c = anglesOf(from, b.name), anglesOf(to, b.name)
			local function mix(i: number): number
				return (a[i] or 0) + ((c[i] or 0) - (a[i] or 0)) * e
			end
			local rx, ry, rz = mix(1), mix(2), mix(3)
			if wob and type(wob[b.name]) == "table" then
				local w = sin(clock * (tonumber(wob.hz) or 6) * 2 * PI) * e
				rx += (wob[b.name][1] or 0) * w
				ry += (wob[b.name][2] or 0) * w
				rz += (wob[b.name][3] or 0) * w
			end
			local d = Vector3.new(mix(4), mix(5), mix(6))
			local pT = if b.parent and T[b.parent] then T[b.parent] else CFrame.identity
			local t = pT * CFrame.new(b.J + d) * CFrame.Angles(rad(rx), rad(ry), rad(rz)) * CFrame.new(-b.J)
			T[b.name] = t
			local puff = if b.name == "Cheeks" then (tonumber(from.puff) or 1) + ((tonumber(to.puff) or 1) - (tonumber(from.puff) or 1)) * e else 1
			for _, q in b.pieces do
				if puff ~= 1 then -- the cheeks swell about their hinge
					local r = q.rest
					q.p.Size = q.size * puff
					q.p.CFrame = place * t * CFrame.new(b.J + (r.Position - b.J) * puff) * r.Rotation
				else
					q.p.CFrame = place * t * q.rest
				end
			end
		end
		local eyes, mouth = to.eyes or "Eyes", to.mouth or "Mouth"
		for _, b in bones do
			if table.find(ALT_EYES, b.name) then
				show(b, b.name == eyes)
			elseif table.find(ALT_MOUTH, b.name) then
				show(b, b.name == mouth)
			elseif b.name == "Lightning" then
				show(b, flash > 0 and (clock * 14) % 1 < 0.6)
			elseif hiddenAtRest[b.name] then
				show(b, false)
			end
		end
	end
	function A.Place(cf: CFrame)
		place = cf
		apply()
	end
	function A.Pose(name: string, seconds: number)
		local p = poses[name]
		if not p then
			return
		end
		from, to, u, dur = to, p, 0, math.max(seconds, 0.01)
		if seconds <= 0 then
			from, u = p, 1
		end
	end
	function A.Flash(seconds: number) -- lightning flickers in his cloud
		flash = seconds
	end
	function A.Step(dt: number)
		clock += dt
		u = math.min(1, u + dt / dur)
		flash = math.max(0, flash - dt)
		apply()
	end
	function A.Anchor(name: string): Vector3
		return place * (anchors[name] or Vector3.new(0, 28, -8))
	end
	function A.Destroy()
		model:Destroy()
	end
	apply()
	return A
end

-- an attribute's JSON (the art's anchors and notes), nil when missing or broken
local function jsonAttr(m: Instance, name: string): any
	local s = m:GetAttribute(name)
	if type(s) ~= "string" then
		return nil
	end
	local ok, v = pcall(HttpService.JSONDecode, HttpService, s)
	return if ok then v else nil
end

-- the storm cloud's stand-in (tools/art/storm_cloud.py's shape in balls): about 3.7 studs wide, 2.2 tall, a lit disc
-- in a front hollow; the same part names as the art (Body, Puff2.., Core)
local CLOUD_ANCHORS: { [string]: Vector3 } = { Socket = Vector3.new(0, 0.37, -0.39), Core = Vector3.new(0, 1.18, -0.665),
	Mouth = Vector3.new(0, 1.18, -1.015), Top = Vector3.new(0, 2.28, -0.115) }
local function standInCloud(): Model
	local m = Instance.new("Model")
	m.Name = "StormCloud"
	local wall, tray = RGB(79, 33, 168), RGB(140, 102, 230)
	for i, b in { { 0, 1.7, -0.1, 1.5 }, { 1.24, 1.0, -0.1, 1.2 }, { 0.72, 1.5, -0.1, 1.4 }, { -0.72, 1.5, -0.1, 1.4 }, { -1.24, 1.0, -0.1, 1.2 },
		{ 0.64, 0.75, -0.1, 1.3 }, { -0.64, 0.75, -0.1, 1.3 }, { 0, 0.6, 0.6, 1.6 }, { 0, 1.4, 0.7, 1.7 }, { 0.6, 0.35, -0.75, 0.6 }, { -0.6, 0.35, -0.75, 0.6 } } do
		local p = piece(m, if i == 1 then "Body" else "Puff" .. i, Vector3.one * b[4], CFrame.new(b[1], b[2], b[3]), if b[2] > 1.2 then tray else wall, Enum.PartType.Ball)
		joint(m, p.Name, Vector3.new(b[1], b[2], b[3]), if i == 1 then nil else "Body")
	end
	local core = piece(m, "Core", Vector3.new(0.1, 1.5, 2.1), CFrame.new(0, 1.18, -0.62) * CFrame.Angles(0, rad(90), 0), RGB(255, 255, 255), Enum.PartType.Cylinder, Enum.Material.Neon)
	core:SetAttribute("Kind", "glow")
	joint(m, "Core", CLOUD_ANCHORS.Core, "Body")
	local root = piece(m, "Root", Vector3.one * 0.05, CFrame.new(), wall)
	root.Transparency = 1
	for k, v in CLOUD_ANCHORS do
		local a = Instance.new("Attachment")
		a.Name = k
		a.Position = v
		a.Parent = root
	end
	m.WorldPivot = CFrame.new()
	return m
end

function M.StormCloud(): any
	local m = art("StormCloud")
	local real = m ~= nil
	local model = (m or standInCloud()) :: Model
	local root = model:FindFirstChild("Root") :: BasePart?
	local pivot = if root then CFrame.new(root.Position) else CFrame.new() -- the Root sits at the bottom centre
	model.PrimaryPart = nil -- StormClouds moves the pieces itself; the pivot is free
	model.WorldPivot = pivot
	local C: any = { model = model, real = real, puffs = {}, anchors = {}, tall = 2.25, wide = 3.6, window = Vector3.new(2.3, 1.64, 1.26) }
	local box = jsonAttr(model, "Cloud")
	local win = if type(box) == "table" then box.window else nil
	if type(win) == "table" and #win >= 3 then
		C.window = Vector3.new(tonumber(win[1]) or 2.3, tonumber(win[2]) or 1.64, tonumber(win[3]) or 1.26)
	end
	local lo, hi = Vector3.one * math.huge, -Vector3.one * math.huge
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") and d ~= root then
			d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch = true, false, false, false
			local rest = pivot:ToObjectSpace(d.CFrame)
			local j = d:FindFirstChild("Joint") :: Attachment?
			local e = { p = d, rest = rest, size = d.Size, joint = if j then pivot:PointToObjectSpace(j.WorldPosition) else rest.Position }
			if d.Name == "Core" or d:GetAttribute("Kind") == "glow" then
				d.CastShadow = false
				C.core = e
			else
				table.insert(C.puffs, e)
				local h = (d.CFrame.RightVector:Abs() * d.Size.X + d.CFrame.UpVector:Abs() * d.Size.Y + d.CFrame.LookVector:Abs() * d.Size.Z) / 2
				lo, hi = lo:Min(rest.Position - h), hi:Max(rest.Position + h)
			end
		end
	end
	if #C.puffs > 0 then
		C.tall, C.wide = hi.Y - math.min(lo.Y, 0), math.max(hi.X - lo.X, hi.Z - lo.Z)
	end
	for k, v in CLOUD_ANCHORS do
		local a = root and root:FindFirstChild(k)
		C.anchors[k] = if a and a:IsA("Attachment") then pivot:PointToObjectSpace(a.WorldPosition) else v
	end
	function C.Destroy()
		model:Destroy()
	end
	return C
end

-- CrashSite.json (2026-12-19, as installed by tools/cutscene_swap.py): anchors in the model's space, and the parts each
-- dressing role colours. The installed model's own anchors (Attachments on its Root) win over these.
local SITE: { [string]: Vector3 } = {
	Root = Vector3.new(-2.16, 17.28, 1.2), PlayerLand = Vector3.new(-2.16, 19.58, 1.2), Jar1 = Vector3.new(3.84, 17.28, -7.2),
	Jar2 = Vector3.new(8.04, 17.28, -1.8), Jar3 = Vector3.new(6.24, 17.28, 4.2), CamPick = Vector3.new(-1.56, 22.28, 14.2),
	PickAim = Vector3.new(4.64, 18.48, -1.8), CamWide = Vector3.new(-2.16, 24.28, 27.2), WideAim = Vector3.new(-0.16, 20.28, -4.8),
}
local ROLES: any = { Top = { "Top" }, Rock = { "Rock" }, Trim = { "Trim", "TrimBands" }, Mound = { "Mound" },
	Cover = { Leaves = { "Leaves1", "Leaves2", "Leaves3" }, Puffs = { "Puffs1", "Puffs2", "Puffs3" }, Grains = { "Grains1", "Grains2", "Grains3" }, Stars = { "Stars1", "Stars2", "Stars3" } },
	Dress = { "Tufts", "Flowers", "Boulders", "Crystals", "Lamps", "LampGlow" } }

local function vec(t: any): Vector3?
	return if type(t) == "table" and #t >= 3 then Vector3.new(tonumber(t[1]) or 0, tonumber(t[2]) or 0, tonumber(t[3]) or 0) else nil
end
local function rgbOf(t: any): Color3?
	return if type(t) == "table" and #t >= 3 then RGB(tonumber(t[1]) or 255, tonumber(t[2]) or 255, tonumber(t[3]) or 255) else nil
end

-- the installed art's columns and solid props as boxes round its Root (lo x, y, z, hi x, y, z), measured from
-- assets/models/Cutscene/CrashSite.glb on 2026-12-19: WakeReveal turns a shot round its subject until its line clears
-- them (the merged Marble mesh cannot fade one column at a time). shortcut: measured once; measure again if the art moves.
local SITE_BLOCKS: { { number } } = {
	{ 15.23, -1.15, -2.46, 18.37, 7.58, 0.45 },
	{ 0.45, -1.15, -17.25, 14.11, 12.06, -9.86 },
	{ 10.98, -1.15, 7.84, 14.11, 9.38, 10.98 },
	{ -10.08, -1.15, 7.84, -6.94, 5.57, 10.98 },
	{ -14.34, -1.15, -2.46, -11.2, 11.39, 0.45 },
	{ 15.23, -0.26, 3.14, 17.92, 1.98, 6.05 },
	{ -6.5, -0.48, 10.08, -2.69, 0.86, 13.89 },
	{ -12.99, -0.26, 2.02, -10.08, 1.98, 6.94 },
	{ -7.04, -0.05, 7.61, -5.22, 1.65, 8.89 },
	{ -11.84, -0.05, -8.99, -10.02, 1.65, -7.71 },
	{ 12.36, -0.05, -8.79, 14.18, 1.65, -7.51 },
	{ -14.44, -0.05, 1.41, -12.62, 1.65, 2.69 },
	{ -2.84, -0.05, -13.79, -1.02, 1.65, -12.51 },
	{ 2.56, -0.05, 12.41, 4.38, 1.65, 13.69 },
	{ -14.87, -0.32, -7.37, -11.53, 1.55, -4.63 },
	{ 16.08, -0.23, -7.04, 18.59, 1.06, -4.96 },
	{ -12.49, -0.17, 6.43, -9.42, 1.35, 9.05 },
	{ 4.12, -0.26, -17.31, 6.62, 1.12, -15.18 },
	{ -11.21, -0.28, -11.59, -9.88, 2.2, -10.63 },
	{ 14.98, -0.28, -10.59, 16.4, 2.2, -9.64 },
	{ -3.01, -0.28, 14.21, -1.47, 2.2, 15.16 },
	{ 9.08, -0.28, -14.99, 10.53, 2.2, -13.92 },
	{ -6.17, -0.1, -16.17, -5.03, 2.7, -15.03 },
	{ 7.43, -0.1, -17.57, 8.57, 2.7, -16.43 },
}
function M.SiteBlocks(real: boolean): { { lo: Vector3, hi: Vector3 } }
	local out = {}
	if real then
		for _, b in SITE_BLOCKS do
			table.insert(out, { lo = Vector3.new(b[1], b[2], b[3]), hi = Vector3.new(b[4], b[5], b[6]) })
		end
	end
	return out
end

local siteAnchors: { [string]: Vector3 } = SITE
-- the installed art's anchors (or, for the stand-in, the 2026-12-19 export's; its Jar1..3 marks are no longer used)
function M.SiteAnchors(real: boolean): { [string]: Vector3 }
	local from = if real then siteAnchors else SITE
	local root = from.Root or Vector3.zero
	local out: { [string]: Vector3 } = {}
	for k, v in from do
		out[k] = v - root
	end
	return out
end

-- the art's dressing for section `zone`: Top / Rock / Trim / Mound take its colours; of the cover families only its Cover
-- shows (in CoverColors); of the dress parts only those in Show, in their colours; the Neon list glows
local function dress(m: Model, zone: number)
	local all = jsonAttr(m, "Dressing") -- { dressing = { [section] = ... }, roles, marble, anchors, note }
	local per = if type(all) == "table" and type(all.dressing) == "table" then all.dressing else all
	local d = if type(per) == "table" then per[tostring(zone)] or per[zone] else nil
	local roles = (if type(all) == "table" and type(all.roles) == "table" then all.roles else nil) or ROLES
	local function each(names: any, fn: (BasePart) -> ())
		for _, n in if type(names) == "table" then names else {} do
			local p = m:FindFirstChild(tostring(n), true)
			if p and p:IsA("BasePart") then
				fn(p)
			end
		end
	end
	local cover = if type(d) == "table" and type(d.Cover) == "string" then d.Cover else "Leaves"
	for fam, names in (roles.Cover or {}) :: any do
		each(names, function(p)
			p.Transparency = if fam == cover then 0 else 1
		end)
	end
	local show = if type(d) == "table" and type(d.Show) == "table" then d.Show else {}
	each(roles.Dress, function(p)
		local c = rgbOf(show[p.Name])
		p.Transparency = if c then 0 else 1
		if c then
			p.Color = c
		end
	end)
	if type(d) ~= "table" then
		return -- no dressing installed: the art's own colours, one cover family, no extra dress
	end
	for _, role in { "Top", "Rock", "Trim", "Mound" } do
		local c = rgbOf(d[role])
		if c then
			each(roles[role], function(p)
				p.Color = c
			end)
		end
	end
	local cc = if type(d.CoverColors) == "table" then d.CoverColors else {}
	each((roles.Cover or {})[cover], function(p)
		local k = tonumber(string.match(p.Name, "(%d+)$")) or 1
		p.Color = rgbOf(cc[k]) or p.Color
	end)
	local neon: { [string]: boolean } = {}
	for _, n in if type(d.Neon) == "table" then d.Neon else {} do
		neon[tostring(n)] = true
	end
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") and neon[p.Name] then
			p.Material = Enum.Material.Neon
		end
	end
end

function M.CrashSite(zone: number?): (Model, boolean)
	local m = art("CrashSite")
	if m then
		-- the anchors: Attachments on the Root (the ground under the pile), else the Dressing table's, else SITE
		local root = m.PrimaryPart or m:FindFirstChild("Root")
		local got: { [string]: Vector3 } = {}
		if root and root:IsA("BasePart") then
			for _, a in root:GetChildren() do
				if a:IsA("Attachment") and a.Name ~= "Joint" then
					got[a.Name] = root.CFrame:PointToObjectSpace(a.WorldPosition)
				end
			end
			got.Root = Vector3.zero
		end
		if not got.Jar1 then
			local all = jsonAttr(m, "Dressing")
			local a = if type(all) == "table" and type(all.anchors) == "table" then all.anchors else jsonAttr(m, "Anchors")
			got = {}
			for k, v in if type(a) == "table" then a else SITE do
				got[tostring(k)] = if typeof(v) == "Vector3" then v else vec(v) or Vector3.zero
			end
			root = nil
		end
		siteAnchors = got
		for _, d in m:GetDescendants() do
			if d:IsA("BasePart") then
				quiet(d)
			end
		end
		dress(m, zone or 1)
		-- PivotTo(the wake spot) puts the pile's ground there
		m.WorldPivot = if root and root:IsA("BasePart") then CFrame.new(root.Position) else CFrame.new(siteAnchors.Root or Vector3.zero)
		return m, true
	end
	m = Instance.new("Model")
	m.Name = "CrashSite"
	local marble, marbleD, gold = RGB(236, 232, 224), RGB(200, 194, 184), RGB(236, 196, 96)
	local rng = Random.new(1912)
	-- behind and beside the pile only: the camera's side (+Z) stays open, and the clouds' side (+X) keeps a gap
	for i, a in { -150, -125, -100, -75, -50, -25, 0, 30, 150, 175 } do
		local ang = rad(a - 90)
		local r = 15 + rng:NextNumber(-1, 1.5)
		local x, z = r * math.cos(ang), r * math.sin(ang)
		local h = if i % 3 == 0 then 11 elseif i % 2 == 0 then 4 else 7
		local col = Instance.new("Model")
		col.Name = "Column"
		col.Parent = m
		piece(col :: any, "Column", Vector3.new(3, 0.8, 3), CFrame.new(x, 0.4, z), marbleD)
		for k = 0, math.floor(h / 1.5) - 1 do -- fluted drums, a little off true as if knocked
			local y = 0.8 + k * 1.5 + 0.75
			piece(col :: any, "Column", Vector3.new(1.5, 2.2, 2.2), CFrame.new(x + rng:NextNumber(-0.06, 0.06), y, z) * CFrame.Angles(0, rng:NextNumber(0, 3), rad(90)), if k % 2 == 0 then marble else marbleD, Enum.PartType.Cylinder)
		end
		if h >= 11 then
			piece(col :: any, "Column", Vector3.new(3, 0.7, 3), CFrame.new(x, 0.8 + math.floor(h / 1.5) * 1.5 + 0.35, z), marbleD)
			piece(col :: any, "Column", Vector3.new(3.1, 0.18, 3.1), CFrame.new(x, 0.8 + math.floor(h / 1.5) * 1.5 + 0.1, z), gold)
		else -- a broken top and its fallen drum
			piece(col :: any, "Column", Vector3.new(1.5, 2.2, 2.2), CFrame.new(x + 2.2, 1.1, z + 0.8) * CFrame.Angles(rng:NextNumber(-0.3, 0.3), rng:NextNumber(0, 3), 0), marble, Enum.PartType.Cylinder)
		end
	end
	m.WorldPivot = CFrame.new()
	return m, false
end

return M
