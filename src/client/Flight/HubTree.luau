--!nocheck
-- HubTree (2027-01-01, owner: "is tehre a way to differentiate them so that theyre both unique?"): the Sky Tree in the hub stands as far as its player
-- has grown it (ShopConfig's ladder "Luck"), on his own screen: a small tree without a level, a little bigger with every one, and a star
-- fruit in its boughs for every two (Assets.Props.HubStarFruit, as on its screen): a small one first, then it is ripe. A new level shows as soon as
-- no window covers the hub: the tree grows, and its star pops with a burst. Its boughs keep their sway (Flight/HubAmbience), and the stars on them
-- sway along.
--   HubTree.Tick(level)   UI/WorldBillboards, twice a second and at once after a buy
--   HubTree.At(p)         a place on the tree as it was built (Cine/TreeFilm's space: the stand's floor), where it is on the tree as it stands now
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local WorldConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WorldConfig"))
local ShopConfig = require(ReplicatedStorage.Config:WaitForChild("ShopConfig"))
local FXKit = require(script.Parent:WaitForChild("FXKit"))
local HubAmbience = require(script.Parent:WaitForChild("HubAmbience"))

local HubTree = {}

local V = Vector3.new
local STAND = WorldConfig.StationCFrame("SkyTree")
local FOOT = V(0, 0.6, 5.6) -- where the trunk stands on its deck
local SMALL = 0.78 -- how big the tree is without a level
local MAX = #ShopConfig.LadderByKey.Luck.Costs
local YOUNG = 0.62 -- how big a star is at its first level of two
-- the stars on the full-grown tree: where its stem ends, in the stand's space (-Z the plaza), how big, and the bough that carries it
local STARS = {
	{ V(5.3, 6.6, 4.5), 1, "HubSkyTreeWingL" }, { V(-5.3, 6.6, 4.5), 1, "HubSkyTreeWingR" },
	{ V(2.5, 6.1, 4.1), 0.95, "HubSkyTreeWingL" }, { V(-2.5, 6.1, 4.1), 0.95, "HubSkyTreeWingR" },
	{ V(3.6, 10.1, 4.2), 1, "HubSkyTreeWingL" }, { V(-3.3, 9.9, 4.2), 1, "HubSkyTreeWingR" },
	{ V(0, 9.4, 3.7), 1.1 }, { V(0.1, 13.9, 3.6), 1.4 },
}
local lp = Players.LocalPlayer

local parts = nil -- { { Part, Size, At (in the stand's space) } }, the tree without its deck
local stars = {} -- [its place in STARS] = { Part, Size, Stem (from the star's middle to the end of its stem) }
local shown = nil -- the level it stands at
local scale = 1
local busy = false
local burst = nil

local function at(p, k)
	return FOOT + (p - FOOT) * k
end
function HubTree.At(p)
	return at(p, scale)
end

-- HubAmbience moves the boughs from where they rest and about their hinges: both grow with the tree
local function swayOf(part)
	for _, m in HubAmbience.Moving do
		if m.Part == part then
			return m
		end
	end
	return nil
end
local function put(part, cf, size, was, k)
	part.Size = size
	part.CFrame = cf
	local m = swayOf(part)
	if m then
		m.Rest = cf
		m.Hinge = STAND * at(at(STAND:PointToObjectSpace(m.Hinge), 1 / was), k)
	end
end

local function place(k)
	for _, p in parts do
		put(p.Part, STAND * (CFrame.new(at(p.At.Position, k)) * p.At.Rotation), p.Size * k, scale, k)
	end
	scale = k
	for l, s in stars do
		local def = STARS[l]
		local size = def[2] * k * s.Grow
		local cf = STAND * CFrame.new(at(def[1], k)) * CFrame.new(s.Stem * size)
		s.Part.Size, s.Part.CFrame = s.Size * size, cf
		if s.Sway then
			s.Sway.Rest, s.Sway.Hinge = cf, s.Bough.Hinge
		end
	end
end

local function addStar(l)
	local src = ReplicatedStorage.Assets.Props:FindFirstChild("HubStarFruit")
	local mesh = src and src:FindFirstChild("HubStarFruit")
	if stars[l] or not mesh then
		return
	end
	local p = mesh:Clone()
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	stars[l] = { Part = p, Size = mesh.Size, Stem = V(0, -mesh.Size.Y / 2, 0), Grow = 1 }
	p.Parent = workspace
end
-- it sways with its bough, once HubAmbience has that one
local function hang()
	for l, s in stars do
		local bough = STARS[l][3]
		if bough and not s.Sway then
			for _, m in HubAmbience.Moving do
				if m.Part.Name == bough then
					s.Bough = m
					s.Sway = { Part = s.Part, Rest = s.Part.CFrame, Hinge = m.Hinge, Axis = m.Axis, Rig = m.Rig, Lid = false, Prop = m.Prop, Phase = m.Phase }
					table.insert(HubAmbience.Moving, s.Sway)
					break
				end
			end
		end
	end
end
local function sizeAt(level)
	return SMALL + (1 - SMALL) * level / MAX
end
-- star n of the tree at a level: 0 not there, YOUNG, 1 ripe
local function starAt(n, level)
	local k = level * #STARS * 2 / MAX - 2 * (n - 1)
	return if k < 1 then 0 elseif k < 2 then YOUNG else 1
end

local function grow(from, level)
	busy = true
	local new, last = {}, 1
	for n in STARS do
		local was, is = starAt(n, from), starAt(n, level)
		if is > was then
			addStar(n)
			if stars[n] then
				new[n], last = { was, is }, n
				stars[n].Grow = math.max(was, 0.01)
			end
		end
	end
	local a, b, t0, popped = sizeAt(from), sizeAt(level), os.clock(), false
	while true do
		local t = os.clock() - t0
		local u = math.clamp(t / 0.7, 0, 1) - 1
		local x = math.clamp((t - 0.45) / 0.45, 0, 1) - 1
		for n, s in new do
			stars[n].Grow = math.max(s[1] + (s[2] - s[1]) * (1 + 2.7 * x ^ 3 + 1.7 * x ^ 2), 0.01)
		end
		place(a + (b - a) * (1 + 2.7 * u ^ 3 + 1.7 * u ^ 2)) -- a little past it and back
		if t > 0.5 and not popped then
			popped = true
			burst = burst or FXKit.burst(workspace, "TreeGrows", FXKit.layers(FXKit.recipe.twinkles(10), FXKit.recipe.embers(12, 16)))
			FXKit.play(burst, STAND * CFrame.new(at(STARS[last][1] - V(0, 1.5, 0.8), b)), Color3.fromRGB(206, 130, 255), 1, false, FXKit.Global)
		end
		if t > 1 then
			break
		end
		RunService.Heartbeat:Wait()
	end
	busy = false
end

function HubTree.Tick(level)
	if not parts then
		local island = workspace:FindFirstChild("HubIsland")
		local tree = island and island:FindFirstChild("SkyTree")
		local visual = tree and tree:FindFirstChild("Visual")
		if not visual or not visual:FindFirstChild("HubSkyTreeWingL") then
			return
		end
		parts = {}
		for _, d in visual:GetDescendants() do
			if d:IsA("BasePart") and d.Name ~= "HubSkyTreeDeck" then
				table.insert(parts, { Part = d, Size = d.Size, At = STAND:ToObjectSpace(d.CFrame) })
			end
		end
	end
	hang()
	if busy or level == shown or lp:GetAttribute("FilmShot") or lp:GetAttribute("FilmName") then
		return
	end
	if shown and level > shown and not FXKit.calm() then
		if lp:GetAttribute("UIModalOpen") == true then
			return -- it waits until he can see it
		end
		local from = shown
		shown = level
		task.spawn(grow, from, level)
		return
	end
	shown = level
	for n in STARS do
		local is = starAt(n, level)
		if is > 0 then
			addStar(n)
			if stars[n] then
				stars[n].Grow = is
			end
		elseif stars[n] then
			stars[n].Part:Destroy()
			stars[n] = nil
		end
	end
	place(sizeAt(level))
end

return HubTree
