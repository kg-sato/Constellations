--!nonstrict
-- PenStations (out of TrainingClient, 2026-12-24): the pens' fences and the training stations in front of them, as every client sees them.
--   rig.State, rig.Visit    TrainingClient sets both: ClientState, and a function that returns the own visit or nil
--   rig.add(plotModel)      once for every pen as it arrives: remember its parts
--   rig.idle(dt)            Heartbeat: every pen's looks twice a second (the own station's waits while its owner flies)
--   rig.turn(dt, closed)    the same: the whirl of wind in every gate and the windmill on its base turn; the own whirl fills its ring only while `closed`: it opens for the
--                           trainee, who lands behind it, and closes when they have gone
--   rig.hang(dt)            PreSimulation: the wind under every trainee, and the others' bodies flat on it
--   rig.stage()             the look the own Workshop shows
--   rig.size()              the string of wind across its ring and the top of its wings, studs over the floor
--   rig.gust(power)         a hard blow of the wind at the own spot; rig.ring() = a ring that runs out over its floor
--   rig.open(first)         the own gate comes apart into the pieces of its films, so that its wings can beat: rig.beat(radians toward the
--                           plaza, how far its string is pulled); rig.whole() = the gate as every client sees it again
--   rig.prompts(on)         the prompts of the own pen are built switched off (WorldBuilder/Plots): only its owner's client turns them on,
--                           and they go off while they train. false = the pen is not here yet
-- What it touches of WorldBuilder/Plots: Plot_<i>.TrainRig, one Model a look (WorldConfig.Train.Stages): every client shows each pen the
-- look its owner's Workshop levels reach (Transparency), a pen without an owner none (owner, 2026-12-24), and TrainMill,
-- the windmill, with every look; and Plot_<i>.Fence, the same with WorldConfig.PenLooks and the owner's Pen Income, the first look without an
-- owner. A look that grows bursts into blocks, with a sound, for everybody near, and a level of Pen Income drops a coin into the mill. It reads the plot attributes PlotIndex, OwnerUserId and
-- PenLevel and the owner's Workshop and EquippedWingTier.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config")
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig"))
local BodyPose = require(script.Parent:WaitForChild("BodyPose"))
local FXKit = require(script.Parent:WaitForChild("FXKit"))
local FlightFilm = require(script.Parent.Parent:WaitForChild("Cine"):WaitForChild("FlightFilm"))

local V, ZERO = Vector3.new, Vector3.zero
local TR = WorldConfig.Train
local lp = Players.LocalPlayer

local rig = { State = nil, Visit = function() end }

local function reduced()
	return rig.State and rig.State.Settings and rig.State.Settings.ReducedMotion == true
end
local function smooth(u)
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end

local pens = {} -- [plot Model] = that pen's Workshop
local refresh = 0 -- seconds to the next check of every pen's look
local shock = nil -- the ring's burst
local film = nil -- Cine/WorkshopFilm, which has the gates in pieces
local alive = nil -- the own one while it is in pieces: { Gate, Folder, Whole, Pen }
local whirled = 0 -- radians the wind in the gates has turned
local warm = nil -- the copies that keep the pictures of all looks loaded
local blocks = nil -- the burst of a look that grows
local breeze = nil -- the gust over a pen

local function penOf(plr)
	local plot = tonumber(plr:GetAttribute("AssignedPlotIndex")) or 0
	for _, r in pens do
		if r.Plot == plot then
			return r
		end
	end
	return nil
end

-- the looks of a list (Train.Stages, PenLooks) that stand in a model, each at its place in the list. A place that lacks its model shows
-- the last one before it
local function looksOf(holder, list)
	local out = {}
	for k, step in list do
		local look = holder and holder:FindFirstChild(step.Look)
		out[k] = if look and look:IsA("Model") then look else nil
	end
	return out
end
local function there(looks, k)
	while k > 1 and not looks[k] do
		k -= 1
	end
	return k
end

-- the look a pen's station shows (WorkshopConfig.Stage); 0 = none: nobody has this pen
local function stageOf(r)
	local owner = Players:GetPlayerByUserId(tonumber(r.Model:GetAttribute("OwnerUserId")) or 0)
	if not owner then
		return 0
	end
	return there(r.Looks, WorkshopConfig.Stage(WorkshopConfig.Levels(owner:GetAttribute("Workshop")), tonumber(owner:GetAttribute("EquippedWingTier")) or 1, TR.Stages))
