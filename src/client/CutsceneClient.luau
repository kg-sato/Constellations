--!strict
-- CutsceneClient (S2, Wave 1): the landing reveal (CONTRACTS 11 step 7 + 11b). FlightClient calls
-- PlayReveal(payload, landingCFrame) after touchdown with the buffered PetDropReveal payload.
-- Beats by rarity (PetsConfig RevealSeconds: Pop 0.8 s, GoldBeam 3 s, DarkOrbit 5 s, Blackout 7.5 s), rarest last;
-- Legendary+ get an anticipation (Lighting darkens: Legendary 60 %, Mythic 85 %, Secret full night, never a black UI
-- frame), a music duck and their own camera shot (DarkOrbit = one full orbit). SKIP only when every pet is already in
-- the index. Summary -> ContinuePressed (AutoSkip / AutoTest continue by themselves) -> HubAction("ReturnToHub") ->
-- cleanup -> FlightState "Hub" -> RevealFinished. Token-guarded; every wait has a timeout.
-- landingCFrame convention: position = landing point, LookVector = flight direction (-Z); the camera sits on the
-- +Z side, the player faces the camera and the pets spawn between them (PetVisualController.SpawnRevealPets).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local PetsConfig = require(Config:WaitForChild("PetsConfig", 10) :: ModuleScript) :: any
local FlightFolder = (script.Parent :: Instance):WaitForChild("Flight", 10) :: Instance
local LightingFx = require(FlightFolder:WaitForChild("LightingFx", 10) :: ModuleScript) :: any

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
local NIGHT = Color3.fromRGB(8, 8, 18)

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

local function shot(focus: Vector3, distance: number, height: number, lookHeight: number, fov: number, orbit: number?, rate: number?)
	local cam = camera()
	if cam and type(cam.SetCutsceneShot) == "function" then
		cam.SetCutsceneShot({ Focus = focus, Yaw = 0, Distance = distance, Height = height, LookHeight = lookHeight, Fov = fov, OrbitSpeed = orbit, Rate = rate })
	end
end

local function darkTarget(snap: any, d: number): { [string]: any }
	local t: { [string]: any } = {
		Brightness = (snap.Brightness or 2) * (1 - d * 0.9),
		Ambient = (snap.Ambient or Color3.new(0.5, 0.5, 0.5)):Lerp(NIGHT, d),
		OutdoorAmbient = (snap.OutdoorAmbient or Color3.new(0.5, 0.5, 0.5)):Lerp(NIGHT, d),
		ExposureCompensation = (snap.ExposureCompensation or 0) - 1.2 * d,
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

local function petName(pet: any): string
	local def = PetsConfig.Get(tostring(pet.SpeciesId))
	return if def then def.Name else tostring(pet.SpeciesId)
end

local function cleanup(landingCF: CFrame)
	local pvc = if ctx then ctx.Get("PetVisualController") else nil
	if pvc and type(pvc.SpawnRevealPets) == "function" then
		pcall(pvc.SpawnRevealPets, {}, landingCF) -- an empty list clears the reveal pets and their VFX
	end
	uiCall("Hide")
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
	local cam = camera()
	if cam and type(cam.SetMode) == "function" then
		cam.SetMode("Cutscene")
	end
	shot(wideFocus, 15 + n * 1.5, 6, 2.5, 60, 0.06, 4)

	local snap = LightingFx.Capture()
	local top = if n > 0 then rarityOf(pets[n]) else nil
	local topDark = if top then DARKNESS[top.Reveal] else nil
	local anticipation = 0
	if topDark then
		-- build-up before anything pops: lights go down, music ducks, camera pushes in
		anticipation = math.min(1.2, top.RevealSeconds * 0.3)
		Signals.Duck:Fire(true)
		LightingFx.TweenTo(darkTarget(snap, topDark), anticipation)
		shot(wideFocus, 11 + n, 3, 3, 55, 0, 2)
		if not sleep(token, anticipation) then
			return
		end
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
		if pvc and type(pvc.PlayRevealBurst) == "function" then
			pcall(pvc.PlayRevealBurst, pos, pet.Rarity)
		end
		local beat = r.RevealSeconds
		if dark then
			Signals.Duck:Fire(true)
			LightingFx.TweenTo(darkTarget(snap, dark), 0.4)
			local orbit = if r.Reveal == "DarkOrbit" then 2 * math.pi / math.max(1, beat - anticipation) else 0.25
			shot(pos, 10, 2.5, 3, 52, orbit, 3)
			if i == n then
				beat = math.max(0.8, beat - anticipation)
			end
		else
			-- REF-156 frames the popped pet large: closer than the wide shot, scaled with the Giant / Colossal size roll
			local size = math.clamp(tonumber(pet.Scale) or 1, 1, 2.5)
			shot(pos, 7 * size ^ 0.8, 2.5 * size ^ 0.8, 1.2 * size, 56, 0.08, 6)
		end
		if not sleep(token, if skipped then SKIPPED_BEAT else beat, function(): boolean
			return skipped
		end) then
			for _, c in conns do
				c:Disconnect()
			end
			return
		end
		if dark then
			LightingFx.TweenTo(snap, 0.6)
			Signals.Duck:Fire(false)
		end
	end
	uiCall("SetSkipVisible", false)
	LightingFx.TweenTo(snap, 0.6)
	Signals.Duck:Fire(false)

	-- summary
	local rewards = if type(payload.Rewards) == "table" then payload.Rewards else {}
	shot(wideFocus, 15 + n * 1.5, 6, 2.5, 60, 0.06, 2)
	local continued = false
	if revealUI and revealUI.ContinuePressed then
		table.insert(conns, revealUI.ContinuePressed:Connect(function()
			continued = true
		end))
	end
	local auto = autoContinue()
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
	uiCall("Hide")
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
