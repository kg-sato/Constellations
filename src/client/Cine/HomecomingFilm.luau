--!nocheck
-- Cine/HomecomingFilm: the flight home after the pet reveal (2026-12-26, owner: "the post reveal cutscene ... shouldnt be longer than 3
-- seconds to get back"). He shoots out of the evening sun over the launch pad and lands before the lens, the money of the run is counted up,
-- the camera rises behind him to where the player's own camera stands, and the stick is his while his pets still come down behind him;
-- then they trot to the pen together. The pets that live there stay there (owner, 2026-12-24). This one and three others (Cine/HomeWays) by
-- turns; every one of them ends on the same second.
-- The time line, seconds since the end of the reveal (o.Due = 2.95 s after it; what comes before this film: Pets/WakeReveal):
--   0.9          the first picture, scene second FROM, behind CutsceneClient's closed clouds, which open over it in 0.5 s
--   1.8          scene second K: he lands (0.13 s of slow motion)
--   2.0 to 2.45  the money counts up; it flies into the HUD after he has the stick
--   2.95         scene second L: the stick is his. The pets of the first version land from 2.7 s on, one after the other
-- However late it begins (a slow server, a long loading frame), it begins that much further in, and a frame that takes too long is made
-- up for in the next one: it ends at o.Due, only its last 0.3 s are always shown. Fast Cutscenes: half as long. A click ends it at once.
-- FlightClient's FlyHome plays it when the server has him back in the hub. The pets come once the reveal has cleaned up after itself
-- (RevealFinished). The very first time (Tour) the evening stays, the pets land with him, and they lead on into OpeningFilm's look round the hub.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local GuiService = game:GetService("GuiService")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local FilmSpeed = require(script.Parent:WaitForChild("FilmSpeed"))
local Client = script.Parent.Parent
local Flight = Client:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local EventSky = require(Flight:WaitForChild("EventSky"))
local BlockFx = require(Client:WaitForChild("Pets"):WaitForChild("BlockFx"))
local CloudCover = require(Client:WaitForChild("UI"):WaitForChild("CloudCover"))
local RescueUI = require(Client:WaitForChild("UI"):WaitForChild("RescueUI"))
local LightingFx = require(Flight:WaitForChild("LightingFx"))
local WorldConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WorldConfig"))
local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))

local HomecomingFilm = {}

local V = Vector3.new
local K, L = 1.5, 2.5 -- scene seconds: his feet hit the ground; the end
local FROM = 0.6 -- the scene second it begins at: the way there lies behind the clouds
local ROUND, TURN = K + 0.22, K + 0.3 -- the lens goes up behind him; he turns to the pad
local HOME = 12.5 -- studs the player's own camera stands behind him
local STAY = 2.4 -- seconds his pets stand beside the way before they go to the pen
local DAWN = 5 -- seconds from the film's low sun to the hub's own light, once he has the stick: at the cut it was a jump from rich colours to pale ones
local SPOT = V(0, 0, 13) -- where he comes down, from WorldConfig.ReturnPoint: the pad and its wings stand clear behind him
local LOWSUN = { ClockTime = 17.2, Brightness = 2.6, OutdoorAmbient = Color3.fromRGB(150, 122, 128), Ambient = Color3.fromRGB(100, 84, 96), AtmosphereDensity = 0.2,
	AtmosphereDecay = Color3.fromRGB(255, 176, 120), ExposureCompensation = -0.38, Haze = 0, Glare = 0, Bloom = 0.2 } -- darker than the hub: a white pet had no face left in this sun; haze laid one flat colour over the painted sky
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

-- the game's own models of pets that act in the film are out of sight while they do: a new one may stand in the pen already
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

------------------------------------------------------------------------------------------------ the lawn

