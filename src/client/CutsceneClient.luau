--!strict
-- CutsceneClient (S2, Wave 1; Day 3 aerial rewrite): the post-flight reveal. FlightClient plays the 0.45 s stall
-- at stamina 0 and calls PlayReveal(payload, landingCFrame) with the buffered PetDropReveal payload; the player then
-- free-falls in open sky and the rolled pets rescue them (docs/DAY3_CUTSCENE_SPEC.md; beats in play() below).
-- Day 4: the rarest pet's catch is built up by a rarity ladder (a guardian star climbs Common -> the pet's rarity one
-- rung at a time; the sky turns gold, stormy or void when it reaches the top tiers) and followed by a held hero moment
-- (wide on the burst, push in, orbit; PetVFX keeps its backdrop up for the hold). Lengths: LADDER_* and HERO_HOLD.
-- Rarest last. SKIP only when every pet is already in the index. Milestone card (sections 2-6, first time, 2.5 s,
-- never skipped) -> aerial hover summary left of the card -> ContinuePressed (AutoSkip / AutoTest continue by
-- themselves) -> HubAction("ReturnToHub") -> cleanup -> FlightState "Hub" -> RevealFinished. Token-guarded; every
-- wait has a timeout. Letterbox bars in and HUD hidden for the whole reveal. Exposure never drops more than 0.35.
-- ReducedMotion: no camera roll, shake or FOV change (CameraController), no lightning, slower FX (RevealStage).
-- landingCFrame: position = the stall point in the sky, LookVector = flight direction (-Z); the camera sits on the
-- +Z side, so the pets gather on +Z of the hovering player.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local GuiService = game:GetService("GuiService")
local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")

local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local PetsConfig = require(Config:WaitForChild("PetsConfig", 10) :: ModuleScript) :: any
local FlightFolder = (script.Parent :: Instance):WaitForChild("Flight", 10) :: Instance
local LightingFx = require(FlightFolder:WaitForChild("LightingFx", 10) :: ModuleScript) :: any
local PetsFolder = (script.Parent :: Instance):WaitForChild("Pets", 10)
local stageMs = if PetsFolder then PetsFolder:FindFirstChild("RevealStage") else nil
local RevealStage: any = nil
if stageMs and stageMs:IsA("ModuleScript") then
	local okStage, mod = pcall(require, stageMs)
	if okStage then
		RevealStage = mod
	else
		warn("[CutsceneClient] RevealStage failed to load: " .. tostring(mod))
	end
end

local M = {}

export type Payload = {
	FinalS: number,
	ZoneId: number,
	RolledPets: { any },
	NewIndexIds: { any },
	Breakthrough: any,
	Rewards: any,
}

local SUMMARY_AUTO_SECONDS = 1.2 -- AutoSkip / AutoTest: continue after the summary has shown this long
local FALLBACK_AUTO_SECONDS = 2.5
local CONTINUE_CAP = 30 -- never wait forever for a tap (the server auto-returns well before this)
-- slow drift of the hover summary camera (rad/s): at 0.06 it turned about 70 degrees in a 20 s wait for a tap, and the
-- escort pets swung in front of the hero mount
local SUMMARY_ORBIT = 0.02
local HUB_WAIT = 3
-- moonlit ambients for the Mythic and Secret falls (Exposure never drops more than 0.35: Day 2 brief, never -1.2)
local MOONLIT, MOONLIT_OUT = Color3.fromRGB(150, 140, 200), Color3.fromRGB(180, 170, 230)
local MILESTONE_SECONDS = 2.5
-- Day 4 reveal lengths (PetsConfig.Rarities[r].RevealSeconds and FlightServer.revealSeconds follow these; measure with
-- tools/reveal_time.py). Ladder: settle, then one rung per rarity rank (gap grows a little per rung), the next gem's
-- flicker, the lock. Hero hold per rank: how long the caught pet is shown before the summary.
local RANKS = { "Common", "Uncommon", "Rare", "Epic", "Legendary", "Mythic", "Secret" }
local LADDER_SETTLE, LADDER_GAP, LADDER_GAP_STEP, LADDER_TRY, LADDER_LOCK = 0.45, 0.36, 0.03, 0.55, 0.35
local HERO_HOLD = { 2.2, 2.3, 2.6, 3.0, 3.8, 4.4, 5.2 }
local HERO_ORBIT = { 0.3, 0.35, 0.6, 0.9, math.pi, 2 * math.pi, 2 * math.pi } -- radians turned during the hold
local MOUNT_MIN_SPAN = 5 -- studs: a smaller Normal-size mount is scaled up to this under the rider (PetVisualController)
-- Day 6: the least height of the mount's back over its feet, by rarity rank (studs at Normal size; PetVisualController
-- scales a lower mount up to it, at most 2x). A real animal is slimmer than the mascot it replaced, and a rider
-- standing on a pet of their own size covered half of it; the rarer the pet, the mightier its mount.
local MOUNT_MIN_SEAT = { 3.4, 3.4, 3.8, 3.8, 4.4, 5.0, 5.6 }
local WHITE_RING = Color3.fromRGB(235, 245, 255)
local GOLD_RING = Color3.fromRGB(255, 205, 90)
-- Day 4: the top tiers grade the whole picture when the ladder reaches them (a client ColorCorrectionEffect that only
-- exists during a reveal): gold hour for Legendary, violet night for Mythic, a colder void for Secret
local GRADE: { [string]: { [string]: any } } = {
	GoldBeam = { TintColor = Color3.fromRGB(255, 232, 190), Saturation = 0.12, Contrast = 0.06, Brightness = 0.02 },
	DarkOrbit = { TintColor = Color3.fromRGB(214, 196, 255), Saturation = 0.05, Contrast = 0.14, Brightness = -0.03 },
	Blackout = { TintColor = Color3.fromRGB(196, 190, 255), Saturation = -0.12, Contrast = 0.2, Brightness = -0.05 },
}
local GRADE_OFF = { TintColor = Color3.new(1, 1, 1), Saturation = 0, Contrast = 0, Brightness = 0 }
local gradeFx: ColorCorrectionEffect? = nil
local function grade(look: { [string]: any }?, seconds: number)
	local fx = gradeFx
	if not fx or not fx.Parent then
		if not look then
			return
		end
		local n = Instance.new("ColorCorrectionEffect")
		n.Name = "RevealGrade"
		n.Parent = Lighting
		gradeFx = n
		fx = n
	end
	local tw = TweenService:Create(fx :: ColorCorrectionEffect, TweenInfo.new(math.max(seconds, 0.01), Enum.EasingStyle.Sine, Enum.EasingDirection.Out), look or GRADE_OFF)
	tw:Play()
	if not look then
		local mine = fx
		task.delay(seconds + 0.1, function()
			if gradeFx == mine then
				gradeFx = nil
			end
			mine:Destroy()
		end)
	end
end

local ctx: any = nil
local State: any = nil
local revealUI: any = nil
local hubAction: any = nil
local cutsceneToken = 0
local fallbackGui: ScreenGui? = nil
local fallbackLabel: TextLabel? = nil

local function localPlayer(): Player
	return Players.LocalPlayer
end

local function autoContinue(): boolean
	local at = localPlayer():GetAttribute("AutoTest")
	return State.Settings.AutoSkip == true or (type(at) == "string" and at ~= "")
end

local function rarityOf(pet: any): any
	return PetsConfig.Rarities[if type(pet) == "table" then pet.Rarity else "Common"] or PetsConfig.Rarities.Common
end

-- waits up to `seconds`; returns false when this reveal was superseded. `stop` ends the wait early.
local function sleep(token: number, seconds: number, stop: (() -> boolean)?): boolean
	local deadline = os.clock() + seconds
	while os.clock() < deadline do
		if cutsceneToken ~= token then
			return false
		end
		if stop and stop() then
			return true
		end
		task.wait(math.min(0.05, deadline - os.clock()))
	end
	return cutsceneToken == token
end

local function camera(): any
	return if ctx then ctx.Get("CameraController") else nil
end

local function shot(focus: Vector3, distance: number, height: number, lookHeight: number, fov: number, orbit: number?, rate: number?, snap: boolean?, side: number?)
	local cam = camera()
	if cam and type(cam.SetCutsceneShot) == "function" then
		cam.SetCutsceneShot({ Focus = focus, Yaw = 0, Distance = distance, Height = height, LookHeight = lookHeight, Fov = fov, OrbitSpeed = orbit, Rate = rate, Snap = snap, Side = side })
	end
