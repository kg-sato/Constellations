--!nonstrict
-- TrainingClient (Day 14): the Flap Training minigame (docs/DAY14_TRAINING_PLAN.md). It opens when the player's
-- Training attribute turns true and closes when it turns false. Day 15 (second pass): Snipe for Baddies' training dummy
-- in our theme. Every pen has a training pinwheel by its gate with a dashed white ring in front of it (Day 17: both stand
-- on the hub floor in front of the pen, the trainee facing the pinwheel and the pen; every position comes from
-- WorldConfig.Train, so nothing here changed with the move); the owner steps into the ring (or the offer card's TRAIN /
-- the Wing Shop teleport them there) and this module sends Train { On = true }.
-- The Training upgrades are on the sign outside the pen's front fence. The trainee faces the pinwheel, the camera goes over
-- the shoulder, the hub HUD goes away and the launch timing bar becomes the meter: a tap on green is a PERFECT wing beat,
-- a gust that spins the pinwheel. This module also spins and colours every pen's pinwheel (plot attribute TrainLevel). The meter is the server clock (one
-- cycle a second), so nothing is synced; each tap sends HubAction Flap { T = server time } and the server grades and
-- pays it. Everything here is cosmetic: the marker, the grade shown at the tap, the wings, the camera and the sounds.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ContextActionService = game:GetService("ContextActionService")
local GuiService = game:GetService("GuiService")
local HttpService = game:GetService("HttpService")

local Config = ReplicatedStorage:WaitForChild("Config")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))

local UI = script.Parent:WaitForChild("UI")
local Kit = require(UI:WaitForChild("ScreenKit"))
local LaunchUI = require(UI:WaitForChild("LaunchUI"))
local TrainingUI = require(UI:WaitForChild("TrainingUI"))
local Impact = require(UI:WaitForChild("Impact"))
local FXKit = require(script.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))

local TrainingClient = {}

local T = ShopConfig.Training
local STEP = "ConstellationTraining"
local READOUTS = { "MISS", "MISS", "x" .. T.GoodPay, "x" .. T.GoodPay, "x" .. T.PerfectPay } -- pay per band, bottom to top
local C = UITheme.Colors

local lp = Players.LocalPlayer
local ctxRef, State = nil, nil
local hubRemote = nil
local active = false
local token = 0
local bag = {} -- connections of one visit
local lastTapCycle = -1e9 -- the meter cycle of the last tap (one flap a cycle)
local lastTopCycle = -1e9
local ticksLeft = 0 -- meter ticks still to sound (the first beats of a visit and after a miss)
local streak = 0
local missRow = 0
local goodSeen = false
local lastStep = nil
local savedWalk, savedJump = nil, nil
local armed = true -- the ring starts training once a visit: step out of it to arm it again
local kick = 0 -- the own pinwheel's extra spin (rad/s) from the flaps, decaying
local rigs = {} -- [plot Model] = the pinwheel state (stepRigs)
local gustPart, gustEm = nil, {}
local qaCount = { Perfect = 0, Good = 0, Miss = 0, Refused = 0, Gain = 0 }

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

-- the Upgrade prompt on the own pen's training sign is built switched off (WorldBuilder/Plots): only its owner's client
-- turns it on, and it goes off while the minigame runs (the UPGRADE button is on the training screen then)
local function syncPrompts(): boolean
	local plots = workspace:FindFirstChild("Plots")
	local m = plots and plots:FindFirstChild("Plot_" .. (tonumber(lp:GetAttribute("AssignedPlotIndex")) or 0))
	local found = false
	for _, d in (if m then m:GetDescendants() else {}) do
		if d:IsA("ProximityPrompt") then
			d.Enabled = not active
			found = true
		end
	end
	return found
end

-- the player's own spot in the ring, facing the pinwheel, and the over-the-shoulder shot (WorldConfig.Train)
local function slot(): (CFrame?, Vector3?, Vector3?)
	local plot = tonumber(lp:GetAttribute("AssignedPlotIndex")) or 0
	if not WorldConfig.Plots[plot] then
		return nil, nil, nil
	end
	local cam, look = WorldConfig.TrainShot(plot)
	return WorldConfig.TrainSpot(plot), cam, look
end

