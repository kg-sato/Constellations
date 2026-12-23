--!strict
-- CutsceneArt (2026-12-19): the ONE loader of the storm scenes' models, ReplicatedStorage.Assets.Cutscene.<Name>, put there by
-- tools/cutscene_swap.py (tools/art/storm_blocks.py, film_clouds.py: anchored parts with JointParent attributes and a "Joint"
-- attachment at each hinge, the pet contract).
--   StormMonster()    the villain: { model, Place(cf, k), Set(controls), Get(k), Step(dt), Anchor(name), Destroy() }; k = times its
--                     size (18 = 300 studs tall); controls at M.StormMonster
--   StormHand()       its open hand, { model, Place(cf, k), Set({ curl, thumb, spread, torn }), Anchor("Grip" | "Tip" | "Wrist"),
--                     Destroy() }; nil until the art is installed
--   FilmCloud(name)   a piece of the films' clouds (Sea, SeaFar, Tower1, Tower2, Bank, Puff1, Puff2, Thunderhead, Wad1, Wad2) or of their
--                     props (named in tools/art/film_props.py) to clone, and its middle from the piece's own origin; nil until the art
--                     is installed
--   StormCloud(k?)    a little storm cloud, k times its size (2026-12-20, storyboards v3): { model,
--                     puffs = { { p, rest, size, joint } }, core, anchors = { Socket, Core, Mouth, Top }, tall, wide,
--                     window = Vector3(width, height, height seen over the lips), Destroy() } (pivot = bottom centre)
-- Assets.Cutscene.<Name> is a Model of anchored parts named as the art's JSON "parts"; it may carry the JSON's tables as JSON
-- string attributes.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local HttpService = game:GetService("HttpService")

local M = {}

