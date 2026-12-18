--!nocheck
-- TutorialCine (Day 19, owner: "a more immersive / cinematic first playthrough / tutorial"): the cinematic pieces of the
-- first minutes. A ModuleScript required by TutorialClient only (ClientBootstrap starts the names in its ORDER, never
-- this folder). Everything here is a client-only overlay that never holds the player.
--   Mount(gui, playerGui, env)   gui = TutorialClient's ScreenGui; env = { State = ClientState, Camera =
--                                CameraController, HudGui = () -> the HUD ScreenGui or nil, OnTourEnd = fn(why) }
--   Bars(on)                     letterbox bars, RevealUI's height, in their own edge-to-edge gui under every other gui
--                                (the flight HUD and the thumbstick stay readable over them)
--   Title(line1, line2, seconds) the chapter card over the intro flight; Title(nil) fades it
--   TourReady() -> boolean       every gate of the hub tour is open right now
--   StartTour() -> boolean       the hub tour (below); false when a gate is shut
--   StopTour(why), TourActive(), Destroy()
-- The hub tour: one camera fly-through of about 6 s that shows a new player where things are. Over the plaza toward
-- the Launch Pad and its gate, one glide past the two stations, a cut to the player's own pen, then a short dip to
-- black under which the camera goes back (no fast pan home, no visible jump). A caption chip names each stop. Every
-- place comes from WorldConfig, so the tour follows the hub's layout when that changes.
-- It never traps: any key, click, tap or gamepad button ends it at once, and so do walking, the Roblox menu, a window
-- (UIModalOpen), training, a flight, a Cinematics scene, Reduced Motion and a respawn. It never starts under any of
-- those, in the air, during AutoTest or while another module has the camera. One function ends it (StopTour) and gives
-- back the camera (SetMode("Default") in a pcall), the HUD and the bars; a watchdog calls it WATCHDOG seconds after the
-- last shot whatever happened, and the shot itself hands the camera back if it is ever asked for a view after its tour.
-- The camera is driven through CameraController's Cutscene mode (shot.Drive), so that module does the writes; the one
-- write here puts the view the player had back just before the hand-back, on every way out, so the follow camera
-- resumes facing the way it did.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TextService = game:GetService("TextService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local WorldConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WorldConfig"))

local Cine = {}

local BAR_H = 0.09 -- RevealUI's letterbox (share of the full screen): the landing reveal's bars take over unseen
local GOLD = { Color3.fromHex("#FFF27A"), Color3.fromHex("#FFB52E") } -- CineUI's title gold
local GOLD_HEX = "#FFE033" -- UITheme.Colors.Gold
local RULE = UDim2.fromScale(0.26, 0.026)
local UP = Vector3.yAxis
local FOV_PAD, FOV_STATION, FOV_PEN = 62, 56, 60
local MAX_TURN, MAX_SPEED = 75, 100 -- degrees and studs a second: a flight faster than either is a cut
local WATCHDOG = 1.5 -- s after the last shot: the tour is ended even if its own step never ran
-- the end of the last shot: the screen starts to fade to black DIP s before the end (DIP_FADE s long), the camera is
-- handed back under the black, then the black clears over the follow camera
local DIP, DIP_FADE = 0.3, 0.22

local lp = Players.LocalPlayer
local gui, barsGui, env = nil, nil, {}
local ui = {} -- Top, Bottom, Fade, Card, Line1, Line2, Rule, CardFade, Cap, CapBody, CapLabel, CapPlain, Skip
local barsOn, barTok, cardTok = false, 0, 0
local lastMt = nil
local tour = nil -- the running tour: Keys, T0, Total, Conns, Cam, Hum, Root, Root0, Shift, Hud, CapI, CapUp, Dipped, HomeCF, LastCF, LastFov

local function reduced()
	local State = env.State
	return (UITheme.Motion ~= nil and UITheme.Motion.reduced == true) or (State ~= nil and State.Settings ~= nil and State.Settings.ReducedMotion == true)
end

-- Reduced Motion: the end value at once
local function tween(o, t, props, delay)
	if reduced() then
		for k, v in props do
			o[k] = v
		end
		return
	end
	TweenService:Create(o, TweenInfo.new(t, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, 0, false, delay or 0), props):Play()
