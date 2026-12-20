--!nocheck
-- WorkshopBeat (Wing Workshop; boards qa/canvas/9-training/v2-02 .. v2-04, spec
-- docs/superpowers/specs/2026-12-19-wing-workshop-design.md): the upgrade beat at the station, and the station's wing
-- stand and quills on every client.
--
-- The beat: about 2.2 s on the vent after a Workshop buy (WorkshopScreen asks; Cinematics closes the window and opens it
-- again with Return). One kind a stat (WorkshopWingSize, WorkshopTopSpeed, WorkshopGlide), so Cinematics' 25 s repeat rule
-- is per stat. A stat's first level cannot be skipped; every later one ends at a tap from 0.3 s, and the window then plays
-- the buy itself. Reduced Motion, AutoTest, a repeat of the same stat within 25 s or a player away from their station
-- never ask (Allowed): the window plays the buy (WorkshopScreen playHere).
--   Wing Size  step up and look back at the wings, arms out as they snap open (a feather puff), the wings swell while
--              the old size fades as an outline, then the facts: WING SIZE n / cap, xN WINGS, +N % STAMINA
--   Top Speed  a crouch with the wings tucked (dust), a lunge in place with speed lines streaking back, longer lines in
--              the stat's colour, then TOP SPEED n / cap, +N % SPEED
--   Glide      the player lifts off the vent, arms out flat, a ring of 12 lights round them fills to the new level, then
--              GLIDE n / cap, N s GLIDE
-- Each beat flashes the quill's new pip. The facts stand in the left third, the player in the right third.
-- Sounds are the closest existing ones; plan Task 8 swaps in WorkshopForge, WingGrow and SpeedRush (marked below).
--
-- The stand: every pen's owner's wings stand on its WingStand (Attachment WingMount) at their Workshop size, their outer
-- side to the plaza, and each quill (GaugeWingSize, GaugeTopSpeed, GaugeGlide) lights its pips up to that stat's level
-- (counted to the cap of the equipped tier). The pips are baked dark into the quill mesh; a lit one is a Neon bead in
-- front of it. All of it is local (folder WorkshopStands): the pen is at its 26-part cap on the server.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Config = ReplicatedStorage:WaitForChild("Config")
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig"))
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local FXKit = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local Kit = require(script.Parent.Parent:WaitForChild("UI"):WaitForChild("ScreenKit"))

local WorkshopBeat = {}

local lp = Players.LocalPlayer
local R = FXKit.recipe
local KIND = { WingSize = "WorkshopWingSize", TopSpeed = "WorkshopTopSpeed", Glide = "WorkshopGlide" }
local STAT_OF = { WorkshopWingSize = "WingSize", WorkshopTopSpeed = "TopSpeed", WorkshopGlide = "Glide" }
-- the stat's colour (the quill's, tools/art/hub_workshop.py) and its words in the facts
local LOOK = {
	WingSize = { Color = Color3.fromRGB(255, 192, 46), Grad = "Gold" },
	TopSpeed = { Color = Color3.fromRGB(255, 106, 42), Grad = "Red" },
	Glide = { Color = Color3.fromRGB(63, 210, 255), Grad = "Cyan" },
}
local REPEAT = 25 -- Cinematics' REPEAT_BRIEF: a second beat of a stat inside it would play the brief form anyway
local PIP_LIT = Color3.fromRGB(255, 250, 226)

local cine = nil
local lastBeat = {} -- stat -> os.clock() of its last beat
local waiting = nil -- { Alive = fn, Resume = fn }: the window that asked for the beat

------------------------------------------------------------------------------------------------ the stand and quills

local function rigOf(plot)
	local plots = workspace:FindFirstChild("Plots")
	local m = plots and plots:FindFirstChild("Plot_" .. tostring(plot))
	local rig = m and m:FindFirstChild("TrainRig")
	return if rig and rig:IsA("Model") then rig else nil
end