end
-- the look of its fence
local function fenceOf(r)
	local level, k = tonumber(r.Model:GetAttribute("PenLevel")) or 0, 1
	for i, step in WorldConfig.PenLooks do
		k = if level >= step.At then i else k
	end
	return there(r.Fences, k)
end

local function seen(look, on)
	for _, d in look:GetDescendants() do
		if d:IsA("BasePart") then
			d.Transparency = if on then 0 else 1
		end
	end
end

-- shows look k at pen r, and the windmill with every look
local function show(r, k)
	for i, look in r.Looks do
		seen(look, i == k)
	end
	r.Stage = k
	if r.Mill then
		seen(r.Mill.Model, k > 0)
	end
end

-- does what changes at pen r now happen before our eyes, or did it come with an owner who has just arrived?
local function news(r): boolean
	local owner = tonumber(r.Model:GetAttribute("OwnerUserId")) or 0
	return owner ~= 0 and owner == r.Owner and os.clock() > r.News and not (lp:GetAttribute("FilmShot") or lp:GetAttribute("FilmName"))
end

-- a look has grown: blocks fly out of a box of this size at each of these places, and `from` booms
local function grew(from, color, size, places)
	local cam = workspace.CurrentCamera
	if not (from and cam) or (cam.CFrame.Position - from.Position).Magnitude > 200 then
		return
	end
	blocks = blocks or FXKit.burst(workspace, "NewLook", FXKit.layers(FXKit.recipe.cubes(12, 26, 1.6), FXKit.recipe.smoke(3, 8)))
	blocks.part.Size = size
	for i, cf in places do
		task.delay(0.06 * (i - 1), FXKit.play, blocks, cf, color, 1, reduced(), FXKit.Global) -- one after the other: the box moves
	end
	rig.State.PlaySfx("BoxSlam", { At = from })
end

-- the whirl blows over its pen
local function blowOver(r)
	local w, cam = r.Whirls[r.Stage], workspace.CurrentCamera
	if not (w and cam) or (cam.CFrame.Position - w.At.Position).Magnitude > 120 then
		return
	end
	if not breeze then
		local streak, feather = FXKit.tex("vfx_streak"), FXKit.tex("vfx_feather")
		breeze = FXKit.burst(workspace, "PenGust", FXKit.layers(
			streak and { n = 26, flash = true, spec = { tex = streak, life = NumberRange.new(0.5, 0.75), size = FXKit.seq({ 0.5, 1.1, 0.3 }, 0.3), alpha = FXKit.fade(0.15),
				speed = NumberRange.new(42, 62), drag = 0.5, spread = Vector2.new(16, 8), dir = Enum.NormalId.Front, orient = Enum.ParticleOrientation.VelocityParallel, rot = NumberRange.new(0),
				color = ColorSequence.new(Color3.fromRGB(230, 250, 255)), squash = FXKit.seq({ 1.6 }), shape = Enum.ParticleEmitterShape.Box } } or {},
			feather and { n = 10, spec = { tex = feather, life = NumberRange.new(1.2, 1.9), size = FXKit.seq({ 0.8, 0.6 }, 0.3), alpha = FXKit.fade(0.05, 0.1, 0.75),
				speed = NumberRange.new(18, 34), drag = 0.8, spread = Vector2.new(18, 10), dir = Enum.NormalId.Front, spin = NumberRange.new(-200, 200), accel = V(0, -2.5, 0), light = 0, influence = 1,
				shape = Enum.ParticleEmitterShape.Box } } or {}))
		breeze.part.Size = V(5, 5, 0.2)
	end
	FXKit.play(breeze, CFrame.lookAt(w.At.Position, WorldConfig.PlotCFrame(r.Plot) * V(0, WorldConfig.PLOT_TOP_Y + 6, 4)), nil, 1, reduced(), FXKit.Global)
	rig.State.PlaySfx("WhooshBig", { At = w.Main })
end