end

------------------------------------------------------------------------------------------------------------ letterbox
function Cine.Bars(show)
	show = show == true
	if not (ui.Top and barsGui) or barsOn == show then
		return
	end
	barsOn = show
	barTok += 1
	local tok = barTok
	if show then
		barsGui.Enabled = true
	end
	tween(ui.Top, 0.4, { Position = UDim2.fromScale(0.5, if show then BAR_H else 0) })
	tween(ui.Bottom, 0.4, { Position = UDim2.fromScale(0.5, if show then 1 - BAR_H else 1) })
	if not show then
		task.delay(0.45, function()
			if barTok == tok and barsGui then
				barsGui.Enabled = false -- parked bars sit past the screen edge
			end
		end)
	end
end

------------------------------------------------------------------------------------------------------------ chapter card
function Cine.Title(line1, line2, seconds)
	cardTok += 1
	local tok = cardTok
	local card = ui.Card
	if not card then
		return
	end
	if not line1 then
		if card.Visible then
			for _, o in ui.CardFade do
				tween(o[1], 0.3, { [o[2]] = 1 })
			end
			task.delay(0.34, function()
				if cardTok == tok and ui.Card == card then
					card.Visible = false
				end
			end)
		end
		return
	end
	local l1, l2, rule = ui.Line1, ui.Line2, ui.Rule
	local s1, s2 = ui.CardFade[2][1], ui.CardFade[5][1] -- the two outlines
	l1.Text, l2.Text = line1, line2 or ""
	card.Visible = true
	-- line 1 types itself in, the rule grows under it, line 2 fades in (each tween takes over from an older fade-out)
	local n = utf8.len(line1) or #line1
	if reduced() then
		l1.MaxVisibleGraphemes = -1
	else
		l1.MaxVisibleGraphemes = 0
		UITheme.animate(l1, 0.5, function(t)
			l1.MaxVisibleGraphemes = if t >= 1 then -1 else math.floor(n * t)
		end)
	end
	tween(l1, 0.1, { TextTransparency = 0 })
	tween(s1, 0.1, { Transparency = 0 })
	rule.BackgroundTransparency, rule.Size = 1, UDim2.fromScale(0.02, RULE.Y.Scale)
	tween(rule, 0.35, { BackgroundTransparency = 0, Size = RULE }, 0.3)
	l2.TextTransparency, s2.Transparency = 1, 1
	tween(l2, 0.3, { TextTransparency = 0 }, 0.4)
	tween(s2, 0.3, { Transparency = 0 }, 0.4)
	if seconds then
		task.delay(seconds, function()
			if cardTok == tok then
				Cine.Title(nil)
			end
		end)
	end
end

------------------------------------------------------------------------------------------------------------ tour captions
local function layoutCaption()
	local mt, cap = lastMt, ui.Cap
	if not (mt and cap and ui.CapPlain) then
		return
	end
	local h = if mt.Touch then 0.062 * mt.Soft else 0.066
	local tw = TextService:GetTextSize(ui.CapPlain, math.max(1, 0.62 * h * mt.H), ui.CapLabel.Font, Vector2.new(1e5, 1e5)).X / mt.H
	cap.Size = UDim2.fromScale(math.clamp(tw + 1.3 * h, 4 * h, 0.6 * mt.W / mt.H), h) -- centred, clear of both thumb corners
end

-- "LAUNCH PAD · Fly from here" in a chip over the bottom bar; nil hides it
local function caption(title, sub)
	local cap = ui.Cap
	if not cap then
		return
	end
	if not title then
		cap.Visible = false
		return
	end
	ui.CapPlain = title .. "  ·  " .. sub
	ui.CapLabel.Text = string.format('<font color="%s">%s</font>  ·  %s', GOLD_HEX, title, sub)
	layoutCaption()
	cap.Visible = true
	UITheme.pop(ui.CapBody, 0.7, 0.26)
end

local function skipText()
	local last = UserInputService:GetLastInputType()
	if string.find(last.Name, "Gamepad", 1, true) then
		return "Press any button to skip"
	elseif last == Enum.UserInputType.Touch or (UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled) then
		return "Tap to skip"
	end
	return "Click or press any key to skip"
