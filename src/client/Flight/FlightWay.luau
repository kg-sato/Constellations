--!strict
-- FlightWay (2026-12-31, owner: "improve the visibilty of the minigame map a bit more so users intuitively know whwre to go"): what a child reads of
-- a flight without a word. One rule in all sections: gold is the way, red hurts.
--   the golden way   arrows of blocks (Assets.CorridorProps.WayArrow) from him to the next ring and on through the ones behind it. The stretch before
--                    him bends with him: wherever he is, it leads from him to the next ring. A light runs along it, forwards. Where the rings make way
--                    for two lanes (SpawnPlan, a fork) it parts: the gold one to the money, the other in the colour of luck
--   the next ring    burns brighter than those behind it (CorridorVFXClient asks Next)
--   what hurts       a red light behind every storm cloud, mine and whirl ahead, the same in all sections. None with wings whose wind blows them apart
--                    (SpawnPlan.WIND_SPEED): nothing hurts them
--   Start(folder)    Begin(items) a run's rings and pickups by S    Step(run, now, dt, gone) once a frame    Next() -> the ring he flies to    Clear()
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CorridorMath = require(Shared:WaitForChild("CorridorMath") :: ModuleScript) :: any
local SpawnPlan = require(Shared:WaitForChild("SpawnPlan") :: ModuleScript) :: any
local FXKit = require((script.Parent :: Instance):WaitForChild("FXKit") :: ModuleScript) :: any

local FlightWay = {}

local V, RGB = Vector3.new, Color3.fromRGB
local GOLD, LIGHT, LUCK, LUCK_LIGHT = RGB(248, 214, 172), RGB(255, 255, 255), RGB(255, 112, 226), RGB(255, 196, 255) -- over the model's own gold
local GLOW = RGB(176, 156, 118) -- times these, for one that glows: a full gold in Neon blows out to white
local DANGER = RGB(255, 34, 30)
local MOST = 26 -- arrows there are
local APART, BEAT = 21, 0.1 -- studs and seconds from one to the next, whichever is more
local SIGHT, SIGHT_SECONDS = 190, 1.4 -- how far ahead they stand
local NEAR, OPEN = 13, 12 -- studs before him at which one is gone, and over which it grows: none under him, where it was a blot at his feet
local GLOWS = 70 -- farther off than this one glows as the rings do; nearer by its steps and its light and shade show what it is
local UNDER = 8.5 -- studs under the middle of the rings: a road that he flies over, through the foot of every ring. In the middle they lay behind one another and before the ring
local TILT = CFrame.Angles(math.rad(26), 0, 0) -- they lie on the way, turned up to the lens above and behind him
local FOLLOW = 9 -- 1/s: how fast the stretch before him swings after him
local WAVE = 5 -- how fast the light runs
local WARN, WARN_FROM = 10, 420 -- red lights there are, and how far off they come
local WARN_SIZE = 3.6 -- times the radius of what hurts

type Point = { S: number, X: number, Y: number, Item: any? }
type Lane = { At: number, Points: { Point }, Color: Color3, Light: Color3 }
type Arrow = { Part: BasePart, Size: Vector3, K: number, Glow: boolean?, Slot: number?, X: number, Y: number, Lit: number }

local folder: Instance? = nil
local arrows: { Arrow } = {}
local used: { [string]: Arrow } = {}
local free: { Arrow } = {}
local lamps: { { Part: BasePart, Gui: BillboardGui, Image: ImageLabel, Item: any? } } = {}
local main: Lane = { At = 1, Points = {}, Color = GOLD, Light = LIGHT }
local lanes: { Lane } = {}
local nextRing: any = nil
local storms: { any } = {}
local seen: { [string]: boolean } = {}

local function still(name: string): BasePart
	local p = Instance.new("Part")
	p.Name, p.Size, p.Transparency = name, V(1, 1, 1), 1
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	return p
end

local function newArrow(): Arrow?
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local props = assets and assets:FindFirstChild("CorridorProps")
	local src = props and props:FindFirstChild("WayArrow")
	local mesh = src and src:FindFirstChildWhichIsA("MeshPart", true)
	if not mesh then
		return nil
	end
	local p = mesh:Clone()
	p:ClearAllChildren()
	p.Name, p.Material, p.Transparency = "WayArrow", Enum.Material.SmoothPlastic, 0
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	return { Part = p, Size = p.Size, K = -1, X = 0, Y = 0, Lit = -1 }
end

