--!strict
-- CutsceneArt (2026-12-19, the after-fall remake): the ONE loader of the scene's models. Each comes from
-- ReplicatedStorage.Assets.Cutscene.<Name> once tools/cutscene_swap.py has installed the art (tools/art/storm_monster.py,
-- storm_film.py, storm_cloud.py: anchored parts with JointParent attributes and a "Joint" attachment at each hinge, the
-- pet contract), and until then from a simple stand-in built here with the same part names and joints, so swapping the
-- art changes nothing else.
--   StormMonster()    the villain (owner's v7, 2026-12-21; it replaced Aeolus): { model, real, Place(cf), Set(controls),
--                     Get(k), Step(dt), Anchor(name), Destroy() } (tools/art/storm_monster.py; controls at M.StormMonster)
--   StormMonster(true) the same villain from StormGiant, sculpted for the fall film's big shots (tools/art/storm_film.py);
--                     Place(cf, k) stands it k times its size (18 = 300 studs tall)
--   StormHand()       its open hand, { model, Place(cf, k), Set({ curl, thumb }), Anchor("Grip" | "Tip" | "Wrist"), Destroy() };
--                     nil until the art is installed
--   FilmCloud(name)   a piece of the fall film's canyon (Sea, SeaFar, Tower1, Tower2, Bank, Puff1, Puff2, Thunderhead, Wad1, Wad2) to
--                     clone, and its middle from the piece's own origin; nil until the art is installed
--   StormCloud()      a little storm cloud (2026-12-20, storyboards v3; it took the wind jar's place): { model, real,
--                     puffs = { { p, rest, size, joint } }, core, anchors = { Socket, Core, Mouth, Top }, tall, wide,
--                     window = Vector3(width, height, height seen over the lips), Destroy() } (pivot = bottom centre)
-- The install contract (tools/cutscene_swap.py): Assets.Cutscene.<Name> is a Model of anchored parts named as the art's
-- JSON "parts"; it may carry the JSON's tables as JSON string attributes.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local HttpService = game:GetService("HttpService")

local M = {}

-- the art's meshes and textures load at join, not at the first landing (a 2026-12-19 capture's first landing hitched
-- about half a second when the site first showed, which held every later beat back)
task.spawn(function()
	local assets = ReplicatedStorage:WaitForChild("Assets", 30)
	local art = assets and assets:FindFirstChild("Cutscene")
	local list = {}
	for _, name in { "StormGiant", "StormHand", "FilmClouds", "StormCloud" } do
		table.insert(list, art and art:FindFirstChild(name))
	end
	if #list > 0 then
		pcall(function()
			game:GetService("ContentProvider"):PreloadAsync(list)
		end)
	end
end)

local rad, sin, clamp = math.rad, math.sin, math.clamp
local RGB = Color3.fromRGB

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

-- StormMonster stand-in: v7's shapes in balls at the art's size (13.6 studs of body, horns to 16.7, fists 23.8 apart);
-- concept studs (tools/art/storm_monster.py) -> model space: X = -1.6 x, Y = 1.6 z + 6.75, Z = 1.6 y - 0.225
local function mv(x: number, y: number, z: number): Vector3
	return Vector3.new(-1.6 * x, 1.6 * z + 6.75, 1.6 * y - 0.225)
