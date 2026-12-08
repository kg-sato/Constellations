--!strict
-- CutsceneClient (S2, Wave 1): the landing reveal (CONTRACTS 11 step 7 + 11b). FlightClient calls
-- PlayReveal(payload, landingCFrame) after touchdown with the buffered PetDropReveal payload.
-- Beats by rarity (PetsConfig RevealSeconds: Pop 0.8 s, GoldBeam 3 s, DarkOrbit 5 s, Blackout 7.5 s), rarest last;
-- Legendary+ get an anticipation (Lighting darkens: Legendary 60 %, Mythic 85 %, Secret full night, never a black UI
-- frame), a music duck and their own camera shot (DarkOrbit = one full orbit). SKIP only when every pet is already in
-- the index. Summary -> ContinuePressed (AutoSkip / AutoTest continue by themselves) -> HubAction("ReturnToHub") ->
-- cleanup -> FlightState "Hub" -> RevealFinished. Token-guarded; every wait has a timeout.
-- Day 2: letterbox bars slide in and the HUD hides for the whole reveal; darkening never drops Exposure more than
-- 0.35 and keeps an ambient floor (no black pets); RevealStage.Fit lights each staged pet with a 3-point rig sized
-- from its box. Staged beats: low-angle anticipation with a rising shake (Mythic / Secret also get a teaser line),
-- establishing shot, FOV-punched push-in / orbit, climax pull-out; Secret plays its orb in three beats (rising ticks,
-- crack + shatter at RevealStage.CrackTime, lights up). A first-time section (2-6) gets a 2.5 s milestone card
-- (RevealUI.ShowMilestone) before the summary; it cannot be skipped. ReducedMotion drops shake and FOV changes
-- (CameraController) and the orb jitter / flash (RevealStage).
-- landingCFrame convention: position = landing point, LookVector = flight direction (-Z); the camera sits on the
-- +Z side, the player faces the camera and the pets spawn between them (PetVisualController.SpawnRevealPets).
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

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
local HUB_WAIT = 3
local SKIPPED_BEAT = 0.25
local DARKNESS = { GoldBeam = 0.6, DarkOrbit = 0.85, Blackout = 1 }
local NIGHT = Color3.fromRGB(46, 44, 82) -- darkening target for the ambients: dusk, never black
local EXPOSURE_DROP = 0.35 -- most Exposure ever taken away (Day 2 brief: never -1.2)
-- staged Mythic set ambients: the far stage's spot lights show only ~3-4 s after the camera cuts there (measured
-- 2026-12-08, same Lighting values throughout), so a moonlit ambient has to light the pet from the first frame
local MOONLIT, MOONLIT_OUT = Color3.fromRGB(150, 140, 200), Color3.fromRGB(180, 170, 230)
local MILESTONE_SECONDS = 2.5
local TEASER = { DarkOrbit = "Something ancient stirs in the moonlight...", Blackout = "The void trembles..." }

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