-- the windmill of pen r turns in the wind of its gate. mill.Paid = seconds since its owner bought a level of Pen Income: the coin in the slot
-- hops up and drops in, the mill spins up, the whirl blows over the pen, and the coin comes up again for the next one
local function grind(r, mill, dt)
	local calm = reduced()
	if mill.Paid then
		local was, t, hop = mill.Paid, mill.Paid + dt, if calm then 0 else 1.5
		mill.Paid = if t < 2.8 then t else nil
		local y = if t < 0.35 then hop * math.sin(t / 0.35 * math.pi / 2) elseif t < 0.55 then hop - (hop + 0.9) * ((t - 0.35) / 0.2) ^ 2 else -0.9 * (1 - smooth((t - 2.4) / 0.4))
		mill.Coin.CFrame = mill.Slot * CFrame.new(0, y, 0) * CFrame.Angles(0, if calm then 0 else 2 * math.pi * smooth((t - 0.12) / 0.3), 0)
		if was < 0.55 and t >= 0.55 then
			mill.Push = 15
			blowOver(r)
		end
	end
	mill.Push *= math.exp(-dt / 1.2)
	mill.Turned += if calm then 0 else (0.9 + mill.Push) * dt
	mill.Sails.CFrame = mill.Hub * CFrame.Angles(0, 0, mill.Turned)
end

-- the wind that holds a trainee: streaks and a few feathers that rise from the spot, at every pen where somebody trains
local function column(r)
	local p = Instance.new("Part")
	p.Name, p.Size, p.Transparency = "TrainWind", V(4.4, 4.4, 0.2), 1
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
	p.CFrame = CFrame.new(r.Spot + V(0, 0.2, 0)) * CFrame.Angles(math.pi / 2, 0, 0) -- its front points up
	p.Parent = workspace
	local streak, feather = FXKit.tex("vfx_streak"), FXKit.tex("vfx_feather")
	return {
		Streak = streak and FXKit.emitter(p, { tex = streak, life = NumberRange.new(0.32, 0.5), size = FXKit.seq({ 0.35, 0.7, 0.2 }, 0.3), alpha = FXKit.fade(0.15),
			speed = NumberRange.new(26, 38), spread = Vector2.new(5, 5), dir = Enum.NormalId.Front, orient = Enum.ParticleOrientation.VelocityParallel, rot = NumberRange.new(0),
			color = ColorSequence.new(Color3.fromRGB(230, 250, 255)), squash = FXKit.seq({ 1.6 }), shape = Enum.ParticleEmitterShape.Box, rate = 34 * FXKit.DeviceScale }) or nil,
		Feather = feather and FXKit.emitter(p, { tex = feather, life = NumberRange.new(0.7, 1.1), size = FXKit.seq({ 0.4, 0.3 }, 0.3), alpha = FXKit.fade(0.05, 0.1, 0.75),
			speed = NumberRange.new(10, 18), spread = Vector2.new(14, 14), dir = Enum.NormalId.Front, spin = NumberRange.new(-200, 200), accel = V(0, -3, 0), drag = 1, light = 0, influence = 1,
			shape = Enum.ParticleEmitterShape.Box, rate = 5 * FXKit.DeviceScale }) or nil,
	}
end
local function blow(r, on)
	if r.Blows == on then
		return
	end
	r.Blows = on
	r.Wind = r.Wind or column(r)
	for _, e in r.Wind do
		e.Enabled = on
	end
end

-- WHO TRAINS, as the others see them: flat on the wind over their Workshop, the wings beating. Their own client floats the character up there
-- (its place replicates, its joints do not), so every client lays the others' bodies down
local flat = {} -- [Player] = { Rig (BodyPose), W }
local used = {}
local add = {}
local function letGo(plr)
	local h = flat[plr]
	if h then
		flat[plr] = nil
		BodyPose.Release(h.Rig)
	end
end
function rig.hang(dt)
	for plr in flat do
		if not plr.Parent then
			letGo(plr)
		end
	end
	table.clear(used)
	for _, plr in Players:GetPlayers() do
		local r = if plr == lp then rig.Visit() and penOf(lp) elseif plr:GetAttribute("Training") == true then penOf(plr) else nil
		if r then
			used[r] = true
		end
		if plr ~= lp then
			local char, h = plr.Character, flat[plr]
			if h and (not r or h.Rig.char ~= char) then
				letGo(plr)
				h = nil
			end
			if r and char and not h then
				local b = BodyPose.Bind(char)
				h = b and { Rig = b, W = 0 } or nil
				flat[plr] = h
			end
			if h then
				h.W = math.min(h.W + dt * 3, 1)
				local t = os.clock() + r.Plot
				add.Root = V(-1.15 + 0.07 * math.sin(t * 1.7), 0.12 * math.sin(t * 0.9), 0.1 * math.sin(t * 1.3))
				BodyPose.Apply(h.Rig, BodyPose.Get("flight", h.Rig), h.W, add)
			end
		end
	end
	for _, r in pens do
		blow(r, used[r] == true)
	end