end
local function standInMonster(): Model
	local m = Instance.new("Model")
	m.Name = "StormMonster"
	local body, deep, top, ink = RGB(64, 34, 140), RGB(34, 16, 84), RGB(112, 72, 206), RGB(14, 5, 36)
	for _, b in { { -3.2, 0, -0.2, 1.7 }, { -2.3, 0.1, 1.5, 1.8 }, { -0.7, 0.2, 2.5, 1.9 }, { 1.2, 0.2, 2.4, 1.85 }, { 2.6, 0.1, 1.3, 1.75 }, { 3.3, 0, -0.3, 1.6 }, { -1.8, -0.1, -1.7, 1.8 }, { 0.2, 0, -2.1, 1.9 }, { 2.0, -0.1, -1.6, 1.75 }, { 0, 0, 0, 2.8 } } do
		piece(m, "Body", Vector3.new(3.2, 2.95, 3.2) * b[4], CFrame.new(mv(b[1], b[2], b[3])), if b[3] > 0.9 then top else body, Enum.PartType.Ball)
		piece(m, "Body", Vector3.new(3.26, 3.0, 3.26) * b[4], CFrame.new(mv(b[1] * 1.02, b[2] + 0.5, b[3] - 0.35)), deep, Enum.PartType.Ball)
	end
	joint(m, "Body", mv(0, 0, 0))
	for _, s in { 1, -1 } do
		local h = piece(m, "Horns", Vector3.new(1.2, 5, 0.9), CFrame.new(mv(s * 2.6, -0.3, 4.6)) * CFrame.Angles(0, 0, rad(s * 22)), RGB(255, 220, 40), nil, Enum.Material.Neon)
		h.Name = "Horns"
		piece(m, "EyeInk", Vector3.new(3.9, 1.7, 0.5), CFrame.new(mv(s * 1.4, -2.75, 0.75)) * CFrame.Angles(0, 0, rad(s * 20)), ink)
		piece(m, "Eyes", Vector3.new(3.3, 1.2, 0.5), CFrame.new(mv(s * 1.4, -2.85, 0.75)) * CFrame.Angles(0, 0, rad(s * 20)), RGB(255, 214, 40), nil, Enum.Material.Neon)
		piece(m, "Pupils", Vector3.new(1.0, 1.3, 0.4), CFrame.new(mv(s * 1.2, -3.0, 0.62)), RGB(226, 24, 24), Enum.PartType.Cylinder, Enum.Material.Neon).CFrame = CFrame.new(mv(s * 1.2, -3.0, 0.62)) * CFrame.Angles(0, rad(90), 0)
	end
	for _, n in { "Horns", "EyeInk", "Eyes", "Pupils" } do
		joint(m, n, if n == "Horns" then mv(0, -0.3, 3.0) else mv(0, -2.8, 0.7), "Body")
	end
	piece(m, "MouthInk", Vector3.new(7.4, 3.2, 0.5), CFrame.new(mv(0, -2.8, -1.45)), ink)
	piece(m, "MouthIn", Vector3.new(5.2, 2.2, 0.5), CFrame.new(mv(0, -2.9, -1.5)), RGB(120, 40, 230), nil, Enum.Material.Neon)
	for i = 0, 6 do
		local x = -1.9 + i * 1.9 / 3
		piece(m, "TeethTop", Vector3.new(0.4, 1.3, 0.9), CFrame.new(mv(x, -3.0, -0.95)) * CFrame.Angles(0, rad(90), rad(180)), RGB(246, 244, 255), Enum.PartType.Wedge)
		if i > 0 and i < 6 then
			piece(m, "Jaw", Vector3.new(0.4, 1.0, 0.8), CFrame.new(mv(x, -3.0, -2.0)) * CFrame.Angles(0, rad(90), 0), RGB(246, 244, 255), Enum.PartType.Wedge)
		end
	end
	piece(m, "Smile", Vector3.new(4.6, 0.35, 0.5), CFrame.new(mv(0, -2.85, -1.2)), ink).Transparency = 1
	for _, n in { "MouthInk", "MouthIn", "TeethTop", "Smile" } do
		joint(m, n, mv(0, -2.8, -0.6), "Body")
	end
	joint(m, "Jaw", mv(0, -2.9, -2.3), "Body")
	for _, side in { { "L", 1 }, { "R", -1 } } do
		local n, s = side[1], side[2]
		for k = 0, 3 do
			piece(m, "Arm" .. n, Vector3.one * 2.3, CFrame.new(mv(s * (4.0 + k * 0.5), -0.4 - 0.2 * k, -0.8 + 0.55 * k)), deep, Enum.PartType.Ball)
		end
		joint(m, "Arm" .. n, mv(s * 3.5, -0.3, -1.3), "Body")
		for _, f in { { 0, 0, 0, 1.0 }, { 0.75, 0.1, 0.1, 0.8 }, { -0.7, 0.1, 0, 0.8 }, { 0.1, -0.2, 0.7, 0.8 }, { 0, 0, -0.6, 0.8 } } do
			piece(m, "Fist" .. n, Vector3.one * 3.2 * f[4], CFrame.new(mv(s * (6.1 + f[1] * 0.8), -1.3 + f[2], 1.9 + f[3])), if f[3] > 0.5 then top else body, Enum.PartType.Ball)
		end
		joint(m, "Fist" .. n, mv(s * 6.1, -1.3, 1.9), "Arm" .. n)
	end
	m.WorldPivot = CFrame.new()
	return m