-- round his landing it breaks open, ring after ring, and closes again: pieces of turf with their stud and the earth under them
-- (tools/art/landing_set.py), none between him and the lens. -> fn(x), x = seconds since the blow; it clears up after itself
local function breakLawn(at, floor, lens)
	local list, last = {}, 0
	local toLens = ((lens - at) * V(1, 0, 1)).Unit
	for i, r in if FXKit.DeviceScale < 1 then { 4.6, 7.4 } else { 4.6, 7.4, 10.4 } do
		local n = math.floor(2 * math.pi * r / 2.4)
		for k = 1, n do
			local a = (k + i * 0.5) / n * 2 * math.pi
			local dir = V(math.cos(a), 0, math.sin(a))
			local q = if dir:Dot(toLens) > 0.35 then nil else BlockFx.Piece("LandSod" .. k % 2 + 1)
			if q then
				local p = q[""].p
				p.Size *= 0.84 + 0.3 * math.random()
				local foot = V(at.X, floor - p.Size.Y / 2 - 0.08, at.Z) + dir * (r + 0.4 * (math.random() - 0.5))
				local rest = CFrame.lookAt(foot, foot + dir)
				p.CFrame, p.Parent = rest, FlightFilm.Room()
				table.insert(list, { P = p, Rest = rest, Late = (r - 4.6) / 62 + 0.02 * math.random(), Up = 1.5 * (0.7 + 0.5 * math.random()) * (1.18 - 0.18 * i), Tip = -math.rad(10 + 14 * math.random()) })
				last = math.max(last, (r - 4.6) / 62 + 0.56)
			end
		end
	end
	return function(x)
		for _, q in if x > 0 then list else {} do
			local t = x - q.Late
			local up = if t <= 0 then 0 elseif t < 0.07 then 1 - (1 - t / 0.07) ^ 2 else 1 - math.clamp((t - 0.07) / 0.44, 0, 1) ^ 2
			q.P.CFrame = q.Rest * CFrame.new(0, q.Up * up, 0) * CFrame.Angles(q.Tip * up, 0, 0)
		end
		if x > last then
			for _, q in list do
				q.P:Destroy()
			end
			table.clear(list)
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

-- the number goes into the HUD's own money line, once it could be read. After a skipped film it stands at his feet for that long: the top
-- of the screen belongs to the cards that waited for the film
local BANK = 0.45
local function bank(g, skipped)
	local l = g:FindFirstChild("Money")
	local signs, lit = {}, {} -- the launch pad's sign hangs where the number stands: it waits until that is gone
	for _, b in workspace:QueryDescendants("BillboardGui") do
		local at = b.Adornee or b.Parent
		if at and at:IsA("BasePart") and (at.Position - WorldConfig.Hub.LaunchPad).Magnitude < 40 then
			table.insert(signs, b)
		end
	end
	local hold = RunService.RenderStepped:Connect(function() -- (every frame: WorldBillboards shows its signs again by its own rules, a few times a second)
		for _, b in signs do
			if b.Enabled then
				b.Enabled, lit[b] = false, true
			end
		end
	end)
	task.delay(if skipped then 1.9 else 0.3 + BANK, function()
		hold:Disconnect()
		for b in lit do
			b.Enabled = true
		end
	end)
	if skipped then
		l.Position = UDim2.fromScale(0.5, 0.76)
	end
	task.wait(if skipped then 1.4 else 0.3)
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

local WAYS = 4
local last = math.random(WAYS) -- the version that ran last
local STANDINS = { { SpeciesId = "SkyChick" }, { SpeciesId = "WindBunny" }, { SpeciesId = "GoldenRobin" } } -- for a test (QAHome) without a run

