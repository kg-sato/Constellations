--!nonstrict
-- TrainingClient (Day 14; since 2026-12-22 the Wind Tunnel, owner: "Build it",
-- docs/superpowers/specs/2026-12-22-wind-tunnel-training-design.md): training is a small flight on the spot. Every pen has a Workshop in
-- front of it, a stone ring with wings and a whirl of wind in it (WorldBuilder/Plots; every position is WorldConfig.Train's). He steps into its
-- ring (or the offer card's TRAIN / the Wing Shop teleport them there) and this module sends Train { On = true }; when the player's Training
-- attribute turns true the gate's wind lifts them flat, the wings beat once and fling them through a burst of clouds into the valley.
-- Flight/WindTunnel is the place they fly in, Flight/TunnelRules what comes and counts there, UI/TunnelUI the screen. This module joins the
-- three with the player's hands and the server:
--   a coin flown through is a HubAction "Flap" with no payload, sent at the server's own pace; by himself every third one is. The server
--   spaces the paid flaps on its clock, counts the row (the Lift), the bar and the Mega and Jackpot Gusts, and pays; "+N", the bar and the
--   gusts are drawn from its answers. Under it all runs what standing at the station always paid (the server's tick);
--   a gate flown through is a HubAction "WorkshopBuy". A stat's first level has its film (Cine/WorkshopBeat) in the middle of the flight,
--   and the film of a Workshop that grew plays on the way out.
-- The real character stays on its spot all the time (the server looks at where it stands), where the other players see it held up by a
-- column of wind. What the player sees of himself is a copy (Cine/FlightDouble).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ContextActionService = game:GetService("ContextActionService")
local UserInputService = game:GetService("UserInputService")
local GuiService = game:GetService("GuiService")
local HttpService = game:GetService("HttpService")

local Config = ReplicatedStorage:WaitForChild("Config")
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))

local Flight = script.Parent:WaitForChild("Flight")
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local FXKit = require(Flight:WaitForChild("FXKit"))
local Rules = require(Flight:WaitForChild("TunnelRules"))
local TunnelBeats = require(Flight:WaitForChild("TunnelBeats"))
local WindTunnel = require(Flight:WaitForChild("WindTunnel"))
local Cine = script.Parent:WaitForChild("Cine")
local FilmSpeed = require(Cine:WaitForChild("FilmSpeed"))
local FlightDouble = require(Cine:WaitForChild("FlightDouble"))
local FlightFilm = require(Cine:WaitForChild("FlightFilm"))
local WorkshopBeat = require(Cine:WaitForChild("WorkshopBeat"))
local UI = script.Parent:WaitForChild("UI")
local Kit = require(UI:WaitForChild("ScreenKit"))
local CloudCover = require(UI:WaitForChild("CloudCover"))
local Impact = require(UI:WaitForChild("Impact"))
local Toasts = require(UI:WaitForChild("Toasts"))
local TunnelUI = require(UI:WaitForChild("TunnelUI"))

local TrainingClient = {}

local V = Vector3.new
local ZERO, FLOOR = Vector3.zero, V(1, 0, 1)
local T = ShopConfig.Training
local TR = WorldConfig.Train
local STUDIO = RunService:IsStudio()
local STEP = "ConstellationTraining"
local KEYS = 56 -- studs a second the keys and the stick steer him
local DRAG = 110 -- studs he moves while a finger goes over the whole height of the screen
local OVER = 1.16 -- he flies where the pointer is: his reach is 86 % of the picture's width
local NUDGE = 12 -- pixels a pointer must go before it takes over from him: a desk that shakes is nobody's hand
local STRAY = 6 -- studs off the spot: something has moved the character away
-- the way in, in seconds: whole on the first visit of a session, if FilmSpeed.Whole says so, else only the jump (Flight/TunnelBeats: three of it)
local LONG = { Jump = 0.24, Up = 0.84, Go = 1.22, Away = 0.62, Clouds = 1.58, Close = 0.42 }
local SHORT = { Jump = 0.1, Go = 0.1, Clouds = 0.42, Close = 0.32 }
local FALL = 0.42 -- of the landing

local lp = Players.LocalPlayer
local ctxRef, State = nil, nil
local hubRemote = nil
local controls = nil -- the PlayerModule's: keys and stick, as the flight reads them (FlightClient steerInput)
-- one training. Phase: "in" (the way in, at the pen), "fly" (the tunnel), "drop" (he falls out of it while the clouds close), "out" (the
-- landing at the pen), "film" (a Workshop film, between two flights or on the way out). What waits checks after it that this is still its visit
local visit = nil
local visits = 0 -- in this session
local token = 0
local bag = {} -- connections of one visit
local armed = true -- the ring starts training once a visit: step out of it to arm it again
local eye, fov = CFrame.new(), 70 -- the lens at the pen
local qaCount = {}

local function hub(action, payload)
	task.spawn(function()
		local ok, err = pcall(function()
			hubRemote = hubRemote or ctxRef.Remotes.Get("HubAction")
			hubRemote:FireServer(action, payload)
		end)
		if not ok then
			warn("[TrainingClient] HubAction " .. action .. " failed: " .. tostring(err))
		end
	end)
end

local function sfx(key, opts)
	if State and State.PlaySfx then
		State.PlaySfx(key, opts)
	end
end

local function humanoid()
	local c = lp.Character
	return c and c:FindFirstChildOfClass("Humanoid")
end

local function reduced()
	return State and State.Settings and State.Settings.ReducedMotion == true
end

local function myPlot(): number
	return tonumber(lp:GetAttribute("AssignedPlotIndex")) or 0
end

local function smooth(u)
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end

-- THE STATION IN THE WORLD ---------------------------------------------------------------------------------------------
-- Everything this module does to the pens' stations goes through the table `rig`:
--   rig.add(plotModel)      Start, once for every pen as it arrives: remember its parts
--   rig.idle(dt)            Start's Heartbeat: every pen's look twice a second (the own one waits while its owner flies)
--   rig.turn(dt, closed)    the same: the whirl of wind in every gate turns; the own one fills its ring only while `closed`: it opens for the
--                           trainee, who lands behind it, and closes when they have gone
--   rig.hang(dt)            Start's PreSimulation: the wind under every trainee, and the others' bodies flat on it
--   rig.stage()             the look the own Workshop shows; rig.grown() = its owner's levels have earned a bigger one
--   rig.size()              the string of wind across its ring and the top of its wings, studs over the floor
--   rig.gust(power)         a hard blow of the wind at the own spot; rig.ring() = a ring that runs out over its floor
--   rig.open(first)         the own gate comes apart into the pieces of its films, so that its wings can beat: rig.beat(radians toward the
--                           plaza, how far its string is pulled); rig.whole() = the gate as every client sees it again
-- What it touches of WorldBuilder/Plots: Plot_<i>.TrainRig, one Model a look (WorldConfig.Train.Stages): every client shows each pen the
-- look its owner's Workshop levels reach (Transparency) and moves TrainPad and TrainPrompt to that look's pad. It reads the plot attributes
-- PlotIndex and OwnerUserId and the owner's Workshop and EquippedWingTier.
local rig = {}
do
	local pens = {} -- [plot Model] = that pen's Workshop
	local refresh = 0 -- seconds to the next check of every pen's look
	local shock = nil -- the ring's burst
	local film = nil -- Cine/WorkshopFilm, which has the gates in pieces
	local alive = nil -- the own one while it is in pieces: { Gate, Folder, Whole, Pen }
	local whirled = 0 -- radians the wind in the gates has turned
	local warm = nil -- the copies that keep the pictures of the three looks loaded

	local function penOf(plr)
		local plot = tonumber(plr:GetAttribute("AssignedPlotIndex")) or 0
		for _, r in pens do
			if r.Plot == plot then
				return r
			end
		end
		return nil
	end

	-- the look a pen shows (WorkshopConfig.Stage); a free pen shows the first
	local function stageOf(r)
		local owner = Players:GetPlayerByUserId(tonumber(r.Model:GetAttribute("OwnerUserId")) or 0)
		if not owner then
			return 1
		end
		return WorkshopConfig.Stage(WorkshopConfig.Levels(owner:GetAttribute("Workshop")), tonumber(owner:GetAttribute("EquippedWingTier")) or 1, TR.Stages)
	end

	-- shows look k at pen r and puts the pad and the Upgrade prompt right of its wings (WorldBuilder/Plots builds them at
	-- the first look's)
	local function seen(look, on)
		for _, d in look:GetDescendants() do
			if d:IsA("BasePart") then
				d.Transparency = if on then 0 else 1
			end
		end
	end
	local function show(r, k)
		for i, look in r.Looks do
			seen(look, i == k)
		end
		r.Stage = k
		local at = WorldConfig.PlotCFrame(r.Plot) * CFrame.new(TR.Rig.X - TR.Stages[k].Pad, WorldConfig.PLOT_TOP_Y, TR.Rig.Z - TR.PadFront)
		if r.Pad then
			r.Pad:PivotTo(at)
		end
		if r.Prompt then
			r.Prompt.CFrame = CFrame.new(at.Position + V(0, TR.Upgrade.Y, 0))
		end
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
			local r = if plr == lp then visit and penOf(lp) elseif plr:GetAttribute("Training") == true then penOf(plr) else nil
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
		if not r or not film or alive then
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
		if State.FlightState ~= "Hub" then
			return
		end
		whirled += if reduced() then 0 else dt * 1.3
		local mine = penOf(lp)
		for _, r in pens do
			r.Wide = if r == mine then math.clamp(r.Wide + (if closed then dt else -dt) / 0.35, 0, 1) else 1
			local w, k = r.Whirls[r.Stage], math.max(smooth(r.Wide), 0.02)
			w.Part.CFrame = w.At * CFrame.Angles(0, 0, whirled)
			w.Part.Transparency = if k > 0.02 then w.Main.Transparency else 1
			if k ~= w.K then
				w.K, w.Part.Size = k, w.Size * V(k, k, 1)
			end
		end
	end

	function rig.stage(): number
		local r = penOf(lp)
		return if r then r.Stage else 1
	end
	function rig.grown(): boolean
		local r = penOf(lp)
		return r ~= nil and stageOf(r) > r.Stage
	end
	function rig.size(): (number, number)
		local r = penOf(lp)
		if not r then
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
		local looks, whirls = {}, {}
		for k, st in TR.Stages do
			local look = model:FindFirstChild(st.Look)
			local main, wind = look and look:FindFirstChild(st.Look), look and look:FindFirstChild(st.Look .. "Swirl")
			if not (main and wind) then
				return
			end
			looks[k], whirls[k] = look, { Main = main, Part = wind, At = wind.CFrame, Size = wind.Size, K = 1 }
		end
		if not warm then -- a picture loads (2 s) only for what is drawn, and until then its gate is grey: one small copy of every look stays drawn
			warm = Instance.new("Folder") -- inside the lawn, for the gate that grows later
			warm.Name = "TrainLooks"
			for k, w in whirls do
				local p = w.Main:Clone()
				p.Size *= 0.02
				p.CFrame = looks[k]:GetPivot() - V(0, 1, 0)
				p.Transparency, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = 0, false, false, false, false
				p.Parent = warm
			end
			warm.Parent = workspace
		end
		local pad, prompt = model:FindFirstChild("TrainPad"), m:FindFirstChild("TrainPrompt")
		pens[m] = { Model = m, Looks = looks, Whirls = whirls, Wide = 1, Stage = 1, Plot = plot, Spot = WorldConfig.TrainSpot(plot).Position, Blows = false,
			Pad = if pad and pad:IsA("Model") then pad else nil, Prompt = if prompt and prompt:IsA("BasePart") then prompt else nil }
		refresh = 0
	end

	function rig.idle(dt)
		refresh -= dt
		if refresh > 0 then
			return
		end
		refresh = 0.5
		local mine = penOf(lp)
		film = film or FlightFilm.Load("WorkshopFilm")
		if mine and film then
			film.Load(mine.Stage)
		end
		for m, r in pens do
			if not m.Parent then
				pens[m] = nil
			elseif not (r == mine and State and (State.WorkshopHold or visit and visit.Phase ~= "film")) then -- it grows in its film (Cine/WorkshopBeat)
				local k = stageOf(r)
				if k ~= r.Stage then
					show(r, k)
				end
			end
		end
	end
end
-- END OF THE STATION ----------------------------------------------------------------------------------------------------

-- the Upgrade prompt over the own pen's Workshop pad is built switched off (WorldBuilder/Plots): only its owner's client
-- turns it on, and it goes off while they train
local function syncPrompts(): boolean
	local plots = workspace:FindFirstChild("Plots")
	local m = plots and plots:FindFirstChild("Plot_" .. myPlot())
	local found = false
	for _, d in (if m then m:GetDescendants() else {}) do
		if d:IsA("ProximityPrompt") then
			d.Enabled = visit == nil
			found = true
		end
	end
	return found
end

local function touchControls(on)
	pcall(function()
		GuiService.TouchControlsEnabled = on
	end)
end

local function lensAtPen()
	local cam = ctxRef.Get("CameraController")
	if cam then
		cam.SetMode("Cutscene")
		cam.SetCutsceneShot({ Focus = ZERO, Yaw = 0, Distance = 10, Height = 4, Drive = function()
			return eye, fov
		end })
	end
end

---------------------------------------------------------------------------------------------------- the numbers on the screen

local function offers()
	return Rules.Offer(WorkshopConfig.Levels(lp:GetAttribute("Workshop")), tonumber(lp:GetAttribute("EquippedWingTier")) or 1, tonumber(lp:GetAttribute("WingPower")) or 0)
end

local function refreshPower()
	local wp = tonumber(lp:GetAttribute("WingPower")) or 0
	TunnelUI.Power(wp)
	if TunnelUI.Stats(offers(), wp) then -- a price was just reached
		sfx("Notify")
		if not reduced() then
			Impact.Hit(0.5, UITheme.Colors.Gold)
		end
	end
end

-- he is out: the next Tailwind level is offered while it can be paid (owner's design, 2026-12-23: never while he flies)
local function offerUpgrade()
	local n, _, rate, button, kind, off = Kit.trainUpgrade()
	if not off then
		task.spawn(TunnelUI.Offer, rate .. " POWER", button, kind, string.upper(T.Names[n + 2] or ""))
	end
end

-- the row as the server last counted it: the Lift chip, and the sparks that stream off him
local function refreshRow(v)
	local lift = ShopConfig.TrainLift(v.Streak)
	v.Heat = math.clamp((lift - 1) / math.max(T.LiftMax - 1, 1e-9), 0, 1)
	TunnelUI.Row(lift, (v.Streak % T.LiftStep) / T.LiftStep)
	WindTunnel.Heat(v.Heat)
end

---------------------------------------------------------------------------------------------------- the end of a visit

-- everything is given back. Safe at any moment, in any phase
local function over()
	local v = visit
	if not v then
		return
	end
	visit, armed = nil, false -- he still stands in the ring
	token += 1
	if STUDIO then
		lp:SetAttribute("QATunnel", nil)
	end
	pcall(function()
		RunService:UnbindFromRenderStep(STEP)
	end)
	ContextActionService:UnbindAction("TrainLeave")
	for _, c in bag do
		c:Disconnect()
	end
	table.clear(bag)
	TunnelUI.Show(false)
	rig.whole()
	local D = WindTunnel.Close() or v.D
	if D then
		D.Destroy()
	end
	local h = v.Hum
	if h.Parent then
		h.HipHeight, h.WalkSpeed, h.AutoRotate = v.Hip, v.Walk, v.Turns
		h.JumpPower, h.JumpHeight = v.JumpPower, v.JumpHeight
	end
	local cam = ctxRef.Get("CameraController")
	if cam then
		cam.SetMode("Default")
	end
	touchControls(true)
	if State.CineBusy == "Tunnel" then
		State.CineBusy = nil
	end
	Toasts.SetHeld(false, "Tunnel")
	syncPrompts()
	if lp:GetAttribute("Training") == true then
		hub("Train", { On = false })
		local tok = token
		task.delay(1, function()
			if token == tok and lp:GetAttribute("Training") == true then
				hub("Train", { On = false })
			end
		end)
	end
end

-- at once, whatever runs: he died, was sent away or flies off
local function cut()
	if visit then
		CloudCover.Set(1)
		over()
		task.spawn(CloudCover.Open, 0.6)
	end
end

---------------------------------------------------------------------------------------------------- the tunnel

local function hold(v, on)
	if v.Held ~= on then
		v.Held = on
		Toasts.SetHeld(on, "Tunnel")
	end
end

-- behind the closed clouds: into the tunnel, for the first time or back from a film
local function into(v)
	rig.whole()
	WindTunnel.Ready(v.Run.Gear)
	if visit ~= v then
		return
	end
	local run = v.Run
	if not v.D or not WindTunnel.Open({
		Run = run,
		Double = v.D,
		Hip = v.Hip,
		SizeLevel = WorkshopConfig.Levels(lp:GetAttribute("Workshop")).WingSize,
		Calm = v.Calm,
		OnCatch = function()
			Rules.Catch(run)
			TunnelUI.Coin(WindTunnel.Middle())
		end,
		OnHit = function()
			Rules.Hit(run)
			v.Hits += 1
		end,
		OnGate = function(offer)
			if offer.State == "open" then -- else he is let through and nothing is bought
				hold(v, true) -- the server's "level n!" comes before its answer
				hub("WorkshopBuy", { Stat = offer.Stat })
			end
		end,
	}) then
		warn("[TrainingClient] the Wind Tunnel is not there (ReplicatedStorage.Assets.WindTunnel)")
		over()
		CloudCover.Open(0.6)
		return
	end
	v.Phase, v.D = "fly", nil
	v.AimX, v.Pointer = 0, false
	refreshPower()
	refreshRow(v)
	TunnelUI.Show(true)
	v.Hint = if v.First and v.Steered < 8 then os.clock() else nil
	TunnelUI.Hint(v.Hint ~= nil)
	task.spawn(WorkshopBeat.Prepare)
	CloudCover.Open(0.7)
end

-- out of the tunnel (the screen is covered): the character comes down onto its spot
local function down(v, phase)
	TunnelUI.Show(false)
	v.D = WindTunnel.Close()
	v.Phase, v.T, v.Cues, v.Lift, v.Up = phase, 0, {}, 0, false
	v.Hum.HipHeight = v.Hip
	lp.Character:PivotTo(v.At * CFrame.new(0, v.Stand, 0)) -- he stands where his copy lands; a film takes that place for his home
	hold(v, false)
end

-- a Workshop film: in the middle of the flight, or (last) as the way out of it
local function film(v, stat, level, last)
	local from = rig.stage()
	v.Film = true
	WorkshopBeat.Hold(true) -- the pen keeps its look and the toasts wait until the film is through
	local function after(why)
		if visit ~= v then
			return
		end
		v.Film = false
		if why == "Died" then
			cut()
		elseif last or v.Quit then -- the film has put him back on his spot
			over()
			CloudCover.Open(0.6)
			offerUpgrade()
		else
			task.spawn(function()
				CloudCover.Close(0.25)
				if visit ~= v then
					return
				end
				State.CineBusy = "Tunnel"
				touchControls(false)
				if lp:GetAttribute("Training") ~= true then -- the film had him out on the lawn, and the server took him for gone
					task.wait(0.3) -- asked at once it still sees him there and says no, and the next feather ends the visit
					if visit ~= v then
						return
					end
					hub("Train", { On = true })
				end
				v.D = FlightDouble.Take()
				into(v)
			end)
		end
	end
	task.spawn(function()
		if not last then
			task.wait(0.32) -- through the gate first
		end
		CloudCover.Close(0.4)
		if visit ~= v then
			WorkshopBeat.Hold(false)
			return
		end
		down(v, "film")
		if v.D then
			v.D.Destroy()
			v.D = nil
		end
		if last then
			hub("Train", { On = false })
		end
		task.wait(0.15)
		if visit ~= v then
			WorkshopBeat.Hold(false)
			return
		end
		local f = WorkshopBeat.Film(stat, level, from, after)
		if not f then
			WorkshopBeat.Hold(false)
			after("Error")
			return
		end
		CloudCover.Open(0.5)
		while not last and visit == v and FlightFilm.Now() == f do
			if f.T > f.Length - 0.45 * FilmSpeed.Rate() then
				CloudCover.Close(0.4)
				return
			end
			RunService.Heartbeat:Wait()
		end
	end)
end

-- LEAVE: he falls out of the wind, through the clouds and down into the gate's ring
local function out(v)
	v.Phase = "drop"
	WindTunnel.Drop()
	TunnelUI.Show(false)
	local due = if rig.grown() then v.Bought else v.Owed
	if due then
		film(v, due.Stat, due.Level, true)
		return
	end
	task.spawn(function()
		CloudCover.Close(0.4)
		if visit ~= v then
			return
		end
		down(v, "out")
		v.T = -0.15
		hub("Train", { On = false })
		v.D.Destroy() -- his wings may have grown on the way: a new copy wears them, and hides them on the real one
		v.D = FlightDouble.Take()
		if not v.D then
			cut()
			return
		end
		v.Short = if v.Calm then nil else TunnelBeats.Next("Out")
		lensAtPen()
		CloudCover.Open(0.6)
	end)
end

-- by LEAVE, X / ButtonB, or the attribute turning false
local function leave()
	local v = visit
	if not v or v.Phase == "drop" or v.Phase == "out" then
		return
	elseif v.Film then
		v.Quit = true
	elseif v.Phase == "fly" then
		out(v)
	else
		cut()
	end
end

---------------------------------------------------------------------------------------------------- every frame

-- where he is steered to (owner, 2026-12-23: "easier to afk / do it mindlessly"): only left and right count. A pointer shows the place, keys
-- and stick push it, a finger moves it by its own way, wherever it lies. Any of them takes over at once from where he is; 1.5 s after the
-- last of it, or after the finger has gone, he follows the coins by himself again (TunnelRules Idle)
local function aim(v, dt, now)
	local run = v.Run
	local k = tonumber(State.Settings.SteerSpeed) or 1
	local ix = if controls then controls:GetMoveVector().X else 0
	if not UserInputService:GetFocusedTextBox() then
		ix += (if UserInputService:IsKeyDown(Enum.KeyCode.Right) then 1 else 0) - (if UserInputService:IsKeyDown(Enum.KeyCode.Left) then 1 else 0)
	end
	ix = math.clamp(ix, -1, 1)
	local from = if run.Idle then WindTunnel.X() else v.AimX
	local x, steers = from, v.Touch ~= nil
	local size = workspace.CurrentCamera.ViewportSize
	if math.abs(ix) > 0.05 then
		v.Pointer, steers = false, true -- the pointer rests until it moves again
		x += ix * KEYS * k * dt
	elseif v.Way > (if run.Idle then NUDGE else 1) then
		v.Pointer, steers = true, true
	end
	if v.Pointer and (steers or not run.Idle) then
		x = (UserInputService:GetMouseLocation().X / size.X - 0.5) * 2 * OVER * Rules.REACH
	end
	x += v.DragX / size.Y * DRAG * k
	v.DragX = 0
	x = math.clamp(x, -Rules.REACH, Rules.REACH)
	v.Way *= math.exp(-3 * dt)
	if steers then
		v.Way = 0
		Rules.Touch(run, now)
		v.Steered += math.abs(x - from)
	end
	v.AimX = x
end

local function fly(v, dt)
	local now, run = os.clock(), v.Run
	if v.Phase == "fly" then
		local modal = lp:GetAttribute("UIModalOpen") == true
		WindTunnel.Pause(modal)
		TunnelUI.Under(modal)
		if modal then
			v.Pointer, v.Touch, v.DragX, v.Way = false, nil, 0, 0
		else
			aim(v, dt, now)
		end
		if STUDIO and lp:GetAttribute("QATrain") == "auto" then -- QA seam: a hand that never misses; QATunnelGate = the stat whose gate it takes
			Rules.Touch(run, now)
			v.AimX = WindTunnel.Auto(lp:GetAttribute("QATunnelGate"))
		end
		if STUDIO and lp:GetAttribute("QATunnelGear") then -- QA seam: at once in that gear of the wind
			run.Gear = lp:GetAttribute("QATunnelGear")
			lp:SetAttribute("QATunnelGear", nil)
		end
		if v.Hint and (v.Steered >= 8 or now - v.Hint > 9) then
			v.Hint = nil
			TunnelUI.Hint(false)
		end
		if Rules.Due(run, now, WindTunnel.Dry()) then
			hub("Flap")
		end
		if v.Streak > 0 and now - v.PaidAt > T.ComboGap then -- the row ended, quietly (the server counts it the same way)
			v.Streak = 0
			refreshRow(v)
		end
		if not v.Film then
			hold(v, WindTunnel.Busy())
		end
		TunnelUI.Bar(math.min(Rules.Filled(run), T.GaugeFlaps), T.GaugeFlaps)
	end
	WindTunnel.Step(dt, if run.Idle then nil else v.AimX)
end

-- true once, when the visit's clock passes `t`
local function cue(v, t)
	if v.T < t or v.Cues[t] then
		return false
	end
	v.Cues[t] = true
	return true
end

-- from one place of the lens to another round the spot, not through it
local function round(centre, from, to, k)
	local a, b = from - centre, to - centre
	local a0, a1 = math.atan2(a.X, a.Z), math.atan2(b.X, b.Z)
	local r0, r1 = (a * FLOOR).Magnitude, (b * FLOOR).Magnitude
	local turn = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
	local ang, r = a0 + turn * k, r0 + (r1 - r0) * k + 1.6 * math.abs(turn) * math.sin(math.pi * k) -- out past his wings on the way
	return centre + V(math.sin(ang) * r, a.Y + (b.Y - a.Y) * k, math.cos(ang) * r)
end

-- THE WAY IN, in the spot's own space (he flies off to -Z). The long one: the gate's wind takes him off his feet and lays him flat before
-- the gate, its wings draw back and the string with them, they beat, and he is flung through it, close past the lens. The short ones: he
-- leaps right into the wind as they beat, dives into it or falls into it backwards (Flight/TunnelBeats). Reduced Motion: the view stands
-- still and he floats up
local function arrive(v, dt)
	v.T += dt
	local t, W, D = v.T, if v.Long then LONG else SHORT, v.D
	local cf = CFrame.new(0, v.Stand, 0)
	local s = t - W.Go -- the gate: drawn back till then; then its wings slam forward and its string swings up over him and rings out
	if s < 0 then
		local wind = if v.Long then smooth((t - W.Up) / (W.Go - W.Up)) else smooth(t / W.Go)
		rig.beat(-0.6 * wind, V(0, 0, 1.3 * wind))
	else
		rig.beat(if s < 0.1 then -0.6 + 1.25 * smooth(s / 0.1) else 0.65 * math.exp(-4 * (s - 0.1)) * math.cos(7 * (s - 0.1)),
			V(0, 1.2 * math.exp(-((s - 0.16) / 0.1) ^ 2), 1.3 * math.exp(-5 * s) * math.cos(16 * s)))
	end
	if v.Calm then
		cf = CFrame.new(0, v.Stand + 3 * smooth(t / 0.8), 0)
	else
		if cue(v, 0) then
			sfx(if v.Long then "StormGust" else "LaunchWhoosh", { Volume = if v.Long then 0.5 else 0.45 })
			if v.Long then
				D.Act("spring", W.Jump * 0.8)
			end
		end
		if cue(v, W.Jump) then
			if v.Long then
				D.Act("lifted", 0.12)
			else
				rig.ring()
			end
		end
		if cue(v, W.Go + 0.01) then
			sfx("WingSlam", { Volume = 0.8 }) -- the gate's
			if v.Long then
				D.Act("flight", 0.14)
				D.Face("laugh")
				rig.ring()
				sfx("LaunchWhoosh", { Volume = 0.55 })
				State.Signals.CameraShake:Fire(0.25, 0.3)
			end
		end
		if v.Short then
			cf = TunnelBeats.Pen(v, t)
		elseif t < W.Go then
			local k = smooth((t - W.Jump) / (W.Up - W.Jump))
			local drawn = smooth((t - W.Up) / (W.Go - W.Up - 0.06))
			local float = k * (1 - drawn)
			v.Tilt = 1.36 * k + 0.05 * float * math.sin(t * 9)
			cf = CFrame.new(0.3 * float * math.sin(t * 5), v.Stand + (v.Bar - 2.7 - v.Stand) * k + 0.25 * float * math.sin(t * 7), 1.7 * drawn) * CFrame.Angles(-v.Tilt, 0, 0)
			v.From = cf.Position
			if cue(v, W.Up - 0.35) then
				D.Act("flight", 0.3)
				D.Face("awe")
			end
		else
			if cue(v, W.Go + 0.2) then
				D.Wings("beat") -- not before he is through: open, they would go through the gate's
			end
			local u = math.clamp((t - W.Go) / W.Away, 0, 1) ^ 1.4
			local by, far = V(0, v.Bar - 1.2, -8), V(v.Side * 3, v.Bar + 6, -23)
			local way = (by - v.From) * (1 - u) + (far - by) * u -- the curve's direction
			cf = CFrame.new(v.From * (1 - u) ^ 2 + by * 2 * u * (1 - u) + far * u * u)
				* CFrame.Angles(-(v.Tilt + (math.atan2(-way.Z, way.Y) - v.Tilt) * smooth(u * 3)), 0, 0)
		end
		if t - v.Blown > 0.07 then
			v.Blown = t
			rig.gust(0.8)
		end
	end
	local body = v.At * cf
	local at = v.Live.Position
	if v.Long then
		at = round(v.At.Position, at, v.At * V(v.Side * 6.9, 2.8, -11.5), smooth(t / 0.7))
	end
	if not v.Calm then
		if (body.Position - at).Magnitude > 7 then -- closer than that the view would whip round after him
			v.Rot = CFrame.lookAt(at, body.Position).Rotation
		end
		eye = CFrame.new(at) * v.Live.Rotation:Lerp(v.Rot, smooth(t / (if v.Long then 0.5 else 0.3)))
		fov = v.Fov + (if v.Long then (62 - v.Fov) * smooth(t / 0.9) else 0) + 16 * smooth((t - W.Go) / 0.3)
	end
	D.Put(body, eye.Position)
	if cue(v, W.Clouds) then
		task.spawn(function()
			CloudCover.Close(W.Close / FilmSpeed.Rate())
			if visit == v then
				if v.Short then
					TunnelBeats.Pen(v, math.huge) -- however slow the last pictures were: his wings are whole when the flight measures them
				end
				into(v)
			end
		end)
	end
end

-- THE LANDING: out of the clouds onto his spot, on his feet, his seat or over his shoulder (Flight/TunnelBeats), in the view the engine's own
-- camera goes on with. Reduced Motion: he stands there
local function land(v, dt)
	v.T += dt
	local t = v.T
	local high = if v.Calm then 0 else 10 * (1 - math.clamp(t / FALL, 0, 1) ^ 2)
	if v.Short and cue(v, v.Short.Land) then
		rig.ring()
		sfx("BodyThud", { Volume = 0.4 })
	end
	v.D.Put(v.At * (if v.Short then TunnelBeats.Pen(v, t) else CFrame.new(0, v.Stand, 0)), eye.Position)
	local focus = v.At.Position + V(0, v.Stand + v.Focus, 0)
	eye, fov = CFrame.lookAt(focus - v.Dir * v.Zoom, focus + V(0, 0.5 * high, 0)), v.Fov
	if t > (if v.Calm then 0.3 else FALL + 0.45) then
		over()
		offerUpgrade()
	end
end

local function step(dt)
	local v = visit
	local root = v and v.Hum.RootPart
	if not v then
		return
	elseif not root or v.Hum.Health <= 0 or v.Phase ~= "film" and ((root.Position - v.At.Position) * FLOOR).Magnitude > STRAY then
		cut()
		return
	end
	if v.Phase ~= "film" and v.Phase ~= "out" then -- what the others see: up on his column of wind, never quite at rest
		v.Lift += (v.Rise - v.Lift) * (1 - math.exp(-2.5 * dt))
		v.Hum.HipHeight = v.Hip + v.Lift * (1 + 0.03 * math.sin(os.clock() * 1.4))
		if not v.Up and v.Lift > 0.95 * v.Rise then -- the station has pushed him aside on his way up
			v.Up = true
			lp.Character:PivotTo(v.At.Rotation + V(v.At.X, root.Position.Y, v.At.Z))
			root.AssemblyLinearVelocity = ZERO
		end
	end
	if v.Phase == "fly" or v.Phase == "drop" then
		fly(v, dt)
	elseif v.Phase == "in" then
		arrive(v, dt * FilmSpeed.Rate())
	elseif v.Phase == "out" then
		land(v, dt)
	end
	if STUDIO and visit == v and os.clock() - (v.Told or 0) > 0.1 then -- tools/tunnel_shots.py reads it
		v.Told = os.clock()
		local f, run = WindTunnel.Facts(), v.Run
		f.Phase, f.Age, f.AimX, f.Steered, f.Hits = v.Phase, os.clock() - v.Born, v.AimX, v.Steered, v.Hits
		f.Idle, f.Queue, f.Part, f.Gauge, f.Dark = run.Idle, run.Queue, run.Part, run.Gauge, os.clock() - v.Drawn > 0.3
		f.Short = if v.Short and (v.Phase == "in" or v.Phase == "out") then v.Short.Name else nil
		f.WantX = WindTunnel.Auto(lp:GetAttribute("QATunnelGate"))
		f.High, f.Rise, f.Off = root.Position.Y - v.At.Y, v.Stand + v.Lift, ((root.Position - v.At.Position) * FLOOR).Magnitude -- the real one, over his Workshop
		lp:SetAttribute("QATunnel", HttpService:JSONEncode(f))
	end
end

---------------------------------------------------------------------------------------------------- the server's answers

-- Flap: info = { Gain, Pay, Streak, Lift, Gauge, Mega, Jackpot, Stars } (HubServer actions.Flap)
local function onFlap(v, ok, info)
	Rules.Answer(v.Run, ok, info)
	if not ok then
		qaCount.Refused += 1
		if info.reason == "Not training" then
			leave()
		end
		return
	end
	local before = ShopConfig.TrainLift(v.Streak)
	v.Streak, v.PaidAt = tonumber(info.Streak) or v.Streak, os.clock()
	local pay = tonumber(info.Pay) or tonumber(info.Gain) or 0
	local mega, jackpot = info.Mega == true, info.Jackpot == true
	refreshRow(v) -- sets v.Heat
	if v.Phase ~= "fly" then -- paid on the way out: the counter has it
	elseif mega then
		TunnelUI.Burst(jackpot, pay)
		WindTunnel.Gust(jackpot)
		local gates, any = offers()
		if any then
			WindTunnel.Offer(gates)
		end
	else
		TunnelUI.Gain(pay, v.Heat, WindTunnel.Middle())
		sfx("CoinGain", { Volume = 0.16 + 0.1 * v.Heat }) -- no Pitch: quick repeats climb the scale (AudioConfig Climb)
		if ShopConfig.TrainLift(v.Streak) > before then -- a step up the Lift: a note that rises with it
			sfx("TimingGood", { Volume = 0.3, Pitch = 0.85 + 0.65 * v.Heat })
		end
	end
	qaCount.Flaps += 1
	qaCount.Megas += if mega then 1 else 0
	qaCount.Jackpots += if jackpot then 1 else 0
	qaCount.Gain += tonumber(info.Gain) or 0
end

local function onBuy(v, ok, info)
	local stat, level = info.Stat, tonumber(info.Level)
	if not ok or not stat or not level then
		WindTunnel.Refused()
		return
	end
	v.Bought = { Stat = stat, Level = level }
	local room = v.Phase == "fly" and WindTunnel.Bought(stat, level, level == 1)
	if room then
		if level == 1 then
			film(v, stat, level, false)
		else
			task.delay(room.After or 0.3, function()
				if visit == v and v.Phase == "fly" then
					TunnelUI.Level(stat, level, room)
				end
			end)
		end
	elseif level == 1 then -- the answer came when he was past the gate: its film waits for the way out
		v.Owed = v.Bought
	end
end

local function onResult(action, ok, info)
	local v = visit
	if action == "BuyLevel" and ok then
		TunnelUI.HideOffer()
	end
	if not v then
		return
	end
	info = if type(info) == "table" then info else {}
	if action == "Flap" then
		onFlap(v, ok, info)
		if STUDIO then
			lp:SetAttribute("QATrainLast", HttpService:JSONEncode({ ok = ok, info = info }))
			lp:SetAttribute("QATrainCount", HttpService:JSONEncode(qaCount))
		end
	elseif action == "WorkshopBuy" then
		onBuy(v, ok, info)
	end
end

---------------------------------------------------------------------------------------------------- the start of a visit

local function sink(fn)
	return function(_, inputState)
		if inputState == Enum.UserInputState.Begin then
			fn()
		end
		return Enum.ContextActionResult.Sink
	end
end

local function hands(v)
	table.insert(bag, UserInputService.InputChanged:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseMovement then
			v.Way += if v.MouseAt then (input.Position - v.MouseAt).Magnitude else 0
			v.MouseAt = input.Position
		end
	end))
	-- one finger at a time, and none that a button took
	table.insert(bag, UserInputService.TouchStarted:Connect(function(input, taken)
		if not taken and not v.Touch then
			v.Touch, v.TouchAt = input, input.Position
		end
	end))
	table.insert(bag, UserInputService.TouchMoved:Connect(function(input)
		if input == v.Touch then
			v.DragX += input.Position.X - v.TouchAt.X
			v.TouchAt = input.Position
		end
	end))
	table.insert(bag, UserInputService.TouchEnded:Connect(function(input)
		if input == v.Touch then
			v.Touch = nil
		end
	end))
	ContextActionService:BindActionAtPriority("TrainLeave", sink(leave), false, Enum.ContextActionPriority.High.Value, Enum.KeyCode.X, Enum.KeyCode.ButtonB)
end

local function enter()
	if visit then
		return
	end
	local plot, h = myPlot(), humanoid()
	local root = h and h.RootPart
	local D = if State and State.FlightState == "Hub" and WorldConfig.Plots[plot] and root and h.Health > 0 then FlightDouble.Take() else nil
	if not D then
		hub("Train", { On = false })
		return
	end
	local cam, at = workspace.CurrentCamera, WorldConfig.TrainSpot(plot)
	local bar, top = rig.size()
	local dir = (at.Position - WorldConfig.TrainShot(plot, rig.stage())) * FLOOR -- between the wings, so neither of them hides him
	local calm = reduced()
	local long = visits == 0 and not calm and FilmSpeed.Whole()
	local speed, jumpPower, jumpHeight = FlightFilm.Stride(h)
	local v = {
		Phase = "in", T = 0, Cues = {}, D = D, Hum = h, At = at, Calm = calm, Long = long, First = visits == 0,
		Hip = h.HipHeight, Walk = speed, JumpPower = jumpPower, JumpHeight = jumpHeight, Turns = h.AutoRotate, Lift = 0,
		Stand = (if h.RigType == Enum.HumanoidRigType.R15 then h.HipHeight else 2) + root.Size.Y / 2,
		Bar = bar, Top = top, Tilt = 0, Blown = -1, From = ZERO, Short = if long or calm then nil else TunnelBeats.Next("In"),
		-- the view he comes from, and the one he goes back to: his own distance, from the plaza
		Live = cam.CFrame, Rot = cam.CFrame.Rotation, Fov = cam.FieldOfView, Zoom = math.clamp((cam.Focus.Position - cam.CFrame.Position).Magnitude, 8, 24),
		Focus = math.clamp(cam.Focus.Position.Y - root.Position.Y, 0, 2.5), Dir = (dir - V(0, 0.28 * dir.Magnitude, 0)).Unit,
		Run = Rules.New(visits < 2, math.random(1, 2 ^ 30)), Streak = 0, PaidAt = 0, Heat = 0, Steered = 0,
		AimX = 0, DragX = 0, Way = 0, Pointer = false, Born = os.clock(), Hits = 0,
	}
	v.From = V(0, v.Stand, 0)
	v.Side = if at:PointToObjectSpace(cam.CFrame.Position).X < 0 then -1 else 1 -- the lens goes the short way round
	v.Rise = math.max(top + 2.2 - v.Stand, 4) -- flat on the wind over the gate's wings: his own pass over them
	visits, visit = visits + 1, v
	token += 1
	qaCount = { Flaps = 0, Megas = 0, Jackpots = 0, Refused = 0, Gain = 0 }
	eye, fov = v.Live, v.Fov
	State.CineBusy = "Tunnel" -- no other scene begins until he is back
	h.WalkSpeed, h.JumpPower, h.JumpHeight, h.AutoRotate = 0, 0, 0, false
	lp.Character:PivotTo(at.Rotation + V(at.X, root.Position.Y, at.Z))
	root.AssemblyLinearVelocity = ZERO -- or his run carries him off the spot
	touchControls(false)
	syncPrompts()
	lensAtPen()
	if not calm then
		rig.open(v.First)
	end
	hands(v)
	table.insert(bag, h.Died:Connect(cut))
	for _, name in { "WingPower", "Workshop", "EquippedWingTier" } do
		table.insert(bag, lp:GetAttributeChangedSignal(name):Connect(function()
			if v.Phase == "fly" then
				refreshPower()
			end
		end))
	end
	table.insert(bag, RunService.PreSimulation:Connect(function(dt)
		if v.D and (v.Phase == "in" or v.Phase == "out") then
			v.D.Body(dt)
		end
	end))
	v.Drawn = os.clock()
	RunService:BindToRenderStep(STEP, Enum.RenderPriority.Camera.Value - 1, function(dt)
		v.Drawn = os.clock()
		step(dt)
	end)
	-- a minimised window draws no frames: he flies on and is paid (owner, 2026-12-23: "so its easier to afk")
	table.insert(bag, RunService.Heartbeat:Connect(function(dt)
		if visit == v and os.clock() - v.Drawn > 0.3 then
			step(dt)
		end
	end))
end

-- the own ring: stepping in starts training (once; step out to arm it again). Not during a scene: the Workshop's
-- upgrade film stands the player on the spot.
local function ringCheck()
	if visit or not State or State.FlightState ~= "Hub" or lp:GetAttribute("Training") == true or State.CineBusy then
		return
	end
	local plot = myPlot()
	local root = lp.Character and lp.Character:FindFirstChild("HumanoidRootPart")
	local h = humanoid()
	if not WorldConfig.Plots[plot] or not root or not h or h.Health <= 0 then
		return
	end
	local spot = WorldConfig.TrainSpot(plot).Position
	local d = ((root.Position - spot) * FLOOR).Magnitude
	if d > TR.Ring + 0.8 then
		armed = true
		if d < 18 then
			FlightDouble.Ready() -- his copy is built on the way to the ring, not on the jump
		end
	elseif d <= TR.Ring and armed and math.abs(root.Position.Y - spot.Y) < 8 and lp:GetAttribute("UIModalOpen") ~= true then
		armed = false
		hub("Train", { On = true })
	end
end

local function onTraining()
	if lp:GetAttribute("Training") == true then
		enter()
	elseif not (visit and visit.Film) then -- a film walks him about: the server may take him for gone, and is asked again after it
		leave()
	end
end

function TrainingClient.Init(ctx)
	ctxRef = ctx
	State = ctx.State
	TunnelUI.Mount(lp:WaitForChild("PlayerGui"), {
		Leave = leave,
		Upgrade = function()
			hub("BuyLevel", { Key = "Training" })
		end,
	})
	lp:GetAttributeChangedSignal("Training"):Connect(onTraining)
	State.Signals.HubActionResult:Connect(onResult)
	lp:GetAttributeChangedSignal("AssignedPlotIndex"):Connect(syncPrompts)
	State.Signals.FlightStateChanged:Connect(function(newState)
		if newState ~= "Hub" then
			cut()
		end
	end)
	lp.CharacterAdded:Connect(cut)
end

function TrainingClient.Start(_ctx)
	task.spawn(function()
		local ps = lp:WaitForChild("PlayerScripts", 10)
		local pm = ps and ps:WaitForChild("PlayerModule", 10)
		local ok, c = pcall(function()
			return require(pm):GetControls()
		end)
		controls = if ok then c else nil
	end)
	task.spawn(WindTunnel.Load)
	task.spawn(function() -- the own plot's prompts: retry until the plot and its index have arrived
		for _ = 1, 60 do
			if syncPrompts() then
				return
			end
			task.wait(1)
		end
	end)
	task.spawn(function() -- the stations: Plots is persistent, but it may arrive after this starts
		local plots = workspace:WaitForChild("Plots", 60)
		if not plots then
			return
		end
		for _, m in plots:GetChildren() do
			rig.add(m)
		end
		plots.ChildAdded:Connect(function(m)
			task.wait(1)
			rig.add(m)
		end)
		if lp:GetAttribute("Training") == true then
			enter()
		end
		RunService.PreSimulation:Connect(rig.hang) -- after the Animator, as BodyPose needs
		local acc = 0
		RunService.Heartbeat:Connect(function(dt)
			rig.idle(dt)
			rig.turn(dt, visit == nil and armed)
			acc += dt
			if acc >= 0.1 then
				acc = 0
				ringCheck()
			end
		end)
	end)
end

return TrainingClient