end

-- the space above the rarity card (RevealUI.CardTop: about 0.8 of the screen on PC, 0.68 on a phone), below the
-- letterbox bar (RevealUI BAR_H 0.09): top and bottom as fractions of the screen height
local function cardBand(): (number, number)
	local ok, cardTop = pcall(function(): number?
		return if revealUI and type(revealUI.CardTop) == "function" then revealUI.CardTop() else nil
	end)
	return 0.13, math.clamp((if ok and type(cardTop) == "number" then cardTop else 0.8) - 0.02, 0.5, 0.9)
end

local function fallbackText(text: string, color: Color3?)
	local l = fallbackLabel
	if not l then
		local pg = localPlayer():FindFirstChildOfClass("PlayerGui")
		if not pg then
			return
		end
		local g = Instance.new("ScreenGui")
		g.Name = "RevealFallback"
		g.ResetOnSpawn = false
		g.DisplayOrder = 20
		g.ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets
		local nl = Instance.new("TextLabel")
		nl.AnchorPoint = Vector2.new(0.5, 0.5)
		nl.Position = UDim2.fromScale(0.5, 0.78)
		nl.Size = UDim2.fromScale(0.7, 0.12)
		nl.BackgroundTransparency = 1
		nl.Font = Enum.Font.FredokaOne
		nl.TextScaled = true
		local s = Instance.new("UIStroke")
		s.Thickness = 3
		s.Color = Color3.new(0, 0, 0)
		s.LineJoinMode = Enum.LineJoinMode.Round
		s.Parent = nl
		nl.Parent = g
		g.Parent = pg
		fallbackGui = g
		fallbackLabel = nl
		l = nl
	end
	local lbl = l :: TextLabel
	lbl.Text = text
	lbl.TextColor3 = color or Color3.new(1, 1, 1)
	lbl.Visible = true
end

local function uiCall(fnName: string, ...: any)
	local ui = revealUI
	if ui and type(ui[fnName]) == "function" then
		local ok, err = pcall(ui[fnName], ...)
		if not ok then
			warn("[CutsceneClient] RevealUI." .. fnName .. " failed: " .. tostring(err))
		end
	end
end

-- the HUD hides under the letterbox bars for the whole reveal
local function setHud(on: boolean)
	local hc = if ctx then ctx.Get("HUDController") else nil
	local g = if hc and type(hc.Gui) == "function" then hc.Gui() else nil
	if g and g:IsA("ScreenGui") then
		g.Enabled = on
	end
	-- the thumbstick and jump button drew over the mount and the summary on phones; nothing moves during a reveal
	GuiService.TouchControlsEnabled = on
	uiCall("SetBars", not on)
end

local function petName(pet: any): string
	local def = PetsConfig.Get(tostring(pet.SpeciesId))
	return if def then def.Name else tostring(pet.SpeciesId)
end

local function cleanup(landingCF: CFrame)
	grade(nil, 0)
	if type(LightingFx.SuspendClockHold) == "function" then
		LightingFx.SuspendClockHold(false, 0)
	end
	local pvc = if ctx then ctx.Get("PetVisualController") else nil
	if pvc and type(pvc.SpawnRevealPets) == "function" then
		pcall(pvc.SpawnRevealPets, {}, landingCF) -- an empty list clears the reveal pets and their VFX
	end
	if RevealStage then
		RevealStage.Hide()
	end
	uiCall("Hide")
	setHud(true)
	if fallbackLabel then
		fallbackLabel.Visible = false
	end
	State.Signals.Duck:Fire(false)
	local cam = camera()
	if cam and type(cam.SetMode) == "function" then
		cam.SetMode("Default")
	end
end

-- Day 3 Icarus freefall -> Saved by Pets (docs/DAY3_CUTSCENE_SPEC.md). FlightClient already played Beat 0 (the 0.45 s
-- stall) and holds the character; this drives it through the fall in open sky with FlightClient.SetHold every frame
-- (or the root directly for the Studio QAReveal seam), recycles the RevealStage aerial FX past it, and stages the
-- rescue by rarity: Tier A (Common-Epic) brisk plunge + swoop catch, Legendary golden plunge + slow-mo + gold beam,
-- Mythic moonlit storm + two rune near-misses + arcane catch, Secret void plunge + fissures + time-freeze orb + nova.
-- Lower-rarity pets of a multi-pet run intercept first (0.55 s each) and fall in formation; the rarest catches last.
-- Day 3 beat lengths from stamina 0 (stall 0.45 s included) were Pop 2.4, GoldBeam 4.4, DarkOrbit 6.4, Blackout 8.8,
-- plus 0.55 s per extra pet; Day 4's ladder and hero hold make them about 4.7 (Common) to 13.6 s (Secret), see
-- PetsConfig RevealSeconds. FlightServer.revealSeconds keeps the server auto-return in step with these.
local FALL_V = 30 -- real studs/s the player drops at full fall speed
local VIRTUAL_V = 85 -- the fall speed the passing clouds and speedlines show
local HERO_SWOOP = 0.9 -- Day 5: seconds the rarest pet takes to swoop in under the rider before the catch
local ESCORT_SWOOP = 0.62 -- seconds an escort pet takes to swoop in beside the falling rider
local HERO_YAW = 0.35 -- the hero shot's camera side (heroShot); the catch light rig is aimed from there
local HERO_DIR = Vector3.new(math.sin(HERO_YAW), 0, math.cos(HERO_YAW)) -- from the catch toward the hero camera
-- rider and mount turn 3/4 to the hero camera (toward the summary card): seen head-on, a long low mount (Galaxy Shark)
-- hid under the rider's feet
local HERO_LOOK = Vector3.new(math.sin(HERO_YAW + 0.8), 0, math.cos(HERO_YAW + 0.8))
local FALL_TEASER = { GoldBeam = "A golden radiance breaks the clouds...", DarkOrbit = "Something ancient answers the fall...", Blackout = "The constellations shatter..." }

type Fall = {
	pos: Vector3, v: number, target: number, vref: number, scale: number, tumble: number, caught: boolean, hover: Vector3?,
	-- sw (Day 5): a pet that is still flying in: t / dur seconds, from p0 over the control point p1 (offsets from pos)
	pets: { { model: Model, off: Vector3, goal: Vector3?, look: Vector3, sw: { t: number, dur: number, p0: Vector3, p1: Vector3, side: number, even: boolean }? } }, upright: number, conn: RBXScriptConnection?,
	direct: boolean,
}

local function rootOf(): BasePart?
	local c = localPlayer().Character
	local r = c and c:FindFirstChild("HumanoidRootPart")
	return if r and r:IsA("BasePart") then r else nil
end

local function flightModule(): any
	return if ctx then ctx.Get("FlightClient") else nil
end

-- the falling player's pose: back-first tumble (35 degrees back at the stall, then about 110 with a wobble and a slow
-- spin); once caught it eases upright facing the camera side (+Z)
local function fallCF(f: Fall): CFrame
	local pitch = math.rad(35 + 75 * math.min(1, f.tumble / 0.6)) + math.rad(10) * math.sin(f.tumble * 3.1)
	local tumbling = CFrame.new(f.pos) * CFrame.Angles(0, math.pi + f.tumble * 0.6, 0) * CFrame.Angles(pitch, 0, math.rad(8) * math.sin(f.tumble * 2.3))
	if f.upright <= 0 then
		return tumbling
	end
	local up = CFrame.lookAt(f.pos, f.pos + HERO_LOOK)
	return tumbling:Lerp(up, math.min(1, f.upright))
end