-- where the own pinwheel's hub is on screen (the "+N" pops rise from there, like Snipe's from the dummy)
local function hubOnScreen(): Vector2?
	local plot = tonumber(lp:GetAttribute("AssignedPlotIndex")) or 0
	local cam = workspace.CurrentCamera
	if not WorldConfig.Plots[plot] or not cam then
		return nil
	end
	local p, on = cam:WorldToScreenPoint(WorldConfig.TrainRig(plot) * Vector3.new(0, WorldConfig.Train.Hub + 1.2, 0))
	return if on then Vector2.new(p.X, p.Y) else nil
end

-- a flap's gust: wind streaks and a few feathers blown from the trainee's chest at the pinwheel (cosmetic, own client)
local function gustFx(grade)
	local root = lp.Character and lp.Character:FindFirstChild("HumanoidRootPart")
	local plot = tonumber(lp:GetAttribute("AssignedPlotIndex")) or 0
	if not root or not WorldConfig.Plots[plot] or reduced() then
		return
	end
	local look = WorldConfig.TrainRig(plot) * Vector3.new(0, WorldConfig.Train.Hub, 0) -- the hub
	if not gustPart then
		gustPart = Instance.new("Part")
		gustPart.Name = "TrainGustFX"
		gustPart.Size = Vector3.new(1.5, 1.5, 0.2)
		gustPart.Transparency = 1
		gustPart.Anchored, gustPart.CanCollide, gustPart.CanQuery, gustPart.CanTouch = true, false, false, false
		gustPart.Parent = workspace
		local streak, feather = FXKit.tex("vfx_streak"), FXKit.tex("vfx_feather")
		if streak then
			gustEm.Streak = FXKit.emitter(gustPart, { tex = streak, life = NumberRange.new(0.28, 0.42), size = FXKit.seq({ 0.35, 0.7, 0.2 }, 0.3), alpha = FXKit.fade(0.15),
				speed = NumberRange.new(26, 38), spread = Vector2.new(12, 12), dir = Enum.NormalId.Front, orient = Enum.ParticleOrientation.VelocityParallel, rot = NumberRange.new(0),
				color = ColorSequence.new(Color3.fromRGB(230, 250, 255)), squash = FXKit.seq({ 1.6 }), shape = Enum.ParticleEmitterShape.Box })
		end
		if feather then
			gustEm.Feather = FXKit.emitter(gustPart, { tex = feather, life = NumberRange.new(0.6, 0.95), size = FXKit.seq({ 0.4, 0.3 }, 0.3), alpha = FXKit.fade(0.05, 0.1, 0.75),
				speed = NumberRange.new(8, 14), spread = Vector2.new(30, 30), dir = Enum.NormalId.Front, spin = NumberRange.new(-200, 200), accel = Vector3.new(0, -5, 0), drag = 1.5, light = 0, influence = 1 })
		end
	end
	local from = root.Position + Vector3.new(0, 1.2, 0)
	gustPart.CFrame = CFrame.lookAt(from + (look - from).Unit * 1.5, look)
	local n = if grade == "Perfect" then 1 elseif grade == "Good" then 0.6 else 0.2
	if gustEm.Streak then
		gustEm.Streak:Emit(math.max(1, math.floor(12 * n)))
	end
	if gustEm.Feather and grade ~= "Miss" then
		gustEm.Feather:Emit(math.floor(5 * n + 0.5))
	end
end

local function refreshLine()
	local lift = ShopConfig.TrainLift(streak)
	-- Day 16: Snipe's combo chip: the lift, and a bar filling toward the next ring bonus; the "+N / FLAP" rate shows in
	-- the pops and on the sign over the pinwheel
	TrainingUI.SetLine("x" .. string.gsub(string.format("%.1f", lift), "%.0$", ""), (streak % T.RingEvery) / T.RingEvery)
end

local function refreshUpgrade()
	local n, name, rate, button, kind, off = Kit.trainUpgrade()
	TrainingUI.SetTitle(name)
	TrainingUI.SetUpgrade(rate .. " POWER", button, kind, off, string.upper(T.Names[n + 2] or ""))
end

local function refreshPower()
	local wp = tonumber(lp:GetAttribute("WingPower")) or 0
	TrainingUI.SetPower(wp)
	local kind, pct, need, before = LuckMath.NextPowerStep(wp)
	if not kind then
		TrainingUI.SetNext("ALL WING POWER BONUSES MAXED", wp, nil, nil)
		return
	end
	local label = if kind == "Flight" then "FLIGHT TIME" else "LUCK"
	local key = kind .. pct
	if lastStep and lastStep ~= key and active then -- a step was just reached: the bar flashes, the reward pops
		sfx("Notify")
		if not reduced() then
			Impact.Hit(0.5, C.Cyan)
		end
		TrainingUI.Hint((if kind == "Flight" then "FLIGHT TIME +" .. (pct - 1) else "LUCK +" .. (pct - 1)) .. "%!")
		local tok = token
		task.delay(1.5, function()
			if token == tok and active then
				TrainingUI.Hint(nil)
			end
		end)
	end
	lastStep = key
	TrainingUI.SetNext("NEXT: +" .. pct .. "% " .. label, wp, need, before)