end

-- the poser: bones parent first, each with its pieces' rest CFrames (pivot space) and its hinge
type Bone = { name: string, parent: string?, J: Vector3, pieces: { { p: BasePart, rest: CFrame, size: Vector3, tr: number, color: Color3? } } }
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

-- the storm monster (owner's villain v7, 2026-12-21): the rest pose is v7's (mouth open, fists up). Set(c) takes any of
--   eyes 0..1 (open), mouth 0..1 (open; under 0.1 the shut grin), fists 0..1 (raised), swing 0..1 (a swat by one arm:
--   side 1 = ArmR (+X), -1 = ArmL), dark 0..1 (only the eyes show), glow Color3 (inside the mouth), clench 0..1
-- Place(cf) sets the pivot (its bottom centre, front -Z); Step(dt) bobs it; Anchor(name) is a world point that follows
-- its part (Mouth, Face, Core, Top, FistL, FistR).
local MONSTER_ANCHORS: { [string]: Vector3 } = {
	Core = Vector3.new(0, 6.75, -0.225), Face = Vector3.new(0, 7.87, -5.025), Mouth = Vector3.new(0, 4.51, -5.185),
	Top = Vector3.new(0, 13.63, -0.225), FistL = Vector3.new(-9.76, 9.79, -2.305), FistR = Vector3.new(9.76, 9.79, -2.305),
}
local EYE_PARTS = { Eyes = true, EyeInk = true, Pupils = true }
local MOUTH_PARTS = { MouthInk = true, MouthIn = true }
function M.StormMonster(giant: boolean?): any
	local m = (if giant then art("StormGiant") else nil) or art("StormMonster")
	local real = m ~= nil
	local model = (m or standInMonster()) :: Model
	model.Name = "CutsceneStormMonster"
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			quiet(d)
		end
	end
	local bones = bonesOf(model)
	local by: { [string]: any } = {}
	for _, b in bones do
		by[b.name] = b
		for _, q in b.pieces do
			q.color = q.p.Color
		end
	end
	local place, scale = model:GetPivot(), 1
	local anchors = table.clone(MONSTER_ANCHORS)
	local root = if real then model.PrimaryPart or model:FindFirstChild("Root") else nil
	if root and root:IsA("BasePart") then
		for _, a in root:GetChildren() do
			if a:IsA("Attachment") and anchors[a.Name] then
				anchors[a.Name] = place:PointToObjectSpace(a.WorldPosition)
			end
		end
	end
	local topY = if by.MouthIn then by.MouthIn.J.Y else 5.79
	local jawY = if by.Jaw then by.Jaw.J.Y else 3.07
	local c = { eyes = 1, mouth = 1, fists = 1, swing = 0, side = 1, dark = 0, clench = 0, glow = RGB(120, 40, 230) }
	local clock = 0
	local T: { [string]: CFrame } = {}
	local DARK = if real then RGB(40, 34, 64) else RGB(16, 8, 34)
	local function put(p: BasePart, size: Vector3, cf: CFrame) -- a piece from the model's own units to its place and scale
		p.Size = size * scale
		p.CFrame = place * (cf + cf.Position * (scale - 1))
	end
	local function set(b: any, sy: number, d: Vector3, on: boolean)
		for _, q in b.pieces do
			local r = q.rest
			if not on then
				q.p.Transparency = 1
				continue
			end
			q.p.Transparency = q.tr
			if sy ~= 1 then -- squash in height about the bone's hinge
				local o = r.Position - b.J
				put(q.p, Vector3.new(q.size.X, q.size.Y * sy, q.size.Z), T[b.name] * CFrame.new(b.J + d + Vector3.new(o.X, o.Y * sy, o.Z)) * r.Rotation)
			else
				put(q.p, q.size, T[b.name] * CFrame.new(d) * r)
			end
		end
	end
	local function apply()
		local bob = sin(clock * 1.8) * 0.4
		for _, b in bones do
			local pT = if b.parent and T[b.parent] then T[b.parent] else CFrame.identity
			local t = pT
			if not b.parent then
				t = CFrame.new(0, bob, 0)
			elseif b.name == "ArmL" or b.name == "ArmR" then
				local s = if b.name == "ArmL" then 1 else -1 -- ArmL sits at -X: it lowers turning +Z
				local raise = (1 - c.fists) * rad(70) * s
				local sw = if (c.side == 1) == (b.name == "ArmR") then c.swing else 0
				t = pT * CFrame.new(b.J) * CFrame.Angles(-sw * rad(105), 0, raise - s * sw * rad(15)) * CFrame.new(-b.J)
			elseif b.name == "FistL" or b.name == "FistR" then
				local k = 1 + 0.12 * c.clench * (0.5 + 0.5 * sin(clock * 16))
				T[b.name] = t
				for _, q in b.pieces do
					put(q.p, q.size * k, t * CFrame.new(b.J + (q.rest.Position - b.J) * k) * q.rest.Rotation)
				end
				continue
			end
			T[b.name] = t
		end
		local eyes, mouth = math.clamp(c.eyes, 0, 1), math.clamp(c.mouth, 0, 1)
		local open = mouth >= 0.1
		local teeth = math.min(1, mouth * 1.6)
		for _, b in bones do
			local n = b.name
			if EYE_PARTS[n] then
				set(b, math.max(eyes, 0.05), Vector3.zero, eyes > 0.04)
			elseif MOUTH_PARTS[n] then
				set(b, mouth, Vector3.zero, open)
			elseif n == "TeethTop" then
				set(b, teeth, Vector3.zero, open)
			elseif n == "Jaw" then
				set(b, teeth, Vector3.new(0, (topY - jawY) * (1 - mouth), 0), open)
			elseif n == "Smile" then
				set(b, 1, Vector3.zero, not open and c.dark < 0.5)
			elseif n == "Horns" then
				set(b, 1, Vector3.zero, true)
				for _, q in b.pieces do
					q.p.Transparency = c.dark * 0.6
				end
			elseif not (n == "FistL" or n == "FistR") then
				set(b, 1, Vector3.zero, true)
			end
			for _, q in b.pieces do
				if n == "MouthIn" then
					q.p.Color = c.glow
				elseif q.p.Material ~= Enum.Material.Neon and not EYE_PARTS[n] and n ~= "TeethTop" and n ~= "Jaw" then
					q.p.Color = (q.color :: Color3):Lerp(DARK, c.dark)
				end
			end
		end
	end
	local A: any = { model = model, real = real }
	function A.Place(cf: CFrame, k: number?)
		place, scale = cf, k or scale
		apply()
	end
	function A.Set(t: { [string]: any })
		for k, v in t do
			c[k] = v
		end
		apply()
	end
	function A.Get(k: string): any
		return c[k]
	end
	function A.Step(dt: number)
		clock += dt
		apply()
	end
	function A.Anchor(name: string): Vector3
		local bone = if name == "FistL" then "ArmL" elseif name == "FistR" then "ArmR" else "Body"
		return place * (((T[bone] or CFrame.identity) * (anchors[name] or anchors.Core)) * scale)
	end
	function A.Destroy()
		model:Destroy()
	end
	apply()
	return A
end

-- the monster's open hand (the fall film): wrist at the pivot, fingers up, palm to the front (-Z), the arm hanging down.
-- Set: curl 0..1 (open to a fist), thumb 0..1 (across the palm)
local HAND_ANCHORS: { [string]: Vector3 } = { Grip = Vector3.new(0, 5.2, -2.6), Tip = Vector3.new(0, 10.4, 0), Wrist = Vector3.zero }
function M.StormHand(): any?
	local model = art("StormHand")
	if not model then
		return nil
	end
	model.Name = "CutsceneStormHand"
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			quiet(d)
		end
	end
	local bones = bonesOf(model)
	local T: { [string]: CFrame } = {}
	local place, scale = CFrame.identity, 1
	local c = { curl = 0, thumb = 0 }
	local function apply()
		for _, b in bones do
			local t = if b.parent and T[b.parent] then T[b.parent] else CFrame.identity
			local turn: CFrame? = nil
			if string.match(b.name, "^F%dA$") then
				turn = CFrame.Angles(-rad(12 + 68 * c.curl), 0, 0)
			elseif string.match(b.name, "^F%dB$") then
				turn = CFrame.Angles(-rad(10 + 85 * c.curl), 0, 0)
			elseif b.name == "TA" then
				turn = CFrame.Angles(-rad(20 * c.thumb), -rad(62 * c.thumb), 0)
			elseif b.name == "TB" then
				turn = CFrame.Angles(-rad(30 * c.thumb), -rad(48 * c.thumb), 0)
			end
			if turn then
				t = t * CFrame.new(b.J) * turn * CFrame.new(-b.J)
			end
			T[b.name] = t
			for _, q in b.pieces do
				local cf = t * q.rest
				q.p.Size = q.size * scale
				q.p.CFrame = place * (cf + cf.Position * (scale - 1))
			end
		end
	end
	local H: any = { model = model }
	function H.Place(cf: CFrame, k: number?)
		place, scale = cf, k or scale
		apply()
	end
	function H.Set(t: { [string]: number })
		for k, v in t do
			(c :: any)[k] = clamp(v, 0, 1)
		end
		apply()
	end
	function H.Anchor(name: string): Vector3
		return place * ((HAND_ANCHORS[name] or Vector3.zero) * scale)
	end
	function H.Destroy()
		model:Destroy()
	end
	apply()
	return H
end

local filmClouds: Model? = nil
function M.FilmCloud(name: string): (BasePart?, Vector3)
	local m = filmClouds or art("FilmClouds")
	filmClouds = m
	local p = m and m:FindFirstChild(name)
	if not (m and p and p:IsA("BasePart")) then
		return nil, Vector3.zero
	end
	local r = m:FindFirstChild("Root")
	quiet(p)
	return p, p.Position - (if r and r:IsA("BasePart") then r.Position else m:GetPivot().Position)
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

function M.StormCloud(size: number?): any
	local m = art("StormCloud")
	local real = m ~= nil
	local model = (m or standInCloud()) :: Model
	local root = model:FindFirstChild("Root") :: BasePart?
	local pivot = if root then CFrame.new(root.Position) else CFrame.new() -- the Root sits at the bottom centre
	model.PrimaryPart = nil -- StormClouds moves the pieces itself; the pivot is free
	model.WorldPivot = pivot
	local C: any = { model = model, real = real, puffs = {}, anchors = {}, tall = 2.25, wide = 3.6, window = Vector2.new(1.74, 1.38) }
	local box = jsonAttr(model, "Cloud")
	local win = if type(box) == "table" then box.window else nil
	if type(win) == "table" then
		C.window = Vector2.new(tonumber(win[1]) or 1.74, tonumber(win[2]) or 1.38)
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
	if size then -- StormClouds places and sizes every piece from these each frame
		for _, e in { C.core, table.unpack(C.puffs) } do
			e.rest, e.size, e.joint = CFrame.new(e.rest.Position * size) * e.rest.Rotation, e.size * size, e.joint * size
		end
		for k, v in C.anchors do
			C.anchors[k] = v * size
		end
		C.tall, C.wide, C.window = C.tall * size, C.wide * size, C.window * size
	end
	function C.Destroy()
		model:Destroy()
	end
	return C
end

return M