-- o: { Pets = { pet data } the run saved, Cash = the run's money, Snow = its Snowflakes or nil, Tour = true: the look round the hub follows,
--      Due = the os.clock() at which he has the stick (nil in a test: the film at its full length), Far = how far he flew, Best = it is his record }
function HomecomingFilm.Play(o)
	local cut = tonumber(Players.LocalPlayer:GetAttribute("QAHome")) -- a test in Studio asks for a version, 1 to WAYS
	local State = FlightFilm.State
	local calm = State.Settings.ReducedMotion == true
	local char = Players.LocalPlayer.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local rootPart = FlightFilm.Root()
	if not (hum and rootPart) then
		return nil
	end
	local n = 1
	if not (o.Tour or calm) then
		n = if cut then math.clamp(cut, 1, WAYS) else last % WAYS + 1
		if n == 4 and not cut and #(o.Pets or {}) == 0 then
			n = 1 -- its pets look up at him
		end
		last = n
	end
	local own = nil -- the way it is told this time (HomeWays), nil = this module's own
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

	-- the pets come a moment after the start (the reveal has to let go of its own first), the way he came
	local pets = {} -- { model, i, r = half its width, side = studs beside him in the air, hand = 1 or -1 (the lens' side), spot, born }
	local jobs = nil -- what is still to be built, one a frame
	local hidden = { Parts = {}, Fx = {} }
	local cleaned = false
	local link = State.Signals.RevealFinished:Connect(function()
		cleaned = true
	end)
	-- Where a pet of half width r stands, x beside him and z behind him, so that the last picture (the player's own view) holds all of
	-- them whole: the larger the further back, none on another or before him; on his pen's side, huge ones on the other too.
	-- 2026-12-29: ahead of him beside the way to the pad, and in the part of the picture that is free: on its left stand the buttons and numbers, and his
	-- own wings fill the middle
	local spots, crowd = {}, 1 -- crowd = how many come
	local screen = workspace.CurrentCamera.ViewportSize
	local function place(r)
		local list = {}
		for _, z in if crowd > 1 then { -12, -15, -19, -23 } else { -3, -6.5, -10, -14, -18, -23 } do -- (further off two of them have room side by side)
			local half = 0.7 * screen.X / math.max(screen.Y, 1) * (12.2 - z) -- half the picture's width there, studs
			for _, at in { 0.46 * half + r, 0.88 * half - r, -0.5 * half + r } do -- beside his wing, at the right edge, beside the buttons
				table.insert(list, V(at * sx, 0, z))
			end
		end
		local best = list[#list - 1]
		for _, p in list do
			local half, x = 0.7 * screen.X / math.max(screen.Y, 1) * (12.2 - p.Z), p.X * sx
			local free = x + r < 0.89 * half and x - r > -0.51 * half and math.abs(x) - r > 2
			for _, q in spots do -- none on another, and none before another in the picture
				local a, b = 12.2 - p.Z, 12.2 - q[1].Z
				free = free and (p - q[1]).Magnitude > r + q[2] + 0.4 and math.abs(p.X / a - q[1].X / b) > 0.8 * (r / a + q[2] / b)
			end
			if free then
				best = p
				break
			end
		end
		table.insert(spots, { best, r })
		return h(best.X, 0, best.Z), math.sign(best.X)
	end
	local function plan()
		jobs = {}
		if not (pvc and type(pvc.SpawnAerialPet) == "function") then
			return
		end
		pcall(pvc.SpawnRevealPets, {}, H)
		local new = o.Pets or {}
		if cut and #new == 0 then
			new = {}
			for i, p in STANDINS do
				new[i] = table.clone(p)
				new[i].Scale = Players.LocalPlayer:GetAttribute("QAHomeScale")
			end
		end
		crowd = #new
		penModels(hidden, new, plot)
		for i, data in new do
			if i <= 3 then
				table.insert(jobs, { data = data, i = i })
			end
		end
	end
	local function build(t)
		local j = table.remove(jobs, 1)
		if not j then
			return
		end
		local where = home * CFrame.new(0, 60, 0) -- out of sight until it comes
		local data = table.clone(j.data)
		data.Scale = (tonumber(data.Scale) or 1) ^ 0.25 -- 2026-12-23: sizes run to 7x; this film's pictures are built for up to 1.6 times
		local ok, m = pcall(pvc.SpawnAerialPet, data, where, 0, { Walk = true, GroundY = floor, MinSpan = 3.6 })
		if ok and m then
			j.model, j.born = m, t
			local size, edge = m:GetExtentsSize(), 2.7
			j.r, j.wide, j.tall = math.max(size.X, size.Z) / 2, size.X, size.Y
			j.spot, j.hand = place(j.r)
			for _, p in pets do
				edge = if p.hand == j.hand then math.abs(p.side) + p.r else edge
			end
			j.side = j.hand * (edge + 0.5 + j.r)
			pvc.SetRevealAir(m, true, true)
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
	local function late(p) -- seconds after him: while he has the stick already the last of them comes down
		return if o.Tour then 0 else 0.42 + 0.2 * p.i
	end
	local function fly(t) -- where they are
		if own then
			own.Pets(pets, t, #jobs)
		end
		for _, p in if own then {} else pets do
			if calm then
				if not p.down and p.model.Parent then
					land(p)
				end
			elseif p.model.Parent then
				local s = t - late(p)
				if s < K + 0.14 then
					local near = if o.Tour then smooth((t - p.born - 0.1) / 0.4) else 1 -- 1 = it has caught up; a little ahead of him then, clear of his wing
					local cf, fwd = flyer(math.max(0, s - 0.45 * (1 - near)), 1.5 * near)
					local goal = cf.Position - right(fwd) * p.side + V(0, math.min(0.8 - 0.8 * p.r, 2.4 - p.tall) + math.sin(t * 5 + p.i) * 0.5, 0) - fwd * (1.5 * (p.i - 1))
					local u = smooth((s - (K - 0.5)) / 0.64)
					goal = goal:Lerp(p.spot, u)
					goal = V(goal.X, math.max(goal.Y, floor), goal.Z)
					pvc.MoveRevealPet(p.model, CFrame.lookAt(goal, goal + V(fwd.X, fwd.Y * (1 - u), fwd.Z)), true)
					pvc.SetRevealGait(p.model, t * 60, true)
				elseif not p.down then
					land(p)
				end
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
		fly(t)
		if #pets > 0 then
			pvc.StepReveal(dt)
		end
	end
	local function walkHome() -- they go on by themselves (the pet controller steps them); the player has the stick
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
	local function sendHome() -- they stay a moment where he sees them whole
		task.delay(STAY, walkHome)
	end

	local function me()
		local p = FlightFilm.Root()
		return if p then p.Position else home.Position
	end

	local function petR()
		return if pets[1] then pets[1].r else 2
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
	local function groundLook() -- aimed below him as he comes: a bare beam of the ruins lies over the top of the picture otherwise
		local eye, at = groundEye(), me():Lerp(both(), smooth((film.T - K + 0.1) / 0.3))
		local d = at - eye
		return eye + CFrame.fromAxisAngle(d:Cross(Vector3.yAxis).Unit, -math.rad(10) * (1 - smooth((film.T - K + 0.3) / 0.3))):VectorToWorldSpace(d)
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
			return require(script.Parent:FindFirstChild("HomeWays"))[n]({ K = K, L = L, home = home, stand = stand, sx = sx, h = h, Behind = BEHIND, Ahead = AHEAD, pvc = pvc, land = land, smooth = smooth, out = out })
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
			{ At = 0, Cam = groundEye, Look = groundLook, Mm = { 28, 26 }, Hand = 0.2, Ease = "Linear", Grade = WARM }, -- (any wider, and the bare beam of the ruins lies over the whole top)
			{ At = ROUND, Cam = roundEye, Look = roundLook, Mm = { 26, 17.1 }, Ease = "InOut", Grade = { In = 1 } },
		}
	end

	local cash = tonumber(o.Cash) or 0
	local counter = nil
	local lawn = nil
	local LAST = if calm then 1.5 else L
	local cues = {
		{ At = if calm then 0.2 else K + 0.1, Keep = true, Do = function() -- a skip still shows what the run paid
			counter = moneyNumber(cash, 0.45, tonumber(o.Snow) or 0)
			if counter then
				State.PlaySfx("CoinGain")
				FlightFilm.Emit("HomeCoins", CFrame.new(h(0, 5.5, 0)), nil, 1)
			end
			if o.Far then
				RescueUI.Run("distance", o.Far)
			end
		end },
		{ At = if calm then 0.6 else K + 0.4, Keep = true, Do = function()
			if o.Far and o.Best then
				RescueUI.Run("best")
				State.PlaySfx("BannerSlam", { Volume = 0.35 })
				State.PlaySfx("Fanfare", { Volume = 0.45 })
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
		lawn = breakLawn(H.Position, floor, low:Lerp(high, 0.5))
		cue({ At = K - 0.72, Sfx = "Hush", Opts = { For = 0.66, To = 0.08 } })
		cue({ At = K - 0.3, Do = function() State.CineWings = "flare" end })
		cue({ At = K, Shake = { 1.2, 0.35 } })
		cue({ At = K, Do = function()
			FlightFilm.Emit("HomeDust", H * CFrame.new(0, 0.6, 0), nil, 1)
			FlightFilm.Emit("HomeHit", H * CFrame.new(0, 0.5, 0), Color3.fromRGB(255, 214, 120), 1)
			State.PlaySfx("LandingBoom")
			State.PlaySfx("HitCrater", { Volume = 0.5 }) -- (one hit and its ground, or they cover the music)
			State.PlaySfx("RockDebris", { Volume = 0.5 })
		end })
		cue({ At = K + 0.12 + late({ i = 1 }), Sfx = "BodyThud", Opts = { Volume = 0.4 } }) -- the pets beside him
		cue({ At = K + 0.35, Do = function() State.CineWings = nil end })
	end
	if not calm then
		cue({ At = FROM + 0.02, Sfx = "CueHome", Opts = { FadeIn = 0.3 } })
		cue({ At = K + (if n == 4 then 0.2 elseif n == 1 and not o.Tour then 0.78 else 0.45), Do = function()
			if pets[2] then
				State.PlaySfx("CrowdPets", { Volume = 0.6 })
			elseif pets[1] then
				State.PlaySfx("PetGreet", { Volume = 0.35 })
			end
		end })
	end
	FlightFilm.GroundRing("HomeDust", 5, true)
	FlightFilm.Fx("HomeHit", FXKit.layers(FXKit.recipe.embers(18, 42), FXKit.recipe.twinkles(6),
		if FXKit.T.star4 then { n = 1, tint = "hot", flash = true, spec = { tex = FXKit.T.star4, life = NumberRange.new(0.14), size = FXKit.seqT({ 0, 5, 0.3, 13, 1, 6 }), alpha = FXKit.fade(0.25, 0.05, 0.4), rot = NumberRange.new(0) } } else nil))
	FlightFilm.Fx("HomeCoins", FXKit.layers(if FXKit.T.star5 then { n = 16, spec = { tex = FXKit.T.star5, life = NumberRange.new(0.7, 1.1), size = FXKit.seq({ 0.9, 0.8, 0.3 }), alpha = FXKit.fade(0, 0.05, 0.75), color = FXKit.cs(Color3.fromRGB(255, 226, 110)),
		speed = NumberRange.new(12, 22), drag = 1, spread = Vector2.new(60, 60), accel = V(0, -30, 0), light = 0.3, spin = NumberRange.new(-200, 200) } } else nil, FXKit.recipe.twinkles(8)))

	-- the seconds by the clock from scene second t to the end
	local SLOW = if calm then nil else { At = K + 0.01, Speed = 0.1, For = 0.09, In = 0.01, Out = 0.1 }
	local held = if SLOW then (1 - SLOW.Speed) * (SLOW.For + (SLOW.In + SLOW.Out) / 2) else 0
	local function left(t)
		return (LAST - t + (if t < K then held else 0)) / FilmSpeed.Rate()
	end
	local due = nil -- the os.clock() it ends at
	local mix = {}
	film = FlightFilm.Play({
		Name = "Homecoming",
		Mode = "Default",
		Hold = true,
		NoSigns = true,
		Alone = true,
		Busy = "Homecoming",
		Skip = LAST - 0.02,
		SkipAfter = 0.15,
		Film = { Length = LAST, Shots = shots, Cues = cues, Slow = { SLOW } },
		Step = function(f, dt)
			local behind = if due then left(f.T) - (due - os.clock()) else 0
			if behind > 0.02 then
				f:Step(behind)
			end
			local t = f.T
			local r = FlightFilm.Root()
			if skyFace() ~= hubFace then
				paintSky()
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
			if lawn then
				lawn(t - K)
			end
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
				BodyPose.Apply(rig, BodyPose.Get("openArms", rig), smooth((x - 0.28) / 0.2)) -- up off his knee
				BodyPose.Apply(rig, BodyPose.Get("stand", rig), smooth((x - 0.62) / 0.3))
				BodyPose.Ground(rig)
			end
		end,
		Done = function(why)
			link:Disconnect()
			if lawn then
				lawn(math.huge)
			end
			State.CineWings = nil
			CloudCover.Look()
			local tours = o.Tour and why == "End" and not film.Skipped
			if why ~= "End" then
				RescueUI.HideRun()
			elseif o.Far then
				task.delay(if o.Best then 1.3 else 0.7, RescueUI.HideRun)
			end
			if counter and tours then -- the look round the hub goes on without the number: it leaves by the top
				local g = counter
				TweenService:Create(g:FindFirstChild("Money"), TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.In, 0, false, 0.3), { Position = UDim2.fromScale(0.5, -0.15) }):Play()
				task.delay(0.65, g.Destroy, g)
			elseif counter and why == "End" then
				task.spawn(bank, counter, film.Skipped)
			elseif counter then
				counter:Destroy()
			end
			local r = FlightFilm.Root()
			if r and hum.Health > 0 then
				r.CFrame = home
				hum.PlatformStand = false
				hum:ChangeState(Enum.HumanoidStateType.GettingUp)
			end
			local function grounded(now) -- all of them beside him; now = those still in the air are put there
				local all = true
				for _, p in pets do
					if not p.down and p.model.Parent then
						all = false
						if now then
							land(p)
						end
					end
				end
				return all
			end
			if tours then
				grounded(true)
				if FlightFilm.Run("OpeningFilm", { Tour = true, Pets = pets, Hidden = hidden }) then
					return
				end
			end
			HomecomingFilm.Noon(if why == "End" and not (calm or film.Skipped) then DAWN else 0.5)
			if why == "End" then
				local t, flying = L, nil -- he has the stick, and those still in the air come down behind him (the pet controller steps them now)
				local function over()
					if own then
						own.Done(pets)
					end
					grounded(true)
					sendHome()
				end
				if film.Skipped or calm or grounded() then
					over()
				else
					flying = RunService.Heartbeat:Connect(function(dt)
						t += dt * FilmSpeed.Rate()
						fly(t)
						if t > L + 1.2 or grounded() then
							flying:Disconnect()
							over()
						end
					end)
				end
			else
				if own then
					own.Done(pets)
				end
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
		link:Disconnect()
		HomecomingFilm.Noon(0)
	else
		local have = if o.Due then (o.Due - os.clock()) * FilmSpeed.Rate() else math.huge
		film:Jump(math.clamp(if calm or have > L - K + held then LAST + held - have else math.max(K + 0.02, L - have), if calm then 0 else FROM, LAST - 0.3))
		due = o.Due and math.max(o.Due, os.clock() + left(film.T))
	end
	return film
end

return HomecomingFilm