end

local function hintText()
	local uis = game:GetService("UserInputService")
	if string.match(uis:GetLastInputType().Name, "^Gamepad") then
		return "PRESS A WHEN THE MARKER IS ON GREEN"
	elseif uis.TouchEnabled then
		return "TAP WHEN THE MARKER IS ON GREEN"
	end
	return "PRESS SPACE WHEN THE MARKER IS ON GREEN"
end

-- one tap: grade it at once (cosmetic), beat the wings, send the stamp; the server's answer pays
local function tapAt(now: number, force: boolean?)
	if not active then
		return
	end
	local cycle, offset = ShopConfig.TrainPhase(now)
	if cycle == lastTapCycle and not force then
		return -- one flap a cycle: a second tap only wobbles nothing
	end
	if cycle - lastTapCycle > T.StreakGap then
		streak = 0
	end
	lastTapCycle = cycle
	local grade = ShopConfig.TrainGrade(offset)
	streak = if grade == "Miss" then 0 else streak + 1
	LaunchUI.ShowResult(grade, offset, streak)
	State.TrainFlapAt = os.clock()
	State.TrainAmp = if grade == "Perfect" then 1 elseif grade == "Good" then 0.7 else 0.25
	kick = math.min(kick + (if grade == "Perfect" then 7 elseif grade == "Good" then 4.5 else 1.2), 22)
	gustFx(grade)
	if grade == "Perfect" then
		sfx("WingFlap")
		sfx("CoinGain", { Volume = 0.35 })
	elseif grade == "Good" then
		sfx("WingFlap")
		sfx("TimingGood", { Volume = 0.4 })
	else
		sfx("TimingMiss", { Volume = 0.4 })
		ticksLeft = 4
	end
	hub("Flap", { T = now })
end

local function tap()
	if lp:GetAttribute("UIModalOpen") == true then
		return
	end
	tapAt(workspace:GetServerTimeNow())
end

local hideNearWing -- forward (Day 17: step() is above it and called a nil global every frame while training)

local function step()
	if not active then
		return
	end
	hideNearWing(nil)
	local now = workspace:GetServerTimeNow()
	local cycle, offset = ShopConfig.TrainPhase(now)
	LaunchUI.SetMarker(1 - math.abs(offset) / (T.Period / 2))
	if offset >= 0 and cycle ~= lastTopCycle then -- the marker just passed the top
		lastTopCycle = cycle
		if ticksLeft > 0 then
			ticksLeft -= 1
			sfx("TimingTick", { Volume = 0.2 })
		end
		if cycle - lastTapCycle >= 2 then -- AFK: a soft beat a second, a breath on the pinwheel
			State.TrainFlapAt = os.clock()
			State.TrainAmp = 0.35
			kick = math.min(kick + 1, 22)
		end
		if cycle - lastTapCycle > T.StreakGap and streak > 0 then
			streak = 0
			refreshLine()
		end
	end
	if RunService:IsStudio() then -- QA seam: QATrain = "P" (tap at the top), "G" (0.1 s late), "M" (at the bottom), "spam"
		local qa = lp:GetAttribute("QATrain")
		if qa == "spam" then
			tapAt(now, true)
		elseif cycle ~= lastTapCycle and ((qa == "P" and math.abs(offset) < 0.02) or (qa == "G" and offset > 0.09 and offset < 0.12) or (qa == "M" and offset > 0.42)) then
			tapAt(now)
		end
	end
end

local leave -- forward

