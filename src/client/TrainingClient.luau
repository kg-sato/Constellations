--!nonstrict
-- TrainingClient (Day 14): the Flap Training minigame (docs/DAY14_TRAINING_PLAN.md). It opens when the player's
-- Training attribute turns true (the pad prompt, the offer card's TRAIN and the Wing Shop all send Train { On = true })
-- and closes when it turns false. Day 15: no shared shrine any more, each player trains on the pad in front of their
-- own plot (WorldConfig.TrainSpot) and buys the Training upgrades at the board on their fence. The player stands on
-- the pad, the hub HUD goes away and the
-- launch timing bar becomes the meter: a tap on green is a PERFECT wing beat. The meter is the server clock (one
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

-- the Train and Upgrade prompts of the player's own plot are built switched off (WorldBuilder/Plots): only their
-- owner's client turns them on, and both go off while the minigame runs (the trainee stands on the Train prompt)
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

-- the player's own spot: on the walk before their gate, turned halfway to the camera (WorldConfig.Train)
local function slot(): (CFrame?, Vector3?)
	local plot = tonumber(lp:GetAttribute("AssignedPlotIndex")) or 0
	if not WorldConfig.Plots[plot] then
		return nil, nil
	end
	local spot = WorldConfig.TrainSpot(plot)
	local cam = spot:VectorToWorldSpace(WorldConfig.Train.Cam * Vector3.new(1, 0, 1)) -- flat offset to the camera
	return CFrame.lookAt(spot.Position, spot.Position + spot.LookVector + cam.Unit), cam
end

local function rate(): number
	return tonumber(lp:GetAttribute("TrainRate")) or 0
end

local function refreshLine()
	local lift = ShopConfig.TrainLift(streak)
	local per = rate() * T.PerfectPay * lift
	local toRing = T.RingEvery - streak % T.RingEvery
	TrainingUI.SetLine(string.format("+%s / FLAP   LIFT x%s   RING IN %d", UITheme.fmtShort(math.floor(per + 0.5)), string.gsub(string.format("%.1f", lift), "%.0$", ""), toRing))
end

local function refreshUpgrade()
	local n, name, rate, button, kind, off = Kit.trainUpgrade()
	TrainingUI.SetUpgrade("LV " .. n .. " " .. name .. "  " .. rate, button, kind, off)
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

local function step()
	if not active then
		return
	end
	local now = workspace:GetServerTimeNow()
	local cycle, offset = ShopConfig.TrainPhase(now)
	LaunchUI.SetMarker(1 - math.abs(offset) / (T.Period / 2))
	if offset >= 0 and cycle ~= lastTopCycle then -- the marker just passed the top
		lastTopCycle = cycle
		if ticksLeft > 0 then
			ticksLeft -= 1
			sfx("TimingTick", { Volume = 0.2 })
		end
		if cycle - lastTapCycle >= 2 then -- AFK: a soft beat a second
			State.TrainFlapAt = os.clock()
			State.TrainAmp = 0.35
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

local function onResult(action, ok, info)
	if not active then
		return
	end
	if action == "Flap" then
		info = if type(info) == "table" then info else {}
		if ok then
			streak = tonumber(info.Streak) or streak
			local gain = tonumber(info.Gain) or 0
			TrainingUI.Gain(gain, info.Grade, info.Ring == true)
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
	local at, camOff = slot()
	if not State or State.FlightState ~= "Hub" or not at or not camOff then
		hub("Train", { On = false })
		return
	end
	active = true
	token += 1
	streak, missRow, goodSeen, lastStep = 0, 0, false, nil
	lastTapCycle, lastTopCycle, ticksLeft = -1e9, -1e9, 8
	qaCount = { Perfect = 0, Good = 0, Miss = 0, Refused = 0, Gain = 0 }
	-- hold the avatar on its pad, facing out of the pen and half toward the camera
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
	-- the hub HUD goes, the meter and the training screen come
	local hud = ctxRef.Get("HUDController")
	local g = hud and hud.Gui and hud.Gui()
	if g then
		g.Enabled = false
	end
	pcall(function()
		GuiService.TouchControlsEnabled = false
	end)
	syncPrompts()
	local cam = ctxRef.Get("CameraController")
	if cam and not reduced() then
		cam.SetMode("Cutscene")
		cam.SetCutsceneShot({ Focus = at.Position, Yaw = math.atan2(camOff.X, camOff.Z), Distance = camOff.Magnitude, Height = WorldConfig.Train.Cam.Y, LookHeight = 3, Fov = 62, Rate = 5 })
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
	local hud = ctxRef.Get("HUDController")
	local g = hud and hud.Gui and hud.Gui()
	if g then
		g.Enabled = true
	end
	pcall(function()
		GuiService.TouchControlsEnabled = true
	end)
	syncPrompts()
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
end

return TrainingClient
