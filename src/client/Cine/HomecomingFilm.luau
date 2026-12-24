--!nocheck
-- Cine/HomecomingFilm (2026-12-21, docs/FILM_PLAN.md row 10): the flight home, 7.5 s on a session's first landing, 3.4 s after that:
-- this one's short cut and three others (Cine/HomeWays), by turns.
-- He dives out of the evening sun over the corridor, shoots past the lens and is gone toward the hub far below; close beside
-- him and the pet he saved; then low in the grass behind the launch pad: he comes through the temple gate straight at the lens and
-- hits the ground so hard that the floor jumps round him. The best pets of his pen run in past the lens and meet the new one, the
-- run's money is counted up in one number, the camera rises behind him to where the player's own camera stands, and the pets
-- trot home together while he already has the stick.
-- It starts where the after-fall film ends: FlightClient plays it when the server has him back in the hub (ActiveState), which is
-- under CutsceneClient's full wind wipe. The pets come once that scene has cleaned up after itself (RevealFinished).
-- The very first time (Tour) the evening stays and the pets lead on into OpeningFilm's look round the hub.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")
local GuiService = game:GetService("GuiService")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local FilmSpeed = require(script.Parent:WaitForChild("FilmSpeed"))
local Client = script.Parent.Parent
local Flight = Client:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local EventSky = require(Flight:WaitForChild("EventSky"))
local CloudCover = require(Client:WaitForChild("UI"):WaitForChild("CloudCover"))
local LightingFx = require(Flight:WaitForChild("LightingFx"))
local WorldConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WorldConfig"))
local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))

local HomecomingFilm = {}

local V = Vector3.new
local LAND = { Whole = 3.5, Short = 1.5 } -- scene second his feet hit the ground
local TAIL = { Whole = 2.2, Short = 1.45 }
local CUT = 1.6 -- from the dive past the lens to close beside him
local HOME = 12.5 -- studs the player's own camera stands behind him
local SPOT = V(0, 0, 13) -- where he comes down, from WorldConfig.ReturnPoint: the pad and its wings stand clear behind him
local LOWSUN = { ClockTime = 17.2, Brightness = 2.6, OutdoorAmbient = Color3.fromRGB(150, 122, 128), Ambient = Color3.fromRGB(100, 84, 96), AtmosphereDensity = 0.2,
	AtmosphereDecay = Color3.fromRGB(255, 176, 120), ExposureCompensation = -0.12, Haze = 0, Glare = 0, Bloom = 0.2 } -- haze laid one flat colour over the painted sky
-- big clouds in the evening sun beyond the hub, where the painted sky is empty: name, size, place, turn
local FAR = { { "Tower1", 1.25, V(-420, 40, 650), -33 }, { "Tower2", 1.35, V(40, 40, 790), 3 }, { "Bank", 1.9, V(-150, 15, 430), -19 }, { "Tower1", 1.1, V(470, 25, 640), 36 }, { "Bank", 1.7, V(250, 0, 430), 30 }, { "Bank", 1.7, V(-470, 0, 350), -53 } } -- clear of each other, their fronts to the hub
local EVENING_CLOUD = Color3.fromRGB(255, 218, 192)
local WARM = { Tint = Color3.fromRGB(255, 240, 222), Contrast = 0.07, Saturation = 0.08, In = 0.3 }
local D = math.rad(1)
-- one knee and one fist on the ground, the other arm thrown back
BodyPose.POSES.heroLand = { Root = V(-26 * D, 0, 0), RootDrop = V(0.52, 0, 0), Waist = V(-26 * D, 8 * D, 0), Neck = V(18 * D, 0, 0), LArm = V(-58 * D, 0, -40 * D), RArm = V(66 * D, 0, -10 * D), LElbow = V(12 * D, 0, 0), RElbow = V(10 * D, 0, 0),
	LLeg = V(96 * D, 0, -10 * D), RLeg = V(8 * D, 0, 10 * D), LKnee = V(-92 * D, 0, 0), RKnee = V(-104 * D, 0, 0) }
BodyPose.POSES.landReach = { Waist = V(8 * D, 0, 0), Neck = V(-14 * D, 0, 0), LArm = V(-30 * D, 0, -52 * D), RArm = V(-30 * D, 0, 52 * D), LElbow = V(18 * D, 0, 0), RElbow = V(18 * D, 0, 0),
	LLeg = V(46 * D, 0, -8 * D), RLeg = V(22 * D, 0, 8 * D), LKnee = V(-34 * D, 0, 0), RKnee = V(-50 * D, 0, 0) }

local function smooth(u)
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end
local function out(u)
	u = math.clamp(u, 0, 1)
	return 1 - (1 - u) * (1 - u) * (1 - u)
end

------------------------------------------------------------------------------------------------ the evening