-- Day 16: Snipe's shot sits low over the trainee's right shoulder, where the right wing would fill the frame; that wing
-- goes invisible to its owner while training (the left one keeps beating in view). on = nil re-asserts the last state.
local nearWing = {}
hideNearWing = function(on: boolean?)
	if on == false then
		for p in nearWing do
			p.LocalTransparencyModifier = 0
		end
		table.clear(nearWing)
		return
	end
	local char = lp.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local wings = char and char:FindFirstChild("ConstellationWings")
	if on == true and root and wings then
		table.clear(nearWing)
		for _, d in wings:GetDescendants() do
			if (d:IsA("BasePart") and root.CFrame:PointToObjectSpace(d.Position).X > 0.3) then
				nearWing[d] = true
			end
		end
		for _, d in wings:GetDescendants() do -- decals go with their part
			if d:IsA("Decal") and d.Parent and nearWing[d.Parent] then
				nearWing[d] = true
			end
		end
	end
	for p in nearWing do
		if p.Parent and p.LocalTransparencyModifier ~= 1 then
			p.LocalTransparencyModifier = 1
		end
	end
end

local function onResult(action, ok, info)
	if not active then
		return
	end
	if action == "Flap" then
		info = if type(info) == "table" then info else {}
		if ok then
			streak = tonumber(info.Streak) or streak
			local gain = tonumber(info.Gain) or 0
			TrainingUI.Gain(gain, info.Grade, info.Ring == true, hubOnScreen())
			if info.Ring then
				sfx("RingChime")
				if not reduced() then
					Impact.Hit(0.35, C.Gold)
				end
			end
			if info.Grade == "Miss" then
				missRow += 1
				if missRow >= 3 then
					TrainingUI.Hint(hintText())
				end
			else
				missRow = 0
				goodSeen = true
				TrainingUI.Hint(nil)
			end
			qaCount[info.Grade or "Miss"] = (qaCount[info.Grade or "Miss"] or 0) + 1
			qaCount.Gain += gain
			refreshLine()
		else
			qaCount.Refused += 1
			if info.reason == "Not training" then
				leave()
			end
		end
		if RunService:IsStudio() then
			lp:SetAttribute("QATrainLast", HttpService:JSONEncode({ ok = ok, info = info }))
			lp:SetAttribute("QATrainCount", HttpService:JSONEncode(qaCount))
		end
	elseif action == "BuyLevel" then
		refreshUpgrade()
		refreshLine()
	end
end

local function sink(fn)
	return function(_, inputState)
		if inputState == Enum.UserInputState.Begin then
			fn()
		end
		return Enum.ContextActionResult.Sink
	end
end

local function enter()
	if active then
		return
	end
	local at, camPos, look = slot()
	if not State or State.FlightState ~= "Hub" or not at or not camPos then
		hub("Train", { On = false })
		return
	end
	active = true
	token += 1
	streak, missRow, goodSeen, lastStep = 0, 0, false, nil
	lastTapCycle, lastTopCycle, ticksLeft = -1e9, -1e9, 8
	qaCount = { Perfect = 0, Good = 0, Miss = 0, Refused = 0, Gain = 0 }
	-- hold the avatar in the middle of its ring, facing the pinwheel
	local h = humanoid()
	if h then
		savedWalk = h.WalkSpeed
		savedJump = if h.UseJumpPower then h.JumpPower else h.JumpHeight
		h.WalkSpeed = 0
		h.JumpPower, h.JumpHeight = 0, 0
	end
	local char = lp.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if char and root then
		char:PivotTo(at.Rotation + Vector3.new(at.X, root.Position.Y, at.Z))
	end
	-- Day 16: the hub HUD stays on (Snipe keeps its buttons and money up while training), over LaunchUI's full-screen
	-- tap catcher (order 20) so its buttons still take clicks
	local hud = ctxRef.Get("HUDController")
	local g = hud and hud.Gui and hud.Gui()
	if g then
		g.DisplayOrder = 22
	end
	pcall(function()
		GuiService.TouchControlsEnabled = false
	end)
	syncPrompts()
	local cam = ctxRef.Get("CameraController")
	if cam and not reduced() then
		cam.SetMode("Cutscene")
		cam.SetCutsceneShot({ Focus = at.Position, Yaw = 0, Distance = 10, Height = 5, Pos = camPos, Look = look, Fov = 70, Rate = 5 })
		hideNearWing(true)
	end
	State.CineWings = "train"
	State.TrainFlapAt, State.TrainAmp = os.clock(), 0.35
	LaunchUI.SetReadouts(READOUTS)
	LaunchUI.SetPhase("Train")
	TrainingUI.Show(true)
	TrainingUI.Hint(hintText())
	refreshPower()
	refreshUpgrade()
	refreshLine()
	for _, name in { "WingPower" } do
		table.insert(bag, lp:GetAttributeChangedSignal(name):Connect(refreshPower))
	end
	for _, name in { "Stardust" } do
		table.insert(bag, lp:GetAttributeChangedSignal(name):Connect(refreshUpgrade))
	end
	table.insert(bag, lp:GetAttributeChangedSignal("TrainRate"):Connect(refreshLine))
	if State.Signals.ProfileChanged then
		table.insert(bag, State.Signals.ProfileChanged:Connect(refreshUpgrade))
	end
	ContextActionService:BindActionAtPriority("TrainFlap", sink(tap), false, Enum.ContextActionPriority.High.Value, Enum.KeyCode.Space, Enum.KeyCode.ButtonA)
	ContextActionService:BindActionAtPriority("TrainLeave", sink(function()
		leave()
	end), false, Enum.ContextActionPriority.High.Value, Enum.KeyCode.X, Enum.KeyCode.ButtonB)
	ContextActionService:BindActionAtPriority("TrainUpgrade", sink(function()
		hub("BuyLevel", { Key = "Training" })
	end), false, Enum.ContextActionPriority.High.Value, Enum.KeyCode.ButtonX)
	RunService:BindToRenderStep(STEP, Enum.RenderPriority.Camera.Value - 1, step)
