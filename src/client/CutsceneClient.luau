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
-- Day 9 (owner): with PetsConfig.RevealPlunge > 0 the player plunges to the ground first and the pets walk up to them
-- (Pets/GroundReveal: the place, the plunge, the walks and the shots; `gnd` in play below). At 0 the aerial reveal plays.
-- Day 10 (owner): PetsConfig.RevealStyle = "Wake" plays Pets/WakeReveal instead (playWake below): BeginFall starts the fall
-- at stamina 0 without waiting for the run's data, PlayReveal hands the data over.
-- 2026-12-26 (owner: 3 seconds at most from the reveal to the hub): every reveal ends in goHome below, which flies him down to the hub
-- (Cine/HomecomingFilm) and gives him the stick HOME_SECONDS after the reveal's end; the time line is in Pets/WakeReveal's header.
-- What needs no film waits for him there (inHub): the card of a section reached for the first time, and CALL THEM BACK.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local GuiService = game:GetService("GuiService")
local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")

local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local PetsConfig = require(Config:WaitForChild("PetsConfig", 10) :: ModuleScript) :: any
local WorldConfig = require(Config:WaitForChild("WorldConfig", 10) :: ModuleScript) :: any
local ZonesConfig = require(Config:WaitForChild("ZonesConfig", 10) :: ModuleScript) :: any
local FlightFolder = (script.Parent :: Instance):WaitForChild("Flight", 10) :: Instance
local LightingFx = require(FlightFolder:WaitForChild("LightingFx", 10) :: ModuleScript) :: any
local BodyPose = require(FlightFolder:WaitForChild("BodyPose", 10) :: ModuleScript) :: any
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

local GroundReveal: any = nil
do
	local ms = if PetsFolder then PetsFolder:FindFirstChild("GroundReveal") else nil
	if ms and ms:IsA("ModuleScript") then
		local ok, mod = pcall(require, ms)
		if ok then
			GroundReveal = mod
		else
			warn("[CutsceneClient] GroundReveal failed to load: " .. tostring(mod))
		end
	end
end

local WakeSets = require((PetsFolder :: Instance):WaitForChild("WakeSets", 10) :: ModuleScript) :: any
local FallStage = require((PetsFolder :: Instance):WaitForChild("FallStage", 10) :: ModuleScript) :: any
local WakeReveal = require((PetsFolder :: Instance):WaitForChild("WakeReveal", 10) :: ModuleScript) :: any
local RescueUI = require((script.Parent :: Instance):WaitForChild("UI"):WaitForChild("RescueUI", 10) :: ModuleScript) :: any
local CloudCover = require((script.Parent :: Instance):WaitForChild("UI"):WaitForChild("CloudCover", 10) :: ModuleScript) :: any
local FilmSpeed = require((script.Parent :: Instance):WaitForChild("Cine"):WaitForChild("FilmSpeed", 10) :: ModuleScript) :: any
-- Day 20 (Fly & Save Pets): the rescue offers' results by run id (PetDropReveal { Phase = "Result" }), for WakeReveal
local rescueResults: { [string]: any } = {}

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
local HUB_WAIT = 2.6 -- from the end of the reveal, the longest wait for the server's answer to ReturnToHub: then the clouds open all the same
local HOME_SECONDS = 2.95 -- from the end of the reveal until he has the stick
-- moonlit ambients for the Mythic and Secret falls (Exposure never drops more than 0.35: Day 2 brief, never -1.2)
local MOONLIT, MOONLIT_OUT = Color3.fromRGB(150, 140, 200), Color3.fromRGB(180, 170, 230)
local MILESTONE_SECONDS = ZonesConfig.CARD_SECONDS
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
local playConns: { [number]: { any } } = {} -- each reveal's Skip/Continue connections, dropped when play returns or fails
local activeFall: any = nil -- Day 7: the running reveal's fall, so a failed or aborted reveal can unbind its step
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
-- Day 7: checks every frame (Heartbeat) instead of every 0.05 s, so a Skip or a superseding reveal is seen on the next
-- frame. A beat still ends on the first frame at or past its deadline, as before, so beat lengths are unchanged.
local function sleep(token: number, seconds: number, stop: (() -> boolean)?): boolean
	local deadline = os.clock() + seconds
	while os.clock() < deadline do
		if cutsceneToken ~= token then
			return false
		end
		if stop and stop() then
			return true
		end
		RunService.Heartbeat:Wait()
	end
	return cutsceneToken == token
end

local function camera(): any
	return if ctx then ctx.Get("CameraController") else nil
end

local function shot(focus: Vector3, distance: number, height: number, lookHeight: number, fov: number, orbit: number?, rate: number?, snap: boolean?, side: number?)
	local cam = camera()
	if cam and type(cam.SetCutsceneShot) == "function" then
		cam.SetCutsceneShot({ Focus = focus, Yaw = if activeFall and activeFall.ground then activeFall.ground.Yaw else 0, Distance = distance, Height = height, LookHeight = lookHeight, Fov = fov, OrbitSpeed = orbit, Rate = rate, Snap = snap, Side = side })
	end
end

-- the space above the rarity card (RevealUI.CardTop: about 0.8 of the screen on PC, 0.68 on a phone), below the
-- letterbox bar (RevealUI BAR_H): top and bottom as fractions of the screen height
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
M.SetHud = setHud -- Day 12: Cinematics uses the same HUD / letterbox switch

local function petName(pet: any): string
	local def = PetsConfig.Get(tostring(pet.SpeciesId))
	return if def then def.Name else tostring(pet.SpeciesId)
end