-- close-up on one revealed pet framed by its real size: the whole pet is always in frame, centred in the space above
-- the rarity card (RevealUI.CardTop: about 0.8 of the screen on PC, 0.68 on a phone), and a Giant / Colossal roll
-- fills more of it from a lower camera so it still reads big (fill 0.58 / 0.67 / 0.74 of the height, capped by that
-- space). The model may still be popping, so its box is scaled up to the RevealScale it will end at. Orbiting shots
-- keep the widest side in frame.
local function petShot(model: Model?, pet: any, fallback: Vector3, fov: number, orbit: number, rate: number, orbiting: boolean, snap: boolean?)
	local size = math.clamp(tonumber(pet.Scale) or 1, 1, 2.5)
	local ok, cardTop = pcall(function(): number?
		return if revealUI and type(revealUI.CardTop) == "function" then revealUI.CardTop() else nil
	end)
	-- top clears the letterbox bar (RevealUI BAR_H 0.09) as well as the screen edge
	local top, bottom = 0.13, math.clamp((if ok and type(cardTop) == "number" then cardTop else 0.8) - 0.02, 0.5, 0.9)
	local fill = math.min(0.58 * size ^ 0.27, (bottom - top) * 0.92)
	local center, ext = fallback + Vector3.new(0, 2.5 * size, 0), Vector3.new(5, 5, 5) * size
	if model and model.Parent then
		local cf, sz = model:GetBoundingBox()
		local pivot = model:GetPivot().Position
		local final, cur = tonumber(model:GetAttribute("RevealScale")), model:GetScale()
		local k = if final and cur > 0 then final / cur else 1
		center, ext = pivot + (cf.Position - pivot) * k, sz * k
	end
	local cam = workspace.CurrentCamera
	local vp = if cam then cam.ViewportSize else Vector2.new(16, 9)
	local aspect = if vp.Y > 0 then vp.X / vp.Y else 16 / 9
	local t = 2 * math.tan(math.rad(fov) / 2)
	local side = if orbiting then math.max(ext.X, ext.Z) else ext.X
	local depth = if orbiting then side else ext.Z
	local dist = math.max(ext.Y / fill, side / (0.75 * aspect)) / t + depth * 0.3
	local lift = 0.12 - 0.04 * (size - 1) -- 0.12 of the distance above the pet's centre, 0.06 for a Colossal
	shot(center, dist, lift * dist, -(0.5 - (top + bottom) / 2) * t * dist, fov, orbit, rate, snap)
end

local function darkTarget(snap: any, d: number): { [string]: any }
	local t: { [string]: any } = {
		Brightness = (snap.Brightness or 2) * (1 - d * 0.55),
		Ambient = (snap.Ambient or Color3.new(0.5, 0.5, 0.5)):Lerp(NIGHT, d * 0.75),
		OutdoorAmbient = (snap.OutdoorAmbient or Color3.new(0.5, 0.5, 0.5)):Lerp(NIGHT, d * 0.75),
		ExposureCompensation = (snap.ExposureCompensation or 0) - EXPOSURE_DROP * d,
	}
	if d >= 0.85 then
		t.ClockTime = 0
	end
	return t
end

-- fallback text (no RevealUI): one centred label, FredokaOne + black stroke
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
	uiCall("SetBars", not on)
end

local function petName(pet: any): string
	local def = PetsConfig.Get(tostring(pet.SpeciesId))
	return if def then def.Name else tostring(pet.SpeciesId)
end

local function cleanup(landingCF: CFrame)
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