end

-- one function, safe to call twice: by LEAVE, X / ButtonB, the attribute turning false, a respawn or leaving the hub
leave = function()
	if not active then
		return
	end
	active = false
	armed = false -- the trainee still stands in the ring
	token += 1
	if lp:GetAttribute("Training") == true then
		hub("Train", { On = false })
		local tok = token
		task.delay(1, function()
			if token == tok and not active and lp:GetAttribute("Training") == true then
				hub("Train", { On = false })
			end
		end)
	end
	pcall(function()
		RunService:UnbindFromRenderStep(STEP)
	end)
	for _, name in { "TrainFlap", "TrainLeave", "TrainUpgrade" } do
		ContextActionService:UnbindAction(name)
	end
	for _, c in bag do
		c:Disconnect()
	end
	table.clear(bag)
	if LaunchUI.GetPhase() == "Train" then
		LaunchUI.SetPhase("Hidden")
	end
	LaunchUI.SetReadouts(nil)
	TrainingUI.Show(false)
	local cam = ctxRef.Get("CameraController")
	if cam then
		cam.SetMode("Default")
	end
	local h = humanoid()
	if h and savedWalk ~= nil then
		h.WalkSpeed = savedWalk
		if h.UseJumpPower then
			h.JumpPower = savedJump or 50
		else
			h.JumpHeight = savedJump or 7.2
		end
	end
	savedWalk, savedJump = nil, nil
	State.CineWings, State.TrainFlapAt, State.TrainAmp = nil, nil, nil
	hideNearWing(false)
	local hud = ctxRef.Get("HUDController")
	local g = hud and hud.Gui and hud.Gui()
	if g then
		g.DisplayOrder = 10
	end
	pcall(function()
		GuiService.TouchControlsEnabled = true
	end)
	syncPrompts()
end

-- every pen's pinwheel: coloured from its plot's TrainLevel (level 0 keeps the plot colour), spun all the time, faster
-- with the level, three times as fast while its owner trains and kicked by the own flaps. The own ring pulses, the
-- others' rings fade. Only pinwheels near the camera turn.
local function addRig(m)
	local rig = m:FindFirstChild("TrainRig")
	local head = rig and rig:FindFirstChild("TrainHead")
	if not head or rigs[m] then
		return
	end
	local blades = {}
	for _, d in head:GetChildren() do
		if d:IsA("BasePart") and d:GetAttribute("Blade") then
			table.insert(blades, { Part = d, Color = d.Color })
		end
	end
	local dashes = {}
	local ring = m:FindFirstChild("TrainRing")
	for _, d in (if ring then ring:GetChildren() else {}) do
		if d:IsA("BasePart") then
			table.insert(dashes, d)
		end
	end
	rigs[m] = { Head = head, Base = head:GetPivot(), Angle = math.random() * math.pi, Level = -1, Blades = blades, Dashes = dashes, Plot = tonumber(m:GetAttribute("PlotIndex")) or 0, Own = nil }
end