-- pip k (1-12) of a stat's quill in the station's frame (its pivot = the vent's centre on the floor, -Z to the plaza):
-- tools/art/hub_workshop.py section 7, each quill a frame at Blender (x, y, 0.85) leaning about Blender Y, pip k at
-- (-0.135 q, -0.155, 4.3 q) with q = 0.12 + 0.07 (k - 1); Blender (x, y, z) is Roblox (-x, z, y). The bead sits on the
-- pip's front face (Blender y - 0.205).
local QUILL = { WingSize = { -4.9, 3.42, -3 }, TopSpeed = { -4.02, 3.3, 0 }, Glide = { -3.14, 3.42, 3 } }
local function pipLocal(stat, k)
	local g = QUILL[stat]
	local q = 0.12 + 0.07 * (k - 1)
	local lx, lz, a = -0.135 * q, 4.3 * q, math.rad(g[3])
	local bx = g[1] + lx * math.cos(a) + lz * math.sin(a)
	local bz = 0.85 - lx * math.sin(a) + lz * math.cos(a)
	return Vector3.new(-bx, bz, g[2] - 0.2)
end

local function pipWorld(plot, stat, k)
	local rig = rigOf(plot)
	return if rig then rig:GetPivot() * pipLocal(stat, k) else nil
end

local holder = nil
local function standFolder()
	if not (holder and holder.Parent) then
		holder = Instance.new("Folder")
		holder.Name = "WorkshopStands"
		holder.Parent = workspace
	end
	return holder
end

local function still(p)
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
end

local shown = {} -- plot -> { Key = string, Items = { Instance } }
local function clearStand(plot)
	local s = shown[plot]
	shown[plot] = nil
	if s then
		for _, x in s.Items do
			x:Destroy()
		end
	end
end

local function buildStand(plot, plr, rig)
	local tier = math.clamp(tonumber(plr:GetAttribute("EquippedWingTier")) or 1, 1, #WingsConfig.List)
	local cap = WorkshopConfig.Cap(tier)
	local lv = WorkshopConfig.Levels(plr:GetAttribute("Workshop"))
	local key = string.format("%d:%d:%d,%d,%d", plr.UserId, tier, math.min(lv.WingSize, cap), math.min(lv.TopSpeed, cap), math.min(lv.Glide, cap))
	if shown[plot] and shown[plot].Key == key then
		return
	end
	clearStand(plot)
	local items = {}
	shown[plot] = { Key = key, Items = items }
	-- the wings on the stand: placed as on a back (HubServer.AttachWing's AttachCFrame) turned to the forge, so the plaza
	-- sees their outer side
	local stand = rig:FindFirstChild("WingStand")
	local mount = stand and stand:FindFirstChild("WingMount")
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local folder = assets and assets:FindFirstChild("Wings")
	local src = folder and folder:FindFirstChild(WingsConfig.List[tier].Id)
	local root = src and src:IsA("Model") and (src.PrimaryPart or src:FindFirstChild("Root"))
	if mount and mount:IsA("Attachment") and root and root:IsA("BasePart") then
		local m = src:Clone()
		local r = m.PrimaryPart or m:FindFirstChild("Root")
		m.PrimaryPart = r
		for _, d in m:GetDescendants() do
			if d:IsA("BasePart") then
				still(d)
				d.CastShadow = false
			end
		end
		local scale = WorkshopConfig.Value("WingSize", math.min(lv.WingSize, cap)).Scale or 1
		if scale ~= 1 then
			m:ScaleTo(m:GetScale() * scale)
		end
		local a = src:GetAttribute("AttachCFrame")
		local turn = rig:GetPivot().Rotation * CFrame.Angles(0, math.pi, 0) * (if typeof(a) == "CFrame" then a.Rotation else CFrame.identity)
		m:PivotTo(CFrame.new(mount.WorldPosition) * turn * r.CFrame:ToObjectSpace(m:GetPivot()))
		m.Name = "StandWings" .. plot
		m.Parent = standFolder()
		table.insert(items, m)
	end
	-- the quills' lit pips
	local pivot = rig:GetPivot()
	for _, stat in WorkshopConfig.Stats do
		for k = 1, math.min(lv[stat], cap) do
			local p = Instance.new("Part")
			p.Name = "Pip" .. stat .. k
			p.Shape = Enum.PartType.Ball
			p.Size = Vector3.new(0.26, 0.26, 0.26)
			p.Material = Enum.Material.Neon
			p.Color = PIP_LIT
			p.CastShadow = false
			still(p)
			p.CFrame = pivot * CFrame.new(pipLocal(stat, k))
			p.Parent = standFolder()
			table.insert(items, p)
		end
	end
end

local function syncStands()
	local owners = {}
	for _, plr in Players:GetPlayers() do
		local i = tonumber(plr:GetAttribute("AssignedPlotIndex"))
		if i and WorldConfig.Plots[i] then
			owners[i] = plr
		end
	end
	for i in WorldConfig.Plots do
		local plr, rig = owners[i], rigOf(i)
		if plr and rig then
			local ok, err = pcall(buildStand, i, plr, rig)
			if not ok then
				warn("[WorkshopBeat] stand " .. i .. ": " .. tostring(err))
			end
		else
			clearStand(i)
		end
	end
end

------------------------------------------------------------------------------------------------ the beat's pieces

local function myPlot()
	return tonumber(lp:GetAttribute("AssignedPlotIndex")) or 0
end

local function D(x, y, z)
	return Vector3.new(math.rad(x), math.rad(y or 0), math.rad(z or 0))
end

local posesDone = false
local function registerPoses()
	if posesDone then
		return
	end
	posesDone = true
	local ok, BodyPose = pcall(function()
		return require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose"))
	end)
	if not (ok and BodyPose.POSES) then
		return
	end
	local P = BodyPose.POSES
	local lift = Vector3.new(-0.45, 0, 0) -- RootDrop under 0 raises the hips: about a stud off the vent
	P.wsLookBack = P.wsLookBack or { Waist = D(-4, 30), Neck = D(10, 62), LArm = D(8, 0, -12), RArm = D(18, 0, 22), LElbow = D(14), RElbow = D(24), LKnee = D(-4), RKnee = D(-4) }
	P.wsArmsOut = P.wsArmsOut or { Waist = D(6), Neck = D(14), LArm = D(12, 0, -84), RArm = D(12, 0, 84), LElbow = D(6), RElbow = D(6), LKnee = D(-6), RKnee = D(-6) }
	P.wsProud = P.wsProud or { Waist = D(5), Neck = D(8), LArm = D(-4, 0, -20), RArm = D(-4, 0, 20), LElbow = D(22), RElbow = D(22), LKnee = D(-3), RKnee = D(-3) }
	P.wsLunge = P.wsLunge or { Root = D(-16), Waist = D(-12), Neck = D(18), LArm = D(-38, 0, -24), RArm = D(-38, 0, 24), LElbow = D(10), RElbow = D(10), LLeg = D(40, 0, -6), RLeg = D(-25, 0, 6), LKnee = D(-55), RKnee = D(-15) }
	P.wsLift = P.wsLift or { RootDrop = lift, Neck = D(14), LArm = D(10, 0, -38), RArm = D(10, 0, 38), LElbow = D(10), RElbow = D(10), LLeg = D(12, 0, -4), RLeg = D(4, 0, 4), LKnee = D(-22), RKnee = D(-12) }
	P.wsGlide = P.wsGlide or { RootDrop = lift, Waist = D(4), Neck = D(10), LArm = D(4, 0, -88), RArm = D(4, 0, 88), LElbow = D(4), RElbow = D(4), LLeg = D(14, 0, -5), RLeg = D(6, 0, 5), LKnee = D(-24), RKnee = D(-16) }
end

-- a shot round a stage point; Side (studs along the camera's right, CameraController) puts the focus off centre
local function shot(st, o)
	if st.full and st.cam then
		local k = st.k or 1 -- big wings: the whole shot steps back so they stay in it
		st.cam.SetCutsceneShot({ Focus = o.Focus, Yaw = st.yaw0 + math.rad(o.Yaw or 0), Distance = (o.D or 10) * k, Height = o.H or 1.5, LookHeight = o.L or 0.5,
			Fov = o.F, Rate = o.R or 5, Snap = o.Snap, Side = o.Side and o.Side * k })
	end
end

-- the quill's new pip flashes (its bead is lit by the stand as soon as the level arrives)
local function pipFlash(st, stat, level)
	local p = pipWorld(myPlot(), stat, math.clamp(level, 1, WorkshopConfig.MaxLevel))
	if p then
		st.burst("WorkshopPip", function()
			return FXKit.layers(R.ring(0.3, 2.6, 0.4), R.twinkles(6))
		end, CFrame.new(p), LOOK[stat].Color, 0.5)
	end
end

-- the facts: a ScreenGui of their own (the HUD is hidden in a scene), one line after another in the left third
local function factsGui(st)
	local g = Instance.new("ScreenGui")
	g.Name = "WorkshopFacts"
	g.ResetOnSpawn = false
	g.IgnoreGuiInset = true
	g.DisplayOrder = 52
	g.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	g.Parent = lp:FindFirstChildOfClass("PlayerGui")
	return st.own(g)
end

local function fact(g, y, h, text, grad, icon, tilt)
	local line = UITheme.frame(g, { Name = "Fact", Transparency = 1, Size = UDim2.fromScale(0.46, h), Position = UDim2.fromScale(0.27, y) })
	line.Rotation = tilt or 0
	if icon then
		UITheme.icon(line, icon, { Name = "Icon", Size = UDim2.fromScale(0.16, 1), Position = UDim2.fromScale(0.09, 0.5), ZIndex = 3 })
	end
	local l = UITheme.label(line, { Name = "Text", Text = text, Size = UDim2.fromScale(if icon then 0.8 else 1, 1), Position = UDim2.fromScale(if icon then 0.6 else 0.5, 0.5), ZIndex = 4, Stroke = 0.12,
		XAlign = if icon then Enum.TextXAlignment.Left else Enum.TextXAlignment.Center })
	UITheme.gradText(l, grad)
	UITheme.pop(line, 1.5, 0.25)
	return line
end

-- the facts beat: the camera pans so the player stands in the right third, then each line pops on a beat
local function facts(st, stat, level, lines)
	st.mark("facts")
	st.pose("wsProud", 0.3)
	shot(st, { Focus = st.at(0, 2.4, 0), Yaw = 6, D = 12, H = 1.4, L = 0.3, F = 40, R = 3, Side = -2.6 })
	local cap = WorkshopConfig.Cap(math.clamp(tonumber(lp:GetAttribute("EquippedWingTier")) or 1, 1, #WingsConfig.List))
	local g = factsGui(st)
	fact(g, 0.3, 0.11, string.format("%s %d / %d", string.upper(WorkshopConfig.Names[stat]), level, cap), LOOK[stat].Grad, nil, -3)
	st.sfx("BannerSlam", { Volume = 0.3 })
	for i, ln in lines do
		if not st.wait(0.3) then
			return
		end
		fact(g, 0.3 + 0.15 * i, 0.075, ln[1], ln[2], ln[3])
		st.sfx("TimingTick", { Volume = 0.5, Pitch = 1 + 0.12 * i })
	end
	st.wait(0.5)
end

-- a copy of the worn wings with no joints (they would weld it to the avatar), as a Force Field outline at `scale` times
-- the worn size
local function ghost(st, scale)
	local char = lp.Character
	local wings = char and char:FindFirstChild("ConstellationWings")
	if not (wings and wings:IsA("Model")) then
		return nil
	end
	local g = wings:Clone()
	for _, d in g:GetDescendants() do
		if d:IsA("JointInstance") or d:IsA("WeldConstraint") or d:IsA("Constraint") or d:IsA("ParticleEmitter") or d:IsA("Trail") or d:IsA("Beam") or d:IsA("Highlight") then
			d:Destroy()
		elseif d:IsA("BasePart") then
			still(d)
			d.CastShadow = false
			d.Material = Enum.Material.ForceField
			d.Color = Color3.new(1, 1, 1)
		end
	end
	g.Name = "WorkshopGhost"
	g.Parent = workspace
	st.own(g)
	if scale ~= 1 then
		g:ScaleTo(g:GetScale() * scale)
	end
	return g
end

local function fadeOut(model, secs)
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			TweenService:Create(d, TweenInfo.new(secs, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Transparency = 1 }):Play()
		end
	end
end

-- speed lines from behind the shoulders and hips, streaking back `len` studs in 0.3 s
local function speedLines(st, len, color, width)
	local root = lp.Character and lp.Character:FindFirstChild("HumanoidRootPart")
	if not root then
		return
	end
	local base = Instance.new("Part")
	base.Name = "WorkshopLines"
	base.Transparency, base.Size, base.CFrame = 1, Vector3.new(0.2, 0.2, 0.2), root.CFrame
	still(base)
	base.Parent = workspace
	st.own(base)
	for _, at in { Vector3.new(-0.9, 1, 0.5), Vector3.new(0.9, 1, 0.5), Vector3.new(-1.3, -0.3, 0.6), Vector3.new(1.3, -0.3, 0.6) } do
		local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
		a0.Position, a1.Position = at, at + Vector3.new(0, 0, 0.3)
		a0.Parent, a1.Parent = base, base
		local b = Instance.new("Beam")
		b.Attachment0, b.Attachment1 = a0, a1
		b.Width0, b.Width1 = width, 0.04
		b.FaceCamera, b.Segments = true, 1
		b.LightEmission, b.LightInfluence = 1, 0
		b.Color = ColorSequence.new(Color3.new(1, 1, 1), color)
		b.Transparency = NumberSequence.new(0.05, 1)
		b.Parent = base
		TweenService:Create(a1, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = at + Vector3.new(0, 0, len) }):Play()
	end
	task.delay(0.5, function()
		base:Destroy()
	end)
end

-- Glide's clock: 12 lights in a ring round the player, facing the camera; they fill to the old level, then the new one
-- lights white
local function clockRing(st, level, cap)
	local beads = {}
	for k = 1, WorkshopConfig.MaxLevel do
		local a = (k - 1) / WorkshopConfig.MaxLevel * 2 * math.pi
		local b = Instance.new("Part")
		b.Name = "WorkshopClock" .. k
		b.Shape = Enum.PartType.Ball
		b.Size = Vector3.new(0.55, 0.55, 0.55)
		b.Material = Enum.Material.Neon
		b.Color = if k <= cap then Color3.fromRGB(70, 46, 150) else Color3.fromRGB(34, 22, 74)
		b.Transparency = 0.35
		b.CastShadow = false
		still(b)
		b.CFrame = CFrame.new(st.at(math.sin(a) * 2.7, 3.3 + math.cos(a) * 2.7, 1.6)) -- round the player, on the camera's side of the wings
		b.Parent = workspace
		beads[k] = st.own(b)
	end
	for k = 1, level - 1 do
		beads[k].Color, beads[k].Transparency = LOOK.Glide.Color, 0
		if not st.wait(0.025) then
			return
		end
	end
	local b = beads[math.clamp(level, 1, WorkshopConfig.MaxLevel)]
	b.Color, b.Transparency, b.Size = Color3.new(1, 1, 1), 0, Vector3.new(0.95, 0.95, 0.95)
	TweenService:Create(b, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = Vector3.new(0.7, 0.7, 0.7) }):Play()
	st.burst("WorkshopClock", function()
		return FXKit.layers(R.ring(0.4, 3, 0.4), R.twinkles(8))
	end, b.CFrame, LOOK.Glide.Color, 0.6)
end

------------------------------------------------------------------------------------------------ the three beats

local BEATS = {}

BEATS.WingSize = function(st, level)
	local stat = "WingSize"
	local v, cap = WorkshopConfig.Value(stat, level), st.cap
	-- A step up (0-0.35): on the vent, a look back over the shoulder at the wings; close, FOV 38
	st.mark("step")
	st.pose("wsLookBack", 0.25)
	st.wings("idle")
	shot(st, { Focus = st.at(0, 2.8, 0), Yaw = 38, D = 9, H = 1.2, L = 0.4, F = 38, Snap = true })
	st.sfx("Whirl", { Volume = 0.3 }) -- Task 8: WorkshopForge
	if not st.wait(0.35) then
		return
	end
	-- B spread (0.35-0.65): arms out, the wings snap wide open, a feather puff
	st.mark("spread")
	st.pose("wsArmsOut", 0.12)
	st.wings("flare")
	st.burst("WorkshopPuff", function()
		return FXKit.layers(R.smoke(8, 2.2), R.twinkles(10))
	end, CFrame.new(st.at(0, 3.4, 0.9)), Color3.new(1, 1, 1), 0.8)
	st.sfx("WingFlapBig", { Volume = 0.5 })
	if not st.wait(0.3) then
		return
	end
	-- C grow (0.65-1.15): the wings flash and swell past their size while the old size fades as an outline; the camera
	-- opens 38 -> 46; the quill's pip
	st.mark("grow")
	local before = WorkshopConfig.Value(stat, math.min(level - 1, cap)).Scale or 1
	local old = ghost(st, before / (v.Scale or 1))
	if old then
		task.delay(0.4, function()
			fadeOut(old, 0.2)
		end)
	end
	local swell = ghost(st, 1)
	if swell then
		for _, d in swell:GetDescendants() do
			if d:IsA("BasePart") then
				d.Material, d.Color = Enum.Material.Neon, LOOK.WingSize.Color
				d.Transparency = 0.45
			end
		end
		local base = swell:GetScale()
		local n = Instance.new("NumberValue")
		n.Value = 1
		st.own(n)
		n.Changed:Connect(function(x)
			if swell.Parent then
				swell:ScaleTo(base * x)
			end
		end)
		TweenService:Create(n, TweenInfo.new(0.15, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Value = 1.3 }):Play()
		fadeOut(swell, 0.35)
	end
	shot(st, { Focus = st.at(0, 3, 0), Yaw = 38, D = 9, H = 1.2, L = 0.6, F = 46, R = 6 })
	pipFlash(st, stat, level)
	st.sfx("RingChime", { Volume = 0.5 }) -- Task 8: WingGrow
	if not st.wait(0.5) then
		return
	end
	st.wings("hover")
	facts(st, stat, level, {
		{ WorkshopConfig.Shown(stat, level) .. " WINGS", "White", "icon_wings" },
		{ string.format("+%.1f %% STAMINA", v.StaminaPct or 0), "Cash", "icon_stamina" },
	})
end

BEATS.TopSpeed = function(st, level)
	local stat = "TopSpeed"
	-- A set (0-0.35): a crouch with the wings tucked, dust curling in
	st.mark("set")
	st.pose("crouch", 0.2)
	st.wings("charge")
	shot(st, { Focus = st.at(0, 2.2, 0), Yaw = 55, D = 9, H = 1, L = 0.2, F = 38, Snap = true })
	st.burst("WorkshopDust", function()
		return FXKit.layers(R.ring(3.2, 0.8, 0.35, true, 0.5), R.smoke(6, 1.6))
	end, CFrame.new(st.at(0, 0.3, 0)), Color3.fromRGB(235, 225, 205), 0.7)
	st.sfx("Charge", { Volume = 0.4 })
	if not st.wait(0.35) then
		return
	end
	-- B dash (0.35-0.8): a lunge in place, speed lines streak back, FOV 38 -> 50, a shake
	st.mark("dash")
	st.pose("wsLunge", 0.1)
	st.wings("launch")
	speedLines(st, 6, Color3.new(1, 1, 1), 0.22)
	shot(st, { Focus = st.at(0, 2.2, 0), Yaw = 55, D = 9, H = 1, L = 0.2, F = 50, R = 9 })
	st.shake(0.6, 0.3)
	st.sfx("LaunchWhoosh", { Volume = 0.5 })
	if not st.wait(0.45) then
		return
	end
	-- C lines stretch (0.8-1.2): the new lines run past the old ones, in the stat's colour; the quill's pip
	st.mark("stretch")
	st.wings("fly")
	speedLines(st, 11, LOOK.TopSpeed.Color, 0.32)
	pipFlash(st, stat, level)
	st.sfx("DiveWhoosh", { Volume = 0.3, Pitch = 1.3 }) -- Task 8: SpeedRush
	if not st.wait(0.4) then
		return
	end
	st.wings("idle")
	facts(st, stat, level, { { WorkshopConfig.Shown(stat, level) .. " SPEED", "White", "icon_speed" } })
end

BEATS.Glide = function(st, level)
	local stat = "Glide"
	-- A lift (0-0.35): the player floats a stud off the vent, the wings beat slowly
	st.mark("lift")
	st.pose("wsLift", 0.3)
	st.wings("hover")
	shot(st, { Focus = st.at(0, 3.2, 0), Yaw = 30, D = 11, H = 1.4, L = 0.4, F = 38, Snap = true })
	st.sfx("Whirl", { Volume = 0.25, Pitch = 0.8 })
	if not st.wait(0.35) then
		return
	end
	-- B spread flat (0.35-0.7): arms out level
	st.mark("spread")
	st.pose("wsGlide", 0.25)
	st.sfx("WingFlapBig", { Volume = 0.35, Pitch = 0.85 })
	if not st.wait(0.35) then
		return
	end
	-- C shimmer and clock (0.7-1.25): the ring fills to the old level and the new one lights white; the quill's pip
	st.mark("clock")
	shot(st, { Focus = st.at(0, 3.2, 0), Yaw = 12, D = 12, H = 1.2, L = 0.3, F = 44, R = 5 })
	clockRing(st, level, st.cap)
	pipFlash(st, stat, level)
	st.sfx("RingChime", { Volume = 0.45, Pitch = 1.1 })
	if not st.wait(0.4) then
		return
	end
	facts(st, stat, level, { { WorkshopConfig.Shown(stat, level) .. " GLIDE", "White", "icon_timer" } })
end

------------------------------------------------------------------------------------------------ the scene defs

-- Studio QA: a held end frame for a capture (part of the scene, so the watchdog at Seconds + 3 does not cut it)
local function qaHold()
	return math.max(RunService:IsStudio() and tonumber(lp:GetAttribute("QAWorkshopBeatHold")) or 0, 0)
end

local function makeDef(stat)
	local def = { Weight = "Scene", SkipAfter = 0.3, Hold = 0 }
	function def.Seconds(_, full)
		return if full then 2.6 + qaHold() else 0.1
	end
	function def.Reach()
		return 12
	end
	function def.Reopen(data)
		return { Train = data.Train, Return = { Stat = data.Stat, Level = data.Level } }
	end
	-- the scene stands on the vent: the avatar is moved there (and back at the end), the stage faces the way it trains
	function def.Open(st)
		if not st.full then
			return
		end
		local plot = myPlot()
		local char = lp.Character
		local root = char and char:FindFirstChild("HumanoidRootPart")
		if not (WorldConfig.Plots[plot] and root) then
			return
		end
		local spot = WorldConfig.TrainSpot(plot)
		local was = char:GetPivot()
		char:PivotTo(spot.Rotation + Vector3.new(spot.X, root.Position.Y, spot.Z))
		st.own(function()
			if char.Parent and lp.Character == char then
				char:PivotTo(was)
			end
		end)
		local f = Vector3.new(spot.LookVector.X, 0, spot.LookVector.Z).Unit
		st.origin = CFrame.lookAt(spot.Position, spot.Position - f)
		st.yaw0 = math.atan2(f.X, f.Z)
		local worn = char:FindFirstChild("ConstellationWings")
		local span = if worn and worn:IsA("Model") then worn:GetExtentsSize() else Vector3.zero
		st.k = math.clamp(math.max(span.X, span.Y) / 8, 1, 1.6)
		-- the own pen's signs float where the facts read: off for the scene, held off before each frame draws
		-- (WorldBillboards turns them back on when it repaints), then as they were
		local plotModel = workspace:FindFirstChild("Plots") and workspace.Plots:FindFirstChild("Plot_" .. plot)
		local quiet = {}
		for _, g in if plotModel then plotModel:GetDescendants() else {} do
			if g:IsA("BillboardGui") and g.Name == "Sign" then
				quiet[g] = g.Enabled
			end
		end
		local hold = RunService.RenderStepped:Connect(function()
			for g in quiet do
				g.Enabled = false
			end
		end)
		st.own(function()
			hold:Disconnect()
			for g, was in quiet do
				if g.Parent then
					g.Enabled = was
				end
			end
		end)
	end
	function def.Beats(st)
		st.cap = WorkshopConfig.Cap(math.clamp(tonumber(lp:GetAttribute("EquippedWingTier")) or 1, 1, #WingsConfig.List))
		BEATS[stat](st, math.clamp(tonumber(st.data.Level) or 1, 1, WorkshopConfig.MaxLevel))
		while qaHold() > 0 and st.wait(0.1) do -- QA: held until the attribute is cleared; the watchdog caps it
		end
	end
	function def.Brief() end -- the window never left: it plays the buy itself (WorkshopScreen's Resume)
	return def
end
local DEFS = { WingSize = makeDef("WingSize"), TopSpeed = makeDef("TopSpeed"), Glide = makeDef("Glide") }

------------------------------------------------------------------------------------------------ API

-- may this buy play at the station? The brief form's rules (Reduced Motion, AutoTest, the same stat within 25 s), read
-- before the window slides away, and the player at their own station in the hub
function WorkshopBeat.Allowed(stat)
	local st = Kit.State()
	if not (cine and KIND[stat] and st) or (UITheme.Motion and UITheme.Motion.reduced) then
		return false
	end
	if (type(st.Settings) == "table" and st.Settings.ReducedMotion == true) or st.FlightState ~= "Hub" or st.CineBusy then
		return false
	end
	local at = lp:GetAttribute("AutoTest")
	if (type(at) == "string" and at ~= "") or lp:GetAttribute("Training") == true then
		return false
	end
	local spot = Kit.trainSpot()
	if not spot or not Kit.near(spot) then
		return false
	end
	local fresh = RunService:IsStudio() and lp:GetAttribute("QACineFresh") == true
	return fresh or os.clock() - (lastBeat[stat] or -100) >= REPEAT
end

-- asks Cinematics for the beat; false = refused (the window plays the buy itself). The first level of a stat plays
-- whole; later ones end at a tap.
function WorkshopBeat.Play(stat, level, w, train)
	if not (cine and DEFS[stat]) then
		return false
	end
	DEFS[stat].SkipAfter = if level <= 1 then 99 else 0.3
	waiting = w
	local ok = cine.Request(KIND[stat], { Stat = stat, Level = level, Train = train == true }, { Ttl = 1.2 })
	if not ok then
		waiting = nil
	end
	return ok == true
end

function WorkshopBeat.Install(c)
	if cine then
		return
	end
	cine = c
	registerPoses()
	for stat, kind in KIND do
		c.Register(kind, DEFS[stat])
	end
	c.Finished:Connect(function(kind)
		local stat = STAT_OF[kind]
		if not stat then
			return
		end
		lastBeat[stat] = os.clock()
		local w = waiting
		waiting = nil
		if w and w.Alive() then
			w.Resume() -- the brief form or a dropped request: the window never closed
		end
		-- else the scene closed the window and Cinematics opens it again with Return (def.Reopen)
	end)
	-- the stands: at once for the own levels (the beat shows the new pip), every 2 s for everybody else
	for _, a in { "Workshop", "EquippedWingTier", "AssignedPlotIndex" } do
		lp:GetAttributeChangedSignal(a):Connect(syncStands)
	end
	task.spawn(function()
		while true do
			syncStands()
			task.wait(2)
		end
	end)
	-- Studio QA seam (the MCP thread cannot send input): a new QAWorkshopBeatTap value taps like the tap catcher, and
	-- Cinematics still applies SkipAfter
	if RunService:IsStudio() then
		lp:GetAttributeChangedSignal("QAWorkshopBeatTap"):Connect(function()
			local ok, ui = pcall(require, script.Parent.Parent:WaitForChild("UI"):WaitForChild("RevealUI"))
			if ok and ui and ui.SkipPressed then
				ui.SkipPressed:Fire()
			end
		end)
	end
end

WorkshopBeat.PipLocal = pipLocal -- QA: tools compare it with the quill mesh

return WorkshopBeat