local function startFall(token: number, at: Vector3, tier: string, direct: boolean): Fall
	local f: Fall = { pos = at, v = 8, target = FALL_V, vref = FALL_V, scale = 1, tumble = 0, caught = false, hover = nil, pets = {}, upright = 0, direct = direct }
	local reducedOn = State.Settings.ReducedMotion == true
	if RevealStage then
		RevealStage.Begin(tier, reducedOn)
		if type(RevealStage.WatchOccluders) == "function" then
			RevealStage.WatchOccluders(function(): Vector3
				return f.pos
			end, if ctx and ctx.PerfStats then ctx.PerfStats.Wrap else nil)
		end
	end
	local fc = flightModule()
	if direct then
		local h = localPlayer().Character and localPlayer().Character:FindFirstChildOfClass("Humanoid")
		if h then
			h.PlatformStand = true
		end
	end
	-- counted in the client script budget (PerfStats) like every other per-frame loop
	local wrap = if ctx and ctx.PerfStats then ctx.PerfStats.Wrap else function(_: string, fn: any): any
		return fn
	end
	f.conn = RunService.RenderStepped:Connect(wrap("Cutscene", function(dt: number)
		if cutsceneToken ~= token then
			return
		end
		local sdt = math.min(dt, 0.1) * f.scale
		if not f.caught then
			f.v += (f.target - f.v) * (1 - math.exp(-4 * sdt))
			f.pos -= Vector3.yAxis * f.v * sdt
			f.tumble += sdt
		elseif f.hover then
			f.pos = f.pos:Lerp(f.hover, 1 - math.exp(-5 * dt))
			f.upright = math.min(1, f.upright + dt * 2.2)
		end
		local cf = fallCF(f)
		if f.direct then
			local r = rootOf()
			if r then
				r.CFrame = cf
				r.AssemblyLinearVelocity = Vector3.zero
			end
		elseif fc and type(fc.SetHold) == "function" then
			fc.SetHold(cf)
		end
		local pvc = if ctx then ctx.Get("PetVisualController") else nil
		if pvc then
			for _, p in f.pets do
				local sw = p.sw
				if sw then
					-- Day 5 swoop: the pet dives in along a curve (fast at first, braking into its place), nose along
					-- the path and banked into the turn; it levels out to its resting look over the last third
					sw.t += dt
					local u = math.min(1, sw.t / sw.dur)
					-- even: a steady pace with soft ends (the hero's long sweep past the lens stays readable all the way)
					local e = if sw.even then u * u * (3 - 2 * u) else 1 - (1 - u) ^ 3
					local q = sw.p0:Lerp(sw.p1, e):Lerp(sw.p1:Lerp(p.off, e), e)
					local tan = (sw.p1 - sw.p0):Lerp(p.off - sw.p1, e)
					local dir = if tan.Magnitude > 0.01 then tan.Unit else p.look
					local fwd = dir:Lerp(p.look, math.clamp((u - 0.62) / 0.38, 0, 1))
					fwd = if fwd.Magnitude > 0.01 then fwd.Unit else p.look
					if p.model.Parent then
						local at2 = f.pos + q
						pvc.MoveRevealPet(p.model, CFrame.lookAt(at2, at2 + fwd) * CFrame.Angles(0, 0, math.rad(40) * math.sin(math.pi * u) * sw.side), true)
					end
					if u >= 1 then
						p.sw = nil
					end
				else
					if p.goal then
						p.off = p.off:Lerp(p.goal, 1 - math.exp(-3.5 * dt))
					end
					if p.model.Parent then
						local at2 = f.pos + p.off
						pvc.MoveRevealPet(p.model, CFrame.lookAt(at2, at2 + p.look), true)
					end
				end
			end
		end
		if RevealStage then
			-- the passing clouds and speedlines show the fall at full speed whatever the real drop is (f.vref: the long
			-- ladder falls slower so the player never reaches the valley floor)
			RevealStage.Step(dt, f.pos, if f.caught then 0 else VIRTUAL_V * f.scale * math.clamp(f.v / f.vref, 0, 1.6))
		end
	end))
	return f
end

local function stopFall(f: Fall?)
	if f and f.conn then
		f.conn:Disconnect()
		f.conn = nil
	end
	if RevealStage then
		RevealStage.End()
	end
end

-- the freefall chase: below and ahead of the falling player, looking up (FOV 74, a 4 degree dutch tilt)
local function fallShot(f: Fall, distance: number, height: number, fov: number, roll: number, rate: number?)
	local cam = camera()
	if cam and type(cam.SetCutsceneShot) == "function" then
		local k = rate or 7
		cam.SetCutsceneShot({ Focus = f.pos, Track = function(): Vector3
			-- lead by the eased lag (speed / rate): the camera otherwise trailed about 4 studs above the 30 studs/s drop,
			-- so the avatar sank to the bottom of the frame and under the pet card instead of sitting centred
			return if f.caught then f.pos else f.pos - Vector3.yAxis * (f.v * f.scale / k)
		end, Yaw = math.pi, Distance = distance, Height = height, LookHeight = 0, Fov = fov, Rate = k, Roll = math.rad(roll) })
	end
end

local function lightFor(snap: any, tier: string): { [string]: any }?
	local e = snap.ExposureCompensation or 0
	if tier == "GoldBeam" then
		return { ExposureCompensation = e - 0.15, Ambient = Color3.fromRGB(210, 176, 128), OutdoorAmbient = Color3.fromRGB(235, 200, 150), ClockTime = 17.4 }
	elseif tier == "DarkOrbit" then
		return { ExposureCompensation = e - 0.3, Ambient = MOONLIT, OutdoorAmbient = MOONLIT_OUT, ClockTime = 0, Brightness = (snap.Brightness or 2) * 0.6 }
	elseif tier == "Blackout" then
		return { ExposureCompensation = e - 0.35, Ambient = MOONLIT, OutdoorAmbient = MOONLIT_OUT, ClockTime = 0, Brightness = (snap.Brightness or 2) * 0.45 }
	end
	return nil
end

-- size of a pet at its final reveal scale (built at that scale before the pop shrinks it)
local function petExt(model: Model): Vector3
	local _, sz = model:GetBoundingBox()
	local final, cur = tonumber(model:GetAttribute("RevealScale")), model:GetScale()
	return sz * (if final and cur > 0 then final / cur else 1)
end

-- height over its pivot at which a rider stands on a pet, at the final reveal scale. Day 6: the pet's measured seat
-- (SeatY, the top of its back or, for an upright creature, of its head; tools/art/pet_seats.py). A real animal's box
-- top is its wing tips, halo or crown, and the rider stood in the air there. Pets without a seat keep the box top.
local function petTop(model: Model): number
	local final, cur = tonumber(model:GetAttribute("RevealScale")), model:GetScale()
	local seat = tonumber(model:GetAttribute("SeatY"))
	if seat then
		return seat * (if final then final else cur)
	end
	local cf, sz = model:GetBoundingBox()
	local k = if final and cur > 0 then final / cur else 1
	return (cf.Position.Y + sz.Y / 2 - model:GetPivot().Position.Y) * k
end

local function play(token: number, payload: Payload, landingCF: CFrame, direct: boolean?)
	local Signals = State.Signals
	State.SetFlightState("Revealing")
	-- Studio-only QA seam (tools/reveal_time.py): beat times in seconds since the reveal started, in QARevealMarks
	local marks, markT0 = {}, os.clock()
	local function mark(name: string)
		if RunService:IsStudio() then
			table.insert(marks, string.format("%s=%.2f", name, os.clock() - markT0))
			localPlayer():SetAttribute("QARevealMarks", table.concat(marks, " "))
		end
	end
	mark("start")
	local rolled = if type(payload.RolledPets) == "table" then payload.RolledPets else {}
	local newIds = if type(payload.NewIndexIds) == "table" then payload.NewIndexIds else {}
	Signals.RevealStarted:Fire({
		finalS = payload.FinalS,
		zoneId = payload.ZoneId,
		rolledPets = rolled,
		newIndexIds = newIds,
		breakthroughReward = payload.Breakthrough,
	})
	-- rarest last
	local pets: { any } = {}
	for _, p in rolled do
		if type(p) == "table" and type(p.SpeciesId) == "string" then
			table.insert(pets, p)
		end
	end
	table.sort(pets, function(a: any, b: any): boolean
		return rarityOf(a).Tier < rarityOf(b).Tier
	end)
	local n = #pets
	local top = if n > 0 then rarityOf(pets[n]) else nil
	local tier = if top then top.Reveal else "Pop"
	local reducedOn = State.Settings.ReducedMotion == true
	local cam = camera()
	if cam and type(cam.SetMode) == "function" then
		cam.SetMode("Cutscene")
	end
	setHud(false)
	State.FallCaught = false
	State.FallHover = false
	local pvc0 = if ctx then ctx.Get("PetVisualController") else nil
	if pvc0 and type(pvc0.SpawnRevealPets) == "function" then
		pcall(pvc0.SpawnRevealPets, {}, landingCF) -- clears the last reveal and restarts its clock
	end
	local homeCF = if direct then (function(): CFrame?
		local r = rootOf()
		return if r then r.CFrame else nil
	end)() else nil
	-- the fall starts neutral whatever was rolled: the tier's sky and clouds arrive when the ladder reaches it (worldShift)
	local f = startFall(token, landingCF.Position, "Pop", direct == true)
	fallShot(f, 15, -8, 74, 4)
	State.PlaySfx("DiveWhoosh")
	local snap = LightingFx.Capture()

	local pvc = if ctx then ctx.Get("PetVisualController") else nil
	local allKnown = n > 0
	for _, p in pets do
		if p.IsNew ~= false then
			allKnown = false
		end
	end
	local skipped = false
	local conns: { any } = {}
	if revealUI and revealUI.SkipPressed then
		table.insert(conns, revealUI.SkipPressed:Connect(function()
			skipped = true
		end))
	end
	uiCall("SetSkipVisible", allKnown)
	local function wait(seconds: number): boolean
		if skipped then
			return cutsceneToken == token
		end
		return sleep(token, seconds, function(): boolean
			return skipped
		end)
	end
	local function toCam(): Vector3
		local c = workspace.CurrentCamera
		local d = if c then c.CFrame.Position - f.pos else Vector3.zAxis
		d = Vector3.new(d.X, 0, d.Z)
		return if d.Magnitude > 0.01 then d.Unit else Vector3.zAxis
	end
	-- Day 5 swoop start (an offset from the fall position): a point just outside a corner of the frame on `side`, so
	-- the pet enters the picture already flying. depth = studs in front of the camera; up = 1 a top corner, -1 a
	-- bottom corner. A near bottom corner (depth 8) sends the pet past the lens, big at first; a far top corner
	-- (depth 46) is a long dive in from the sky.
	local function swoopStart(side: number, depth: number, up: number): Vector3
		local c = workspace.CurrentCamera
		if not c then
			return Vector3.new(side * 40, 28 * up, 14)
		end
		local vp = c.ViewportSize
		local halfH = depth * math.tan(math.rad(c.FieldOfView) / 2)
		local halfW = halfH * (if vp.Y > 0 then vp.X / vp.Y else 16 / 9)
		local cf = c.CFrame
		return cf.Position + cf.LookVector * depth + cf.RightVector * side * halfW * 1.15 + cf.UpVector * up * halfH * 0.9 - f.pos
	end
	-- sw = { Side, Dur, From (offset), Ctrl (control point, from `off`) }: the pet swoops in to `off`
	-- (PetVisualController opts.Swoop grows it on the way)
	local function spawnPet(pet: any, off: Vector3, delay: number, opts: any?, sw: any?): Model?
		if not (pvc and type(pvc.SpawnAerialPet) == "function") then
			return nil
		end
		local p0 = if sw then sw.From else off
		local at = f.pos + p0
		if sw then
			opts = opts or {}
			opts.Swoop = sw.Dur
		end
		local ok, m = pcall(pvc.SpawnAerialPet, pet, CFrame.lookAt(at, at + Vector3.zAxis), delay, opts)
		if ok and m then
			table.insert(f.pets, { model = m, off = off, goal = nil, look = Vector3.zAxis,
				sw = if sw then { t = 0, dur = sw.Dur, p0 = p0, p1 = off + sw.Ctrl, side = sw.Side, even = sw.Even == true } else nil })
			return m
		end
		return nil
	end
	-- crescent slot k of n beside the player, toward the camera side (+Z), sized by the pet
	local function slot(k: number, ext: Vector3): Vector3
		local side = if k % 2 == 1 then 1 else -1
		local rank = math.ceil(k / 2)
		return Vector3.new(side * (3 + ext.X * 0.5 + (rank - 1) * 4.5), -2.2 - ext.Y * 0.35, 3 + ext.Z * 0.5 - (rank - 1) * 1.5)
	end

	-- lower-rarity intercepts first: a comet from below, the pet flares out beside the player and falls in formation
	for i = 1, n - 1 do
		local pet = pets[i]
		if not wait(0.25) then
			return stopFall(f)
		end
		local col = rarityOf(pet).Color
		-- the fall camera sits on the -Z side (fallShot Yaw = pi): intercepts happen on that side, clear of the wings
		local preview = Vector3.new(if i % 2 == 1 then 6 else -6, -3, -3)
		-- Day 5: the pet itself swoops in (ESCORT_SWOOP s) instead of a comet that turned into it: it comes up past
		-- the lens from a bottom corner, swings out over its place and drops into it. The card and the sound come 0.3 s
		-- into the flight (0.25 + 0.3 = the 0.55 s the server times); the ring pops where and when the pet arrives.
		local swoop = RevealStage ~= nil and not skipped and not reducedOn
		local side = if i % 2 == 1 then 1 else -1
		local m = spawnPet(pet, preview, 0, nil, if swoop then { Side = side, Dur = ESCORT_SWOOP, From = swoopStart(side, 8, -1), Ctrl = Vector3.new(side * 9, 11, 3) } else nil)
		if swoop then
			State.PlaySfx("DiveWhoosh")
			if not wait(0.3) then
				return stopFall(f)
			end
		end
		uiCall("ShowPet", pet, i, n)
		mark("pet" .. i)
		State.PlaySfx("RevealPop")
		if RevealStage then
			task.delay(if swoop then ESCORT_SWOOP - 0.3 else 0, function()
				if cutsceneToken == token and RevealStage then
					RevealStage.Shockwave(f.pos + preview, col:Lerp(WHITE_RING, 0.5), 12, 0.45)
				end
			end)
		end
		f.scale = 0.7
		task.delay(0.3, function()
			if cutsceneToken == token and f.scale == 0.7 then
				f.scale = 1
			end
		end)
		if m then
			local pf = f.pets[#f.pets]
			local g = slot(i, petExt(m))
			pf.goal = Vector3.new(g.X, g.Y, -g.Z) -- in formation on the fall camera's side; the summary re-seats them
		end
	end

	local hero: Model? = nil
	local heroPet = if n > 0 then pets[n] else nil
	local heroExt = Vector3.new(5, 5, 5)
	local heroSeat = 5 -- Day 6: the height of the hero's back over its feet (petTop); its box may rise well above that
	-- the rarest pet catches the player on its back: it rides under the feet for the rest of the reveal
	-- vfxHold: seconds from the catch to the end of the hero moment (PetVFX keeps the hero backdrop up that long)
	local function catchHero(fromAbove: boolean, color: Color3, ringColor: Color3, vfxHold: number?)
		if not heroPet then
			return
		end
		-- Day 5: the hero pet itself swoops in for the catch (HERO_SWOOP seconds): in from far off one edge of the
		-- frame, a wide sweep past the lens on that side (big for a moment), then under the rider and up under the
		-- feet. The guardian star goes out as the pet appears. With Reduced Motion or a skipped reveal the pet appears
		-- under the feet as before.
		local swoop = RevealStage ~= nil and not skipped and not reducedOn
		if RevealStage and not skipped and type(RevealStage.StarEnd) == "function" then
			RevealStage.StarEnd()
		end
		-- the escorts rise to flank the rider's shoulders: the hero camera orbits up to 360 degrees, and on the fall
		-- camera's side they passed between it and the rider (the summary re-seats them in the crescent)
		for i, p in f.pets do
			local ext = petExt(p.model)
			local side = if i % 2 == 1 then 1 else -1
			p.goal = Vector3.new(side * (3.5 + ext.X * 0.5 + (math.ceil(i / 2) - 1) * 4), 3.5 + ext.Y * 0.5, 0)
		end
		local side = if fromAbove then -1 else 1
		hero = spawnPet(heroPet, Vector3.new(0, -6, 0), 0,
			{ Hold = vfxHold, View = HERO_DIR, MinSpan = MOUNT_MIN_SPAN, MinSeat = MOUNT_MIN_SEAT[table.find(RANKS, heroPet.Rarity) or 1] },
			if swoop then { Side = side, Dur = HERO_SWOOP, Even = true, From = swoopStart(side, 44, 0.15), Ctrl = Vector3.new(side * 11, -9, -9) } else nil)
		if swoop then
			-- the fall slows to a crawl while the pet dives under the rider, so the catch lands where the swoop ends
			State.PlaySfx("DiveWhoosh")
			local was = f.scale
			f.scale = 0.3
			local alive = wait(HERO_SWOOP - 0.04)
			f.scale = was
			if not alive then
				return
			end
		end
		f.caught = true
		State.FallCaught = true
		f.hover = f.pos + Vector3.new(0, 3, 0)
		uiCall("ShowPet", heroPet, n, n)
		uiCall("Flash", color, 0.12 + 0.025 * (if top then top.Tier else 1))
		mark("catch")
		if hero then
			heroExt = petExt(hero)
			heroSeat = petTop(hero)
			f.pets[#f.pets].off = Vector3.new(0, -3 - petTop(hero) * 0.92, 0) -- the feet sink a little into its back
			f.pets[#f.pets].look = HERO_LOOK
			-- the escorts stay over the mount's highest point: a big mount's wings rise past the rider's shoulders
			local mountHigh = -3 - heroSeat * 0.92 + heroExt.Y
			for i = 1, #f.pets - 1 do
				local g = f.pets[i].goal
				if g and g.Y < mountHigh + 0.5 then
					f.pets[i].goal = Vector3.new(g.X, mountHigh + 0.5, g.Z)
				end
			end
		end
		if RevealStage then
			RevealStage.Shockwave(f.pos - Vector3.new(0, 3, 0), ringColor, 30, 0.6)
			RevealStage.Calm()
			if tier == "GoldBeam" and type(RevealStage.FadeBeams) == "function" then
				task.delay(0.6, function() -- the gold rays and pillar belong to the catch; the pet's backdrop takes over
					if cutsceneToken == token and RevealStage then
						RevealStage.FadeBeams(0.6)
					end
				end)
			end
		end
		Signals.FovPunch:Fire(62, 0.3)
		Signals.CameraShake:Fire(0.4, 0.25)
		if hero and RevealStage then
			task.delay(0.3, function()
				if cutsceneToken == token and hero and hero.Parent then
					RevealStage.Fit(hero, tier, HERO_DIR)
				end
			end)
		end
	end
	-- rider + mount in frame, tracking the hover, orbiting at `orbit` rad/s from the camera side (+Z): the whole
	-- stack (rider about 3 studs over the hover point, the mount under the feet) fits the band above the rarity card,
	-- so a Giant or Colossal mount is never clipped by the card or the letterbox
	-- distMul > 1 backs the camera off the fitted framing (the wide beat on the burst); keepYaw reframes the running
	-- shot without restarting its orbit angle; petOnly frames the mount itself (see below)
	local function heroShot(orbit: number, fov: number?, bandTop: number?, rate: number?, distMul: number?, keepYaw: boolean?, petOnly: boolean?)
		local c = camera()
		if not (c and type(c.SetCutsceneShot) == "function") then
			return
		end
		fov = fov or 58
		local top, bottom = cardBand()
		top = bandTop or top
		-- framed box: 3 studs under the pet to `up` studs over the rider's root. Under a teaser line (bandTop) it reaches
		-- the top of the character's box, wings included: the raised wing tips sat on the Secret line
		local up = 3
		local ch = if bandTop then localPlayer().Character else nil
		if ch then
			local bcf, bsize = ch:GetBoundingBox()
			up = math.clamp(bcf.Position.Y + bsize.Y * 0.5 - f.pos.Y + 0.5, 3, 12) -- shortcut: axis-aligned top, the rider is upright by now
		end
		-- Day 6: the rider stands on the mount's back (heroSeat), and a real animal's head, wings or halo rise above
		-- that, so the mount's box runs from petLow to petHigh round the rider's feet (3 under the root)
		local petLow = -3 - heroSeat * 0.92
		local petHigh = petLow + heroExt.Y
		local boxTop = math.max(up, petHigh)
		local h = boxTop - petLow
		local side = math.max(heroExt.X, heroExt.Z, 8) -- 8: the folded wings either side of the rider
		local mid = (boxTop + petLow) * 0.5 -- centre of the framed box over the rider's root
		if petOnly then
			-- Day 4 pet close-up: the mount fills the band, with the rider's legs on its back (the rider's body and wings
			-- may leave the frame). The full stack put a Normal pet at about a sixth of the frame height.
			local closeTop = math.max(petHigh, -3 + 0.9) -- at least 0.9 over its back (the rider's shoes)
			h = closeTop - (petLow - 0.3) -- from 0.3 under the mount
			side = math.max(heroExt.X, heroExt.Z) * 1.05
			-- aimed a little above the box's middle: a pet's mass sits at the top of its box (fins, tails and legs make
			-- the box taller than the body), and a flat pet floated high over an empty lower half
			mid = closeTop - h * 0.42
		end
		local vp = workspace.CurrentCamera and workspace.CurrentCamera.ViewportSize or Vector2.new(16, 9)
		local aspect = if vp.Y > 0 then vp.X / vp.Y else 16 / 9
		local t = 2 * math.tan(math.rad(fov :: number) / 2)
		local dist = (math.max(h / ((bottom - top) * 0.88), side / (0.75 * aspect)) / t + side * 0.3) * (distMul or 1)
		if RevealStage then
			RevealStage.ClearClouds(dist + 16) -- a chunk is up to 22 studs wide
		end
		c.SetCutsceneShot({ Focus = f.pos, Track = function(): Vector3
			return f.pos + Vector3.new(0, mid, 0)
		end, Yaw = HERO_YAW, Distance = dist, Height = 0.1 * dist, LookHeight = -(0.5 - (top + bottom) / 2) * t * dist, Fov = fov, OrbitSpeed = orbit, Rate = rate or 3, KeepYaw = keepYaw })
	end

	local rank = if top then math.clamp(top.Tier, 1, #RANKS) else 1
	-- the sky and the clouds turn to a tier's set when the ladder reaches it (the fall starts neutral)
	local shifted = "Pop"
	local storm, heart, beatHz = false, false, 1.0
	local function worldShift(set: string)
		if set == shifted then
			return
		end
		shifted = set
		local lit = lightFor(snap, set)
		if lit then
			Signals.Duck:Fire(true)
			-- the section skies hold an afternoon clock; the tier's own clock (gold hour, night) has to win for this beat
			if type(LightingFx.SuspendClockHold) == "function" then
				LightingFx.SuspendClockHold(true, 0)
			end
			LightingFx.TweenTo(lit, 0.6)
		end
		grade(GRADE[set], 0.6)
		if RevealStage and type(RevealStage.Shift) == "function" then
			RevealStage.Shift(set)
		end
		if set == "GoldBeam" then
			if RevealStage and not skipped then
				RevealStage.GoldRays(f.pos)
			end
		elseif set == "DarkOrbit" then
			storm = true
			task.spawn(function() -- the storm: a lightning fork every 0.3 s until the catch
				while storm and cutsceneToken == token do
					if RevealStage and not skipped then
						RevealStage.Lightning(f.pos)
					end
					task.wait(0.3)
				end
			end)
		elseif set == "Blackout" then
			storm = false
			heart = true
			task.spawn(function() -- the heartbeat quickens until the orb shatters
				while heart and cutsceneToken == token do
					if not skipped then
						State.PlaySfx("TimingTick", { Pitch = 0.45 + beatHz * 0.12 })
					end
					task.wait(1 / beatHz)
				end
			end)
		end
	end
	local function stopLoops()
		storm, heart = false, false
	end

	-- Day 4 rarity ladder: the build-up before the catch. The guardian star circles the falling player and climbs the
	-- rarities one rung at a time (the UI gem lights, a chime, rings to fall through, the speedlines take the colour).
	-- Below Secret the next gem flickers before the ladder locks on the pet's rarity.
	local function ladder(): boolean
		mark("ladder")
		-- a longer fall: ease the real drop so the whole build-up stays inside about 70 studs (the valley floor's
		-- relief starts 120 studs under the flight window); the clouds and speedlines carry the speed
		local pre = LADDER_SETTLE + LADDER_TRY + LADDER_LOCK + 2
		for r = 1, rank do
			pre += LADDER_GAP + LADDER_GAP_STEP * r
		end
		f.target = math.min(FALL_V * 0.6, 70 / pre)
		f.vref = f.target
		if not wait(LADDER_SETTLE) then
			return false
		end
		uiCall("LadderShow")
		if RevealStage and not skipped and type(RevealStage.Star) == "function" then
			RevealStage.Star(PetsConfig.Rarities.Common.Color)
		end
		for r = 1, rank do
			local rar = PetsConfig.Rarities[RANKS[r]]
			uiCall("LadderStep", r)
			if not skipped then
				State.PlaySfx("RingChime")
				if RevealStage and type(RevealStage.StarColor) == "function" then
					RevealStage.StarColor(rar.Color, r)
					RevealStage.Pulse(f.pos, rar.Color, r)
					RevealStage.Tint(rar.Color)
				end
			end
			if r >= 5 then
				worldShift(rar.Reveal)
			end
			if r == 7 then
				beatHz = 1.6
			end
			if not wait(LADDER_GAP + LADDER_GAP_STEP * r) then
				return false
			end
		end
		if rank < #RANKS then
			uiCall("LadderTry", rank + 1)
			for k = 0, 2 do -- three quick ticks under the flicker
				task.delay(k * 0.16, function()
					if cutsceneToken == token and not skipped then
						State.PlaySfx("TimingTick", { Pitch = 0.8 + k * 0.08 })
					end
				end)
			end
			if not wait(LADDER_TRY) then
				return false
			end
		end
		uiCall("LadderLock", rank)
		mark("lock")
		if not skipped then
			State.PlaySfx(if rank >= 3 then "TimingPerfect" else "TimingGood")
			if RevealStage and type(RevealStage.Pulse) == "function" then
				RevealStage.Pulse(f.pos, top.Color, rank + 2)
			end
			Signals.CameraShake:Fire(0.15 + rank * 0.05, 0.2)
		end
		if not wait(LADDER_LOCK) then
			return false
		end
		-- Studio QA only: hold the locked ladder for the UI sweep's probe and capture (0 on live servers)
		local ladHold = if RunService:IsStudio() then tonumber(localPlayer():GetAttribute("QA_LadderHold")) or 0 else 0
		if ladHold > 0 then
			f.scale = 0
			if not sleep(token, ladHold) then
				return false
			end
			f.scale = 1
		end
		return true -- the eased fall speed stays for the tier's set-piece: the catch follows within 2 s
	end

	-- the held hero moment after the catch, HERO_HOLD[rank] long: (1) wide on the burst, (2) a push-in to a close-up of
	-- the pet itself with a small hop of rider and mount, (3) a pull-back to the rider on the mount with the tier's orbit.
	-- The close-up takes most of the hold for Common..Epic; Legendary and above give the orbit more of it.
	-- bandTop: frame under a teaser line (Secret).
	local function heroMoment(bandTop: number?): boolean
		local hold = HERO_HOLD[rank]
		local close = hold * (if rank >= 5 then 0.5 else 0.62)
		heroShot(0, nil, bandTop, 8, 1.35, false, true)
		if not wait(0.3) then
			return false
		end
		heroShot(0.12, nil, bandTop, 2.4, 0.85, true, true) -- 0.85: the box may run a touch past the band's foot
		local h0 = f.hover
		if h0 and not skipped and not reducedOn then
			f.hover = h0 + Vector3.new(0, 1.6, 0)
			task.delay(0.22, function()
				if cutsceneToken == token and f.hover then
					f.hover = h0
				end
			end)
		end
		if not wait(close - 0.3) then
			return false
		end
		mark("wide")
		heroShot(HERO_ORBIT[rank] / (hold - close), nil, bandTop, 2.2, 1, true)
		return wait(hold - close)
	end

	if n == 0 then
		-- the server rolls no pet for a very short flight (FlightServer MIN_PAID_FRAC): a short fall, the wings catch air
		if not wait(0.9) then
			return stopFall(f)
		end
		f.caught = true
		State.FallCaught = true
		State.FallHover = true -- no mount: the wings catch the air
		f.hover = f.pos + Vector3.new(0, 2, 0)
	else
		if not ladder() then
			stopLoops()
			return stopFall(f)
		end
		if tier == "Pop" then
			-- Common..Epic: the ladder locks, the star dives under the player and the pet catches them
			State.PlaySfx("RevealPop")
			catchHero(false, top.Color, WHITE_RING, HERO_HOLD[rank])
			if not heroMoment(nil) then
				return stopFall(f)
			end
		elseif tier == "GoldBeam" then
			-- slow-mo suspense in the gold sky: 0.25x, a low close shot under the player, the teaser, gold rings pulsing up
			f.scale = 0.25
			fallShot(f, 9, -6, 66, 2, 5)
			uiCall("Teaser", FALL_TEASER.GoldBeam)
			for k = 0, 2 do
				task.delay(k * 0.25, function()
					if cutsceneToken == token and RevealStage and not skipped then
						RevealStage.Shockwave(f.pos - Vector3.new(0, 12 - k * 3, 0), GOLD_RING, 16 + k * 4, 0.6) -- rising
					end
				end)
			end
			if not wait(0.75) then
				return stopFall(f)
			end
			uiCall("Teaser", nil)
			f.scale = 1
			if RevealStage then
				RevealStage.GoldPillar(f.pos, -HERO_DIR) -- behind the pet from the hero camera, not between them
			end
			State.PlaySfx("RevealLegendary")
			if not wait(0.25) then
				return stopFall(f)
			end
			catchHero(false, top.Color, GOLD_RING, 0.35 + HERO_HOLD[rank])
			if RevealStage then
				RevealStage.Nova(f.pos, 10, GOLD_RING)
			end
			if not wait(0.35) then
				return stopFall(f)
			end
			if not heroMoment(nil) then -- a 180 degree arc around the hero
				return stopFall(f)
			end
		elseif tier == "DarkOrbit" then
			-- 2a: time dilates in the storm, a rune ring opens under the feet, heartbeat
			f.scale = 0.22
			if RevealStage then
				RevealStage.RuneRing(f.pos - Vector3.new(0, 4, 0), 9)
			end
			uiCall("Teaser", FALL_TEASER.DarkOrbit)
			-- one lub-dub of the 1.2 Hz heartbeat (0.83 s period) fills the 0.75 s beat; ticks 0.42 s apart read as 2.4 Hz
			for k = 0, 1 do
				task.delay(k * 0.18, function()
					if cutsceneToken == token and not skipped then
						State.PlaySfx("TimingTick", { Pitch = if k == 0 then 0.5 else 0.42 })
					end
				end)
			end
			if not wait(0.75) then
				stopLoops()
				return stopFall(f)
			end
			-- 2b: a surge, then 0.15x through a stack of three spinning rune circles with rising chimes
			f.scale = 1.4
			if RevealStage then
				for k = 1, 3 do
					RevealStage.RuneRing(f.pos - Vector3.new(0, k * 4, 0), 7 + k) -- inside the ~14 studs fallen before the catch
				end
			end
			if not wait(0.25) then
				stopLoops()
				return stopFall(f)
			end
			f.scale = 0.15
			for k = 1, 3 do
				task.delay((k - 1) * 0.22, function()
					if cutsceneToken == token and not skipped then
						State.PlaySfx("TimingTick", { Pitch = 1 + 0.15 * k })
					end
				end)
			end
			if not wait(0.7) then
				stopLoops()
				return stopFall(f)
			end
			uiCall("Teaser", nil)
			stopLoops()
			-- arcane shockwave catch: triple spheres, a 0.12 s hit-stop, the pet materialises below and hoists the player
			f.scale = 0
			if RevealStage then
				RevealStage.Nova(f.pos, 12, Color3.fromRGB(80, 230, 255))
				task.delay(0.08, function()
					if RevealStage then
						RevealStage.Nova(f.pos, 16, Color3.fromRGB(255, 70, 210))
					end
				end)
				task.delay(0.16, function()
					if RevealStage then
						RevealStage.Nova(f.pos, 20, Color3.fromRGB(170, 110, 255))
					end
				end)
			end
			State.PlaySfx("RevealMythic")
			if not wait(0.12) then
				return stopFall(f)
			end
			f.scale = 1
			catchHero(false, top.Color, Color3.fromRGB(255, 90, 220), 0.58 + HERO_HOLD[rank])
			if pvc and type(pvc.PlayRevealBurst) == "function" then
				pcall(pvc.PlayRevealBurst, f.pos - Vector3.new(0, 3, 0), "Mythic")
			end
			if RevealStage then
				-- the sanctuary halo sits under the mount's belly once the hover has lifted the rider: at the rider's feet it
				-- cut through a Giant Storm Dragon's back and neck for the whole orbit
				local at = f.hover or f.pos
				local belly = if hero then 3 + heroSeat * 0.92 + 0.4 else 2.5
				RevealStage.RuneRing(at - Vector3.new(0, belly, 0), 11)
				RevealStage.Lanterns(f.pos + Vector3.new(0, 1, 0), 12)
			end
			if not wait(0.58) then
				return stopFall(f)
			end
			if not heroMoment(nil) then -- a full 360 degree orbit
				return stopFall(f)
			end
		else -- Blackout (Secret): the void and the heartbeat arrived with the last rung
			local t0 = os.clock()
			uiCall("Teaser", FALL_TEASER.Blackout)
			for k = 0, 2 do
				beatHz = 1.6 + 1.9 * math.min(1, (os.clock() - t0) / 1.5)
				if RevealStage and not skipped then
					RevealStage.Fissures(f.pos, toCam(), 26 + k * 8)
				end
				Signals.CameraShake:Fire(0.2 + k * 0.15, 0.45)
				if not wait(0.6 - k * 0.1) then -- accelerating: 0.6, 0.5, 0.4 s
					stopLoops()
					return stopFall(f)
				end
			end
			beatHz = 3.5
			uiCall("Teaser", nil)
			-- time freeze: 0.05x inside a faceted prismatic orb; crack lines race across it
			f.scale = 0.05
			local orb = if RevealStage and not skipped then RevealStage.Orb(f.pos, 4.5) else nil
			for k = 1, 5 do
				if orb then
					orb.Crack(k / 5)
				end
				State.PlaySfx("TimingTick", { Pitch = 1 + k * 0.12 })
				if not wait(0.18) then
					stopLoops()
					return stopFall(f)
				end
			end
			stopLoops()
			-- nova: the orb shatters, the fall stops dead, beams pour down from behind, the pet descends from the rift
			if orb then
				orb.Shatter()
			end
			-- stacked on the stinger's onset: at their configured 0.8 / 0.9 the catch peaked at -0.5 dBFS on a recording
			State.PlaySfx("EggCrack", { Volume = 0.55 })
			State.PlaySfx("GateShatter", { Volume = 0.6 })
			State.PlaySfx("RevealSecret")
			if RevealStage then
				RevealStage.Nova(f.pos, 26, Color3.fromRGB(255, 236, 170))
				RevealStage.Shockwave(f.pos, Color3.fromRGB(120, 240, 255), 40, 0.8)
				RevealStage.RainbowBeams(f.pos, -HERO_DIR)
				RevealStage.BlowClouds(70)
			end
			Signals.CameraShake:Fire(1.0, 0.4)
			f.scale = 1
			catchHero(true, top.Color, Color3.fromRGB(120, 240, 255), 0.9 + HERO_HOLD[rank])
			if not wait(0.9) then
				return stopFall(f)
			end
			-- the server-wide Secret banner (PetGachaServer RareDrop toast to every player) is named on screen with the hero
			-- orbit: shown at the catch, the close catch shot put the raised wing tips over it
			uiCall("Teaser", "SECRET DISCOVERY! The whole server sees your " .. petName(heroPet) .. "!")
			-- a full 360 degree orbit, framed below the discovery line (RevealUI Teaser, just under the top letterbox bar;
			-- its gui starts below the top bar inset, so ask RevealUI where it ends)
			local okT, teaserBottom = pcall(function(): number?
				return if revealUI and type(revealUI.TeaserBottom) == "function" then revealUI.TeaserBottom() else nil
			end)
			if not heroMoment((if okT and type(teaserBottom) == "number" then teaserBottom else 0.16) + 0.02) then
				return stopFall(f)
			end
		end
	end
	stopLoops()
	mark("holdEnd")
	-- Studio QA only: hold the hero beat for captures (0 on live servers)
	local hold = if RunService:IsStudio() then tonumber(localPlayer():GetAttribute("QA_RevealHold")) or 0 else 0
	if hold > 0 and not sleep(token, hold) then
		return stopFall(f)
	end

	-- skipped or done: everything to its end state (caught, hovering, the pets in their crescent)
	uiCall("SetSkipVisible", false)
	uiCall("Teaser", nil)
	uiCall("LadderHide")
	if RevealStage and type(RevealStage.StarEnd) == "function" then
		RevealStage.StarEnd()
	end
	if not f.caught then
		if heroPet and not hero then
			hero = spawnPet(heroPet, Vector3.new(0, -6, 3), 0)
		end
		f.caught = true
		State.FallCaught = true
		f.hover = f.pos + Vector3.new(0, 2, 0)
	end
	f.scale = 1
	LightingFx.TweenTo(snap, 0.8)
	if type(LightingFx.SuspendClockHold) == "function" then
		LightingFx.SuspendClockHold(false, 0.8)
	end
	grade(nil, 0.8)
	uiCall("Teaser", nil)
	if RevealStage then
		RevealStage.Unfit(0.8)
	end
	State.FallHover = true -- WingMotion: spread from the ride tuck for the summary
	Signals.Duck:Fire(false)
	-- crescent beside the player for the summary: the hero in front, the others either side
	-- the hero mount is turned 3/4 (HERO_LOOK), so its sideways reach mixes its width and length
	local heroHalfX = (math.abs(HERO_LOOK.Z) * heroExt.X + math.abs(HERO_LOOK.X) * heroExt.Z) * 0.5
	for i, p in f.pets do
		local ext = petExt(p.model)
		if p.model ~= hero then
			-- level with the hero and clear of its width: in front of it they hid the pet that made the catch
			local rank = math.ceil(i / 2)
			local g = slot(i, ext)
			p.goal = Vector3.new(math.sign(g.X) * (math.max(3, heroHalfX + 1.2) + ext.X * 0.5 + (rank - 1) * 4.5), g.Y, 0.5 + ext.Z * 0.25 - (rank - 1) * 1.5)
		end
	end
	local landing = f.hover or f.pos
	local wideFocus = landing + Vector3.new(0, -1, 3)
	local big = 1
	for _, p in pets do
		big = math.max(big, math.clamp(tonumber(p.Scale) or 1, 1, 2.5))
	end
	local wk = big ^ 0.9

	-- the aerial hover: the player and the pets in the open space left of the right-aligned card (the section card,
	-- then the rewards card, sit in the same place, so one framing holds through both beats)
	local sumDist, sumH, sumLook, side = (15 + n * 1.5) * wk, 4 * wk, 0.5 * wk, 0
	local okL, cardLeft = pcall(function(): number?
		return if revealUI and type(revealUI.SummaryLeft) == "function" then revealUI.SummaryLeft() else nil
	end)
	local vcam = workspace.CurrentCamera
	if okL and type(cardLeft) == "number" and cardLeft > 0.2 and cardLeft < 0.8 and vcam and vcam.ViewportSize.Y > 0 then
		-- the crescent must fit the open space left of the card: on 4:3 the Sky Chick sat half under the rewards card
		local reach = math.max(4, heroHalfX) -- the rider's spread wings, or a mount wider than them (Day 6)
		for _, p in f.pets do
			if p.model ~= hero and p.goal then
				reach = math.max(reach, math.abs(p.goal.X) + petExt(p.model).X * 0.5)
			end
		end
		local perStud = 2 * math.tan(math.rad(60) / 2) * vcam.ViewportSize.X / vcam.ViewportSize.Y
		sumDist = math.max(sumDist, 2 * reach / ((cardLeft - 0.03) * 0.85) / perStud)
		local d = math.sqrt(sumDist ^ 2 + (sumH - sumLook) ^ 2)
		local width = d * perStud
		side = (0.5 - (0.03 + cardLeft) / 2) * width
	end

	-- first-time section milestone (sections 2-6): its own 2.5 s beat during the aerial hover, never skipped
	local bt = payload.Breakthrough
	if type(bt) == "table" and (tonumber(bt.ZoneId) or 0) >= 2 then
		-- rate 5: the card opens with the move, and at rate 3 it sat over the rider for about 0.3 s on phone 20:9
		shot(wideFocus, sumDist, sumH, sumLook, 60, SUMMARY_ORBIT, 5, false, side)
		uiCall("ShowMilestone", bt)
		State.PlaySfx("RevealLegendary")
		if pvc and type(pvc.PlayRevealBurst) == "function" then
			pcall(pvc.PlayRevealBurst, landing + Vector3.new(0, 3, 0), "Legendary")
			task.delay(0.35, function()
				if cutsceneToken == token then
					pcall(pvc.PlayRevealBurst, landing + Vector3.new(0, 5, 0), "Epic")
				end
			end)
		end
		Signals.FovPunch:Fire(52, 0.4)
		-- Studio QA only: hold the card for captures (0 on live servers)
		local msHold = if RunService:IsStudio() then tonumber(localPlayer():GetAttribute("QA_MilestoneHold")) or 0 else 0
		if not sleep(token, MILESTONE_SECONDS + msHold) then
			return stopFall(f)
		end
		uiCall("HideMilestone")
	end

	-- aerial hover summary
	local rewards = if type(payload.Rewards) == "table" then payload.Rewards else {}
	shot(wideFocus, sumDist, sumH, sumLook, 60, SUMMARY_ORBIT, 5, false, side) -- rate 5, as for the section card
	local continued = false
	if revealUI and revealUI.ContinuePressed then
		table.insert(conns, revealUI.ContinuePressed:Connect(function()
			continued = true
		end))
	end
	local auto = autoContinue()
	if n == 0 then
		State.Toast("Info", { Text = "No pet this time. Fly further to find pets!" })
	end
	mark("summary")
	if revealUI then
		uiCall("ShowSummary", rewards, payload.Breakthrough, newIds)
	else
		fallbackText(string.format("+%d Stardust   +%d Wing Power", tonumber(rewards.Stardust) or 0, tonumber(rewards.WingPower) or 0), nil)
		auto = true
	end
	-- the Studio QA seam (direct) played from the hub would end its summary at once on the hub check, so it holds 3 s;
	-- the UI sweep sets ActiveState "Landing" first and holds the summary until it sets "Hub" again
	local qaHub = f.direct and localPlayer():GetAttribute("ActiveState") == "Hub"
	local waitFor = if qaHub then 3
		elseif auto then (if revealUI then SUMMARY_AUTO_SECONDS else FALLBACK_AUTO_SECONDS)
		else CONTINUE_CAP
	local alive = sleep(token, waitFor, function(): boolean
		return continued or (not qaHub and localPlayer():GetAttribute("ActiveState") == "Hub")
	end)
	for _, c in conns do
		c:Disconnect()
	end
	if not alive then
		return stopFall(f)
	end
	mark("continue")
	-- back to the hub (the server may already have returned us: that reply is ok too)
	if localPlayer():GetAttribute("ActiveState") ~= "Hub" and hubAction then
		hubAction:FireServer("ReturnToHub", nil)
	end
	if not sleep(token, HUB_WAIT, function(): boolean
		return localPlayer():GetAttribute("ActiveState") == "Hub"
	end) then
		return stopFall(f)
	end
	stopFall(f)
	State.FallCaught = nil
	State.FallHover = nil
	if f.direct then
		local h = localPlayer().Character and localPlayer().Character:FindFirstChildOfClass("Humanoid")
		local r = rootOf()
		if r and homeCF then
			r.CFrame = homeCF
		end
		if h and h.Health > 0 then
			h.PlatformStand = false
		end
	end
	cleanup(landingCF)
	State.SetFlightState("Hub")
	Signals.RevealFinished:Fire()
end

-- Starts the reveal; a newer call supersedes an older one.
function M.PlayReveal(payload: Payload, landingCF: CFrame, direct: boolean?)
	cutsceneToken += 1
	local token = cutsceneToken
	task.spawn(function()
		local ok, err = pcall(play, token, payload, landingCF, direct)
		if not ok then
			warn("[CutsceneClient] reveal failed: " .. tostring(err))
			if cutsceneToken == token then
				-- never strand the player in the cutscene
				LightingFx.Cancel()
				if hubAction and localPlayer():GetAttribute("ActiveState") ~= "Hub" then
					hubAction:FireServer("ReturnToHub", nil)
				end
				cleanup(landingCF)
				State.SetFlightState("Hub")
				State.Signals.RevealFinished:Fire()
			end
		end
	end)
end

-- Stops a running reveal without returning (FlightClient abort: death, server forfeit).
function M.Abort()
	cutsceneToken += 1
	LightingFx.Cancel()
	grade(nil, 0)
	if type(LightingFx.SuspendClockHold) == "function" then
		LightingFx.SuspendClockHold(false, 0)
	end
	if RevealStage then
		RevealStage.End()
	end
	uiCall("Hide")
	setHud(true)
	if fallbackLabel then
		fallbackLabel.Visible = false
	end
	State.Signals.Duck:Fire(false)
end

function M.IsPlaying(): boolean
	return State ~= nil and State.FlightState == "Revealing"
end

function M.Init(c: any)
	ctx = c
	State = c.State
	hubAction = c.Remotes.Get("HubAction")
end

function M.Start(_c: any)
	-- Beat 0 (stamina 0): the letterbox bars slide in with the stall, before the reveal payload arrives; a run that ends
	-- without a reveal takes them back out (DynamicHUD fades the flight gauges on the same change)
	State.Signals.FlightStateChanged:Connect(function(new: string)
		if new == "Diving" then
			uiCall("SetBars", true)
		elseif new == "Hub" then
			uiCall("SetBars", false)
			GuiService.TouchControlsEnabled = true -- never leave a phone without controls in the hub
		end
	end)
	-- Studio-only QA seam (tools/reveal_check.py): LocalPlayer attribute QAReveal = JSON Payload plays that reveal at
	-- the player's feet without a flight (IsStudio is false on live servers)
	if RunService:IsStudio() then
		local lp = localPlayer()
		lp:GetAttributeChangedSignal("QAReveal"):Connect(function()
			local raw = lp:GetAttribute("QAReveal")
			local hrp = lp.Character and lp.Character:FindFirstChild("HumanoidRootPart")
			if type(raw) ~= "string" or raw == "" or not (hrp and hrp:IsA("BasePart")) then
				return
			end
			if raw == "abort" then -- the UI sweep ends a held reveal (QA_LadderHold) and puts the character back in the plaza
				M.Abort()
				cleanup(hrp.CFrame)
				local hum = lp.Character and lp.Character:FindFirstChildOfClass("Humanoid")
				if hum then
					hum.PlatformStand = false
				end
				hrp.CFrame = CFrame.new(0, 7, 20)
				State.FallCaught, State.FallHover = nil, nil
				State.SetFlightState("Hub")
				State.Signals.RevealFinished:Fire()
				return
			end
			local ok, payload = pcall(function()
				return game:GetService("HttpService"):JSONDecode(raw)
			end)
			if ok and type(payload) == "table" then
				-- Day 4: a profile that has never flown starts in the Launchpad scene, which owns the camera and the launch
				-- UI: step off the pad first (the plaza spawn), and let FlightClient's pad check close the scene
				if State.FlightState == "Aiming" or State.FlightState == "Timing" then
					hrp.CFrame = CFrame.new(0, 7, 20)
					task.wait(0.4)
				end
				-- the fall needs open sky: start 400 studs over the hub, the character goes back home afterwards
				M.PlayReveal(payload :: any, CFrame.new(hrp.Position + Vector3.new(0, 400, -120)), true)
			end
		end)
	end
	local ui = (script.Parent :: Instance):FindFirstChild("UI")
	local ms = ui and ui:FindFirstChild("RevealUI")
	if not ms or not ms:IsA("ModuleScript") then
		return -- fallback label only
	end
	local ok, mod = pcall(require, ms)
	if not ok or type(mod) ~= "table" then
		warn("[CutsceneClient] RevealUI failed to load: " .. tostring(mod))
		return
	end
	local pg = localPlayer():WaitForChild("PlayerGui", 10)
	if pg and type(mod.Mount) == "function" then
		local okMount, err = pcall(mod.Mount, pg)
		if not okMount then
			warn("[CutsceneClient] RevealUI.Mount failed: " .. tostring(err))
			return
		end
	end
	revealUI = mod
end

return M