local function paint(r, level)
	r.Level = level
	local pal = T.Blades[math.clamp(level, 0, #T.Blades - 1) + 1]
	for _, b in r.Blades do
		b.Part.Color = if level <= 0 then b.Color else pal[b.Part:GetAttribute("Blade") or 1]
		b.Part.Material = if level >= T.NeonFrom then Enum.Material.Neon else Enum.Material.SmoothPlastic
	end
end

local function stepRigs(dt)
	local cam = workspace.CurrentCamera
	if not cam then
		return
	end
	local camPos = cam.CFrame.Position
	local myPlot = tonumber(lp:GetAttribute("AssignedPlotIndex")) or 0
	kick *= math.exp(-dt * 1.5)
	local pulse = 0.15 + 0.15 * math.sin(os.clock() * 4)
	for m, r in rigs do
		if not m.Parent or not r.Head.Parent then
			rigs[m] = nil
			continue
		end
		local level = tonumber(m:GetAttribute("TrainLevel")) or 0
		if level ~= r.Level then
			paint(r, level)
		end
		if (r.Base.Position - camPos).Magnitude > 240 then
			continue
		end
		local own = r.Plot == myPlot
		local speed = 1 + 0.18 * level
		if own then
			speed += kick
		else
			local owner = Players:GetPlayerByUserId(tonumber(m:GetAttribute("OwnerUserId")) or 0)
			if owner and owner:GetAttribute("Training") == true then
				speed *= 3
			end
		end
		r.Angle = (r.Angle + speed * dt) % (2 * math.pi)
		r.Head:PivotTo(r.Base * CFrame.Angles(0, 0, r.Angle))
		if r.Own ~= own or own then
			r.Own = own
			local a = if own then pulse else 0.7
			for _, d in r.Dashes do
				d.Transparency = a
			end
		end
	end
end

-- the own ring: stepping in starts training (once; step out to arm it again)
local function ringCheck()
	if active or not State or State.FlightState ~= "Hub" or lp:GetAttribute("Training") == true then
		return
	end
	local plot = tonumber(lp:GetAttribute("AssignedPlotIndex")) or 0
	local root = lp.Character and lp.Character:FindFirstChild("HumanoidRootPart")
	local h = humanoid()
	if not WorldConfig.Plots[plot] or not root or not h or h.Health <= 0 then
		return
	end
	local spot = WorldConfig.TrainSpot(plot).Position
	local d = ((root.Position - spot) * Vector3.new(1, 0, 1)).Magnitude
	if d > WorldConfig.Train.Ring + 0.8 then
		armed = true
	elseif d <= WorldConfig.Train.Ring and armed and math.abs(root.Position.Y - spot.Y) < 8 and lp:GetAttribute("UIModalOpen") ~= true then
		armed = false
		hub("Train", { On = true })
	end
end

function TrainingClient.Init(ctx)
	ctxRef = ctx
	State = ctx.State
	local pg = lp:WaitForChild("PlayerGui")
	TrainingUI.Mount(pg, {
		Leave = function()
			leave()
		end,
		Upgrade = function()
			hub("BuyLevel", { Key = "Training" })
		end,
	})
	lp:GetAttributeChangedSignal("Training"):Connect(function()
		if lp:GetAttribute("Training") == true then
			enter()
		else
			leave()
		end
	end)
	State.Signals.HubActionResult:Connect(onResult)
	lp:GetAttributeChangedSignal("AssignedPlotIndex"):Connect(syncPrompts)
	State.Signals.FlightStateChanged:Connect(function(newState)
		if newState ~= "Hub" then
			leave()
		end
	end)
	LaunchUI.LaunchPressed:Connect(function()
		if active and LaunchUI.GetPhase() == "Train" then
			tap()
		end
	end)
	lp.CharacterAdded:Connect(function()
		leave()
	end)
end

function TrainingClient.Start(_ctx)
	if lp:GetAttribute("Training") == true then
		enter()
	end
	task.spawn(function() -- the own plot's prompts: retry until the plot and its index have arrived
		for _ = 1, 60 do
			if syncPrompts() then
				return
			end
			task.wait(1)
		end
	end)
	task.spawn(function() -- the pinwheels: Plots is persistent, but it may arrive after this starts
		local plots = workspace:WaitForChild("Plots", 60)
		if not plots then
			return
		end
		for _, m in plots:GetChildren() do
			addRig(m)
		end
		plots.ChildAdded:Connect(function(m)
			task.wait(1)
			addRig(m)
		end)
		local acc = 0
		RunService.Heartbeat:Connect(function(dt)
			stepRigs(dt)
			acc += dt
			if acc >= 0.1 then
				acc = 0
				ringCheck()
			end
		end)
	end)
end

return TrainingClient