-- the hub's own light with the sun low over it; Noon gives the hub its day back
function HomecomingFilm.Evening(seconds)
	local vfx = FlightFilm.Get("CorridorVFXClient")
	local light = table.clone(vfx.HubLight() or {})
	for k, v in LOWSUN do
		light[k] = v
	end
	LightingFx.SuspendClockHold(true, 0)
	FlightFilm.Light(light, seconds)
end
function HomecomingFilm.Noon(seconds)
	LightingFx.SuspendClockHold(false, seconds)
	FlightFilm.Day(0, seconds)
end

------------------------------------------------------------------------------------------------ the pets

local function rank(rarity)
	return (PetsConfig.Rarities[rarity] or PetsConfig.Rarities.Common).Tier or 1
end

local function same(a, b)
	return a.SpeciesId == b.SpeciesId and math.abs((tonumber(a.Scale) or 1) - (tonumber(b.Scale) or 1)) < 1e-3
end

-- the best pets that stand in the player's pen, best first, without the ones he only brings home now
local function penPets(limit, new)
	local list = {}
	local i = Players.LocalPlayer:GetAttribute("AssignedPlotIndex")
	local plots = workspace:FindFirstChild("Plots")
	local plot = i and plots and plots:FindFirstChild("Plot_" .. i)
	for _, ped in if plot then plot:GetChildren() else {} do
		local species = ped:GetAttribute("PetSpecies")
		if type(species) == "string" and species ~= "" then
			local pet = { SpeciesId = species, Scale = ped:GetAttribute("PetScale"), MutMod = ped:GetAttribute("PetMut"), Rarity = ped:GetAttribute("PetRarity") }
			local fresh = false
			for _, n in new do
				fresh = fresh or same(n, pet)
			end
			if not fresh then
				table.insert(list, pet)
			end
		end
	end
	table.sort(list, function(a, b)
		return rank(a.Rarity) > rank(b.Rarity)
	end)
	for k = #list, limit + 1, -1 do
		list[k] = nil
	end
	return list
end

-- the game's own models of pets that act in the film are out of sight while they do
local hideModel, hide = FlightFilm.Cover, FlightFilm.Hide

local function penModels(into, list, plotIndex)
	local vis = workspace:FindFirstChild("PetVisuals")
	local pens = vis and vis:FindFirstChild("Pedestals")
	if not pens or not plotIndex then
		return
	end
	local frame, taken = WorldConfig.PlotCFrame(plotIndex), {}
	for _, p in list do
		for _, m in pens:GetChildren() do
			if m:IsA("Model") and not taken[m] and m:GetAttribute("SpeciesId") == p.SpeciesId then
				local at = frame:PointToObjectSpace(m:GetPivot().Position)
				if math.abs(at.X) < 24 and math.abs(at.Z) < 24 then
					taken[m] = true
					hideModel(into, m)
					break
				end
			end
		end
	end
end

------------------------------------------------------------------------------------------------ the money, one number

-- snow = the Snowflakes the flight brought while Boreas was here (Frostfall): over the money, where only sky is
-- (his face is under it), and a part of its number
local function moneyNumber(cash, seconds, snow)
	local pg = Players.LocalPlayer:FindFirstChildOfClass("PlayerGui")
	if not pg or cash <= 0 then
		return nil
	end
	local g = UITheme.screenGui(pg, "HomecomingMoney", 60)
	-- as high in the picture on every screen: a phone's top strip would push it down onto his face as he jumps for joy
	local top, foot = GuiService:GetGuiInset()
	local full = workspace.CurrentCamera.ViewportSize.Y
	local high = (0.235 * full - top.Y) / (full - top.Y - foot.Y)
	local l = UITheme.label(g, { Name = "Money", Text = "+$0", Size = UDim2.fromScale(0.5, 0.14), Position = UDim2.fromScale(0.5, high), ZIndex = 5, Stroke = 0.14 })
	l:SetAttribute("SculptPaint", "cash")
	l:SetAttribute("SculptGlint", true)
	UITheme.countTo(l, 0, cash, if UITheme.Motion and UITheme.Motion.reduced then 0 else seconds, { Prefix = "+$", Format = function(n)
		return if n >= 1e5 then UITheme.fmtShort(n) else UITheme.fmt(math.floor(n))
	end })
	if snow > 0 then
		local _, _, v = UITheme.iconLabel(l, "icon_snowflake", { Name = "Snow", Text = "+0", Size = UDim2.fromScale(0.3, 0.62), Position = UDim2.fromScale(0.5, -0.26), Ratio = 3, ZIndex = 5 })
		UITheme.countTo(v, 0, snow, if UITheme.Motion and UITheme.Motion.reduced then 0 else seconds, { Prefix = "+" })
	end
	UITheme.pop(l, 1.9, 0.3)
	return g