end

------------------------------------------------------------------------------------------------------------ tour shots
local function unit(v, fallback)
	local f = Vector3.new(v.X, 0, v.Z)
	return if f.Magnitude > 0.05 then f.Unit else fallback
end

-- The tour's shots as keys: the camera flies to Pos between A0 and A1, then drifts along Drift (studs a second) until
-- the next key takes over; Look is the point it looks at. Every place is read from WorldConfig, whatever the hub's
-- layout; the numbers here are camera offsets in studs. A flight that would turn the camera faster than MAX_TURN or
-- carry it faster than MAX_SPEED (both averaged over the flight) is a cut instead, on the same beats. The pen always
-- is one: it may lie anywhere round the hub. A station is seen from the launch lane, which the hub keeps clear: from
-- the point of the runway line abeam of it, a third of the way to its side, back toward the spawn by about its own
-- distance from the runway, 10 up, zoomed so its stand fills the same share of the picture near or far. Returns the
-- keys and the second the last shot ends.
local function buildKeys(startCF, startFov, plotIndex)
	local hub = WorldConfig.Hub
	local spawn, pad = hub.Spawn.Position, hub.LaunchPad
	local run = unit(pad - spawn, -Vector3.zAxis) -- along the runway, spawn to pad
	local east = run:Cross(UP) -- the runway's right-hand side
	local keys, t = {}, 0
	local function add(move, hold, pos, look, fov, drift, title, sub, capIn, capOut)
		local key = { A0 = t, A1 = t + move, Pos = pos, Look = look, Fov = fov, Drift = drift or Vector3.zero }
		local prev = keys[#keys]
		if prev then
			local turn = math.deg(math.acos(math.clamp((prev.Look - prev.Pos).Unit:Dot((look - pos).Unit), -1, 1)))
			key.Cut = turn > MAX_TURN * move or (pos - prev.Pos).Magnitude > MAX_SPEED * move
		end
		if title then
			key.Cap = { In = key.A1 + capIn, Out = key.A1 + capOut, Title = title, Sub = sub }
		end
		t = key.A1 + hold
		table.insert(keys, key)
		return key
	end
	-- the view the player has now (Home: it follows the player's own small moves); its look point lies far down the
	-- view line, so the first flight turns the camera evenly
	add(0, 0, startCF.Position, startCF.Position + startCF.LookVector * 60, startFov).Home = true
	-- over the plaza, behind the spawn, pushing in on the Launch Pad and its gate
	add(0.75, 0.95, spawn - run * 16 + UP * 24, pad + UP * 4, FOV_PAD, run * 5, "LAUNCH PAD", "Fly from here", -0.35, 1.1)
	-- one glide past the two stations
	local stations = {}
	for _, s in { { At = hub.WingShop, Title = "WING SHOP", Sub = "New wings" }, { At = hub.DailyChest, Title = "DAILY GIFT", Sub = "Free reward" } } do
		if typeof(s.At) == "Vector3" then
			table.insert(stations, s)
		end
	end
	local glide = if #stations == 2 then unit(stations[2].At - stations[1].At, east) * 2 else Vector3.zero
	for i, s in stations do
		local p = s.At
		local foot = spawn + run * (p - spawn):Dot(run) -- the runway line abeam of the station
		local out = Vector3.new(p.X - foot.X, 0, p.Z - foot.Z).Magnitude
		local side = unit(p - foot, east) -- runway to station
		local back = if Vector3.new(spawn.X - foot.X, 0, spawn.Z - foot.Z).Magnitude > 4 then unit(spawn - foot, -run) else -run
		local pos = foot + side * math.min(out * 0.3, 14) + back * math.clamp(out * 1.2, 16, 56) + UP * 10
		local look = Vector3.new(p.X, foot.Y + 7, p.Z)
		local fov = math.clamp(math.deg(2 * math.atan(20.5 / (look - pos).Magnitude)), 38, FOV_STATION)
		if i == 1 then
			add(0.8, if #stations == 1 then 0.6 else 0, pos, look, fov, glide, s.Title, s.Sub, -0.35, 0.75)
		else
			add(1.6, 0.2, pos, look, fov, glide, s.Title, s.Sub, -0.7, 0.2)
		end
	end
	-- the player's own pen, from above its open front, pushing in
	local plot = WorldConfig.Plots[plotIndex]
	if plot then
		local c = Vector3.new(plot.Center.X, spawn.Y, plot.Center.Z)
		local f = unit(plot.Facing, east)
		-- 12 studs to the gate's right (plot +X): the training tower stands left of the gate and would fill the foreground
		add(0, 1.4, c + f * (WorldConfig.PLOT_SIZE.X / 2 + 16) + f:Cross(UP) * 12 + UP * 25, c + UP * 2, FOV_PEN, f * -2.5, "YOUR PEN", "Pets earn Stardust", 0, 1.1)
	end
	return keys, math.max(t, keys[#keys].A1 + 0.9) -- the last shot holds through the dip to black
end

-- the view at `now` seconds into the tour: a smoothstep blend from the key before to the key being flown to, each
-- moving along its own drift, so the speed never jumps (a cut is on the new key at once)
local function pose(t, now)
	local keys = t.Keys
	local i = #keys
	while i > 2 and now < keys[i].A0 do
		i -= 1
	end
	local a, b = keys[i - 1], keys[i]
	local u = if b.Cut then 1 else math.clamp((now - b.A0) / math.max(b.A1 - b.A0, 0.001), 0, 1)
	local e = u * u * (3 - 2 * u)
	local sa = if a.Home then t.Shift else Vector3.zero
	local sb = if b.Home then t.Shift else Vector3.zero
	local pa = a.Pos + a.Drift * (now - a.A1) + sa
	local pb = b.Pos + b.Drift * (now - b.A1) + sb
	return CFrame.lookAt(pa:Lerp(pb, e), (a.Look + sa):Lerp(b.Look + sb, e)), a.Fov + (b.Fov - a.Fov) * e
end

------------------------------------------------------------------------------------------------------------ hub tour
local function body()
	local c = lp.Character
	local hum = c and c:FindFirstChildOfClass("Humanoid")
	local root = c and c:FindFirstChild("HumanoidRootPart")
	if hum and root and root:IsA("BasePart") then
		return hum, root
	end
	return nil, nil
end

local function hudGui()
	local ok, g = pcall(function()
		return env.HudGui and env.HudGui()
	end)
	return if ok and typeof(g) == "Instance" and g:IsA("ScreenGui") then g else nil
end

-- the camera back to the player: only out of Cutscene mode (a flight or another scene that took over keeps its own).
-- home = the view the player had: written first, because the follow camera resumes facing the way the camera faces
local function restoreCamera(cam, home)
	pcall(function()
		if cam.GetMode() == "Cutscene" then
			local camera = workspace.CurrentCamera
			if home and camera then
				camera.CFrame = home
			end
			cam.SetMode("Default")
		end
	end)
end

function Cine.TourActive()
	return tour ~= nil
end

function Cine.TourReady()
	local State, cam = env.State, env.Camera
	if tour or not (gui and gui.Parent and State and type(cam) == "table") then
		return false
	end
	if type(cam.GetMode) ~= "function" or type(cam.SetMode) ~= "function" or type(cam.SetCutsceneShot) ~= "function" then
		return false
	end
	if reduced() or State.FlightState ~= "Hub" or State.CineBusy ~= nil or cam.GetMode() ~= "Default" then
		return false
	end
	if lp:GetAttribute("UIModalOpen") == true or lp:GetAttribute("Training") == true or lp:GetAttribute("IntroPending") == true then
		return false
	end
	local active, auto = lp:GetAttribute("ActiveState"), lp:GetAttribute("AutoTest")
	if (active ~= nil and active ~= "Hub") or (auto ~= nil and auto ~= "") or workspace:GetAttribute("QAFtueAuto") == true then
		return false
	end
	if UserInputService:GetFocusedTextBox() ~= nil or workspace.CurrentCamera == nil then
		return false
	end
	local hum, root = body()
	return hum ~= nil and root ~= nil and hum.Health > 0 and hum.FloorMaterial ~= Enum.Material.Air and hum.MoveDirection.Magnitude < 0.05
end

-- why the tour must end now (nil = it goes on)
local function tourOver(t, now)
	local State = env.State
	if now >= t.Total then
		return "end"
	elseif State.FlightState ~= "Hub" then
		return "left"
	elseif lp:GetAttribute("UIModalOpen") == true then
		return "window"
	elseif lp:GetAttribute("Training") == true then
		return "training"
	elseif lp:GetAttribute("IntroPending") == true then
		return "intro"
	elseif State.CineBusy ~= nil then
		return "scene"
	elseif reduced() then
		return "reduced"
	elseif t.Cam.GetMode() ~= "Cutscene" then
		return "camera"
	elseif not (t.Hum.Parent and t.Root.Parent) or t.Hum.Health <= 0 then
		return "died"
	elseif t.Hum.MoveDirection.Magnitude > 0.1 or (t.Root.Position - t.Root0).Magnitude > 6 then
		return "moved"
	end
	return nil
end

function Cine.StopTour(why)
	local t = tour
	if not t then
		return
	end
	tour = nil
	for _, c in t.Conns do
		pcall(function()
			c:Disconnect()
		end)
	end
	restoreCamera(t.Cam, t.HomeCF + t.Shift)
	pcall(function()
		if t.Hud and t.Hud.Parent then
			t.Hud.Enabled = true
		end
	end)
	pcall(Cine.Bars, false)
	pcall(caption, nil)
	pcall(function()
		-- the dip clears over the player's own view: always a tween, so it takes over from a dip that is still fading in
		TweenService:Create(ui.Fade, TweenInfo.new(0.3), { BackgroundTransparency = 1 }):Play()
	end)
	pcall(function()
		ui.Skip.Visible = false
	end)
	if type(env.OnTourEnd) == "function" then
		task.spawn(env.OnTourEnd, why)
	end
end

-- once a frame while the tour runs (Heartbeat): the end checks and the captions on their beats
local function step(t)
	if tour ~= t then
		return
	end
	local now = os.clock() - t.T0
	local ok, why = pcall(tourOver, t, now)
	if not ok or why then
		Cine.StopTour(if ok then why else "error")
		return
	end
	t.Shift = t.Root.Position - t.Root0
	if not t.Dipped and now >= t.Total - DIP and ui.Fade then
		t.Dipped = true
		tween(ui.Fade, DIP_FADE, { BackgroundTransparency = 0 })
	end
	local up = t.CapUp
	if up and now >= up.Cap.Out then
		t.CapUp = nil
		caption(nil)
	end
	local keys = t.Keys
	while keys[t.CapI] and not keys[t.CapI].Cap do
		t.CapI += 1
	end
	local nextKey = keys[t.CapI]
	if nextKey and now >= nextKey.Cap.In then
		t.CapI += 1
		t.CapUp = nextKey
		caption(nextKey.Cap.Title, nextKey.Cap.Sub)
	end
end

-- CameraController asks this for the view every frame while the tour's shot is the running one
local function drive(t)
	if tour ~= t then
		-- the shot outlived its tour, so the camera was never handed back: do it now
		if not t.Healed then
			t.Healed = true
			task.defer(restoreCamera, t.Cam, t.HomeCF + t.Shift)
		end
		return t.LastCF, t.LastFov
	end
	local cf, fov = pose(t, os.clock() - t.T0)
	t.LastCF, t.LastFov = cf, fov
	return cf, fov
end

function Cine.StartTour()
	if not Cine.TourReady() then
		return false
	end
	local State, cam = env.State, env.Camera
	local camera = workspace.CurrentCamera
	local hum, root = body()
	local okKeys, keys, total = pcall(buildKeys, camera.CFrame, camera.FieldOfView, tonumber(lp:GetAttribute("AssignedPlotIndex")) or 0)
	if not okKeys or type(keys) ~= "table" or #keys < 2 or type(total) ~= "number" then
		warn("[TutorialCine] no tour: " .. tostring(keys))
		return false
	end
	local t = {
		Keys = keys, T0 = os.clock(), Total = total, Conns = {}, Cam = cam, Hum = hum, Root = root, Root0 = root.Position,
		Shift = Vector3.zero, CapI = 1, HomeCF = camera.CFrame, LastCF = camera.CFrame, LastFov = camera.FieldOfView,
	}
	tour = t
	-- armed before anything else: whatever happens below, the tour is ended and the camera handed back
	task.delay(t.Total + WATCHDOG, function()
		if tour == t then
			warn("[TutorialCine] watchdog ended the hub tour")
			Cine.StopTour("watchdog")
		end
	end)
	local function stop(why)
		return function()
			Cine.StopTour(why)
		end
	end
	local ok, err = pcall(function()
		cam.SetMode("Cutscene")
		cam.SetCutsceneShot({ Focus = root.Position, Yaw = 0, Distance = 10, Height = 5, Drive = function()
			return drive(t)
		end })
		if cam.GetMode() ~= "Cutscene" then
			error("the camera was not handed over")
		end
		local hg = hudGui()
		if hg and hg.Enabled then -- the hub HUD waits under the bars; StopTour brings it back
			t.Hud = hg
			hg.Enabled = false
		end
		Cine.Bars(true)
		if ui.Skip then
			ui.Skip.Text = skipText()
			ui.Skip.Visible = true
		end
		table.insert(t.Conns, RunService.Heartbeat:Connect(function()
			step(t)
		end))
		table.insert(t.Conns, UserInputService.InputBegan:Connect(function(input)
			local ty = input.UserInputType
			if ty == Enum.UserInputType.Keyboard or ty == Enum.UserInputType.Touch or ty == Enum.UserInputType.MouseButton1 or ty == Enum.UserInputType.MouseButton2
				or ty == Enum.UserInputType.MouseButton3 or string.find(ty.Name, "Gamepad", 1, true) then
				Cine.StopTour("input")
			end
		end))
		table.insert(t.Conns, GuiService.MenuOpened:Connect(stop("menu")))
		-- a flight state change runs its listeners before FlightClient sets its own camera, so this hands back first
		table.insert(t.Conns, State.Signals.FlightStateChanged:Connect(function(new)
			if new ~= "Hub" then
				Cine.StopTour("left")
			end
		end))
		table.insert(t.Conns, lp.CharacterAdded:Connect(stop("respawn")))
		table.insert(t.Conns, lp.CharacterRemoving:Connect(stop("respawn")))
		table.insert(t.Conns, hum.Died:Connect(stop("died")))
	end)
	if not ok then -- a tour that could not be set up whole is ended at once: camera, HUD and bars as they were
		warn("[TutorialCine] the hub tour did not start: " .. tostring(err))
		Cine.StopTour("error")
		return false
	end
	return true
end

------------------------------------------------------------------------------------------------------------ build
function Cine.Mount(parent, playerGui, e)
	env = e or {}
	if gui == parent and ui.Card and ui.Card.Parent and barsGui and barsGui.Parent then
		return
	end
	gui = parent
	-- the letterbox: its own edge-to-edge gui (the tutorial gui keeps the safe insets)
	local old = playerGui:FindFirstChild("TutorialBars")
	if old then
		old:Destroy()
	end
	barsGui = Instance.new("ScreenGui")
	barsGui.Name = "TutorialBars"
	barsGui.ResetOnSpawn = false
	barsGui.IgnoreGuiInset = true
	barsGui.ScreenInsets = Enum.ScreenInsets.None
	barsGui.DisplayOrder = -1 -- under every other gui: the HUD, the flight HUD and the touch controls (0) draw over the bars
	barsGui.Enabled = false
	barsGui.Parent = playerGui
	for _, top in { true, false } do
		local f = Instance.new("Frame")
		f.Name = if top then "Top" else "Bottom"
		f.AnchorPoint = Vector2.new(0.5, if top then 1 else 0)
		f:SetAttribute("AnchorReason", "letterbox bar slides in from its own screen edge")
		f.Size = UDim2.fromScale(1, BAR_H)
		f.Position = UDim2.fromScale(0.5, if top then 0 else 1)
		f.BackgroundColor3 = Color3.new(0, 0, 0)
		f.BorderSizePixel = 0
		f.Parent = barsGui
		ui[f.Name] = f
	end
	barsOn = false
	local fade = Instance.new("Frame") -- the tour's dip to black, over the world and under every gui
	fade.Name = "Fade"
	fade.AnchorPoint = Vector2.new(0.5, 0.5)
	fade.Position = UDim2.fromScale(0.5, 0.5)
	fade.Size = UDim2.fromScale(1, 1)
	fade.BackgroundColor3 = Color3.new(0, 0, 0)
	fade.BackgroundTransparency = 1
	fade.BorderSizePixel = 0
	fade.Parent = barsGui
	ui.Fade = fade
	-- the chapter card: where the steering hint shows after it, under the flight HUD's section pill
	local card = UITheme.frame(parent, { Name = "IntroCard", Transparency = 1, Size = UDim2.fromScale(0.9, 0.2), Position = UDim2.fromScale(0.5, 0.27), ZIndex = 8, Visible = false })
	card.Interactable = false
	local l1 = UITheme.label(card, { Name = "Line1", Text = "", Size = UDim2.fromScale(1, 0.56), Position = UDim2.fromScale(0.5, 0.3), ZIndex = 9, Stroke = 0.1 })
	local grad = Instance.new("UIGradient")
	grad.Rotation = 90
	grad.Color = ColorSequence.new(GOLD[1], GOLD[2])
	grad.Parent = l1
	local rule = UITheme.frame(card, { Name = "Rule", Color = GOLD[2], Transparency = 1, Size = RULE, Position = UDim2.fromScale(0.5, 0.65), ZIndex = 9 })
	UITheme.corner(rule, 0.5)
	local l2 = UITheme.label(card, { Name = "Line2", Text = "", Size = UDim2.fromScale(0.9, 0.24), Position = UDim2.fromScale(0.5, 0.85), ZIndex = 9, Stroke = 0.12, MaxText = 44 })
	ui.Card, ui.Line1, ui.Line2, ui.Rule = card, l1, l2, rule
	ui.CardFade = {
		{ l1, "TextTransparency" }, { l1:FindFirstChildOfClass("UIStroke"), "Transparency" }, { rule, "BackgroundTransparency" },
		{ l2, "TextTransparency" }, { l2:FindFirstChildOfClass("UIStroke"), "Transparency" },
	}
	-- the tour's caption chip (the holder takes the text's width, the chip inside keeps Size (1, 1) so its pop never
	-- drifts) and the skip line in the bottom bar
	local cap = UITheme.frame(parent, { Name = "TourCaption", Transparency = 1, Size = UDim2.fromScale(0.5, 0.066), Position = UDim2.fromScale(0.5, 0.83), ZIndex = 20, Visible = false })
	cap.SizeConstraint = Enum.SizeConstraint.RelativeYY
	cap.Interactable = false
	local chip = UITheme.frame(cap, { Name = "Chip", Color = UITheme.Colors.Charcoal, Transparency = 0.15, ZIndex = 20 })
	UITheme.corner(chip, 0.5)
	UITheme.stroke(chip, 0.07, GOLD[2], Enum.ApplyStrokeMode.Border)
	local capLabel = UITheme.label(chip, { Name = "Text", Text = "", Size = UDim2.fromScale(0.9, 0.62), ZIndex = 21, Stroke = 0.12 })
	capLabel.RichText = true
	local skip = UITheme.label(parent, { Name = "TourSkip", Text = "", Size = UDim2.fromScale(0.7, 0.034), Position = UDim2.fromScale(0.5, 0.955), ZIndex = 20, Stroke = 0.12 })
	skip.Visible = false
	skip.Interactable = false
	ui.Cap, ui.CapBody, ui.CapLabel, ui.CapPlain, ui.Skip = cap, chip, capLabel, nil, skip
	UITheme.watchLayout(parent, function(mt)
		lastMt = mt
		skip.Size = UDim2.fromScale(0.7, if mt.Touch then 0.046 else 0.034)
		layoutCaption()
	end)
end

function Cine.Destroy()
	Cine.StopTour("destroyed")
	barTok += 1
	cardTok += 1
	barsOn = false
	if barsGui then
		barsGui:Destroy()
	end
	for _, name in { "Card", "Cap", "Skip" } do
		if ui[name] then
			ui[name]:Destroy()
		end
	end
	gui, barsGui, ui = nil, nil, {}
end

return Cine