local function play(token: number, payload: Payload, landingCF: CFrame)
	local Signals = State.Signals
	State.SetFlightState("Revealing")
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
	local landing = landingCF.Position
	local wideFocus = landing + Vector3.new(0, 0, 3)
	-- wide shots pull back for a Giant / Colossal pet so it stays whole next to the player
	local big = 1
	for _, p in pets do
		big = math.max(big, math.clamp(tonumber(p.Scale) or 1, 1, 2.5))
	end
	local wk = big ^ 0.9
	local cam = camera()
	if cam and type(cam.SetMode) == "function" then
		cam.SetMode("Cutscene")
	end
	shot(wideFocus, (15 + n * 1.5) * wk, 6 * wk, 2.5 * wk, 60, 0.06, 4)
	setHud(false)

	local snap = LightingFx.Capture()
	local top = if n > 0 then rarityOf(pets[n]) else nil
	local topDark = if top then DARKNESS[top.Reveal] else nil
	local anticipation = 0
	if topDark then
		-- build-up before anything pops: lights go down, music ducks, camera pushes in
		anticipation = math.min(1.2, top.RevealSeconds * 0.3)
		Signals.Duck:Fire(true)
		LightingFx.TweenTo(darkTarget(snap, topDark), anticipation)
		-- low-angle anticipation: the camera drops and looks up while a shake builds
		shot(wideFocus, (11 + n) * wk, 1 * wk, 4 * wk, 50, 0, 2)
		Signals.CameraShake:Fire(0.15 + 0.25 * topDark, anticipation)
		if TEASER[top.Reveal] then
			uiCall("Teaser", TEASER[top.Reveal])
		end
		if not sleep(token, anticipation) then
			return
		end
		uiCall("Teaser", nil)
	elseif not sleep(token, 0.2) then
		return
	end

	local models: { Model } = {}
	local pvc = if ctx then ctx.Get("PetVisualController") else nil
	if n > 0 and pvc and type(pvc.SpawnRevealPets) == "function" then
		local ok, res = pcall(pvc.SpawnRevealPets, pets, landingCF)
		if ok and type(res) == "table" then
			models = res
		else
			warn("[CutsceneClient] SpawnRevealPets failed: " .. tostring(res))
		end
	end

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
	local fromStage = false -- the camera is on a RevealStage set 3,000+ studs away: cut back instead of gliding
	local beatId = 0 -- guards the delayed push-in of a staged beat

	for i, pet in pets do
		local r = rarityOf(pet)
		local model = models[i]
		local pos = if model and model.Parent then model:GetPivot().Position else landing
		if revealUI then
			uiCall("ShowPet", pet, i, n)
		else
			fallbackText(string.upper(tostring(pet.Rarity)) .. "  " .. petName(pet) .. "!", r.Color)
		end
		local dark = DARKNESS[r.Reveal]
		if r.Reveal == "Blackout" then
			State.PlaySfx("RevealSecret")
		elseif r.Reveal == "DarkOrbit" then
			State.PlaySfx("RevealMythic")
		elseif r.Reveal == "GoldBeam" then
			State.PlaySfx("RevealLegendary")
		else
			State.PlaySfx("RevealPop")
		end
		beatId += 1
		local beat = r.RevealSeconds
		if dark and i == n then
			beat = math.max(0.8, beat - anticipation)
		end
		-- QA only: hold staged beats (half on the wide shot) for screen captures; 0 on live servers
		local hold = if dark and RunService:IsStudio() then tonumber(localPlayer():GetAttribute("QA_RevealHold")) or 0 else 0
		beat += hold
		-- Legendary+ cut to their built set (RevealStage, REF-157..162) and the pet moves there for its beat
		local home: CFrame? = nil
		if dark and model and model.Parent and RevealStage and pvc and type(pvc.MoveRevealPet) == "function" then
			local okShow, spot = pcall(RevealStage.Show, r.Reveal, if skipped then SKIPPED_BEAT else beat, State.Settings.ReducedMotion == true)
			if okShow and typeof(spot) == "CFrame" then
				home = pvc.MoveRevealPet(model, spot)
				pos = spot.Position
				pcall(RevealStage.Fit, model)
				if r.Reveal == "Blackout" then
					-- the orb hides the pet until it cracks: its effects start at the shatter
					local m, myBeat = model, beatId
					task.delay(if skipped then 0 else RevealStage.CrackTime(beat), function()
						if cutsceneToken == token and beatId == myBeat and m.Parent then
							pcall(pvc.PlayRarityVFX, m, "Secret")
						end
					end)
				else
					-- the camera cuts to the stage only after this, so the effects take the stage's camera side (+Z):
					-- placed from the old camera, the Mythic sky column could stand between the new shot and the pet
					pcall(pvc.PlayRarityVFX, model, pet.Rarity, spot.LookVector)
				end
			elseif not okShow then
				warn("[CutsceneClient] RevealStage.Show failed: " .. tostring(spot))
			end
		end
		if pvc and type(pvc.PlayRevealBurst) == "function" and not (home and r.Reveal == "Blackout") then
			pcall(pvc.PlayRevealBurst, pos, pet.Rarity)
		end
		if dark then
			Signals.Duck:Fire(true)
			-- the sky temple is bright (REF-157); the rune arena and the crystal void stay dark
			local target = if home and r.Reveal == "GoldBeam" then snap else darkTarget(snap, dark)
			if home and r.Reveal == "DarkOrbit" then
				target.Ambient, target.OutdoorAmbient = MOONLIT, MOONLIT_OUT
			end
			LightingFx.TweenTo(target, 0.4)
			local orbit = if r.Reveal == "DarkOrbit" then 2 * math.pi / math.max(1, beat) else 0.25
			if home then
				-- establishing shot of the whole set first (the built place is the point), then an eased push-in with an
				-- FOV punch, and a climax pull-out near the end of the beat
				local m, p, myBeat = model, pet, beatId
				local live = beat - hold
				local secret = r.Reveal == "Blackout"
				local crack = if secret then RevealStage.CrackTime(beat) else 0
				-- Secret: the orb wraps the pet (RevealStage.Fit radius ~0.54 of the pet's final box diagonal), so its
				-- shots frame the orb, not the pet inside it
				local orbR, orbLift = 0, 0
				if secret and m and m.Parent then
					local cf, sz = m:GetBoundingBox()
					local final, cur = tonumber(m:GetAttribute("RevealScale")), m:GetScale()
					local k = if final and cur > 0 then final / cur else 1
					-- only the box offset from the pivot grows with the pop; scaling the pivot's own lift (a Flying pet
					-- stands 1.2 up) by k (~20 at pop start) aimed the camera ~25 studs above the orb
					local py = m:GetPivot().Position.Y
					orbR, orbLift = math.max(3, 0.54 * sz.Magnitude * k), (cf.Position.Y - py) * k + (py - pos.Y)
				end
				-- Secret frames the orb itself (looking 10 studs up put a Normal pet's orb behind the rarity card)
				shot(pos, math.max(if secret then 26 else 36, orbR * 4.6 + 8), math.max(9, orbR * 0.9), if secret then orbLift else 10, 62, 0.05, 4, true)
				local function at(sec: number, fn: () -> ())
					task.delay(sec, function()
						if cutsceneToken == token and beatId == myBeat and not skipped then
							fn()
						end
					end)
				end
				local pushAt = if secret then math.max(0.3, crack - 1.2) else math.min(1.4, live * 0.4) + hold * 0.5
				at(pushAt, function()
					if orbR > 0 then
						shot(pos, orbR * 3.3 + 6, orbLift + orbR * 0.35, orbLift, 52, 0.15, 2.5, false)
					else
						petShot(m, p, pos, 52, orbit, 2.5, true)
					end
					Signals.FovPunch:Fire(48, 0.35)
				end)
				if secret then
					-- (a) rising ticks and a growing shake into the crack, (b) crack, shatter and lights up
					for i = 1, 6 do
						at(crack * (i - 1) / 6, function()
							State.PlaySfx("TimingTick", { Pitch = 0.8 + i * 0.14 })
							Signals.CameraShake:Fire(0.1 + i * 0.07, crack / 6 + 0.1)
						end)
					end
					at(crack, function()
						State.PlaySfx("EggCrack")
						State.PlaySfx("GateShatter")
						Signals.CameraShake:Fire(1.2, 0.5)
						Signals.FovPunch:Fire(64, 0.4)
						LightingFx.TweenTo(darkTarget(snap, 0.35), 0.8)
						petShot(m, p, pos, 54, orbit, 2, true)
					end)
				end
				at(live * 0.8 + hold, function()
					petShot(m, p, pos, 64, orbit * 0.5, 1.5, true) -- climax pull-out
				end)
			else
				petShot(model, pet, pos, 52, orbit, 3, true)
			end
		else
			-- REF-156 frames the popped pet large: closer than the wide shot, scaled with the Giant / Colossal size roll
			petShot(model, pet, pos, 56, 0.08, 6, false)
		end
		if not sleep(token, if skipped then SKIPPED_BEAT else beat, function(): boolean
			return skipped
		end) then
			for _, c in conns do
				c:Disconnect()
			end
			if home and model then
				pvc.MoveRevealPet(model, home, true)
			end
			if RevealStage then
				RevealStage.Hide()
			end
			return
		end
		fromStage = home ~= nil
		if home and model then
			pvc.MoveRevealPet(model, home, true)
			RevealStage.Hide()
		end
		if dark then
			LightingFx.TweenTo(snap, 0.6)
			Signals.Duck:Fire(false)
		end
	end
	uiCall("SetSkipVisible", false)
	LightingFx.TweenTo(snap, 0.6)
	Signals.Duck:Fire(false)

	-- first-time section milestone (sections 2-6): its own 2.5 s beat before the summary, never skipped
	local bt = payload.Breakthrough
	if type(bt) == "table" and (tonumber(bt.ZoneId) or 0) >= 2 then
		shot(wideFocus, (13 + n) * wk, 3.5 * wk, 3 * wk, 58, 0.12, 3, fromStage)
		fromStage = false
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
		if not sleep(token, MILESTONE_SECONDS) then
			return
		end
		uiCall("HideMilestone")
	end

	-- summary
	local rewards = if type(payload.Rewards) == "table" then payload.Rewards else {}
	-- the rewards card sits right of centre (RevealUI.SummaryLeft): frame the player and the new pets in the open
	-- space on its left (a centred card hid the pet row)
	local sumDist, sumH, sumLook, side = (15 + n * 1.5) * wk, 6 * wk, 2.5 * wk, 0
	local okL, cardLeft = pcall(function(): number?
		return if revealUI and type(revealUI.SummaryLeft) == "function" then revealUI.SummaryLeft() else nil
	end)
	local vcam = workspace.CurrentCamera
	if okL and type(cardLeft) == "number" and cardLeft > 0.2 and cardLeft < 0.8 and vcam and vcam.ViewportSize.Y > 0 then
		local d = math.sqrt(sumDist ^ 2 + (sumH - sumLook) ^ 2)
		local width = 2 * d * math.tan(math.rad(60) / 2) * vcam.ViewportSize.X / vcam.ViewportSize.Y
		side = (0.5 - (0.03 + cardLeft) / 2) * width
	end
	shot(wideFocus, sumDist, sumH, sumLook, 60, 0.06, 2, fromStage, side)
	local continued = false
	if revealUI and revealUI.ContinuePressed then
		table.insert(conns, revealUI.ContinuePressed:Connect(function()
			continued = true
		end))
	end
	local auto = autoContinue()
	if n == 0 then
		-- the server rolls no pet for a very short landing (FlightServer MIN_PAID_FRAC); say why instead of nothing
		State.Toast("Info", { Text = "No pet this time. Fly further to find pets!" })
	end
	if revealUI then
		uiCall("ShowSummary", rewards, payload.Breakthrough, newIds)
	else
		fallbackText(string.format("+%d Stardust   +%d Wing Power", tonumber(rewards.Stardust) or 0, tonumber(rewards.WingPower) or 0), nil)
		auto = true
	end
	local waitFor = if auto then (if revealUI then SUMMARY_AUTO_SECONDS else FALLBACK_AUTO_SECONDS) else CONTINUE_CAP
	local alive = sleep(token, waitFor, function(): boolean
		return continued or localPlayer():GetAttribute("ActiveState") == "Hub"
	end)
	for _, c in conns do
		c:Disconnect()
	end
	if not alive then
		return
	end

	-- back to the hub (the server may already have returned us: that reply is ok too)
	if localPlayer():GetAttribute("ActiveState") ~= "Hub" and hubAction then
		hubAction:FireServer("ReturnToHub", nil)
	end
	if not sleep(token, HUB_WAIT, function(): boolean
		return localPlayer():GetAttribute("ActiveState") == "Hub"
	end) then
		return
	end
	cleanup(landingCF)
	State.SetFlightState("Hub")
	Signals.RevealFinished:Fire()
end

-- Starts the reveal; a newer call supersedes an older one.
function M.PlayReveal(payload: Payload, landingCF: CFrame)
	cutsceneToken += 1
	local token = cutsceneToken
	task.spawn(function()
		local ok, err = pcall(play, token, payload, landingCF)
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
	if RevealStage then
		RevealStage.Hide()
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
			local ok, payload = pcall(function()
				return game:GetService("HttpService"):JSONDecode(raw)
			end)
			if ok and type(payload) == "table" then
				M.PlayReveal(payload :: any, CFrame.new(hrp.Position - Vector3.new(0, 3, 0)))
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