-- opening: the block clouds are just tearing open over the hub, and finish that by themselves
local function cleanup(landingCF: CFrame, opening: boolean?)
	grade(nil, 0)
	RescueUI.Hide(true, opening)
	RescueUI.HideCallBack(true)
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
local FALL_TEASER = { GoldBeam = "A golden radiance splits the stars...", DarkOrbit = "Something ancient answers the fall...", Blackout = "The constellations shatter..." }
-- Day 7 catch: one continuous motion inside the unchanged HERO_SWOOP beat (no beat length or reveal total changes;
-- tools/catch_day7_model.py models these numbers, qa/catch_day7/timeline.png). Before: the pet grew from a third of its
-- size on a 0.9 s curve to 6 studs under the rider, snapped up under the feet in one frame at the catch, and the rider
-- was hoisted 3 studs and stood on its back in the flight pose.
-- 1 anticipation (CATCH_ANTIC): the fall slows to CATCH_SLOW, the tumble rights itself part way, the rider braces and
--   reaches; 2 the pet dives in at full size from a top corner, passes the rider and swings up under them, arriving at
--   the seat with no speed of its own (contact at CATCH_AT, the moment the cutscene's wait ends, as before);
-- 3 contact: rider and mount ride a critically damped spring (CATCH_W) from the fall's own speed, dip about 1.5 studs
--   and rise CATCH_LIFT, the mount's nose dips CATCH_PITCH and comes back past level by half; 4 a riding pose blends in.
local CATCH_AT = HERO_SWOOP - 0.04 -- contact, seconds after the swoop starts (the existing wait)
local CATCH_ANTIC = 0.25
local CATCH_SLOW = 0.3 -- the fall's time scale while the pet dives in (Day 5 value)
local CATCH_RECLINE = 0.5 -- how far the back-first tumble rights itself before contact (0 tumble .. 1 upright)
local CATCH_UPRIGHT = 0.45 -- seconds after contact to sit fully upright
local CATCH_W = 10 -- rad/s of the spring that carries rider and mount after contact
local CATCH_DIP, CATCH_DIP_T = 1.8, 0.2 -- the impact dip in the spring's target: depth (studs) and when it is deepest
-- the target starts 2 v / w under the contact point and eases back (CATCH_LEAD_T): the spring then takes the fall's
-- speed on without first braking it (a hitch in the speed at contact)
local CATCH_LEAD_T = 0.15
local CATCH_LIFT, CATCH_LIFT_AT, CATCH_LIFT_DUR = 3, 0.25, 0.6 -- the Day 3 hover lift, now after the dip
local CATCH_PITCH = math.rad(12) -- the mount's nose dip on impact; a damped swing, the overshoot is half of it
local PITCH_W, PITCH_TAU = 2 * math.pi / 0.6, 0.6 / (2 * math.log(2))
local PITCH_T1 = math.atan(PITCH_W * PITCH_TAU) / PITCH_W -- first extremum of e^(-t/tau) sin(wt)
local PITCH_NORM = math.exp(-PITCH_T1 / PITCH_TAU) * math.sin(PITCH_W * PITCH_T1)
local CATCH_POSE_IN = 0.25 -- seconds for the rider's pose to blend in (from whatever pose the rider had)
local CATCH_RIDE_IN = 0.35 -- seconds from the brace to the riding pose after contact
local SCALE_EASE = 0.08 -- seconds a fall time scale change takes (a jump read as a hitch)
local STAND_DROP = 3 -- studs from the rider's root to the soles (standing on the mount, as on Day 6)

local function smooth(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

type Mount = { model: Model, seatH: number }
type Fall = {
	pos: Vector3, v: number, target: number, vref: number, scale: number, tumble: number, caught: boolean, hover: Vector3?,
	-- sw (Day 5): a pet that is still flying in: t / dur seconds, from p0 over the control point p1 (offsets from pos);
	-- Day 7: with p2 the path is a cubic (the hero's dive) that eases out to a stop at `off`
	pets: { { model: Model, off: Vector3, goal: Vector3?, look: Vector3, sw: { t: number, dur: number, p0: Vector3, p1: Vector3, p2: Vector3?, side: number, even: boolean }? } }, upright: number,
	direct: boolean,
	-- Day 7: the render step's name (BindToRenderStep), velocity (studs/s, for the spring), eased time scale, the
	-- anticipation clock (seconds since the hero's swoop started), the catch (contact point, seconds since, dip depth,
	-- uprightness at contact), the mount, the rider's pose (weight goal, weight, seconds since contact for the ride
	-- blend, "sit" / "ride"), and the cloud speed at contact (eased to 0, not cut)
	bound: string?, vel: Vector3, scaleFrom: number, scaleGoal: number, scaleT: number, scaleDur: number, swoopT: number?,
	catchAt: Vector3?, catchT: number, impact: number, lead: number, upFrom: number, mount: Mount?,
	poseGoal: number, poseW: number, rideT: number?, kind: string, cloudV: number,
	-- Day 9: the ground reveal (GroundReveal.New), the pose before `kind`, and where the upright player turns to
	ground: any, poseFrom: string, face: Vector3, faceNow: Vector3,
}

local function rootOf(): BasePart?
	local c = localPlayer().Character
	local r = c and c:FindFirstChild("HumanoidRootPart")
	return if r and r:IsA("BasePart") then r else nil
end

local function flightModule(): any
	return if ctx then ctx.Get("FlightClient") else nil
end

-- eases the fall's time scale to `s` over `seconds` (default SCALE_EASE; 0 = at once)
local function setScale(f: Fall, s: number, seconds: number?)
	f.scaleFrom, f.scaleGoal, f.scaleT, f.scaleDur = f.scale, s, 0, seconds or SCALE_EASE
	if f.scaleDur <= 0 then
		f.scale = s
	end
end

-- the falling player's pose: back-first tumble (35 degrees back at the stall, then about 110 with a wobble and a slow
-- spin); once caught it eases upright facing the camera side (+Z)
local function fallCF(f: Fall): CFrame
	local pitch = math.rad(35 + 75 * math.min(1, f.tumble / 0.6)) + math.rad(10) * math.sin(f.tumble * 3.1)
	local tumbling = CFrame.new(f.pos) * CFrame.Angles(0, math.pi + f.tumble * 0.6, 0) * CFrame.Angles(pitch, 0, math.rad(8) * math.sin(f.tumble * 2.3))
	if f.upright <= 0 then
		return tumbling
	end
	local up = CFrame.lookAt(f.pos, f.pos + f.faceNow)
	return tumbling:Lerp(up, math.min(1, f.upright))
end

-- Day 7 rider poses (Flight/BodyPose), written in the reveal's render step: the last write before the frame is drawn
-- (FlightClient's flight pose and the Animator write theirs earlier in the frame and take the joints back as soon as
-- these writes stop; ridePoseStop also resets them).
local poseRig: any = nil
local poseMix: any = {}

local function ridePoseStop()
	if poseRig then
		BodyPose.Release(poseRig)
		poseRig = nil
	end
end

local function ridePoseBind(char: Model): boolean
	if poseRig and poseRig.char == char then
		return true
	end
	ridePoseStop()
	poseRig = BodyPose.Bind(char)
	return poseRig ~= nil
end

-- blends the rider toward the brace (before contact) and then the riding pose, by f.poseW over whatever pose the
-- joint already holds this frame
local function ridePose(f: Fall, dt: number)
	local goal = f.poseGoal
	if goal <= 0 and f.poseW <= 0 then
		return
	end
	f.poseW = math.clamp(f.poseW + (if goal > f.poseW then dt else -dt) / CATCH_POSE_IN, 0, 1)
	local char = localPlayer().Character
	if not (char and ridePoseBind(char)) then
		return
	end
	local w = smooth(f.poseW)
	local mix = if f.rideT then smooth(f.rideT / CATCH_RIDE_IN) else 0
	BodyPose.Apply(poseRig, BodyPose.Mix(BodyPose.Get(f.poseFrom, poseRig), BodyPose.Get(f.kind, poseRig), mix, poseMix), w)
end

-- Day 7: how the rider rides a mount. A four-legged or long-bodied pet is sat astride; an upright creature (the seat
-- is the top of its head: owl, hamster, golem), a slime or a jelly is stood on, as on Day 6. Derived from what the
-- client already has (SeatY and the pet's box at Normal size; tools/art/pet_seats.py measures SeatY on the back or, for
-- an upright creature, on the head): a seat near the top of the box, or a body much taller than long, is stood on.
local function mountKind(model: Model): string
	local seat = tonumber(model:GetAttribute("SeatY"))
	local final = tonumber(model:GetAttribute("RevealScale")) or model:GetScale()
	local _, sz = model:GetBoundingBox()
	local k = model:GetScale()
	if not seat or k <= 0 or final <= 0 then
		return "ride"
	end
	local h, len = sz.Y / k, sz.Z / k -- Normal size (the box is in the pet's own axes; pets face -Z)
	if h <= 0 or seat / h >= 0.8 or len < 0.6 * h then
		return "ride"
	end
	return "sit"
end

-- studs from the rider's root down to the mount's back: the soles standing, the seat of the hips sitting astride
local function seatDrop(kind: string): number
	if kind ~= "sit" then
		return STAND_DROP
	end
	local r = rootOf()
	local h = localPlayer().Character and localPlayer().Character:FindFirstChildOfClass("Humanoid")
	local half = if h and r and h.RigType == Enum.HumanoidRigType.R15 then r.Size.Y / 2 else 1
	return half + 0.25 -- R15: the hip joints sit at the root's bottom face; R6: at the torso's
end

-- the caught rider rides a spring from the contact point: dips (impact > 0) and lifts by `lift`
local function startCatch(f: Fall, lift: number, impact: number)
	f.caught = true
	f.catchAt = f.pos
	f.catchT = 0
	f.impact = impact
	f.lead = 2 * math.max(0, -f.vel.Y) / CATCH_W
	if impact <= 0 then
		-- Reduced Motion, skipped and mount-less catches: no dip, the rider eases straight to the hover
		f.lead = 0
		f.vel = Vector3.zero
	end
	f.upFrom = math.min(1, f.upright)
	f.hover = f.pos + Vector3.new(0, lift, 0)
	f.swoopT = nil
end

local function startFall(token: number, at: Vector3, tier: string, direct: boolean): Fall
	local f: Fall = { pos = at, v = 8, target = FALL_V, vref = FALL_V, scale = 1, tumble = 0, caught = false, hover = nil, pets = {}, upright = 0, direct = direct,
		bound = nil, vel = Vector3.zero, scaleFrom = 1, scaleGoal = 1, scaleT = 0, scaleDur = 0, swoopT = nil,
		catchAt = nil, catchT = 0, impact = 0, lead = 0, upFrom = 0, mount = nil, poseGoal = 0, poseW = 0, rideT = nil, kind = "ride", cloudV = 0,
		ground = nil, poseFrom = "brace", face = HERO_LOOK, faceNow = HERO_LOOK }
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
	-- Day 7: a render step bound just before FlightClient's (Camera - 1, which applies SetHold to the character) and the
	-- camera (Camera + 1), so rider, pets and camera all move in the same frame. A RenderStepped connection had no set
	-- order against them, and the pets were posed on Heartbeat: the mount juddered a frame against its rider.
	local name = "ConstellationCutscene" .. token
	f.bound = name
	RunService:BindToRenderStep(name, Enum.RenderPriority.Camera.Value - 2, wrap("Cutscene", function(dt0: number)
		if cutsceneToken ~= token then
			return
		end
		local dt = math.min(dt0, 0.1)
		local reduced = State.Settings.ReducedMotion == true
		if f.scaleT < f.scaleDur then
			f.scaleT = math.min(f.scaleDur, f.scaleT + dt)
			f.scale = f.scaleFrom + (f.scaleGoal - f.scaleFrom) * smooth(f.scaleT / f.scaleDur)
		else
			f.scale = f.scaleGoal
		end
		local sdt = dt * f.scale
		if f.ground and not f.caught then
			f.ground.Fall(dt)
		elseif not f.caught then
			f.v += (f.target - f.v) * (1 - math.exp(-4 * sdt))
			f.pos -= Vector3.yAxis * f.v * sdt
			f.vel = -Vector3.yAxis * f.v * f.scale
			f.tumble += sdt
			f.cloudV = VIRTUAL_V * f.scale * math.clamp(f.v / f.vref, 0, 1.6)
			local st = f.swoopT
			if st then
				-- anticipation: the tumble rights itself part way while the pet dives in
				f.swoopT = st + dt
				f.upright = CATCH_RECLINE * smooth((st + dt) / CATCH_ANTIC)
			end
		elseif f.hover then
			-- critically damped spring toward the hover, in sub-steps of at most 1/240 s with the target sampled in each,
			-- so it moves the same at any frame rate; after a catch the target first dips (impact) and then lifts
			local hover = f.hover :: Vector3
			local c0 = f.catchAt
			local n = math.max(1, math.ceil(dt * 240))
			local hstep = dt / n
			for _ = 1, n do
				f.catchT += hstep
				local goal = hover
				if c0 then
					local x = f.catchT / CATCH_DIP_T
					goal = c0:Lerp(hover, smooth((f.catchT - CATCH_LIFT_AT) / CATCH_LIFT_DUR))
						- Vector3.yAxis * (f.impact * x * x * math.exp(2 * (1 - x)) + f.lead * math.exp(-f.catchT / CATCH_LEAD_T))
				end
				f.vel += ((goal - f.pos) * (CATCH_W * CATCH_W) - f.vel * (2 * CATCH_W)) * hstep
				f.pos += f.vel * hstep
			end
			if c0 and f.catchT > math.max(12 * CATCH_DIP_T, 20 * CATCH_LEAD_T, CATCH_LIFT_AT + CATCH_LIFT_DUR) then
				f.catchAt = nil -- the dip is spent (under a micrometre) and the lift done: the spring tracks the hover
			end
			f.upright = f.upFrom + (1 - f.upFrom) * smooth(f.catchT / CATCH_UPRIGHT)
			if f.rideT then
				f.rideT += dt
			end
		end
		-- after contact: the mount's nose dips and swings back past level (a damped swing), rider and mount share a slow
		-- bob once they have settled; neither with Reduced Motion
		local mount = f.mount
		local pitch, bob = 0, 0
		if f.caught and mount and not reduced then
			if f.impact > 0 and f.catchT < 3 then
				pitch = -CATCH_PITCH / PITCH_NORM * math.exp(-f.catchT / PITCH_TAU) * math.sin(PITCH_W * f.catchT)
			end
			bob = 0.12 * math.sin(f.catchT * math.pi) * smooth((f.catchT - 1) / 0.6)
		end
		local lift = Vector3.yAxis * bob
		if f.ground then
			-- (the nudge: a half turn must not stop at a zero vector)
			f.faceNow = if f.caught then (f.faceNow:Lerp(f.face, 1 - math.exp(-7 * dt)) + Vector3.xAxis * 0.001).Unit else f.face
		end
		local cf = fallCF(f) + lift
		if pitch ~= 0 then
			cf *= CFrame.Angles(pitch * 0.4, 0, 0) -- the rider leans with the mount
		end
		if f.direct then
			local r = rootOf()
			if r then
				r.CFrame = cf
				r.AssemblyLinearVelocity = Vector3.zero
			end
		elseif fc and type(fc.SetHold) == "function" then
			fc.SetHold(cf)
		end
		ridePose(f, dt)
		local pvc = if ctx then ctx.Get("PetVisualController") else nil
		if pvc then
			if f.ground then
				f.ground.Step(dt)
			end
			for _, p in f.pets do
				local sw = p.sw
				if sw then
					-- Day 5 swoop: the pet dives in along a curve (fast at first, braking into its place), nose along
					-- the path and banked into the turn; it levels out to its resting look over the last third
					sw.t += dt
					local u = math.min(1, sw.t / sw.dur)
					local q, tan = p.off, p.look
					local p2 = sw.p2
					if p2 then
						-- Day 7 hero dive (cubic): enters fast, eases out to a stop at the seat as contact comes
						local e = 1 - (1 - u) ^ 2
						local m = 1 - e
						q = sw.p0 * (m * m * m) + sw.p1 * (3 * m * m * e) + p2 * (3 * m * e * e) + p.off * (e * e * e)
						tan = (sw.p1 - sw.p0) * (m * m) + (p2 - sw.p1) * (2 * m * e) + (p.off - p2) * (e * e)
					else
						-- even: a steady pace with soft ends (the hero's long sweep past the lens stays readable all the way)
						local e = if sw.even then u * u * (3 - 2 * u) else 1 - (1 - u) ^ 3
						q = sw.p0:Lerp(sw.p1, e):Lerp(sw.p1:Lerp(p.off, e), e)
						tan = (sw.p1 - sw.p0):Lerp(p.off - sw.p1, e)
					end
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
						local pcf = CFrame.lookAt(at2, at2 + p.look)
						if mount and p.model == mount.model then
							-- the mount moves with its rider, pitching about the seat so the rider stays on its back
							pcf = (pcf + lift) * CFrame.new(0, mount.seatH, 0) * CFrame.Angles(pitch, 0, 0) * CFrame.new(0, -mount.seatH, 0)
						end
						pvc.MoveRevealPet(p.model, pcf, true)
					end
				end
			end
			if type(pvc.StepReveal) == "function" then
				pvc.StepReveal(dt)
			end
		end
		if RevealStage then
			-- the passing clouds and speedlines show the fall at full speed whatever the real drop is (f.vref: the long
			-- ladder falls slower so the player never reaches the valley floor); after the catch they slow to a stop
			RevealStage.Step(dt, f.pos, if f.caught then f.cloudV * (1 - smooth(f.catchT / 0.35)) else f.cloudV, if f.ground and f.ground.hero then f.ground.Centre() + Vector3.new(0, 1.5, 0) else nil)
		end
	end))
	return f
end

local function stopFall(f: Fall?)
	if f and f.bound then
		RunService:UnbindFromRenderStep(f.bound)
		f.bound = nil
	end
	if f and (f :: any).wake then
		(f :: any).posing:Disconnect();
		(f :: any).wake.Stop()
	end
	-- a superseded reveal must not clear the stage and pose of the one that replaced it
	if activeFall == nil or activeFall == f then
		ridePoseStop()
		if RevealStage then
			RevealStage.End()
		end
		if GroundReveal then
			GroundReveal.Hide()
		end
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

-- how a landing plays: PetsConfig.RevealStyle, or in Studio the QA_RevealStyle attribute
local function styleOf(): string
	local qa = if RunService:IsStudio() then localPlayer():GetAttribute("QA_RevealStyle") else nil
	return if type(qa) == "string" and qa ~= "" then qa else PetsConfig.RevealStyle
end

-- the summary's camera: everybody within `reach` studs of the middle fits the open space left of the right-aligned card.
-- Returns the distance (at least `dist`) and how far the picture is moved aside.
local function beside(dist: number, rise: number, reach: number): (number, number)
	local okL, cardLeft = pcall(function(): number?
		return if revealUI and type(revealUI.SummaryLeft) == "function" then revealUI.SummaryLeft() else nil
	end)
	local vcam = workspace.CurrentCamera
	if not (okL and type(cardLeft) == "number" and cardLeft > 0.2 and cardLeft < 0.8 and vcam and vcam.ViewportSize.Y > 0) then
		return dist, 0
	end
	-- on 4:3 the Sky Chick sat half under the rewards card
	local perStud = 2 * math.tan(math.rad(60) / 2) * vcam.ViewportSize.X / vcam.ViewportSize.Y
	dist = math.max(dist, 2 * reach / ((cardLeft - 0.03) * 0.85) / perStud)
	return dist, (0.5 - (0.03 + cardLeft) / 2) * math.sqrt(dist ^ 2 + rise ^ 2) * perStud
end

-- Studio-only QA seam (tools/reveal_time.py): beat times in seconds since the reveal started, in QARevealMarks
local function marker(): (string, number?) -> ()
	local marks, t0 = {}, os.clock()
	return function(name: string, at: number?)
		if RunService:IsStudio() then
			table.insert(marks, string.format("%s=%.2f", name, (at or os.clock()) - t0))
			localPlayer():SetAttribute("QARevealMarks", table.concat(marks, " "))
		end
	end
end

-- the QA seam goes home to where it started, or to the plaza when it cuts off another reveal in mid-air (live reveals
-- cannot overlap: one per run, and the next run starts from the hub the server put the player back in)
local function homeOf(direct: boolean?): CFrame?
	local r = rootOf()
	return if not direct then nil elseif activeFall then WorldConfig.Hub.Spawn + Vector3.new(0, 5, 0) elseif r then r.CFrame else nil
end

local function askHome()
	if localPlayer():GetAttribute("ActiveState") ~= "Hub" and hubAction then
		hubAction:FireServer("ReturnToHub", nil)
	end
end

local function buyBack()
	if hubAction then
		hubAction:FireServer("PromptPurchase", { Kind = "Product", Key = "SaveAllThree" })
	end
end

-- once he has the stick (and the very first time, once the look round the hub is over)
local function inHub(token: number, payload: Payload, mark: (string) -> ())
	if not sleep(token, 90, function(): boolean
		return State.CineBusy == nil
	end) then
		return
	end
	mark("stick") -- stick - over = the way home (tools/film_lab.py)
	local busy = os.clock()
	if not sleep(token, 90, function(): boolean
		if State.CineBusy ~= nil then
			busy = os.clock()
		end
		return State.FlightState ~= "Hub" or os.clock() - busy > 0.2 -- a film right behind another one leaves a gap of a frame
	end) then
		return
	end
	local function gone(): boolean -- he flies again, or a film began
		return State.FlightState ~= "Hub" or State.CineBusy ~= nil
	end
	local bt = payload.Breakthrough
	if type(bt) == "table" and (tonumber(bt.ZoneId) or 0) >= 2 and not gone() then
		local closed = false
		uiCall("ShowMilestone", bt)
		State.PlaySfx("RevealLegendary")
		local link = if revealUI and revealUI.SkipPressed then revealUI.SkipPressed:Connect(function()
			closed = true
		end) else nil
		sleep(token, 0.4, gone)
		uiCall("TapSkips", not gone())
		sleep(token, MILESTONE_SECONDS - 0.4, function(): boolean
			return closed or gone()
		end)
		if link then
			link:Disconnect()
		end
		uiCall("HideMilestone")
		if cutsceneToken ~= token then
			return -- the next reveal has the tap now
		end
		if State.CineBusy == nil then -- a film that began has it now, and gives it back itself
			uiCall("TapSkips", false)
		end
	end
	local till = (payload :: any).BackUntil or 0
	local left = math.min(10, till - os.clock())
	local _, result = next(rescueResults) -- this run's
	if left >= 2 and result and type(result.Pets) == "table" and not gone() then
		RescueUI.ShowCallBack(left, { Pets = result.Pets, Zone = tonumber((payload :: any).ZoneId), Until = till, Buy = buyBack }, Vector2.new(0.69, 0.46))
		task.delay(2.5, RescueUI.DockCallBack)
	end
end

-- home, once the block clouds are closed: the hub comes back under them and he flies down to it. since = when the reveal ended
local function goHome(token: number, payload: Payload, f: any, homeCF: CFrame?, landingCF: CFrame, since: number, mark: (string, number?) -> ())
	mark("over", since)
	askHome() -- (the server may already have returned us: that reply is ok too)
	if not sleep(token, math.max(0.3, since + HUB_WAIT - os.clock()), function(): boolean
		return localPlayer():GetAttribute("ActiveState") == "Hub"
	end) then
		return stopFall(f)
	end
	stopFall(f) -- W.Stop leaves the clouds closed
	if activeFall == f then
		activeFall = nil
	end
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
	local pets = {}
	for _, msg in rescueResults do -- this run's
		for _, s in if type(msg.Saved) == "table" and type(msg.Pets) == "table" then msg.Saved else {} do
			table.insert(pets, msg.Pets[tonumber(s)])
		end
	end
	cleanup(landingCF, true)
	local fc = flightModule()
	if fc and type(fc.FlyHome) == "function" then
		fc.FlyHome(payload, if #pets > 0 then pets else payload.RolledPets, since + HOME_SECONDS)
	end
	mark("hub")
	State.PlaySfx("LandingChime")
	task.spawn(CloudCover.Open, 0.5 / FilmSpeed.Rate())
	State.SetFlightState("Hub") -- the film is on by now (State.CineBusy): no other one starts under it
	State.Signals.RevealFinished:Fire()
	inHub(token, payload, mark)
end

-- the end the older reveals share: section card, rewards summary, Continue, home. focus / dist / high / look / side = the
-- summary's camera, burst = where the section card's light bursts, pets = how many were rolled
type Ending = {
	token: number, payload: Payload, f: any, conns: { any }, mark: (string) -> (), homeCF: CFrame?, landingCF: CFrame,
	focus: Vector3, dist: number, high: number, look: number, side: number, burst: Vector3, pets: number,
}
local function finish(e: Ending)
	local token, payload, f, conns, mark, homeCF, landingCF = e.token, e.payload, e.f, e.conns, e.mark, e.homeCF, e.landingCF
	local Signals = State.Signals
	local pvc = if ctx then ctx.Get("PetVisualController") else nil
	local newIds = if type(payload.NewIndexIds) == "table" then payload.NewIndexIds else {}
	-- first-time section milestone: its own beat during the aerial hover; a click or key puts it away from 0.4 s on
	local bt = payload.Breakthrough
	if type(bt) == "table" and (tonumber(bt.ZoneId) or 0) >= 2 then
		-- rate 5: the card opens with the move, and at rate 3 it sat over the rider for about 0.3 s on phone 20:9
		shot(e.focus, e.dist, e.high, e.look, 60, SUMMARY_ORBIT, 5, false, e.side)
		uiCall("ShowMilestone", bt)
		State.PlaySfx("RevealLegendary")
		if pvc and type(pvc.PlayRevealBurst) == "function" then
			pcall(pvc.PlayRevealBurst, e.burst + Vector3.new(0, 3, 0), "Legendary")
			task.delay(0.35, function()
				if cutsceneToken == token then
					pcall(pvc.PlayRevealBurst, e.burst + Vector3.new(0, 5, 0), "Epic")
				end
			end)
		end
		Signals.FovPunch:Fire(52, 0.4)
		-- Studio QA only: hold the card for captures (0 on live servers)
		local msHold = if RunService:IsStudio() then tonumber(localPlayer():GetAttribute("QA_MilestoneHold")) or 0 else 0
		if not sleep(token, 0.4) then
			return stopFall(f)
		end
		local closed = false
		if revealUI and revealUI.SkipPressed then
			table.insert(conns, revealUI.SkipPressed:Connect(function()
				closed = true
			end))
		end
		uiCall("TapSkips", true)
		local alive = sleep(token, MILESTONE_SECONDS + msHold - 0.4, function(): boolean
			return closed
		end)
		uiCall("TapSkips", false)
		if not alive then
			return stopFall(f)
		end
		uiCall("HideMilestone")
	end

	-- aerial hover summary
	local rewards = if type(payload.Rewards) == "table" then payload.Rewards else {}
	shot(e.focus, e.dist, e.high, e.look, 60, SUMMARY_ORBIT, 5, false, e.side) -- rate 5, as for the section card
	local continued = false
	if revealUI and revealUI.ContinuePressed then
		table.insert(conns, revealUI.ContinuePressed:Connect(function()
			continued = true
		end))
	end
	local auto = autoContinue()
	if e.pets == 0 and type(payload.Rescue) ~= "table" then
		State.Toast("Info", { Text = "No pet this time. Fly farther to find pets!" })
	end
	mark("summary")
	if revealUI then
		uiCall("ShowSummary", rewards, payload.Breakthrough, newIds, payload.RolledPets)
	else
		fallbackText(string.format("+$%d   +%d Wing Power", tonumber(rewards.Stardust) or 0, tonumber(rewards.WingPower) or 0), nil)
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
	local since = os.clock()
	askHome()
	CloudCover.Close() -- the way home lies behind the block clouds
	if cutsceneToken ~= token then
		return stopFall(f)
	end
	payload.Breakthrough = nil -- its card has been shown above
	goHome(token, payload, f, homeCF, landingCF, since, mark)
end

-- Day 10: the wake-up landing (Pets/WakeReveal has the scene). box.payload may still be nil: the fall starts without it.
local function playWake(token: number, box: { payload: Payload? }, landingCF: CFrame, direct: boolean?)
	local Signals = State.Signals
	State.SetFlightState("Revealing")
	local mark = marker()
	mark("start")
	local cam = camera()
	if cam and type(cam.SetMode) == "function" then
		cam.SetMode("Cutscene")
	end
	setHud(false)
	State.FallCaught, State.FallHover = false, false
	local pvc = if ctx then ctx.Get("PetVisualController") else nil
	if pvc and type(pvc.SpawnRevealPets) == "function" then
		pcall(pvc.SpawnRevealPets, {}, landingCF) -- clears the last reveal and restarts its clock
	end
	local homeCF = homeOf(direct)
	local reduced = State.Settings.ReducedMotion == true
	if RevealStage then
		RevealStage.Begin("Pop", reduced)
	end
	if direct then
		local h = localPlayer().Character and localPlayer().Character:FindFirstChildOfClass("Humanoid")
		if h then
			h.PlatformStand = true
		end
	end
	local snap = LightingFx.Capture()

	local skipped = false
	local conns: { any } = {}
	playConns[token] = conns
	if revealUI and revealUI.SkipPressed then
		table.insert(conns, revealUI.SkipPressed:Connect(function()
			skipped = true
		end))
	end
	local started = false
	if direct then
		table.clear(rescueResults) -- the QA seam plays without a run; else RunStarted does it (M.Start)
	end
	local W = WakeReveal.New({
		state = State, pvc = pvc, stage = RevealStage, camera = cam, fc = flightModule(), ui = uiCall, direct = direct == true, reduced = reduced,
		from = landingCF.Position, spot = WakeSets.Spot(tonumber(localPlayer():GetAttribute("AssignedPlotIndex")) or 1), band = cardBand, mark = mark,
		hold = if RunService:IsStudio() then tonumber(localPlayer():GetAttribute("QA_RevealHold")) or 0 else 0, -- for captures
		wait = function(seconds: number, stop: any?): boolean
			return sleep(token, seconds, stop)
		end,
		skipped = function(): boolean
			return skipped
		end,
		clearSkip = function()
			skipped = false
		end,
		result = function(runId: string): any?
			return rescueResults[runId]
		end,
		choose = function(runId: string, slots: { string })
			if hubAction then
				hubAction:FireServer("ChooseRescue", { RunId = runId, Slots = slots })
			end
		end,
		home = askHome,
		-- the AutoTest flight picks by itself; the AutoSkip setting does not: the choice is the game, not a cutscene
		auto = function(): boolean
			local at = localPlayer():GetAttribute("AutoTest")
			return type(at) == "string" and at ~= ""
		end,
		hurry = function(): boolean -- the Auto-Launch pass is flying (FlightClient)
			return State.AutoFly == true
		end,
		-- the rarest pet's rarity lights the place (gold hour, moonlight, void); nil = back to the section's own light
		light = function(rar: any?, seconds: number)
			local lit = if rar then lightFor(snap, rar.Reveal) else nil
			if rar and not lit then
				return
			end
			if type(LightingFx.SuspendClockHold) == "function" then
				LightingFx.SuspendClockHold(lit ~= nil, if lit then 0 else seconds)
			end
			LightingFx.TweenTo(lit or snap, seconds)
			grade(if rar then GRADE[rar.Reveal] else nil, seconds)
		end,
	})
	local f: any = { direct = direct == true, ground = W, wake = W, bound = "ConstellationCutscene" .. token }
	activeFall = f
	local wrap = if ctx and ctx.PerfStats then ctx.PerfStats.Wrap else function(_: string, fn: any): any
		return fn
	end
	-- before FlightClient's step (Camera - 1, which applies SetHold) and the camera's (Camera + 1), as in startFall
	RunService:BindToRenderStep(f.bound, Enum.RenderPriority.Camera.Value - 2, wrap("Cutscene", function(dt: number)
		if cutsceneToken == token then
			W.Step(math.min(dt, 0.1))
		end
	end))
	f.posing = RunService.PreSimulation:Connect(W.Pose)
	local payload: Payload? = W.Run(function(): Payload?
		local p = box.payload
		if p and not started then
			started = true
			Signals.RevealStarted:Fire({
				finalS = p.FinalS,
				zoneId = p.ZoneId,
				rolledPets = if type(p.RolledPets) == "table" then p.RolledPets else {},
				newIndexIds = if type(p.NewIndexIds) == "table" then p.NewIndexIds else {},
				breakthroughReward = p.Breakthrough,
			})
		end
		return p
	end)
	if not payload then
		return stopFall(f)
	end
	uiCall("SetSkipVisible", false)
	for _, c in conns do
		c:Disconnect()
	end
	-- 2026-12-19 (the after-fall remake): no summary card and no Continue; W.Run returns behind the closed clouds
	goHome(token, payload, f, homeCF, landingCF, (payload :: any).Since or os.clock(), mark)
end

local function play(token: number, payload: Payload, landingCF: CFrame, direct: boolean?)
	local Signals = State.Signals
	State.SetFlightState("Revealing")
	local mark = marker()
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
	local homeCF = homeOf(direct)
	-- the fall starts neutral whatever was rolled: the tier's sky and clouds arrive when the ladder reaches it (worldShift)
	local f = startFall(token, landingCF.Position, "Pop", direct == true)
	activeFall = f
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
	playConns[token] = conns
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
	-- Day 9: the ground reveal of this run, or nil for the aerial one (Studio: the QA_RevealPlunge attribute overrides)
	local plunge = (if RunService:IsStudio() then tonumber(localPlayer():GetAttribute("QA_RevealPlunge")) else nil) or (if styleOf() == "Aerial" then 0 else PetsConfig.RevealPlunge) or 0
	local gnd: any = nil
	if GroundReveal and plunge > 0 then
		local char = localPlayer().Character
		local hum, r = char and char:FindFirstChildOfClass("Humanoid"), rootOf()
		gnd = GroundReveal.New({ f = f, pvc = pvc, stage = RevealStage, camera = cam, zoneId = tonumber(payload.ZoneId) or 1, reduced = reducedOn,
			stand = if hum and r and hum.RigType == Enum.HumanoidRigType.R15 then hum.HipHeight + r.Size.Y / 2 else STAND_DROP,
			sfx = State.PlaySfx, skipped = function(): boolean
				return skipped
			end, band = cardBand }, plunge)
		f.ground = gnd
		f.face, f.faceNow = gnd.back, gnd.back
		f.poseFrom, f.kind = "crouch", "rest"
	else
		fallShot(f, 15, -8, 74, 4)
	end
	-- where the set-pieces play: the rarest pet's middle on the ground, the falling player in the aerial reveal
	local function centre(): Vector3
		return if gnd then gnd.Centre() else f.pos
	end
	local back: Vector3 = if gnd then gnd.back else -HERO_DIR -- away from the hero camera
	-- on the ground the novas burst behind the pet, clear of it, not over it
	local function novaAt(): Vector3
		return if gnd then centre() + back * (4 + gnd.Size() * 0.6) else f.pos
	end
	local function toCam(): Vector3
		if gnd then
			return gnd.toCam
		end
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
				sw = if sw then { t = 0, dur = sw.Dur, p0 = p0, p1 = off + sw.Ctrl, p2 = nil, side = sw.Side, even = sw.Even == true } else nil })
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

	-- Day 9: the plunge to the ground, the landing, and the lower-rarity pets walking up one by one
	local function groundOpen(): boolean
		if reducedOn then
			gnd.ShotRush()
		else
			gnd.ShotFall()
			if not wait(0.45) then
				return false
			end
			gnd.ShotRush()
		end
		if not wait(0.95 - gnd.t) then -- through the cloud bank: the flash hides the clouds going
			return false
		end
		gnd.Prepare(if n > 0 then pets[n] else nil)
		if not skipped then
			uiCall("Flash", Color3.new(1, 1, 1), 0.25)
			State.PlaySfx("DiveWhoosh", { Pitch = 1.25 })
			Signals.FovPunch:Fire(88, 0.15)
		end
		if RevealStage then
			RevealStage.Ground(true)
		end
		if not wait(plunge - gnd.t) then
			return false
		end
		gnd.Land()
		f.poseGoal, f.poseW = 1, 1
		startCatch(f, 0, if reducedOn or skipped then 0 else 0.7)
		State.FallCaught = true -- the wings fold
		mark("impact")
		task.delay(0.15, function() -- out of the crouch
			f.rideT = f.rideT or 0
		end)
		if RevealStage then
			RevealStage.Ground()
		end
		if not skipped then
			gnd.ShotImpact()
			State.PlaySfx("LandingBoom")
			Signals.CameraShake:Fire(0.6, 0.3)
			if RevealStage then
				RevealStage.Shockwave(gnd.ground + Vector3.new(0, 0.4, 0), WHITE_RING, 18, 0.5)
				RevealStage.Dust(gnd.ground + Vector3.new(0, 0.3, 0), WHITE_RING, 24, 9)
			end
		end
		for i = 1, n - 1 do
			local pet = pets[i]
			if not wait(0.25) then
				return false
			end
			local at = gnd.Escort(i, pet)
			if not skipped then
				State.PlaySfx("DiveWhoosh", { Volume = 0.4 })
				if i == 1 then
					gnd.ShotLane()
				end
			end
			if not wait(0.3) then
				return false
			end
			uiCall("ShowPet", pet, i, n)
			mark("pet" .. i)
			State.PlaySfx("RevealPop")
			local col = rarityOf(pet).Color
			task.delay(0.6, function() -- it has arrived
				if cutsceneToken == token and RevealStage and not skipped then
					RevealStage.Shockwave(at + Vector3.new(0, 0.4, 0), col:Lerp(WHITE_RING, 0.5), 9, 0.45)
				end
			end)
		end
		return true
	end
	if gnd and not groundOpen() then
		return stopFall(f)
	end

	-- lower-rarity intercepts first: a comet from below, the pet flares out beside the player and falls in formation
	for i = 1, (if gnd then 0 else n - 1) do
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
		setScale(f, 0.7)
		task.delay(0.3, function()
			if cutsceneToken == token and f.scaleGoal == 0.7 then
				setScale(f, 1)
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
	-- Day 7: the mount's pivot (its feet) under the rider's root: the soles (standing) or the seat (astride) rest on
	-- its back, 0.92 of its seat height (catchHero)
	local mountOff = -STAND_DROP - heroSeat * 0.92
	-- the rarest pet catches the player on its back: it rides under the feet for the rest of the reveal
	-- vfxHold: seconds from the catch to the end of the hero moment (PetVFX keeps the hero backdrop up that long)
	local function catchHero(fromAbove: boolean, color: Color3, ringColor: Color3, vfxHold: number?): boolean
		if not heroPet then
			return true
		end
		if gnd then
			-- Day 9: the black shape lifts and the pet runs up to the player, in the same beat the aerial dive takes
			if RevealStage and not skipped then
				RevealStage.StarEnd()
			end
			uiCall("Flash", color, math.min(0.2, 0.12 + 0.025 * (if top then top.Tier else 1)))
			uiCall("ShowPet", heroPet, n, n)
			gnd.Run(CATCH_AT)
			if not skipped then
				gnd.ShotRun()
			end
			if not wait(CATCH_AT) then
				return false
			end
			gnd.Arrive(vfxHold)
			hero = if gnd.hero then gnd.hero.model else nil
			mark("catch")
			if RevealStage then
				RevealStage.Shockwave(gnd.Feet(), ringColor, 24, 0.6)
				if tier == "GoldBeam" then
					task.delay(0.6, function()
						if cutsceneToken == token and RevealStage then
							RevealStage.FadeBeams(0.6)
						end
					end)
				end
			end
			Signals.FovPunch:Fire(62, 0.3)
			Signals.CameraShake:Fire(0.4, 0.25)
			task.delay(0.3, function()
				if cutsceneToken == token and RevealStage and hero and hero.Parent then
					RevealStage.Fit(hero, tier, gnd.view)
				end
			end)
			return true
		end
		-- Day 5: the hero pet itself swoops in for the catch (HERO_SWOOP seconds). Day 7: one continuous catch in the
		-- same beat (see CATCH_* at the top): the rider braces as the fall slows, the pet dives in at its full size from
		-- a top corner, passes the rider and swings up under them, stopping at the seat as contact comes; rider and mount
		-- then dip and rise together and the rider settles into a riding pose. With Reduced Motion or a skipped reveal
		-- the pet appears under the rider (no dive, dip or pitch).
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
		local p0 = if swoop then swoopStart(side, 40, 0.85) else Vector3.new(0, -6, 0)
		hero = spawnPet(heroPet, p0, 0,
			{ Hold = vfxHold, View = HERO_DIR, MinSpan = MOUNT_MIN_SPAN, MinSeat = MOUNT_MIN_SEAT[math.min(top.Tier, #MOUNT_MIN_SEAT)],
				Swoop = if swoop then CATCH_AT else nil, Grow = false, Ridden = true })
		local entry = if hero then f.pets[#f.pets] else nil
		if hero and entry then
			heroExt = petExt(hero)
			heroSeat = petTop(hero)
			f.kind = mountKind(hero)
			-- the pet's pivot (its feet) under the rider's root: the rider's soles or seat rest just inside its back
			local seatOff = Vector3.new(0, -seatDrop(f.kind) - heroSeat * 0.92, 0)
			mountOff = seatOff.Y
			entry.off = seatOff
			entry.look = HERO_LOOK
			f.mount = { model = hero, seatH = heroSeat * 0.92 }
			if swoop then
				-- from a top corner far behind the rider (the fall camera looks up from below), down past the rider's
				-- side clear of the wings, swung under the seat, up to it
				entry.sw = { t = 0, dur = CATCH_AT, p0 = p0, p1 = Vector3.new(side * 8, 2, 6), p2 = seatOff + Vector3.new(-side * 2.5, -4.5, -1.5), side = side, even = false }
			end
		end
		if swoop then
			-- anticipation: the fall slows (eased, CATCH_ANTIC) and the rider braces while the pet dives in
			State.PlaySfx("DiveWhoosh")
			local was = f.scaleGoal
			setScale(f, CATCH_SLOW, CATCH_ANTIC)
			f.swoopT = 0
			f.poseGoal = if hero then 1 else 0
			local alive = wait(CATCH_AT) -- HERO_SWOOP - 0.04, as before
			setScale(f, was)
			if not alive then
				return false
			end
		end
		-- contact: the mount arrives at the seat this frame (its dive ends here), so nothing snaps
		if entry then
			entry.sw = nil
		end
		startCatch(f, CATCH_LIFT, if swoop then CATCH_DIP else 0)
		f.poseGoal = if hero then 1 else 0
		f.rideT = if swoop then 0 else CATCH_RIDE_IN -- no brace without the dive: straight into the riding pose
		State.FallCaught = true
		uiCall("ShowPet", heroPet, n, n)
		uiCall("Flash", color, 0.12 + 0.025 * (if top then top.Tier else 1))
		mark("catch")
		if hero then
			-- the escorts stay over the mount's highest point: a big mount's wings rise past the rider's shoulders
			local mountHigh = mountOff + heroExt.Y
			for i = 1, #f.pets - 1 do
				local g = f.pets[i].goal
				if g and g.Y < mountHigh + 0.5 then
					f.pets[i].goal = Vector3.new(g.X, mountHigh + 0.5, g.Z)
				end
			end
		end
		if RevealStage then
			-- the contact ring at the seat, where rider and mount meet
			RevealStage.Shockwave(f.pos + Vector3.new(0, mountOff + heroSeat * 0.92, 0), ringColor, 30, 0.6)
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
		return true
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
		if gnd then
			gnd.ShotPet(orbit, fov, bandTop, rate or 3, distMul or 1, keepYaw == true, petOnly == true)
			return
		end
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
		-- that, so the mount's box runs from petLow (mountOff, Day 7) to petHigh round the rider's feet or seat
		local petLow = mountOff
		local petHigh = petLow + heroExt.Y
		local boxTop = math.max(up, petHigh)
		local h = boxTop - petLow
		local side = math.max(heroExt.X, heroExt.Z, 8) -- 8: the folded wings either side of the rider
		local mid = (boxTop + petLow) * 0.5 -- centre of the framed box over the rider's root
		if petOnly then
			-- Day 4 pet close-up: the mount fills the band, with the rider's legs on its back (the rider's body and wings
			-- may leave the frame). The full stack put a Normal pet at about a sixth of the frame height.
			local closeTop = math.max(petHigh, mountOff + heroSeat * 0.92 + 0.9) -- at least 0.9 over its back (the rider's shoes or lap)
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

	-- Day 17: the rarities keep this (aerial) cutscene's 7 ranks: Sacred..Eternal play as Mythic, Blackout and up as Secret
	local rank = if not top then 1 elseif top.Tier <= 6 then top.Tier elseif top.Reveal == "Blackout" or top.Tier >= PetsConfig.Rarities.Secret.Tier then #RANKS else 6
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
				RevealStage.GoldRays(centre(), if gnd then back else nil)
			end
		elseif set == "DarkOrbit" then
			storm = true
			task.spawn(function() -- the storm: a lightning fork every 0.3 s until the catch
				while storm and cutsceneToken == token do
					if RevealStage and not skipped then
						RevealStage.Lightning(centre())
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
		if gnd and not skipped then
			gnd.ShotLane()
		end
		if not wait(LADDER_SETTLE) then
			return false
		end
		if gnd then -- the rarest pet comes over the rim as a black shape and reaches the spot as the ladder locks
			gnd.Enter(pre - 2 - LADDER_SETTLE - (if rank < #RANKS then 0 else LADDER_TRY))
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
					if gnd then
						RevealStage.Shockwave(gnd.ground + Vector3.new(0, 0.4, 0), rar.Color, 15 + 2 * r, 0.55)
					else
						RevealStage.Pulse(f.pos, rar.Color, r)
					end
					RevealStage.Tint(rar.Color)
				end
			end
			if gnd then
				gnd.Outline(rar.Color)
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
		uiCall("LadderLock", rank, heroPet and heroPet.Rarity)
		mark("lock")
		if not skipped then
			State.PlaySfx(if rank >= 3 then "TimingPerfect" else "TimingGood")
			if RevealStage and gnd then
				RevealStage.Shockwave(gnd.Feet(), top.Color, 14 + 2 * rank, 0.5)
				if rank == 4 then -- Epic: the sky draws in onto the shape before it lifts
					RevealStage.Implode(centre(), 9, top.Color, LADDER_LOCK + 0.1, toCam())
				end
			elseif RevealStage and type(RevealStage.Pulse) == "function" then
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
			setScale(f, 0, 0)
			if not sleep(token, ladHold) then
				return false
			end
			setScale(f, 1, 0)
		end
		return true -- the eased fall speed stays for the tier's set-piece: the catch follows within 2 s
	end

	-- Day 8: the extra reveal layers (RevealStage Summon, Implode, GodRays, FireRing, Zaps, Nebula). Each one is only
	-- called when the synced RevealStage has it and the reveal is not skipped, and none of them waits, so no beat moves.
	local function stage(name: string, ...: any)
		if RevealStage and not skipped then
			local fn = (RevealStage :: any)[name]
			if type(fn) == "function" then
				local ok, err = pcall(fn, ...) -- a broken layer never stops the beat
				if not ok then
					warn("[CutsceneClient] RevealStage." .. name .. ": " .. tostring(err))
				end
			end
		end
	end
	-- the ground under the mount's feet (the sanctuary halo's height), or under the rider with no mount
	local function feetAt(): Vector3
		return if gnd then gnd.Feet() else (f.hover or f.pos) + Vector3.new(0, if hero then mountOff - 0.4 else -2.5, 0)
	end
	-- the escorts flanking the rider play their species' signature trick one after another (the hero is ridden, so it
	-- has none here); PetStyles skips it under ReducedMotion
	local function escortTricks()
		local pv = if ctx then ctx.Get("PetVisualController") else nil
		if skipped or reducedOn or not pv or type(pv.PlayPetTrick) ~= "function" then
			return
		end
		local k = 0
		for _, p in (if gnd then gnd.pets else f.pets) do
			local m = p.model
			if m ~= hero and m.Parent then
				k += 1
				task.delay(k * 0.35, function()
					if cutsceneToken == token and m.Parent then
						pcall(pv.PlayPetTrick, m)
					end
				end)
			end
		end
	end

	-- the held hero moment after the catch, HERO_HOLD[rank] long: (1) wide on the burst, (2) a push-in to a close-up of
	-- the pet itself (Day 7: no hop here, the catch dips and lifts rider and mount), (3) a pull-back to the rider on the mount with the tier's orbit.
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
		escortTricks()
		-- (Day 4's small hop of rider and mount here is gone: Day 7's catch dips and lifts them on contact)
		if not wait(close - 0.3) then
			return false
		end
		mark("wide")
		heroShot(HERO_ORBIT[rank] / (hold - close), nil, bandTop, 2.2, 1, true)
		return wait(hold - close)
	end

	if n == 0 then
		-- the server rolls no pet for a very short flight (FlightServer MIN_PAID_FRAC): a short fall, the wings catch air
		if not wait(if gnd then 0.4 else 0.9) then
			return stopFall(f)
		end
		if not gnd then
			startCatch(f, 2, 0)
		end
		State.FallCaught = true
		State.FallHover = not gnd -- no mount: the wings catch the air
	else
		if not ladder() then
			stopLoops()
			return stopFall(f)
		end
		if tier == "Pop" then
			-- Common..Epic: the ladder locks, the star dives under the player and the pet catches them
			State.PlaySfx("RevealPop")
			if rank >= 4 and not gnd then -- Day 8, Epic: the sky draws in onto the rider while the pet swoops in
				stage("Implode", f.pos, 9, top.Color, HERO_SWOOP * 0.9, toCam())
			end
			if not catchHero(false, top.Color, WHITE_RING, HERO_HOLD[rank]) then
				return stopFall(f)
			end
			if rank >= 3 then -- Day 8, Rare and Epic: a summoning circle opens under the mount for the hold
				stage("Summon", feetAt(), 3 + rank, top.Color, HERO_HOLD[rank])
			end
			if rank >= 4 then
				stage("Nova", novaAt(), 7, top.Color)
			end
			if not heroMoment(nil) then
				return stopFall(f)
			end
		elseif tier == "GoldBeam" then
			-- slow-mo suspense in the gold sky: 0.25x, a low close shot under the player, the teaser, gold rings pulsing up
			setScale(f, 0.25)
			if not gnd then
				fallShot(f, 9, -6, 66, 2, 5)
			elseif not skipped then
				gnd.ShotSpot()
			end
			uiCall("Teaser", FALL_TEASER.GoldBeam)
			-- Day 8: god rays pour down behind the catch and the gold sky spirals in onto the rider through the slow-mo
			stage("GodRays", centre(), back, GOLD_RING, 2.4)
			stage("Implode", centre(), 14, GOLD_RING, 0.95, toCam())
			for k = 0, 2 do
				task.delay(k * 0.25, function()
					if cutsceneToken == token and RevealStage and not skipped then
						RevealStage.Shockwave(if gnd then gnd.Feet() + Vector3.new(0, k * 3, 0) else f.pos - Vector3.new(0, 12 - k * 3, 0), GOLD_RING, 16 + k * 4, 0.6) -- rising
					end
				end)
			end
			if not wait(0.75) then
				return stopFall(f)
			end
			uiCall("Teaser", nil)
			setScale(f, 1)
			if RevealStage then
				RevealStage.GoldPillar(centre(), back) -- behind the pet from the hero camera, not between them
			end
			State.PlaySfx("RevealLegendary")
			if not wait(0.25) then
				return stopFall(f)
			end
			if not catchHero(false, top.Color, GOLD_RING, 0.35 + HERO_HOLD[rank]) then
				return stopFall(f)
			end
			if RevealStage then
				RevealStage.Nova(novaAt(), 10, GOLD_RING)
			end
			stage("Summon", feetAt(), 9, GOLD_RING, HERO_HOLD[rank] + 0.35)
			stage("FireRing", feetAt(), 6, Color3.fromRGB(255, 170, 60), 1.4)
			if not wait(0.35) then
				return stopFall(f)
			end
			if not heroMoment(nil) then -- a 180 degree arc around the hero
				return stopFall(f)
			end
		elseif tier == "DarkOrbit" then
			-- 2a: time dilates in the storm, a rune ring opens under the feet, heartbeat
			setScale(f, 0.22)
			if RevealStage then
				RevealStage.RuneRing(if gnd then gnd.Feet() else f.pos - Vector3.new(0, 4, 0), 9)
			end
			if gnd and not skipped then
				gnd.ShotSpot()
			end
			stage("Summon", if gnd then gnd.Feet() else f.pos - Vector3.new(0, 4.2, 0), 9, Color3.fromRGB(255, 70, 210), 2.2)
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
			setScale(f, 1.4)
			if RevealStage then
				for k = 1, 3 do
					RevealStage.RuneRing(if gnd then gnd.Feet() + Vector3.new(0, k * 4, 0) else f.pos - Vector3.new(0, k * 4, 0), 7 + k) -- inside the ~14 studs fallen before the catch
				end
			end
			if not wait(0.25) then
				stopLoops()
				return stopFall(f)
			end
			setScale(f, 0.15)
			stage("Implode", centre(), 16, Color3.fromRGB(170, 110, 255), 0.8, toCam()) -- Day 8: converges on the triple nova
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
			setScale(f, 0)
			if RevealStage then
				RevealStage.Nova(novaAt(), 12, Color3.fromRGB(80, 230, 255))
				task.delay(0.08, function()
					if RevealStage then
						RevealStage.Nova(novaAt(), 16, Color3.fromRGB(255, 70, 210))
					end
				end)
				task.delay(0.16, function()
					if RevealStage then
						RevealStage.Nova(novaAt(), 20, Color3.fromRGB(170, 110, 255))
					end
				end)
			end
			State.PlaySfx("RevealMythic")
			if not wait(0.12) then
				return stopFall(f)
			end
			setScale(f, 1)
			if not catchHero(false, top.Color, Color3.fromRGB(255, 90, 220), 0.58 + HERO_HOLD[rank]) then
				return stopFall(f)
			end
			if pvc and type(pvc.PlayRevealBurst) == "function" then
				pcall(pvc.PlayRevealBurst, if gnd then novaAt() else f.pos - Vector3.new(0, 3, 0), "Mythic")
			end
			if RevealStage then
				-- the sanctuary halo sits under the mount's belly once the hover has lifted the rider: at the rider's feet it
				-- cut through a Giant Storm Dragon's back and neck for the whole orbit
				local at = f.hover or f.pos
				local belly = if hero then -mountOff + 0.4 else 2.5
				RevealStage.RuneRing(if gnd then gnd.Feet() else at - Vector3.new(0, belly, 0), 11)
				RevealStage.Lanterns(centre() + Vector3.new(0, 1, 0), 12)
			end
			-- Day 8: the textured summoning circle stays under the mount for the hold, and sparks keep crackling round the
			-- rider through it (a few every 0.5 s, out of the reveal's particle budget)
			stage("Summon", feetAt(), 11, Color3.fromRGB(255, 70, 210), 0.58 + HERO_HOLD[rank])
			stage("Zaps", centre(), 14, { Color3.fromRGB(80, 230, 255), Color3.fromRGB(255, 70, 210) }, 24)
			local zapEnd = os.clock() + 0.58 + HERO_HOLD[rank] - 0.5
			task.spawn(function()
				while cutsceneToken == token and os.clock() < zapEnd do
					task.wait(0.5)
					if cutsceneToken ~= token then
						break
					end
					stage("Zaps", if gnd then centre() else f.hover or f.pos, 18, { Color3.fromRGB(80, 230, 255), Color3.fromRGB(255, 70, 210) }, 6)
				end
			end)
			if not wait(0.58) then
				return stopFall(f)
			end
			if not heroMoment(nil) then -- a full 360 degree orbit
				return stopFall(f)
			end
		else -- Blackout (Secret): the void and the heartbeat arrived with the last rung
			local t0 = os.clock()
			uiCall("Teaser", FALL_TEASER.Blackout)
			if gnd and not skipped then
				gnd.ShotSpot()
			end
			for k = 0, 2 do
				beatHz = 1.6 + 1.9 * math.min(1, (os.clock() - t0) / 1.5)
				if k == 0 then -- Day 8: the void behind the rider fills with slow cosmic clouds and stars
					stage("Nebula", centre(), toCam(), 22, 4.8)
				end
				if RevealStage and not skipped then
					RevealStage.Fissures(centre(), toCam(), 26 + k * 8)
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
			setScale(f, 0.05)
			local orb = if RevealStage and not skipped then RevealStage.Orb(centre(), if gnd then math.max(4.5, 0.6 * gnd.Size()) else 4.5) else nil
			stage("Implode", centre(), 12, Color3.fromRGB(200, 240, 255), 0.9, toCam()) -- Day 8: the sky pulls into the orb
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
				RevealStage.Nova(novaAt(), 26, Color3.fromRGB(255, 236, 170))
				RevealStage.Shockwave(if gnd then gnd.Feet() else f.pos, Color3.fromRGB(120, 240, 255), 40, 0.8)
				RevealStage.RainbowBeams(centre(), back)
				RevealStage.BlowClouds(70)
			end
			stage("GodRays", centre(), back, Color3.fromRGB(255, 236, 170), 2.5)
			Signals.CameraShake:Fire(1.0, 0.4)
			setScale(f, 1)
			if not catchHero(true, top.Color, Color3.fromRGB(120, 240, 255), 0.9 + HERO_HOLD[rank]) then
				return stopFall(f)
			end
			stage("Summon", feetAt(), 12, Color3.fromRGB(120, 240, 255), 0.9 + HERO_HOLD[rank])
			if not wait(0.9) then
				return stopFall(f)
			end
			-- the server-wide Secret banner (PetGachaServer RareDrop toast to every player) is named on screen with the hero
			-- orbit: shown at the catch, the close catch shot put the raised wing tips over it
			uiCall("Teaser", string.upper(heroPet.Rarity) .. " DISCOVERY! The whole server sees your " .. petName(heroPet) .. "!")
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
		startCatch(f, 2, 0)
		State.FallCaught = true
	end
	setScale(f, 1)
	LightingFx.TweenTo(snap, 0.8)
	if type(LightingFx.SuspendClockHold) == "function" then
		LightingFx.SuspendClockHold(false, 0.8)
	end
	grade(nil, 0.8)
	uiCall("Teaser", nil)
	if RevealStage then
		RevealStage.Unfit(0.8)
	end
	State.FallHover = not gnd -- WingMotion: spread from the ride tuck for the summary (folded on the ground)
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
	local gReach = 0
	if gnd then
		gReach, wideFocus = gnd.Settle()
	end
	local big = 1
	for _, p in pets do
		big = math.max(big, math.clamp(tonumber(p.Scale) or 1, 1, 2.5))
	end
	local wk = big ^ 0.9

	-- the aerial hover: the player and the pets in the open space left of the right-aligned card (the section card,
	-- then the rewards card, sit in the same place, so one framing holds through both beats)
	local sumDist, sumH, sumLook, side = (15 + n * 1.5) * wk, 4 * wk, 0.5 * wk, 0
	local reach = if gnd then gReach else math.max(4, heroHalfX) -- the rider's spread wings, or a mount wider than them (Day 6)
	for _, p in f.pets do
		if p.model ~= hero and p.goal then
			reach = math.max(reach, math.abs(p.goal.X) + petExt(p.model).X * 0.5)
		end
	end
	sumDist, side = beside(sumDist, sumH - sumLook, reach)

	finish({ token = token, payload = payload, f = f, conns = conns, mark = mark, homeCF = homeCF, landingCF = landingCF,
		focus = wideFocus, dist = sumDist, high = sumH, look = sumLook, side = side, burst = landing, pets = n })
end

-- runs a reveal; a newer one supersedes an older one
local function start(landingCF: CFrame, fn: (token: number) -> ()): number
	cutsceneToken += 1
	local token = cutsceneToken
	task.spawn(function()
		local ok, err = pcall(fn, token)
		-- early returns (superseded or aborted reveals) and errors skip play's own disconnect: drop them here
		local conns = playConns[token]
		playConns[token] = nil
		if conns then
			for _, c in conns do
				c:Disconnect()
			end
		end
		if not ok then
			-- this reveal's render step, even when a newer reveal has taken over (unbinding an unknown name is a no-op)
			RunService:UnbindFromRenderStep("ConstellationCutscene" .. token)
			warn("[CutsceneClient] reveal failed: " .. tostring(err))
			if cutsceneToken == token then
				if activeFall then
					stopFall(activeFall) -- unbind the render step and give the joints back
					activeFall = nil
				end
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
	return token
end

-- the wake-up that is still falling without its data, and which reveal it is
local open: { payload: Payload? }? = nil
local openToken = 0

local function wake(payload: Payload?, landingCF: CFrame, direct: boolean?)
	local box: { payload: Payload? } = { payload = payload }
	open = box
	openToken = start(landingCF, function(token: number)
		playWake(token, box, landingCF, direct)
	end)
end

-- stamina 0: the fall starts at once, whether the run's pets are known yet or not (only the wake-up reveal can do that)
function M.BeginFall(landingCF: CFrame)
	if styleOf() == "Wake" then
		wake(nil, landingCF, false)
	end
end

-- The run's pets: handed to the fall that waits for them, or a new reveal.
function M.PlayReveal(payload: Payload, landingCF: CFrame, direct: boolean?)
	local box = open
	if box and not box.payload and openToken == cutsceneToken and not direct then
		box.payload = payload
	elseif styleOf() == "Wake" then
		local late = if direct then tonumber(localPlayer():GetAttribute("QA_RevealDelay")) or 0 else 0
		wake(if late > 0 then nil else payload, landingCF, direct)
		if late > 0 then -- Studio QA: the data comes this late, or never above 60
			local mine = open :: any
			task.delay(late, function()
				mine.payload = if late < 60 then payload else nil
			end)
		end
	else
		start(landingCF, function(token: number)
			play(token, payload, landingCF, direct)
		end)
	end
end

-- Day 20 (Fly & Save Pets): PetDropReveal { Phase = "Result" } from FlightClient. A pick's (or the timeout's) result
-- waits here for the running wake-up; the pets of a call-back have a scene in the hub.
function M.RescueResult(msg: any)
	if type(msg) ~= "table" or type(msg.RunId) ~= "string" then
		return
	end
	if msg.How ~= "CallBack" then
		rescueResults[msg.RunId] = msg
		return
	end
	RescueUI.HideCallBack()
	local back, with = {}, {} -- those that came back, and those of this landing he had already
	for s, pet in if type(msg.Saved) == "table" and type(msg.Pets) == "table" then msg.Pets else {} do
		table.insert(if table.find(msg.Saved, s) then back else with, pet)
	end
	local n = #back
	if n == 0 then
		return
	end
	State.Toast("Info", { Text = string.format("Called back! +%d pet%s saved", n, if n == 1 then "" else "s") })
	ctx.Get("Cinematics").Request("CallBack", { Pets = back, With = with }) -- Cine/SetsCallBack
end

-- Stops a running reveal without returning (FlightClient abort: death, server forfeit).
function M.Abort()
	cutsceneToken += 1
	RescueUI.Hide(true)
	RescueUI.HideCallBack(true)
	if activeFall then
		stopFall(activeFall)
		activeFall = nil
	end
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
	if RunService:IsStudio() then
		WakeSets.QA(localPlayer())
	end
	-- the last run's answers go as the next run starts. Not at the landing: a phone that was away for a while gets offer and answer
	-- together, before it has landed
	State.Signals.RunStarted:Connect(function()
		table.clear(rescueResults)
	end)
	-- the fall film's set: its skies load during the flight, the section's crash plain is built while the player stalls
	local zone = 1
	State.Signals.ZoneEntered:Connect(function(id: number)
		zone = id
	end)
	-- Beat 0 (stamina 0): the letterbox bars slide in with the stall, before the reveal payload arrives; a run that ends
	-- without a reveal takes them back out (DynamicHUD fades the flight gauges on the same change)
	State.Signals.FlightStateChanged:Connect(function(new: string)
		if new == "Flying" then
			FallStage.Prepare()
		elseif new == "Diving" then
			uiCall("SetBars", true)
			if styleOf() == "Wake" then
				WakeSets.Prepare(zone)
			end
		elseif new == "Hub" then
			uiCall("SetBars", false)
			GuiService.TouchControlsEnabled = true -- never leave a phone without controls in the hub
		end
	end)
	-- Studio-only QA seam (tools/reveal_check.py): LocalPlayer attribute QAReveal = JSON Payload plays that reveal at
	-- the player's feet without a flight (IsStudio is false on live servers)
	if RunService:IsStudio() then
		local lp = localPlayer()
		-- Day 20 (tools/rescue_probe.py): QARescueResult = JSON of a PetDropReveal Result, as if the server sent it;
		-- QARescueTap = "n", "double:n", "hover:n" (or "peek:n"), "swipe" or "skip" for the running choice (WakeReveal.QATap)
		lp:GetAttributeChangedSignal("QARescueResult"):Connect(function()
			local raw = lp:GetAttribute("QARescueResult")
			if type(raw) == "string" and raw ~= "" then
				local ok, msg = pcall(function()
					return game:GetService("HttpService"):JSONDecode(raw)
				end)
				if ok then
					M.RescueResult(msg)
				end
			end
		end)
		lp:GetAttributeChangedSignal("QARescueTap"):Connect(function()
			local v = lp:GetAttribute("QARescueTap")
			local f = activeFall :: any
			if type(v) == "string" and v ~= "" and f and f.wake and type(f.wake.QATap) == "function" then
				f.wake.QATap(v)
			end
		end)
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
				hrp.CFrame = WorldConfig.Hub.Spawn + Vector3.new(0, 5, 0)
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
					hrp.CFrame = WorldConfig.Hub.Spawn + Vector3.new(0, 5, 0)
					task.wait(0.4)
				end
				-- the fall needs open sky: start 400 studs over the hub, the character goes back home afterwards
				-- QARevealAt = a Vector3 starts it there instead (a stall point in the corridor: tools/reveal_clip.py at=)
				local from = lp:GetAttribute("QARevealAt")
				M.PlayReveal(payload :: any, CFrame.new(if typeof(from) == "Vector3" then from else hrp.Position + Vector3.new(0, 400, -120)), true)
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