end

function rig.gust(power)
	local r = penOf(lp)
	if r and r.Wind and not reduced() then
		local k = power * FXKit.DeviceScale
		if r.Wind.Streak then
			r.Wind.Streak:Emit(FXKit.take(FXKit.Global, math.max(1, math.floor(12 * k))))
		end
		if r.Wind.Feather then
			r.Wind.Feather:Emit(FXKit.take(FXKit.Global, math.floor(5 * k + 0.5)))
		end
	end
end

function rig.ring()
	local r = penOf(lp)
	if r then
		shock = shock or FXKit.burst(workspace, "TrainShock", FXKit.layers(FXKit.recipe.ring(2, 15, 0.5, true), FXKit.recipe.smoke(4, 6)))
		FXKit.play(shock, CFrame.new(r.Spot + V(0, 0.2, 0)), Color3.new(1, 1, 1), 1, reduced(), FXKit.Global)
	end
end

function rig.open(first)
	local r = penOf(lp)
	if not r or r.Stage == 0 or not film or alive then
		return
	end
	local folder = Instance.new("Folder")
	folder.Name, folder.Parent = "TrainGate", workspace
	local gate = film.Gate(r.Stage, WorldConfig.PlotCFrame(r.Plot) * CFrame.new(TR.Rig.X, WorldConfig.PLOT_TOP_Y, TR.Rig.Z), folder)
	if not gate then
		folder:Destroy()
		return
	end
	alive = { Gate = gate, Folder = folder, Whole = r.Looks[r.Stage], Pen = r }
	rig.beat(0, ZERO)
	local this = alive
	local function off()
		if alive == this then
			seen(this.Whole, false)
		end
	end
	if first then
		task.delay(0.3, off) -- the first time the pieces take some frames to be drawn: until then the gate itself stands there
	else
		off()
	end
end
function rig.beat(beat, bend)
	if alive then
		alive.Gate.Beat, alive.Gate.Bend = beat, bend
		alive.Gate.Whirl, alive.Gate.Turn = smooth(alive.Pen.Wide), whirled
		alive.Gate.Draw(os.clock())
	end
end
function rig.whole()
	if alive then
		seen(alive.Whole, true)
		alive.Folder:Destroy()
		alive = nil
	end
end

function rig.turn(dt, closed)
	if rig.State.FlightState ~= "Hub" then
		return
	end
	whirled += if reduced() then 0 else dt * 1.3
	local mine = penOf(lp)
	for _, r in pens do
		r.Wide = if r == mine then math.clamp(r.Wide + (if closed then dt else -dt) / 0.35, 0, 1) else 1
		local w, k = r.Whirls[r.Stage], math.max(smooth(r.Wide), 0.02)
		if not w then
			continue
		end
		if r.Mill then
			grind(r, r.Mill, dt)
		end
		w.Part.CFrame = w.At * CFrame.Angles(0, 0, whirled)
		w.Part.Transparency = if k > 0.02 then w.Main.Transparency else 1
		if k ~= w.K then
			w.K, w.Part.Size = k, w.Size * V(k, k, 1)
		end
	end
end

function rig.stage(): number
	local r = penOf(lp)
	return if r then math.max(r.Stage, 1) else 1
end
function rig.size(): (number, number)
	local r = penOf(lp)
	if not r or r.Stage == 0 then
		return TR.Stages[1].Bar, TR.Stages[1].Bar + 2.4
	end
	local cf, size = r.Looks[r.Stage]:GetBoundingBox()
	return TR.Stages[r.Stage].Bar, cf.Y + size.Y / 2 - WorldConfig.PLOT_TOP_Y
end