-- the art's meshes and textures load at join, not at the first landing (a 2026-12-19 capture's first landing hitched
-- about half a second when the site first showed, which held every later beat back)
task.spawn(function()
	local assets = ReplicatedStorage:WaitForChild("Assets", 30)
	local art = assets and assets:FindFirstChild("Cutscene")
	local list = {}
	for _, name in { "StormGiant", "StormHand", "FilmClouds", "FilmProps", "StormCloud" } do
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

-- the storm monster (owner's villain v7, 2026-12-21, in blocks since 2026-12-22): the rest pose has its mouth open and its fists up.
-- Set(c) takes any of eyes 0..1 (open), mouth 0..1 (open; 0 = its teeth shut into each other), fists 0..1 (raised), swing 0..1 (a
--   swat by one arm: side 1 = ArmR (+X), -1 = ArmL), dark 0..1 (only the eyes show), glow Color3 (inside the mouth), clench 0..1,
--   look Vector2 (-1..1: where his pupils are in his eyes, x to his right, y up)
-- Place(cf) sets the pivot (its bottom centre, front -Z); Step(dt) bobs it; Anchor(name) is a world point that follows
-- its part (Mouth, Face, Core, Top, FistL, FistR).
local EYE_PARTS = { Eyes = true, EyeInk = true, Pupils = true }
local JAW = 1.75 -- studs its jaw comes up to shut
function M.StormMonster(): any
	local model = art("StormGiant") :: Model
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
	local anchors: { [string]: Vector3 } = {}
	for _, a in (model:FindFirstChild("Root") :: Instance):GetChildren() do
		if a:IsA("Attachment") then
			anchors[a.Name] = place:PointToObjectSpace(a.WorldPosition)
		end
	end
	local c = { eyes = 1, mouth = 1, fists = 1, swing = 0, side = 1, dark = 0, clench = 0, glow = RGB(120, 40, 230), look = Vector2.zero }
	local clock = 0
	local T: { [string]: CFrame } = {}
	local DARK = RGB(40, 34, 64)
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
		for _, b in bones do
			local n = b.name
			if EYE_PARTS[n] then
				set(b, math.max(eyes, 0.05), if n == "Pupils" then Vector3.new(0.75 * c.look.X, 0.3 * c.look.Y * eyes, 0) else Vector3.zero, eyes > 0.04)
			elseif n == "MouthIn" then
				set(b, math.max(mouth, 0.05), Vector3.zero, mouth > 0.04)
			elseif n == "Jaw" or n == "TeethLow" then
				set(b, 1, Vector3.new(0, JAW * (1 - mouth), 0), true)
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
				elseif q.p.Material ~= Enum.Material.Neon and not EYE_PARTS[n] then
					q.p.Color = (q.color :: Color3):Lerp(DARK, c.dark)
				end
			end
		end
	end
	local A: any = { model = model }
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
-- Set: curl 0..1 (open to a fist), thumb 0..1 (across the palm), spread 0..1 (the fingers fanned out: at 12 times its size a player
-- fits between two of them), torn 0..1 (a hole burst through the palm, how hot its
-- edge still is; 0 = whole)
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
	local c = { curl = 0, thumb = 0, spread = 0, torn = 0 }
	local isTorn = -1
	local COLD, HOT = RGB(74, 48, 112), RGB(160, 146, 126) -- Neon shows the second as white
	local function apply()
		if c.torn ~= isTorn then
			isTorn = c.torn
			for _, b in bones do
				local shown = if b.name == "Palm" then isTorn == 0 elseif b.name == "PalmTorn" or b.name == "TornRim" then isTorn ~= 0 else true
				for _, q in b.pieces do
					q.p.Transparency = if shown then q.tr else 1
					if b.name == "TornRim" then
						q.p.Material = if isTorn > 0.6 then Enum.Material.Neon else Enum.Material.SmoothPlastic
						q.p.Color = if isTorn > 0.6 then HOT else COLD
					end
				end
			end
		end
		for _, b in bones do
			local t = if b.parent and T[b.parent] then T[b.parent] else CFrame.identity
			local turn: CFrame? = nil
			if string.match(b.name, "^F%dA$") then
				local i = tonumber(string.sub(b.name, 2, 2)) or 0
				turn = CFrame.Angles(0, 0, rad(({ -20, -9, 9, 20 })[i] or 0) * c.spread) * CFrame.Angles(-rad(12 * (1 - c.spread) + 68 * c.curl), 0, 0)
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

local film: { [string]: Model } = {}
function M.FilmCloud(name: string): (BasePart?, Vector3)
	for _, pack in { "FilmClouds", "FilmProps" } do
		local m = film[pack] or art(pack)
		if m then
			film[pack] = m
		end
		local p = m and m:FindFirstChild(name)
		if m and p and p:IsA("BasePart") then
			local r = m:FindFirstChild("Root")
			quiet(p)
			return p, p.Position - (if r and r:IsA("BasePart") then r.Position else m:GetPivot().Position)
		end
	end
	return nil, Vector3.zero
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

function M.StormCloud(size: number?): any
	local model = art("StormCloud") :: Model
	local root = model:FindFirstChild("Root") :: BasePart -- it sits at the bottom centre
	local pivot = CFrame.new(root.Position)
	model.PrimaryPart = nil -- StormClouds moves the pieces itself; the pivot is free
	model.WorldPivot = pivot
	local k = size or 1 -- StormClouds places and sizes every piece from these each frame
	local win = jsonAttr(model, "Cloud").window
	local C: any = { model = model, puffs = {}, anchors = {}, window = Vector2.new(win[1], win[2]) * k }
	local lo, hi = Vector3.zero, Vector3.zero
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") and d ~= root then
			d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch = true, false, false, false
			local rest = pivot:ToObjectSpace(d.CFrame)
			local e = { p = d, rest = CFrame.new(rest.Position * k) * rest.Rotation, size = d.Size * k,
				joint = pivot:PointToObjectSpace((d:FindFirstChild("Joint") :: Attachment).WorldPosition) * k }
			if d.Name == "Core" then
				d.CastShadow = false
				C.core = e
			else
				table.insert(C.puffs, e)
				local h = (d.CFrame.RightVector:Abs() * d.Size.X + d.CFrame.UpVector:Abs() * d.Size.Y + d.CFrame.LookVector:Abs() * d.Size.Z) * k / 2
				lo, hi = lo:Min(e.rest.Position - h), hi:Max(e.rest.Position + h)
			end
		end
	end
	C.tall, C.wide = hi.Y - lo.Y, math.max(hi.X - lo.X, hi.Z - lo.Z)
	for _, a in root:GetChildren() do
		if a:IsA("Attachment") then
			C.anchors[a.Name] = pivot:PointToObjectSpace(a.WorldPosition) * k
		end
	end
	function C.Destroy()
		model:Destroy()
	end
	return C
end

return M
