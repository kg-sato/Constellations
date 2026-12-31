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
--   what he trains for is the next section (2026-12-31, TunnelRules.Road): the bar at the foot, its key (1) or the gate flown through is a HubAction
--   "WorkshopBuy", and where new wings are the next step the bar leads to the Wing Shop. One upgrade since 2026-12-29 (owner:
--   "give players less options to diverge"): it lifts size, speed and glide together, and its short film plays in the middle of the flight, once a
--   visit (Cine/WorkshopBeat; owner, 2026-12-24: "only cutscenes for when all 3 are upgraded by 1 level").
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
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))

local Flight = script.Parent:WaitForChild("Flight")
local Rules = require(Flight:WaitForChild("TunnelRules"))
local TunnelBeats = require(Flight:WaitForChild("TunnelBeats"))
local rig = require(Flight:WaitForChild("PenStations"))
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
local TunnelUI = require(UI:WaitForChild("TunnelUI"))

local TrainingClient = {}

local V = Vector3.new
local ZERO, FLOOR = Vector3.zero, V(1, 0, 1)
local T = ShopConfig.Training
local TR = WorldConfig.Train
local STUDIO = RunService:IsStudio()
local STEP = "ConstellationTraining"
local ANSWER = 5 -- seconds a buy waits for the server's answer
local STRAY = 6 -- studs off the spot: something has pushed him, he is put back. Past the station's radius he has been sent away: the visit ends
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

local function syncPrompts(): boolean
	return rig.prompts(visit == nil)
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

-- the three upgrades as the cards and the gates offer them; the server's answer may be here before the attribute
local function offers(v)
	local levels = WorkshopConfig.Levels(lp:GetAttribute("Workshop"))
	for stat, level in v.Levels do
		levels[stat] = math.max(levels[stat], level)
	end
	levels.Wings = Rules.Lowest(levels)
	return Rules.Offer(levels, tonumber(lp:GetAttribute("EquippedWingTier")) or 1, tonumber(lp:GetAttribute("WingPower")) or 0, v.Orders)
end

-- the road to the next section, as the foot of the screen shows it
local STARTS = {}
for i, z in ZonesConfig.List do
	STARTS[i] = z.StartS
