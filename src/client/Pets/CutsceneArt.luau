--!strict
-- CutsceneArt (2026-12-19): the ONE loader of the storm scenes' models, ReplicatedStorage.Assets.Cutscene.<Name>, put there by
-- tools/cutscene_swap.py (tools/art/storm_blocks.py, film_clouds.py: anchored parts with JointParent attributes and a "Joint"
-- attachment at each hinge, the pet contract).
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
	for _, name in { "FilmClouds", "FilmProps", "StormCloud" } do
		table.insert(list, art and art:FindFirstChild(name))
	end
	if #list > 0 then
		pcall(function()
			game:GetService("ContentProvider"):PreloadAsync(list)
		end)
	end
end)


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
	for i = 1, #C.puffs do -- a see-through one round each of the larger ones: a cloud with thin edges, not a pile of stones (owner, 2027-01-01: "too solid / opaque")
		local e = C.puffs[i]
		if math.min(e.size.X, e.size.Y) > 0.72 * k then
			local p = e.p:Clone()
			p.Name, p.Transparency, p.CastShadow = "Veil", 0.72, false
			p.Parent = model
			table.insert(C.puffs, { p = p, rest = e.rest, size = e.size * 1.2, joint = e.joint })
		end
	end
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