function FlightWay.Start(into: Instance)
	folder = into
	storms = SpawnPlan.StormClouds()
	for i = 1, WARN do
		local p = still("Warning")
		local g = Instance.new("BillboardGui")
		g.LightInfluence, g.Brightness, g.MaxDistance, g.Enabled = 0, 1.5, 0, false
		g.StudsOffset = V(0, 0, -6) -- behind the thing itself
		local im = Instance.new("ImageLabel")
		im.BackgroundTransparency, im.Size, im.Image, im.ImageColor3 = 1, UDim2.fromScale(1, 1), FXKit.tex("vfx_glow") or "", DANGER
		im.Parent = g
		g.Parent = p
		p.Parent = into
		lamps[i] = { Part = p, Gui = g, Image = im }
	end
end

function FlightWay.Clear()
	for _, a in used do
		a.Part.Parent = nil
		table.insert(free, a)
	end
	table.clear(used)
	for _, l in lamps do
		l.Gui.Enabled, l.Item = false, nil
	end
	nextRing = nil
end

function FlightWay.Begin(items: { any })
	FlightWay.Clear()
	table.clear(main.Points)
	table.clear(lanes)
	main.At = 1
	local byFork: { [string]: Lane } = {}
	for _, it in items do
		if it.Kind == "Ring" then
			table.insert(main.Points, { S = it.S, X = it.Ox, Y = it.Oy, Item = it })
		elseif it.Fork then
			local id = string.sub(it.Id, 1, #it.Id - 1) -- "F7L2": section 7's lane L
			local lane = byFork[id]
			if not lane then
				local luck = it.Effect == "RunLuck"
				lane = { At = 1, Points = {}, Color = if luck then LUCK else GOLD, Light = if luck then LUCK_LIGHT else LIGHT }
				byFork[id] = lane
				table.insert(lanes, lane)
			end
			table.insert(lane.Points, { S = it.S, X = it.Ox, Y = it.Oy, Item = it })
		end
	end
end

function FlightWay.Next(): any
	return nextRing
end

local function ease(u: number): number
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end

-- where the lane is at s: from him to its next point in a soft bend, then from point to point
local function laneAt(lane: Lane, i: number, s: number, run: any): (number, number)
	local b = lane.Points[i]
	local a = lane.Points[i - 1]
	local first = i == lane.At
	local from = if first then run.S else a.S
	local x0, y0 = if first then run.Ox else a.X, if first then run.Oy else a.Y
	local u = ease((s - from) / math.max(b.S - from, 1))
	return x0 + (b.X - x0) * u, y0 + (b.Y - y0) * u
end

local function place(a: Arrow, s: number, x: number, y: number, dx: number, dy: number, k: number)
	if math.abs(k - a.K) > 0.02 then
		a.K = k
		a.Part.Size = a.Size * math.max(k, 0.05)
	end
	a.X, a.Y = x, y
	-- it points along the way: turned a little to the side the way goes to
	a.Part.CFrame = CorridorMath.frameAt(s, x, y - UNDER) * CFrame.Angles(0, -math.atan2(dx, 26), 0) * CFrame.Angles(math.atan2(dy, 40), 0, 0) * TILT
end

local function stepLane(lane: Lane, id: number, run: any, now: number, dt: number, sight: number, apart: number, wave: boolean)
	local pts, s = lane.Points, run.S
	while lane.At <= #pts and pts[lane.At].S < s + 2 do
		lane.At += 1
	end
	local first = pts[lane.At]
	if not first or first.S > s + sight * 2 then
		return
	end
	local i = lane.At
	local at = math.ceil((s + NEAR) / apart) * apart -- they stand still on the way; he comes to them
	local last = math.min(s + sight, pts[#pts].S - 6)
	while at <= last do
		while pts[i] and pts[i].S < at do
			i += 1
		end
		local b, a = pts[i], pts[i - 1]
		if not b then
			break
		end
		local gap = b.S - (if i == lane.At then s else a.S)
		if i > lane.At and gap > 4.2 * apart and gap > 200 and at < b.S - 60 then -- the rings pause here (a fork): the way goes on behind it
			at = math.max(at + apart, math.ceil((b.S - 60) / apart) * apart)
			continue
		end
		local clear = math.min(b.S - at, if a and i > lane.At then at - a.S else 99) -- none stands in a ring
		if clear > 5 then
			local key = id .. ":" .. at
			local x, y = laneAt(lane, i, at, run)
			local x2, y2 = laneAt(lane, i, math.min(at + 4, b.S), run)
			local it = used[key]
			if not it then
				local new = table.remove(free) or (if #arrows < MOST then newArrow() else nil)
				if not new then
					return
				end
				if #free == 0 and not table.find(arrows, new) then
					table.insert(arrows, new)
				end
				new.K, new.X, new.Y, new.Lit = -1, x, y, -1
				new.Part.Color = lane.Color
				new.Part.Parent = folder
				used[key], it = new, new
			end
			seen[key] = true
			local soft = if i == lane.At then 1 - math.exp(-FOLLOW * dt * (1 + 40 / math.max(at - s, 4))) else 1
			local k = math.min(ease((at - s - NEAR) / OPEN), ease((s + sight - at) / (sight * 0.25)))
			place(it, at, it.X + (x - it.X) * soft, it.Y + (y - it.Y) * soft, (x2 - x) * 26 / 4, (y2 - y) * 40 / 4, k)
			local glows = at - s > GLOWS
			if glows ~= it.Glow then
				it.Glow, it.Lit = glows, -1
				it.Part.Material = if glows then Enum.Material.Neon else Enum.Material.SmoothPlastic
			end
			local lit = if wave then math.floor(4 * math.max(0, math.cos(now * WAVE * 2 - at / apart * 0.9)) + 0.5) / 4 else 0.35
			if lit ~= it.Lit then
				it.Lit = lit
				local c = lane.Color:Lerp(lane.Light, lit)
				it.Part.Color = if glows then Color3.new(c.R * GLOW.R, c.G * GLOW.G, c.B * GLOW.B) else c
			end
		end
		at += apart
	end
end

local function warn(run: any, now: number, gone: { [string]: boolean }, wave: boolean)
	local n = 0
	if run.MaxSpeed < SpawnPlan.WIND_SPEED then
		for _, item in storms do
			local ahead = item.S - run.S
			if ahead > -4 and ahead < WARN_FROM and not gone[item.Id] and n < WARN then
				n += 1
				local l = lamps[n]
				if l.Item ~= item then
					l.Item = item
					l.Part.Position = CorridorMath.worldPos(item.S, item.Ox, item.Oy)
					local size = item.Radius * WARN_SIZE
					l.Gui.Size, l.Gui.Enabled = UDim2.fromScale(size, size), true
				end
				local far, close = ease((WARN_FROM - ahead) / 90), ease((ahead + 4) / 16)
				local beat = if wave then 0.1 * math.sin(now * 5 + item.S) else 0
				l.Image.ImageTransparency = 1 - math.min(far, close) * (0.8 + beat)
			end
		end
	end
	for i = n + 1, WARN do
		local l = lamps[i]
		if l.Item then
			l.Item, l.Gui.Enabled = nil, false
		end
	end
end

-- calm = Reduced Motion: nothing beats or runs. gone = the storm clouds that have burst
function FlightWay.Step(run: any, now: number, dt: number, gone: { [string]: boolean }, calm: boolean)
	table.clear(seen)
	local sight = math.max(SIGHT, SIGHT_SECONDS * run.MaxSpeed)
	local apart = math.max(APART, BEAT * run.MaxSpeed)
	if sight / apart > 16 then
		apart = sight / 16
	end
	apart = math.floor(apart + 0.5)
	stepLane(main, 0, run, now, dt, sight, apart, not calm)
	for i, lane in lanes do
		if lane.At <= #lane.Points then
			stepLane(lane, i, run, now, dt, sight, apart, not calm)
		end
	end
	for key, a in used do
		if not seen[key] then
			used[key] = nil
			a.Part.Parent = nil
			table.insert(free, a)
		end
	end
	local p = main.Points[main.At]
	nextRing = p and p.Item
	warn(run, now, gone, not calm)
end

return FlightWay