end
local function road(gate, wp, worn, best)
	local wear = best > worn
	local tier = if wear then best else worn
	local r = Rules.Road(tier, gate.Level - 1, Kit.Flies, STARTS, #WingsConfig.List)
	local kind = table.remove(r.ToGo, if wear then #r.ToGo + 1 else 1)
	local o = { Zone = r.Goal or #STARTS, Done = if wear then 0 else math.min(r.Done, 3), ToGo = { unpack(r.ToGo, 1, 4) }, Have = wp, Need = gate.Cost, State = gate.State }
	o.Title = if r.Goal then "NEXT: " .. string.upper(ZonesConfig.List[r.Goal].Name) elseif gate.State == "done" then "YOU FLY TO THE END!" else "FLY FASTER!"
	if wear then
		o.State = "wear"
	elseif gate.State ~= "asked" and (kind == "wings" or gate.State == "tier") then -- these wings are at their top, or a new pair leads there sooner
		local pair = WingsConfig.List[tier + 1]
		if pair then
			o.Have, o.Need = tonumber(lp:GetAttribute("Stardust")) or 0, pair.Cost
			o.State = if o.Have >= o.Need then "wings" else "save"
		end
	end
	return o
end

local function refresh(v)
	v.Stale = false
	local wp, worn, best = tonumber(lp:GetAttribute("WingPower")) or 0, tonumber(lp:GetAttribute("EquippedWingTier")) or 1, tonumber(lp:GetAttribute("WingTier")) or 1
	local gates, any = offers(v)
	local r = road(gates[1], wp, worn, best)
	gates[1].Zone = r.Zone
	TunnelUI.Power(wp)
	WindTunnel.Prices(gates, any)
	if any and v.Phase == "fly" and gates[1].State == "open" then
		WindTunnel.Offer(gates) -- the gate comes as soon as he can pay for it (it came with a gust only)
	end
	if TunnelUI.Road(r) then -- a price was just reached
		sfx("Notify")
		if not reduced() then
			Impact.Hit(0.5, UITheme.Colors.Gold)
		end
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
	ContextActionService:UnbindAction("TrainBuy")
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
	syncPrompts()
	if v.Shop and h.Health > 0 then -- the bar said "New Wings!"
		task.delay(0.2, Kit.goTo, "WingShop", function()
			State.Signals.OpenScreen:Fire("Wings")
		end)
	end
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

-- a card, its key or its gate: the server is asked, and decides. true = he waits for its answer. What cannot be bought shakes its card
local function buy(stat)
	local v = visit
	if not v or v.Phase ~= "fly" or v.Film or lp:GetAttribute("UIModalOpen") == true then
		return false
	end
	local gates = offers(v)
	local g = gates[table.find(WorkshopConfig.Offers, stat) or 0]
	if not g then
		return false
	elseif g.State == "open" then
		table.insert(v.Orders, { Stat = stat, Level = g.Level, Cost = g.Cost, At = os.clock() })
		v.Stale = true
		hub("WorkshopBuy", { Stat = stat })
	elseif g.State ~= "asked" then
		TunnelUI.Deny()
		sfx("UIError")
		return false
	end
	return true
end

-- his legs rest while he trains: the keys that steer would walk him off his spot
local function still(h)
	h.WalkSpeed, h.JumpPower, h.JumpHeight, h.AutoRotate = 0, 0, 0, false
end

local leave -- below

-- what a farther flight is worth to him, once it can be seen: "+94 m", and the section he reaches now
local function tell(v, was, now)
	local function reached(far)
		local n = 1
		for i, s in STARTS do
			n = if far >= s then i else n
		end
		return n
	end
	TunnelUI.Farther(now - was, if WindTunnel.X() < 0 then 1 else -1)
	local zone = reached(now)
	if zone > reached(was) then
		task.delay(1.1, function()
			if visit == v and v.Phase == "fly" and not v.Film then
				TunnelUI.Reach(zone, ZonesConfig.List[zone].Name)
				sfx("Notify")
			end
		end)
	end
end

-- the bar's button: the training's level, or the way to the wings that come next
local function press(state)
	if state == "wings" or state == "wear" then
		if visit and visit.Phase == "fly" and not visit.Film then
			visit.Shop = true
			leave()
		end
	else
		buy(WorkshopConfig.Offers[1])
	end
end

-- the server has taken him for gone (a film walks him about, a slow line): he asks to go on, and falls out of the wind only when it keeps saying no
local function again(v)
	if v.Asks then
		return
	end
	v.Asks = true
	task.spawn(function()
		for _ = 1, 8 do
			if visit ~= v or v.Phase ~= "fly" or lp:GetAttribute("Training") == true then
				break
			end
			hub("Train", { On = true })
			task.wait(0.4)
		end
		v.Asks = nil
		if visit == v and v.Phase == "fly" and lp:GetAttribute("Training") ~= true then
			leave()
		end
	end)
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
			if offer.State == "open" and not buy(offer.Stat) then -- a shut one lets him through and nothing is bought
				WindTunnel.Refused(offer.Stat)
			end
		end,
	}) then
		warn("[TrainingClient] the Wind Tunnel is not there (ReplicatedStorage.Assets.WindTunnel)")
		over()
		CloudCover.Open(0.6)
		return
	end
	v.Phase, v.D = "fly", nil
	v.Run.Own, v.Hand.Drag = 1, 0 -- he begins on his own line, not where the hand was before a film, nor by a finger's way during it
	still(v.Hum) -- a film gives him his legs back at its end (owner, 2026-12-24: "you exit the training section prematurly")
	if lp:GetAttribute("Training") ~= true then
		again(v)
	end
	refresh(v)
	refreshRow(v)
	TunnelUI.Show(true)
	WindTunnel.Room(TunnelUI.Top())
	v.Hint = if v.First and v.Steered < 8 then os.clock() else nil
	TunnelUI.Hint(v.Hint ~= nil)
	task.spawn(WorkshopBeat.Prepare, v.Levels)
	CloudCover.Open(0.7)
	local t = v.Tell -- what the film was for
	v.Tell = nil
	if t and visit == v and v.Phase == "fly" then
		tell(v, t[1], t[2])
	end
end

-- out of the tunnel (the screen is covered): the character comes down onto its spot
local function down(v, phase)
	TunnelUI.Show(false)
	v.D = WindTunnel.Close()
	v.Phase, v.T, v.Cues, v.Lift, v.Up = phase, 0, {}, 0, false
	v.Hum.HipHeight = v.Hip
	lp.Character:PivotTo(v.At * CFrame.new(0, v.Stand, 0)) -- he stands where his copy lands; a film takes that place for his home
end

-- all three upgrades have come to their next level: the film of it, `wait` seconds from now in the middle of the flight, or (last) as the
-- way out of it, behind the closed clouds
local function film(v, wait, last)
	local from = rig.stage()
	v.Film, v.Owed, v.Shown = true, false, true
	WorkshopBeat.Hold(true) -- the pen keeps its look until the film shows the next one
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
		else
			task.spawn(function()
				CloudCover.Close(0.25)
				if visit ~= v then
					return
				end
				State.CineBusy = "Tunnel"
				touchControls(false)
				v.D = FlightDouble.Take()
				into(v)
			end)
		end
	end
	task.spawn(function()
		if not last then
			task.wait(wait)
			if visit == v then -- a reset meanwhile has closed and opened them itself
				CloudCover.Close(0.4)
			end
		end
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
		WorkshopBeat.Warm(v.Levels, from)
		if visit ~= v then
			WorkshopBeat.Hold(false)
			return
		end
		local f = WorkshopBeat.Film(v.Levels, from, after)
		WorkshopBeat.Hold(false) -- the film has put every look of the pen out of sight
		if not f then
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
	task.spawn(function()
		CloudCover.Close(0.4)
		if visit ~= v then
			return
		elseif v.Owed then
			film(v, 0, true)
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
function leave()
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

-- the pointer's place on the screen; none on a phone, and a finger on a laptop's glass is no pointer
local function pointer()
	if not UserInputService.MouseEnabled or UserInputService:GetLastInputType() == Enum.UserInputType.Touch then
		return nil, nil
	end
	local at = UserInputService:GetMouseLocation()
	return at.X, at.Y
end

-- where he is steered to (owner, 2026-12-23: "easier to afk / do it mindlessly"): only left and right count. A pointer shows the place,
-- keys and stick push it, a finger moves it by its own way, wherever it lies. Any of them takes over at once from where he is; 1.5 s
-- after the last of it, or after the finger has gone, or 5 s after a pointer's last move he follows the coins by himself again
-- (TunnelRules.Steer). The pointer is asked for its place, not told of its moves: so none is missed, over a button or in a film
local function aim(v, dt, now)
	local run, hand = v.Run, v.Hand
	local ix = if controls then controls:GetMoveVector().X else 0
	if not UserInputService:GetFocusedTextBox() then
		ix += (if UserInputService:IsKeyDown(Enum.KeyCode.Right) then 1 else 0) - (if UserInputService:IsKeyDown(Enum.KeyCode.Left) then 1 else 0)
	end
	if UserInputService.MouseBehavior ~= Enum.MouseBehavior.Default then -- held fast by the walking camera (Shift Lock, first person)
		UserInputService.MouseBehavior = Enum.MouseBehavior.Default
	end
	local size, at, mx, my = workspace.CurrentCamera.ViewportSize, WindTunnel.X(), pointer()
	local from = if run.Idle then at else hand.X
	Rules.Steer(hand, run, now, { Push = math.clamp(ix, -1, 1), MouseX = mx, MouseY = my, Width = size.X, Height = size.Y,
		Speed = tonumber(State.Settings.SteerSpeed) or 1, X = at, Dt = dt })
	v.Steered += math.abs(hand.X - from)
end

local function fly(v, dt)
	local now, run = os.clock(), v.Run
	if v.Phase == "fly" then
		local modal = lp:GetAttribute("UIModalOpen") == true
		WindTunnel.Pause(modal)
		TunnelUI.Under(modal)
		if modal then
			table.clear(v.Hand.Fingers) -- they belong to the window
			v.Hand.Drag = 0
		else
			aim(v, dt, now)
		end
		if STUDIO and lp:GetAttribute("QATrain") == "auto" then -- QA seam: a hand that never misses; QATunnelGate = the stat whose gate it takes
			Rules.Touch(run, now)
			v.Hand.X = WindTunnel.Auto(lp:GetAttribute("QATunnelGate"))
		elseif STUDIO and lp:GetAttribute("QATrain") == "leave" then -- QA seam: the Leave button
			lp:SetAttribute("QATrain", nil)
			leave()
			return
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
		if v.Orders[1] and now - v.Orders[1].At > ANSWER then
			table.remove(v.Orders, 1)
			v.Stale = true
		end
		if v.Stale then -- once a frame: power, level and answer of one buy arrive one after the other, and no card may flicker between them
			refresh(v)
		end
	end
	WindTunnel.Step(dt, if run.Idle then nil else v.Hand.X)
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
	end
end

local function step(dt)
	local v = visit
	local root = v and v.Hum.RootPart
	if not v then
		return
	end
	local off = if root and v.Phase ~= "film" then ((root.Position - v.At.Position) * FLOOR).Magnitude else 0
	if not root or v.Hum.Health <= 0 or off > WorldConfig.Hub.StationRadius then
		cut()
		return
	end
	if v.Phase ~= "film" and v.Phase ~= "out" then -- what the others see: up on his column of wind, never quite at rest
		v.Lift += (v.Rise - v.Lift) * (1 - math.exp(-2.5 * dt))
		v.Hum.HipHeight = v.Hip + v.Lift * (1 + 0.03 * math.sin(os.clock() * 1.4))
		if off > STRAY or not v.Up and v.Lift > 0.95 * v.Rise then -- the station has pushed him aside on his way up
			v.Up = v.Up or v.Lift > 0.95 * v.Rise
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
		f.Phase, f.Age, f.AimX, f.Steered, f.Hits = v.Phase, os.clock() - v.Born, v.Hand.X, v.Steered, v.Hits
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
		if info.reason == "Not training" and v.Phase == "fly" then
			again(v)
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
		v.Stale = true
	else
		TunnelUI.Gain(pay, v.Heat, WindTunnel.Middle())
		-- no sound of its own: the caught note is it (TrainNote; until 28 December CoinGain too, Volume = 0.16 + 0.1 * v.Heat)
		if ShopConfig.TrainLift(v.Streak) > before then -- a step up the Lift: a note that rises with it
			sfx("TimingGood", { Volume = 0.3, Pitch = 0.85 + 0.65 * v.Heat })
		end
	end
	qaCount.Flaps += 1
	qaCount.Megas += if mega then 1 else 0
	qaCount.Jackpots += if jackpot then 1 else 0
	qaCount.Gain += tonumber(info.Gain) or 0
end

-- WorkshopBuy: info = { Stat, Level, WingPower }. A no names no stat: it answers the first of those that wait
local function onBuy(v, ok, info)
	local at = if ok then nil else 1
	for i, o in v.Orders do
		at = at or if o.Stat == info.Stat then i else nil
	end
	local order, stat, level = at and table.remove(v.Orders, at), info.Stat, tonumber(info.Level)
	v.Stale = true
	if not ok or not v.Levels[stat] or not level then
		if order then
			WindTunnel.Refused(order.Stat)
			TunnelUI.Deny()
		end
		return
	end
	local low, worn = Rules.Lowest(v.Levels), tonumber(lp:GetAttribute("EquippedWingTier")) or 1
	local effect = WorkshopConfig.Effects[#WorkshopConfig.Unlocked(WorkshopConfig.Total(v.Levels, worn)) + 1]
	for of in v.Levels do -- the wings' level is that of all three stats
		v.Levels[of] = math.max(v.Levels[of], level)
	end
	-- its film once a visit, then only when the look at the pen grows; every other level is a popup (2026-12-29: each level is one buy now, and a
	-- player with much Wing Power would have gone from film to film). In a minimised window a film would stand still, and he with it
	local grows = WorkshopConfig.Stage(v.Levels, worn, TR.Stages) > rig.stage()
	local set = Rules.Lowest(v.Levels) > low and (grows or not v.Shown) and os.clock() - v.Drawn < 1
	if effect and WorkshopConfig.Total(v.Levels, worn) >= effect.At then
		task.delay(1, function()
			while visit == v and (v.Film or v.Owed) do -- the film first
				task.wait(0.3)
			end
			State.Toast("Reward", { Text = "New wing effect: " .. effect.Name .. "!" })
		end)
	end
	task.spawn(WorkshopBeat.Prepare, v.Levels)
	if v.Phase ~= "fly" or v.Film then -- he is on his way out, where the film is still shown, or into one, which shows this level too
		v.Owed = v.Owed or set
		return
	end
	local was, now = Kit.Flies(worn, level - 1), Kit.Flies(worn, level)
	local wait = WindTunnel.Bought(stat, level, set)
	TunnelUI.Bought()
	if set then
		v.Tell = { was, now }
		film(v, wait, false)
		return
	end
	task.delay(wait, function()
		if visit == v and v.Phase == "fly" and not v.Film then
			tell(v, was, now)
		end
	end)
end

local asks = 0 -- in a row, for one and the same visit
local function onResult(action, ok, info)
	local v = visit
	if action == "Train" and not v then
		-- the server saw him a moment ago somewhere else (he was just brought here): he stands in the ring, so it is asked again
		local at = lp.Character and lp.Character:FindFirstChild("HumanoidRootPart")
		local spot = WorldConfig.Plots[myPlot()] and WorldConfig.TrainSpot(myPlot())
		if ok or not at or not spot or ((at.Position - spot.Position) * FLOOR).Magnitude > TR.Ring + 2 or asks >= 5 then
			asks = 0
		else
			asks += 1
			task.delay(0.4, function()
				if not visit and lp:GetAttribute("Training") ~= true then
					hub("Train", { On = true })
				end
			end)
		end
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
	v.Hand.MouseX, v.Hand.MouseY = pointer() -- a move while he jumps into the wind counts already
	table.insert(bag, UserInputService.TouchStarted:Connect(function(input, taken)
		Rules.Finger(v.Hand, input, input.Position.X, true, taken)
	end))
	table.insert(bag, UserInputService.TouchMoved:Connect(function(input)
		Rules.Finger(v.Hand, input, input.Position.X, false)
	end))
	table.insert(bag, UserInputService.TouchEnded:Connect(function(input)
		v.Hand.Fingers[input] = nil
	end))
	table.insert(bag, UserInputService.WindowFocusReleased:Connect(function() -- a phone call: a finger's end may never come
		table.clear(v.Hand.Fingers)
	end))
	ContextActionService:BindActionAtPriority("TrainLeave", sink(leave), false, Enum.ContextActionPriority.High.Value, Enum.KeyCode.X, Enum.KeyCode.ButtonB)
	ContextActionService:BindActionAtPriority("TrainBuy", function(_, inputState, input)
		if v.Phase ~= "fly" or UserInputService:GetFocusedTextBox() or lp:GetAttribute("UIModalOpen") == true then
			return Enum.ContextActionResult.Pass
		elseif inputState == Enum.UserInputState.Begin then
			buy(WorkshopConfig.Offers[1])
		end
		return Enum.ContextActionResult.Sink
	end, false, Enum.ContextActionPriority.High.Value, Enum.KeyCode.One)
end

local function enter()
	if visit then
		return
	end
	local plot, h = myPlot(), humanoid()
	local root = h and h.RootPart
	local D = if State and State.FlightState == "Hub" and not State.CineBusy and WorldConfig.Plots[plot] and root and h.Health > 0 then FlightDouble.Take() else nil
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
		Hand = Rules.Hand(), Born = os.clock(), Hits = 0,
		Levels = WorkshopConfig.Levels(lp:GetAttribute("Workshop")), Orders = {}, -- as the server last told them, and the buys that wait for its answer
	}
	v.From = V(0, v.Stand, 0)
	v.Side = if at:PointToObjectSpace(cam.CFrame.Position).X < 0 then -1 else 1 -- the lens goes the short way round
	local worn = lp.Character and lp.Character:FindFirstChild("ConstellationWings")
	local deep = if worn and worn:GetAttribute("Skeleton") then 3.8 * worn:GetScale() else 0 -- a folding pair (Flight/WingRig) beats deeper than the old ones
	v.Rise = math.max(top + 2.2 + deep - v.Stand, 4) -- flat on the wind over the gate's wings: his own pass over them
	visits, visit = visits + 1, v
	token += 1
	qaCount = { Flaps = 0, Megas = 0, Jackpots = 0, Refused = 0, Gain = 0 }
	eye, fov = v.Live, v.Fov
	State.CineBusy = "Tunnel" -- no other scene begins until he is back
	still(h)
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
	for _, name in { "WingPower", "Workshop", "EquippedWingTier", "WingTier", "Stardust" } do
		table.insert(bag, lp:GetAttributeChangedSignal(name):Connect(function()
			v.Stale = true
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
	elseif visit and visit.Phase == "fly" then
		again(visit)
	elseif not (visit and visit.Film) then -- a film walks him about: the server may take him for gone, and is asked again after it
		leave()
	end
end

function TrainingClient.Init(ctx)
	ctxRef = ctx
	State = ctx.State
	rig.State, rig.Visit = State, function()
		return visit
	end
	TunnelUI.Mount(lp:WaitForChild("PlayerGui"), {
		Leave = leave,
		Step = press,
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