end

-- the number goes into the HUD's own money line. It gets there as the film ends: after that the top of the screen belongs to
-- the cards that waited for the film. wait = it stands at his feet for so long first (the film was skipped)
local BANK = 0.45
local function bank(g, wait)
	local l = g:FindFirstChild("Money")
	if wait then
		l.Position = UDim2.fromScale(0.5, 0.76)
		task.wait(wait)
	end
	local row = nil
	for _, f in FlightFilm.Get("HUDController").GetCurrencyRows() do
		row = if f.Name == "Stardust" then f else row
	end
	if row and row.AbsoluteSize.X > 0 and g.AbsoluteSize.X > 0 then
		local at = (row.AbsolutePosition + row.AbsoluteSize / 2 - g.AbsolutePosition) / g.AbsoluteSize
		local how = TweenInfo.new(BANK, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		TweenService:Create(l, how, { Position = UDim2.fromScale(at.X, at.Y) }):Play()
		TweenService:Create(l.PopScale, how, { Scale = 0.3 }):Play()
		task.wait(BANK)
		UITheme.pop(row, 1.22, 0.25)
	end
	g:Destroy()
end

------------------------------------------------------------------------------------------------ the film

local whole = true -- the next landing home may play whole: the session's first (FilmSpeed.Whole)
local WAYS = 4
local last = math.random(WAYS) -- the short version that ran last; after the whole film any but the first, which shares its end
local STANDINS = { { SpeciesId = "SkyChick", Rarity = "Common" }, { SpeciesId = "WindBunny", Rarity = "Uncommon" }, { SpeciesId = "GoldenRobin", Rarity = "Epic" } } -- for a test (QAHome) of the others with an empty pen

-- o: { Pets = { pet data } the run saved, Cash = the run's money, Snow = its Snowflakes or nil, Tour = true: the look round the hub follows }
function HomecomingFilm.Play(o)
	local cut = tonumber(Players.LocalPlayer:GetAttribute("QAHome")) -- a test in Studio asks for a version: 0 = whole, 1 .. = the short ones
	local first = if cut then cut == 0 else whole and (o.Tour or FilmSpeed.Whole())
	whole = false
	if first then
		last = math.random(WAYS - 1)
	end
	local State = FlightFilm.State
	local calm = State.Settings.ReducedMotion == true
	local char = Players.LocalPlayer.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local rootPart = FlightFilm.Root()
	if not (hum and rootPart) then
		return nil
	end
	local n = 1
	if not (first or calm) then
		n = if cut then cut else last % WAYS + 1
		if n == 4 and not cut and #penPets(3, {}) + #(o.Pets or {}) < 3 then
			n = 1 -- its ring needs three
		end
		last = n
	end
	local own = nil -- the way it is told this time (HomeWays), nil = this module's own
	local K = if first then LAND.Whole else LAND.Short
	local L = K + (if first then TAIL.Whole else TAIL.Short)
	local GROUND = if first then K - 0.85 else 0 -- the cut to the grass he comes down in
	local ROUND = K + (if first then 0.42 else 0.3)
	local TURN = K + (if first then 1.05 else 0.5) -- he jumps for joy with his face to the lens, and turns as he lands from it
	local ret = WorldConfig.ReturnPoint
	local floor = WorldConfig.Hub.TopY
	local stand = hum.HipHeight + rootPart.Size.Y / 2
	if stand < 1.5 then
		stand = 3
	end
	local at = V(ret.X + SPOT.X, floor, ret.Z + SPOT.Z)
	local H = CFrame.lookAt(at, at + ret.LookVector) -- the spot he lands on, facing the pad
	local home = H * CFrame.new(0, stand, 0)
	local plot = Players.LocalPlayer:GetAttribute("AssignedPlotIndex")
	local gate = if plot then WorldConfig.PlotCFrame(plot) * V(0, 0, -14) else H * V(12, 0, 40)
	gate = V(gate.X, floor, gate.Z)
	-- his pen's side of the landing spot: the pets come from there and stand there, the lens keeps to the other side
	local sx = if H:PointToObjectSpace(gate).X < 0 then -1 else 1
	local function h(x, y, z)
		return H * V(x * sx, y, z)
	end
	local pvc = FlightFilm.Get("PetVisualController")
	local film = nil

	-- Pets/FallStage writes the sky the fall began under back as it clears up, a moment after this film has begun
	local function paintSky()
		EventSky.SetSection(2, true) -- EventSky believes the hub's is up and would do nothing
		EventSky.SetSection(nil, true)
	end
	local function skyFace()
		local s = Lighting:FindFirstChildOfClass("Sky")
		return s and s.SkyboxBk
	end
	paintSky()
	local hubFace = skyFace()
	if not calm then
		HomecomingFilm.Evening(0)
		CloudCover.Look(EVENING_CLOUD) -- the clouds before him tear open onto it
	end

	-- his way: down the corridor's sky, through the temple gate, over the launch pad
	local pts = { V(31, 97, -200), V(19, 54, -128), V(9, 32, -92), V(2, 17, -62) }
	if first then
		table.insert(pts, 1, V(37, 150, -288))
		table.insert(pts, 1, V(36, 218, -393))
	end
	for i, p in pts do
		pts[i] = V(p.X * sx, p.Y, p.Z)
	end
	table.insert(pts, home.Position)
	local way, long = FlightFilm.Path(pts)
	local arrive = home.Rotation * CFrame.Angles(0, math.pi, 0) -- toward the lens
	local function flyer(t, ahead)
		local x = math.clamp(t / K, 0, 1)
		local u = math.clamp(x * (1.42 - 0.42 * x) + (ahead or 0) / long, 0, 1)
		local p, a, b = way(u), way(math.max(0, u - 0.025)), way(math.min(1, u + 0.025))
		local f1, f2 = p - a, b - p
		local fwd = if f2.Magnitude > 0.05 then f2.Unit else f1.Unit
		local turn = if f1.Magnitude > 0.05 and f2.Magnitude > 0.05 then f1.Unit:Cross(f2.Unit).Y else 0
		local air = CFrame.lookAt(p, p + fwd) * CFrame.Angles(0, 0, math.clamp(turn * 3.4, -1, 1)) * CFrame.Angles(math.rad(-55), 0, 0)
		return air:Lerp(CFrame.new(p) * arrive, smooth((t - (K - 0.36)) / 0.3)), fwd
	end
	local function right(fwd) -- the lens keeps to this side of him, the new pet to the other
		return fwd:Cross(Vector3.yAxis).Unit * sx
	end

	-- the pets. The new one catches up with him a moment after the start (the after-fall scene has to let go of its own first)
	-- and flies at his far wing; the pen's best come running at the landing.
	local pets = {} -- { model, new, i, r = half its width, side = studs beside him in the air, spot, born }
	local jobs = nil -- what is still to be built, one a frame
	local hidden = { Parts = {}, Fx = {} }
	local running, cleaned = false, false
	local link = State.Signals.RevealFinished:Connect(function()
		cleaned = true
	end)
	-- Where a pet of half width r stands, x beside him and z behind him, so that the last picture (the player's own view) holds all of
	-- them whole: the new one on his pen's side, the larger the further back, and his own on the other; none on another or before him.
	local spots = {}
	local function place(r, new)
		local list = {}
		if new then
			list[1] = V(3.2 + r, 0, math.clamp(7.5 - 1.5 * r, -14, 4.5)) -- before his spread wings, which hid a small one
		end
		for ring = 0, 2 do
			for _, a in if new then { -20, -45, 5 } else { 172, 188, 205, 222 } do
				table.insert(list, V(math.cos(a * D), 0, math.sin(a * D)) * (3.4 + r + 3.6 * ring))
			end
		end
		local best = list[#list]
		for _, p in list do
			local free = math.abs(p.X) < 1.25 * (12.2 - p.Z) and math.abs(p.X) - r > 1.6
			for _, q in spots do
				free = free and (p - q[1]).Magnitude > r + q[2] + 0.4
			end
			if free then
				best = p
				break
			end
		end
		table.insert(spots, { best, r })
		return h(best.X, 0, best.Z)
	end
	local function meet() -- what the others run up to
		local c = if spots[1] then spots[1][1] else V(4.2, 0, 1.2)
		return h(c.X, 0, c.Z)
	end
	local function plan()
		jobs = {}
		if not (pvc and type(pvc.SpawnAerialPet) == "function") then
			return
		end
		pcall(pvc.SpawnRevealPets, {}, H)
		local new = o.Pets or {}
		for i, data in new do
			if i <= 2 then
				table.insert(jobs, { data = data, new = true, i = i })
			end
		end
		local mine = penPets(own and own.Most or (if FXKit.DeviceScale < 1 then 2 else 3), new)
		if own and cut and #mine == 0 then
			mine = {}
			for i, p in STANDINS do
				mine[i] = table.clone(p)
				mine[i].Scale = Players.LocalPlayer:GetAttribute("QAHomeScale")
			end
		end
		penModels(hidden, mine, plot)
		penModels(hidden, new, plot) -- it may stand in the pen already: it gets there on its own feet
		for i, data in mine do
			table.insert(jobs, { data = data, new = false, i = i })
		end
	end
	local function build(t)
		local j = table.remove(jobs, 1)
		if not j then
			return
		end
		local where = home * CFrame.new(0, if j.new then 60 else -80, 0) -- out of sight until it comes
		local data = table.clone(j.data)
		data.Scale = (tonumber(data.Scale) or 1) ^ 0.47 -- 2026-12-23: sizes run to 7x; this film's pictures are built for 1 to 2.5
		local ok, m = pcall(pvc.SpawnAerialPet, data, where, 0, { Walk = true, GroundY = floor, MinSpan = if j.new then 3.6 else nil })
		if ok and m then
			j.model, j.born = m, t
			local size, last = m:GetExtentsSize(), pets[#pets]
			j.r, j.wide, j.tall = math.max(size.X, size.Z) / 2, size.X, size.Y
			j.spot = place(j.r, j.new)
			j.from = h(-9 - j.r - 1.5 * (j.i - 1), 0, 10 + 2.5 * j.i) -- his own: from behind the lens, past it on its free side
			j.side = if last then last.side + last.r + j.r + 0.5 else 3.2 + j.r
			pvc.SetRevealAir(m, true)
			table.insert(pets, j)
		end
	end
	local function land(p) -- on its feet beside him
		p.down = true
		pvc.SetRevealAir(p.model, false)
		pvc.SetRevealGait(p.model, 0, false)
		pvc.MoveRevealPet(p.model, CFrame.lookAt(p.spot, V(home.X, floor, home.Z)))
		pvc.SetRevealPose(p.model, "hop", 0.5)
	end
	local function runOut()
		running = true
		for _, p in pets do
			if not p.new and p.model.Parent then
				local want = 0.7 + 0.17 * p.i -- seconds until it stands with the new one
				pvc.SetRevealAir(p.model, false)
				pvc.MoveRevealPet(p.model, CFrame.lookAt(p.from, V(p.spot.X, p.from.Y, p.spot.Z)))
				local dur = pvc.RevealWalkTo(p.model, p.spot, 1, meet())
				dur = pvc.RevealWalkTo(p.model, p.spot, math.clamp(dur / want, 0.8, 3.4), meet())
				task.delay(dur / FlightFilm.Now().Rate, function() -- its way is stepped by the film's clock
					if p.model.Parent and not p.gone then
						pvc.SetRevealPose(p.model, if p.i % 2 == 1 then "nuzzle" else "hop", 0.9)
						State.PlaySfx("PetGreet", { Volume = 0.35, Pitch = 0.9 + 0.14 * p.i })
					end
				end)
			end
		end
	end
	local function stepPets(t, dt)
		if not cleaned then
			return
		end
		if not jobs then
			plan()
			if not calm then
				HomecomingFilm.Evening(0) -- the corridor's effects have just asked for the hub's noon again
			end
		end
		build(t)
		if own then
			own.Pets(pets, t, #jobs)
		elseif not (running or calm) and t >= K + 0.1 and #jobs == 0 then
			runOut()
		end
		for _, p in if own then {} else pets do
			if calm then
				if not p.down and p.model.Parent then
					land(p)
				end
			elseif p.new and p.model.Parent then
				if t < K + 0.14 then
					local near = smooth((t - p.born - 0.1) / (if first then 0.55 else 0.4)) -- 1 = it has caught up; a little ahead of him then, clear of his wing
					local cf, fwd = flyer(math.max(0, t - 0.45 * (1 - near)), 1.5 * near)
					local goal = cf.Position - right(fwd) * p.side + V(0, math.min(0.8 - 0.8 * p.r, 2.4 - p.tall) + math.sin(t * 5 + p.i) * 0.5, 0) - fwd * (1.5 * (p.i - 1))
					local u = smooth((t - (K - 0.5)) / 0.64)
					goal = goal:Lerp(p.spot, u)
					goal = V(goal.X, math.max(goal.Y, floor), goal.Z)
					pvc.MoveRevealPet(p.model, CFrame.lookAt(goal, goal + V(fwd.X, fwd.Y * (1 - u), fwd.Z)), true)
					pvc.SetRevealGait(p.model, t * 60, true)
				elseif not p.down then
					land(p)
				end
			end
		end
		if #pets > 0 then
			pvc.StepReveal(dt)
		end
	end
	local function sendHome() -- they go on by themselves (the pet controller steps them); the player has the stick
		local last = 0
		for i, p in pets do
			if p.model.Parent then
				local dur = pvc.RevealWalkTo(p.model, gate + V(2.5 * (i - 2), 0, 0), 1.5)
				last = math.max(last, dur)
				task.delay(dur, function()
					if p.model.Parent then
						pvc.RemoveRevealPet(p.model)
					end
				end)
			end
		end
		task.delay(last, hide, hidden, false)
	end

	local function me()
		local p = FlightFilm.Root()
		return if p then p.Position else home.Position
	end

	-- the lens hangs ahead of him beside his own way; he comes down on it, sweeps by, whole in the picture, and is off toward the hub
	local function passEye()
		local t = film.T
		local q, fwd = flyer(t, if t < 0.62 then 58 - 104 * t else -6.5 - 34 * (1 - math.exp(-3.06 * (t - 0.62))))
		return q.Position + right(fwd) * (5 + 11 * smooth(t / 0.5)) + V(0, -7 + 13 * smooth((t - 0.55) / 0.8), 0)
	end
	local function passLook()
		local p = me()
		return (p + V(0, 0.8, 0)):Lerp(p:Lerp(V(4 * sx, 16, -30), 0.3), smooth((film.T - 0.8) / 0.6))
	end
	-- close in front of him, the pet at his far wing: the lens stands so far off that all of it is in the picture
	local function petR()
		return if pets[1] and pets[1].new then pets[1].r else 2
	end
	local function room()
		local p = pets[1]
		if not (p and p.new) then
			return 12.5
		end
		return math.max(12.5, 1.5 + p.r + math.max(1.7 * p.tall, 1.45 * (2 + 0.4 * p.r + p.wide / 2)))
	end
	local function faceEye()
		local cf, fwd = flyer(film.T)
		local x = (film.T - CUT) / (GROUND - CUT)
		return cf.Position + fwd * (room() - 1.5 * x) + right(fwd) * (4 - 3 * x) + V(0, 0.6, 0)
	end
	local function faceLook()
		local cf, fwd = flyer(film.T)
		return cf.Position - right(fwd) * (1.2 + 0.6 * petR()) + V(0, 0.5, 0)
	end
	-- low in the grass where he comes down; the blow throws the lens back; then up behind him, where the player's own camera stands
	local tilt = math.rad(12)
	local BEHIND, AHEAD = h(0, stand + 1.5 + math.sin(tilt) * HOME, math.cos(tilt) * HOME), h(0, stand + 1.5, 0)
	local low, high = h(-4.6, 0.8, 9), h(-5.2, 1.3, 10.6)
	local round = FlightFilm.Path({ high, h(-5.4, 3.4, 12.5), BEHIND })
	local function big() -- studs of the new pet's half width that need a wider picture
		return math.max(0, petR() - 2.5)
	end
	local function off(p) -- the same place, further from him by as much
		return p + (p - home.Position) * V(1, 0, 1) * 0.12 * big()
	end
	local function both()
		return h(0.6 + 0.45 * big(), 4.1, 0) -- over his head there is room for the money
	end
	local function groundEye()
		return off(low:Lerp(high, out((film.T - K) / 0.3)))
	end
	local function groundLook()
		return me():Lerp(both(), smooth((film.T - K + 0.1) / 0.3))
	end
	local function roundU()
		return smooth((film.T - ROUND) / (L - 0.12 - ROUND))
	end
	local function roundEye()
		local u = roundU()
		return round(u) + (off(high) - high) * (1 - smooth(u / 0.7))
	end
	local function roundLook()
		local u = roundU()
		return both():Lerp(h(2.4, 3.9, 0), smooth(u / 0.4)):Lerp(AHEAD, smooth((u - 0.35) / 0.65))
	end

	if n > 1 then -- another way to tell it: its own pictures and moves, the same evening, money, pets and end
		local ok, way = pcall(function()
			return require(script.Parent:FindFirstChild("HomeWays"))[n]({ K = K, L = L, home = home, stand = stand, sx = sx, h = h, Behind = BEHIND, Ahead = AHEAD, pvc = pvc, land = land, runOut = runOut, smooth = smooth, out = out })
		end)
		if ok then
			own = way
		else
			warn("[HomeWays] " .. tostring(way))
		end
	end

	local shots
	if calm then
		shots = { { At = 0, Cam = BEHIND, Look = AHEAD, Mm = 17.1 } }
	elseif own then
		shots = own.Shots
	else
		shots = {
			{ At = GROUND, Cam = groundEye, Look = groundLook, Mm = { 20, 24 }, Hand = 0.2, Ease = "Linear", Grade = WARM },
			{ At = ROUND, Cam = roundEye, Look = roundLook, Mm = { 24, 17.1 }, Ease = "InOut", Grade = { In = 1 } },
		}
		if first then
			table.insert(shots, 1, { At = 0, Cam = passEye, Look = passLook, Mm = { 24, 26.5 }, Hand = 0.25, Ease = "Linear", Grade = WARM })
			table.insert(shots, 2, { At = CUT, Cam = faceEye, Look = faceLook, Mm = { 30, 33 }, Hand = 0.35, Roll = { 3 * sx, -3 * sx }, Ease = "Linear" })
		end
	end

	local cash = tonumber(o.Cash) or 0
	local counter = nil
	local COUNT = if calm then 0.2 else K + (if first then 0.55 else 0.4)
	local LAST = if calm then 1.6 else L
	local cues = {
		{ At = COUNT, Keep = true, Do = function() -- a skip still shows what the run paid
			counter = moneyNumber(cash, if first then 0.75 else 0.5, tonumber(o.Snow) or 0)
			if counter then
				State.PlaySfx("CoinGain", { Volume = 0.5 })
				FlightFilm.Emit("HomeCoins", CFrame.new(h(0, 5.5, 0)), nil, 1)
			end
		end },
	}
	local function cue(c)
		table.insert(cues, c)
	end
	if own then
		for _, c in own.Cues do
			cue(c)
		end
	elseif not calm then
		local quake = FlightFilm.Quake(H.Position, { 4.6, 7.4, 10.4 }, 2.3, 1.5, low:Lerp(high, 0.5))
		cue({ At = 0.02, Sfx = "CueHome", Opts = { FadeIn = 0.3 } })
		if first then
			cue({ At = 0.02, Sfx = "GlideWind", Opts = { For = 2.8, FadeOut = 1 } })
			cue({ At = 0.36, Sfx = "WhooshBig" })
			cue({ At = 0.5, Sfx = "WhooshBy" })
			cue({ At = 1.0, Sfx = "PetJoy", Opts = { Volume = 0.5 } })
			cue({ At = CUT, Sfx = "WingFlapBig", Opts = { Volume = 0.6 } })
			cue({ At = GROUND - 0.06, Sfx = "WhooshFast" })
		else
			cue({ At = 0.02, Sfx = "WhooshFast" })
		end
		cue({ At = K - 0.72, Sfx = "Hush", Opts = { For = 0.66, To = 0.08 } })
		cue({ At = K - 0.3, Do = function() State.CineWings = "flare" end })
		cue({ At = K, Shake = { 1.2, 0.35 } })
		cue({ At = K, Do = function()
			quake()
			FlightFilm.Emit("HomeDust", H * CFrame.new(0, 0.6, 0), nil, 1)
			FlightFilm.Emit("HomeHit", H * CFrame.new(0, 0.5, 0), Color3.fromRGB(255, 214, 120), 1)
			State.PlaySfx("LandingBoom")
			State.PlaySfx("HitCrater")
			State.PlaySfx("HitSub")
			State.PlaySfx("RockDebris", { Volume = 0.5 })
		end })
		cue({ At = K + 0.12, Sfx = "BodyThud", Opts = { Volume = 0.4 } }) -- the pet beside him
		cue({ At = K + 0.35, Do = function() State.CineWings = nil end })
		cue({ At = K + 0.45, Sfx = "CrowdPets", Opts = { Volume = 0.6 } })
	end
	if not calm then
		if o.Tour then -- the look round the hub goes on without the number: it leaves by the top
			cue({ At = L - 0.25, Do = function()
				local l = counter and counter:FindFirstChild("Money")
				if l then
					TweenService:Create(l, TweenInfo.new(0.24, Enum.EasingStyle.Back, Enum.EasingDirection.In), { Position = UDim2.fromScale(0.5, -0.15) }):Play()
				end
			end })
		else
			cue({ At = L - 1.1, Do = function() HomecomingFilm.Noon(1.1) end })
		end
	end
	if not o.Tour then
		cue({ At = LAST - BANK, Do = function()
			if counter then
				task.spawn(bank, counter)
				counter = nil
			end
		end })
	end
	FlightFilm.GroundRing("HomeDust", 5, true)
	FlightFilm.Fx("HomeHit", FXKit.layers(FXKit.recipe.embers(18, 42), FXKit.recipe.twinkles(6),
		if FXKit.T.star4 then { n = 1, tint = "hot", flash = true, spec = { tex = FXKit.T.star4, life = NumberRange.new(0.14), size = FXKit.seqT({ 0, 5, 0.3, 13, 1, 6 }), alpha = FXKit.fade(0.25, 0.05, 0.4), rot = NumberRange.new(0) } } else nil))
	FlightFilm.Fx("HomeCoins", FXKit.layers(if FXKit.T.star5 then { n = 16, spec = { tex = FXKit.T.star5, life = NumberRange.new(0.7, 1.1), size = FXKit.seq({ 0.9, 0.8, 0.3 }), alpha = FXKit.fade(0, 0.05, 0.75), color = FXKit.cs(Color3.fromRGB(255, 226, 110)),
		speed = NumberRange.new(12, 22), drag = 1, spread = Vector2.new(60, 60), accel = V(0, -30, 0), light = 0.3, spin = NumberRange.new(-200, 200) } } else nil, FXKit.recipe.twinkles(8)))

	local far = {}
	for _, c in if first and not calm then FAR else {} do
		table.insert(far, FlightFilm.Cloud(c[1], c[2], CFrame.new(c[3]) * CFrame.Angles(0, c[4] * D, 0), EVENING_CLOUD))
	end
	local function noClouds()
		for _, p in far do
			p:Destroy()
		end
		table.clear(far)
	end

	local slow = { { At = K + 0.01, Speed = 0.1, For = 0.09, In = 0.01, Out = 0.1 } }
	if first then
		table.insert(slow, 1, { At = 0.42, Speed = 0.3, For = 0.5 })
	end
	local mix, up = {}, {}
	film = FlightFilm.Play({
		Name = if first then "Homecoming" else "Homecoming short",
		Mode = "Default",
		Hold = true,
		NoSigns = true,
		Alone = true,
		Busy = "Homecoming",
		Skip = if calm then nil else L - 0.02,
		Film = { Pace = if first then 1.2 else 1.1, Least = if first then 1.3 else nil, Length = LAST, Shots = shots, Cues = cues,
			Slow = if calm then nil else slow },
		Step = function(f, dt)
			local t = f.T
			local r = FlightFilm.Root()
			if skyFace() ~= hubFace then
				paintSky()
			end
			for i, p in far do
				p.CFrame += V(dt * (5 + i % 3), 0, 0)
			end
			if t > CUT then
				noClouds()
			end
			if not calm and t < GROUND then
				FlightFilm.Lamp()
			end
			hum.PlatformStand = true
			if not (calm or own) and t < K and State.CineWings == nil then
				State.CineWings = "fly"
			end
			if calm then
				r.CFrame = home
			elseif own then
				own.Step(f, t, t - K)
				r.CFrame = own.Him(t)
			elseif t < K then
				r.CFrame = (flyer(t))
			else -- down facing the lens, then round past the pets to the pad
				r.CFrame = home * CFrame.Angles(0, -math.pi * sx * (1 - smooth((t - TURN) / (L - 0.25 - TURN))), 0)
			end
			r.AssemblyLinearVelocity, r.AssemblyAngularVelocity = Vector3.zero, Vector3.zero
			stepPets(t, dt)
			if jobs then
				hide(hidden, true)
			end
		end,
		Body = function(f, _dt, rig)
			local x = f.T - K
			if calm then
				BodyPose.Apply(rig, BodyPose.Get("stand", rig), 1)
			elseif own then
				own.Body(rig, f.T, x)
			elseif x < 0 then
				BodyPose.Apply(rig, BodyPose.Mix(BodyPose.Get("flight", rig), BodyPose.Get("landReach", rig), smooth((x + 0.4) / 0.3), mix), 1)
			else
				local down = BodyPose.Mix(BodyPose.Get("landReach", rig), BodyPose.Get("heroLand", rig), out(x / 0.08), mix)
				BodyPose.Apply(rig, down, 1)
				if first and f.T > ROUND then -- up off his knee: he jumps for joy as they come running, or opens his arms to them
					up.RootMove = BodyPose.React("jumpForJoy", f.T - ROUND, BodyPose.Get("heroLand", rig), mix)
					BodyPose.Apply(rig, mix, 1, up)
				else
					BodyPose.Apply(rig, BodyPose.Get("openArms", rig), smooth((x - 0.42) / 0.25))
				end
				BodyPose.Apply(rig, BodyPose.Get("stand", rig), smooth((f.T - L + 0.75) / 0.5))
				BodyPose.Ground(rig)
			end
		end,
		Done = function(why)
			link:Disconnect()
			State.CineWings = nil
			if own then
				own.Done(pets)
			end
			noClouds()
			CloudCover.Look()
			if counter and why == "End" and (film.Skipped or not o.Tour) then
				task.spawn(bank, counter, if film.Skipped then 1.4 else nil)
			elseif counter then
				counter:Destroy()
			end
			local r = FlightFilm.Root()
			if r and hum.Health > 0 then
				r.CFrame = home
				hum.PlatformStand = false
				hum:ChangeState(Enum.HumanoidStateType.GettingUp)
			end
			local tour = if o.Tour and why == "End" and not film.Skipped then FlightFilm.Run("OpeningFilm", { Tour = true, Pets = pets, Hidden = hidden }) else nil
			if tour then
				return
			end
			HomecomingFilm.Noon(if why == "End" then 0.2 else 0.5)
			if why == "End" then
				for _, p in pets do -- a skipped film ends as the whole one does: all of them beside him
					if not p.down and (p.new or not running) and p.model.Parent then
						land(p)
					end
				end
				sendHome()
			else
				for _, p in pets do
					if p.model.Parent then
						pvc.RemoveRevealPet(p.model)
					end
				end
				hide(hidden, false)
			end
		end,
	})
	if not film then
		if own then
			own.Done(pets)
		end
		noClouds()
		link:Disconnect()
		HomecomingFilm.Noon(0)
	end
	return film
end

return HomecomingFilm