function rig.add(m)
	local model = m:FindFirstChild("TrainRig")
	local plot = tonumber(m:GetAttribute("PlotIndex")) or 0
	if not model or pens[m] or not WorldConfig.Plots[plot] then
		return
	end
	local looks, whirls, fences = looksOf(model, TR.Stages), {}, looksOf(m:FindFirstChild("Fence"), WorldConfig.PenLooks)
	for k, look in looks do
		local main, wind = look:FindFirstChild(look.Name), look:FindFirstChild(look.Name .. "Swirl")
		if not (main and wind) then
			return
		end
		whirls[k] = { Main = main, Part = wind, At = wind.CFrame, Size = wind.Size, K = 1 }
	end
	if not looks[1] then
		return
	end
	if not warm then -- a picture loads (2 s) only for what is drawn, and until then its model is grey: one small copy of every look stays drawn
		warm = Instance.new("Folder") -- inside the lawn, for the gate or the fence that grows later
		warm.Name = "TrainLooks"
		local function keep(part, look)
			local p = part:Clone()
			p.Size *= 0.02
			p.CFrame = look:GetPivot() - V(0, 1, 0)
			p.Transparency, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = 0, false, false, false, false
			p.Parent = warm
		end
		for k, w in whirls do
			keep(w.Main, looks[k])
		end
		for _, look in fences do
			for _, d in look:GetDescendants() do
				if d:IsA("BasePart") then
					keep(d, look)
				end
			end
		end
		warm.Parent = workspace
	end
	local mill = model:FindFirstChild("TrainMill")
	local sails, coin = mill and mill:FindFirstChild("WorkshopMillSails"), mill and mill:FindFirstChild("WorkshopMillCoin")
	local r = { Model = m, Looks = looks, Whirls = whirls, Fences = fences, Wide = 1, Stage = 1, Fence = 1, Plot = plot, Spot = WorldConfig.TrainSpot(plot).Position, Blows = false,
		Income = tonumber(m:GetAttribute("PenLevel")) or 0, Mill = if sails and coin then { Model = mill, Sails = sails, Hub = sails.CFrame, Coin = coin, Slot = coin.CFrame, Turned = plot, Push = 0 } else nil }
	pens[m] = r
	m:GetAttributeChangedSignal("PenLevel"):Connect(function()
		refresh = 0
		local level = tonumber(m:GetAttribute("PenLevel")) or 0
		if r.Mill and level > r.Income and news(r) then
			r.Mill.Paid = 0
		end
		r.Income = level
	end)
	refresh = 0
end

function rig.idle(dt)
	refresh -= dt
	if refresh > 0 then
		return
	end
	refresh = 0.5
	local mine, State, visit = penOf(lp), rig.State, rig.Visit()
	film = film or FlightFilm.Load("WorkshopFilm")
	if mine and film then
		film.Load(math.max(mine.Stage, 1))
	end
	for m, r in pens do
		if not m.Parent then
			pens[m] = nil
			continue
		end
		local owner = tonumber(m:GetAttribute("OwnerUserId")) or 0
		if owner ~= r.Owner then
			r.Owner, r.News = owner, os.clock() + 3 -- the looks that come with him are no news
		end
		local pcf, k = WorldConfig.PlotCFrame(r.Plot), fenceOf(r)
		if k ~= r.Fence then
			for i, look in r.Fences do
				seen(look, i == k)
			end
			if k > r.Fence and news(r) then
				local sides, half = {}, WorldConfig.PLOT_SIZE.X / 2
				for q = 0, 3 do
					sides[q + 1] = pcf * CFrame.Angles(0, q * math.pi / 2, 0) * CFrame.new(0, WorldConfig.PLOT_TOP_Y + 2, 1 - half)
				end
				grew(m:FindFirstChild("Base"), m.Banner.Color, V(2 * half - 2, 2, 1), sides)
			end
			r.Fence = k
		end
		if not (r == mine and State and (State.WorkshopHold or visit and visit.Phase ~= "film")) then -- it grows in its film (Cine/WorkshopBeat)
			k = stageOf(r)
			if k ~= r.Stage then
				local up = r.Stage > 0 and k > r.Stage and news(r)
				show(r, k)
				if up then
					local at = pcf * CFrame.new(TR.Rig.X, WorldConfig.PLOT_TOP_Y + TR.Stages[k].Bar / 2, TR.Rig.Z)
					grew(r.Whirls[k].Main, Color3.new(1, 1, 1), V(10, 8, 3), { at, at, at })
				end
			end
		end
	end
end

function rig.prompts(on): boolean
	local plots = workspace:FindFirstChild("Plots")
	local m = plots and plots:FindFirstChild("Plot_" .. (tonumber(lp:GetAttribute("AssignedPlotIndex")) or 0))
	local found = false
	for _, d in (if m then m:GetDescendants() else {}) do
		if d:IsA("ProximityPrompt") then
			d.Enabled = on
			found = true
		end
	end
	return found
end

return rig
