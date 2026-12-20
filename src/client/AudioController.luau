--!strict
-- AudioController (S6, Wave 3): plays every sound key in Shared/AudioConfig (CONTRACTS 8, GDD 6E).
-- Listens State.Signals.Sfx(key, opts) (= ClientState.PlaySfx) and Signals.Duck(on); sets UITheme.sfx so UI presses
-- play UIClick. SoundGroups Music / SFX / UI / Ambience under SoundService with AudioConfig.Groups volumes.
--   opts.Stop = true   stops a key (looped keys fade out: FlightClient stops WindLoop on touchdown / abort)
--   opts.Volume / opts.Pitch override the configured volume / PlaybackSpeed for that play
--   opts.At = BasePart plays it in 3D on that part (one reused Sound per key and part: other players' wings)
-- Per key: pooled Sounds, max 3 at once (the oldest is stolen), Jitter / fixed Pitch / Climb (streak pitch steps),
-- Pair key played with it (two-element rule). WindLoop volume and pitch follow the flight speed (State.Run.S).
-- Music: one playlist per state (Flight = Launching/Flying/Diving, else Hub); switching state pauses one state's
-- track and resumes the other's; AudioConfig.MusicRestGap seconds of silence between tracks; the Settings sliders set each
-- group (MusicVolume 0 stops the music).
-- Duck: Music + Ambience groups drop by DuckDb during cutscenes (Signals.Duck) and for 0.7 s on launch.
-- Moments no other module plays (other modules must not also PlaySfx these): SaluteClink on Signals.Saluted,
-- Purchase / OverdriveStart / CoinGain / UIError on Signals.HubActionResult, EventStart when a major world
-- event begins, Notify on ClosestUpgrade toasts.
local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared", 10) :: Instance
local AudioConfig = require(Shared:WaitForChild("AudioConfig", 10) :: ModuleScript) :: any

local MAX_VOICES = 3
local TOP_SPEED = 250 -- WingsConfig.MAX_SPEED: wind volume / pitch scale against it (tier 1 = quieter wind)
local CLIMB_WINDOW = 1.5 -- s: a repeat inside this window climbs one pitch step
local CLIMB_STEP = 0.055
local CLIMB_MAX = 6
local PERFECT_STEP = 0.06 -- +6% per consecutive Perfect (GDD 6B)
local LAUNCH_DUCK_SECONDS = 0.7
local MUSIC_FADE = 0.6
local FLIGHT_STATES = { Launching = true, Flying = true, Diving = true }
local DUCKED_GROUPS = { "Music", "Ambience" }
local QUIET_ACTIONS = { RequestSnapshot = true, SetFtueStep = true, SetSettings = true, Train = true, ReturnToHub = true, Flap = true }
local OK_SOUNDS: { [string]: string } = {
	BuyWing = "Purchase",
	BuyLevel = "Purchase",
	WorkshopBuy = "Purchase",
	ActivateOverdrive = "OverdriveStart",
	ClaimDaily = "CoinGain",
	ClaimChest = "CoinGain",
	ClaimPlaytime = "CoinGain",
	ClaimRestedBonus = "CoinGain",
	ClaimIndexReward = "CoinGain",
}
local NOTIFY_TOASTS = { ClosestUpgrade = true } -- rare drops sound through LuckBanner

local Sounds: { [string]: any } = AudioConfig.Sounds
local DUCK_FACTOR = 10 ^ ((AudioConfig.DuckDb :: number) / 20)

local AudioController = {}

local State: any = nil
local rng = Random.new()
local groups: { [string]: SoundGroup } = {}
local pools: { [string]: { Sound } } = {}
local started: { [Sound]: number } = {} -- os.clock() of each voice's last Play
local loops: { [string]: Sound } = {}
local loopToken: { [string]: number } = {}
local fading: { [string]: boolean } = {} -- looped key fading out (step must not touch its volume)
local climbStep: { [string]: number } = {}
local climbAt: { [string]: number } = {}
local warned: { [string]: boolean } = {}
local perfectStreak = 0

-- music
local tracks: { [string]: Sound } = {}
local keyOf: { [Sound]: string } = {}
local current: { [string]: Sound? } = {} -- per music state: the track in progress (paused while the other state plays)
local nextIndex: { [string]: number } = { Hub = 0, Flight = 0 }
local restUntil: { [string]: number } = { Hub = 0, Flight = 0 }
local musicState = "Hub"
local musicToken = 0
local musicOn = true
local userVolume: { [string]: number } = {} -- SoundGroup name -> the Settings slider (0 to 1)

-- duck
local duckCutscene = false
local duckLaunch = false
local duckToken = 0
local ducked = false

-- wind
local windLastS = 0
local windSmooth = 0

local function warnOnce(key: string, msg: string)
	if not warned[key] then
		warned[key] = true
		warn("[AudioController] " .. msg)
	end
end

local function tween(inst: Instance, seconds: number, props: { [string]: any }): Tween
	local tw = TweenService:Create(inst, TweenInfo.new(seconds, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), props)
	tw:Play()
	return tw
end

local function newSound(key: string, def: any): Sound
	local s = Instance.new("Sound")
	s.Name = "Sfx_" .. key
	s.SoundId = def.Id
	s.Volume = def.Volume
	s.Looped = def.Looped == true
	s.SoundGroup = groups[def.Group] or groups.SFX
	s.Parent = SoundService
	return s
end

-- PlaybackSpeed for one play: opts.Pitch, else fixed Pitch x (climb step or jitter) x Perfect streak.
local function pitchFor(key: string, def: any, opts: any?): number
	if opts and type(opts.Pitch) == "number" then
		return opts.Pitch
	end
	local p = def.Pitch or 1
	if def.Climb then
		local now = os.clock()
		local step = if now - (climbAt[key] or -math.huge) <= CLIMB_WINDOW then math.min((climbStep[key] or 0) + 1, CLIMB_MAX) else 0
		climbStep[key], climbAt[key] = step, now
		if step > 0 then
			return p * (1 + CLIMB_STEP * step)
		end
	end
	if def.Jitter then
		p *= rng:NextNumber(def.Jitter[1], def.Jitter[2])
	end
	if key == "TimingPerfect" then
		p *= 1 + PERFECT_STEP * math.clamp(perfectStreak - 1, 0, 5)
	end
	return p
end

local function stopLoop(key: string, seconds: number)
	local s = loops[key]
	if not s or not s.IsPlaying then
		return
	end
	loopToken[key] = (loopToken[key] or 0) + 1
	local token = loopToken[key]
	fading[key] = true
	tween(s, seconds, { Volume = 0 }).Completed:Once(function()
		if loopToken[key] == token then
			s:Stop()
		end
	end)
end

local function play(key: string, opts: any?, isPair: boolean?)
	local def = Sounds[key]
	if not def then
		warnOnce(key, "unknown sound key " .. tostring(key))
		return
	end
	if def.Group == "Music" then
		return -- music keys belong to the playlists below
	end
	local stop = opts ~= nil and opts.Stop == true
	if def.Pair and not isPair and not stop then
		play(def.Pair, nil, true)
	end
	if def.Id == "" then
		return
	end
	if opts and typeof(opts.At) == "Instance" and not def.Looped then
		local at = opts.At :: Instance
		local s = at:FindFirstChild("Sfx_" .. key) :: Sound?
		if not s then
			local n = newSound(key, def)
			n.RollOffMode = Enum.RollOffMode.InverseTapered
			n.RollOffMinDistance, n.RollOffMaxDistance = 12, 90
			n.Parent = at
			s = n
		end
		local v = s :: Sound
		v.Volume = tonumber(opts.Volume) or def.Volume
		v.PlaybackSpeed = pitchFor(key, def, opts)
		v.TimePosition = 0
		v:Play()
		return
	end
	local volume = if opts and type(opts.Volume) == "number" then opts.Volume else def.Volume
	if def.Looped then
		if stop then
			stopLoop(key, 0.4)
			return
		end
		local s = loops[key]
		if not s then
			s = newSound(key, def)
			loops[key] = s
		end
		local loop = s :: Sound
		loopToken[key] = (loopToken[key] or 0) + 1 -- cancels a pending fade-out stop
		fading[key] = nil
		loop.Volume = volume
		loop.PlaybackSpeed = pitchFor(key, def, opts)
		if not loop.IsPlaying then
			loop:Play()
		end
		return
	end
	local pool = pools[key]
	if not pool then
		pool = {}
		pools[key] = pool
	end
	if stop then
		for _, v in pool do
			v:Stop()
		end
		return
	end
	local voice: Sound? = nil
	for _, v in pool do
		if not v.IsPlaying then
			voice = v
			break
		end
	end
	if not voice then
		if #pool < MAX_VOICES then
			voice = newSound(key, def)
			table.insert(pool, voice :: Sound)
		else
			local oldest = pool[1]
			for _, v in pool do
				if (started[v] or 0) < (started[oldest] or 0) then
					oldest = v
				end
			end
			voice = oldest
		end
	end
	local s = voice :: Sound
	s.Volume = volume
	s.PlaybackSpeed = pitchFor(key, def, opts)
	s.TimePosition = 0
	started[s] = os.clock()
	s:Play()
end

local function groupVolume(name: string): number
	local v = (AudioConfig.Groups[name] :: number) * (userVolume[name] or 1)
	return if ducked and table.find(DUCKED_GROUPS, name) then v * DUCK_FACTOR else v
end

-- the three Settings sliders: Music, Sound Effects (game sounds and buttons) and Ambience
local function setVolumes(settings: any)
	local sfx = tonumber(settings.SfxVolume) or 1
	userVolume.Music, userVolume.Ambience = tonumber(settings.MusicVolume) or 1, tonumber(settings.AmbienceVolume) or 1
	userVolume.SFX, userVolume.UI = sfx, sfx
	for name, g in groups do
		tween(g, 0.1, { Volume = groupVolume(name) })
	end
end

-- duck: Music + Ambience groups drop by DuckDb while a cutscene or the launch burst holds it
local function applyDuck()
	local want = duckCutscene or duckLaunch
	if want == ducked then
		return
	end
	ducked = want
	local seconds = if want then 0.1 else AudioConfig.DuckRelease
	for _, name in DUCKED_GROUPS do
		local g = groups[name]
		if g then
			tween(g, seconds, { Volume = groupVolume(name) })
		end
	end
end

local function launchDuck()
	duckLaunch = true
	duckToken += 1
	local token = duckToken
	applyDuck()
	task.delay(LAUNCH_DUCK_SECONDS, function()
		if duckToken == token then
			duckLaunch = false
			applyDuck()
		end
	end)
end

-- music ------------------------------------------------------------------------------------------------------------

local function stateOfTrack(key: string): string
	for state, list in AudioConfig.Playlists do
		if table.find(list, key) then
			return state
		end
	end
	return "Hub"
end

local function startNext(state: string)
	local list = AudioConfig.Playlists[state]
	if not list then
		return
	end
	for _ = 1, #list do
		nextIndex[state] = nextIndex[state] % #list + 1
		local key = list[nextIndex[state]]
		local s = tracks[key]
		if s then
			current[state] = s
			s.TimePosition = 0
			s.Volume = 0
			s:Play()
			tween(s, MUSIC_FADE * 2, { Volume = Sounds[key].Volume })
			return
		end
	end
end

local function resumeOrStart(state: string)
	musicToken += 1
	if not musicOn or state ~= musicState then
		return
	end
	local s = current[state]
	if s then
		s:Resume()
		tween(s, MUSIC_FADE, { Volume = Sounds[keyOf[s]].Volume })
		return
	end
	local wait = restUntil[state] - os.clock()
	if wait <= 0 then
		startNext(state)
		return
	end
	local token = musicToken
	task.delay(wait, function()
		if token == musicToken and musicOn and musicState == state and not current[state] then
			startNext(state)
		end
	end)
end

local function pauseTrack(s: Sound?)
	if not s or not s.IsPlaying then
		return
	end
	local track = s :: Sound
	tween(track, MUSIC_FADE, { Volume = 0 }).Completed:Once(function()
		-- a quick switch back resumes the same track before the fade ends: keep it playing then
		if current[musicState] ~= track or not musicOn then
			track:Pause()
		end
	end)
end

local function onTrackEnded(state: string, s: Sound)
	if current[state] ~= s then
		return
	end
	current[state] = nil
	local gap = AudioConfig.MusicRestGap
	restUntil[state] = os.clock() + rng:NextNumber(gap[1], gap[2])
	if state == musicState then
		resumeOrStart(state)
	end
end

local function setMusicState(state: string)
	if state == musicState then
		return
	end
	pauseTrack(current[musicState])
	musicState = state
	resumeOrStart(state)
	local amb = loops.AmbienceHub
	if amb then
		if state == "Hub" then
			play("AmbienceHub", { Volume = 0 })
			tween(amb, 1, { Volume = Sounds.AmbienceHub.Volume })
		else
			stopLoop("AmbienceHub", 0.8)
		end
	end
end

local function setMusicOn(on: boolean)
	if on == musicOn then
		return
	end
	musicOn = on
	if on then
		resumeOrStart(musicState)
	else
		musicToken += 1
		pauseTrack(current[musicState])
	end
end

-- per-frame: WindLoop follows the flight speed (no allocations; early out when the wind is not playing)
local function step(dt: number)
	local s = loops.WindLoop
	if not s or not s.IsPlaying or fading.WindLoop or dt <= 0 then
		return
	end
	local run = State.Run
	local f = 0
	if run then
		f = math.clamp((run.S - windLastS) / dt / TOP_SPEED, 0, 1)
		windLastS = run.S
	end
	windSmooth += (f - windSmooth) * math.min(1, dt * 4)
	s.Volume = Sounds.WindLoop.Volume * (0.3 + 0.7 * windSmooth)
	s.PlaybackSpeed = 0.8 + 0.4 * windSmooth
end

-- module --------------------------------------------------------------------------------------------------------------

function AudioController.Init(c: any)
	State = c.State
	local okAcoustic, acoustic = pcall(function(): any
		return (SoundService :: any).AcousticSimulationEnabled
	end)
	if okAcoustic and acoustic == true then
		warnOnce("acoustic", "SoundService.AcousticSimulationEnabled is true; set it false in Studio (GDD 6E)")
		pcall(function()
			(SoundService :: any).AcousticSimulationEnabled = false
		end)
	end
	for name, volume in AudioConfig.Groups do
		local found = SoundService:FindFirstChild(name)
		local g: SoundGroup
		if found and found:IsA("SoundGroup") then
			g = found
		else
			g = Instance.new("SoundGroup")
			g.Name = name
			g.Parent = SoundService
		end
		g.Volume = volume
		groups[name] = g
	end
	for key, def in Sounds do
		if def.Id ~= "" then
			if def.Group == "Music" then
				local s = newSound(key, def)
				tracks[key] = s
				keyOf[s] = key
				local state = stateOfTrack(key)
				s.Ended:Connect(function()
					onTrackEnded(state, s)
				end)
			elseif not def.Looped then
				pools[key] = { newSound(key, def) }
			end
		end
	end

	local S = State.Signals
	S.Sfx:Connect(function(key: string, opts: any)
		play(key, if type(opts) == "table" then opts else nil)
	end)
	S.Duck:Connect(function(on: boolean)
		duckCutscene = on == true
		applyDuck()
	end)
	S.LaunchResolved:Connect(function(timing: string, _offset: number, streak: number)
		perfectStreak = if timing == "Perfect" and type(streak) == "number" then streak else 0
	end)
	S.FlightStateChanged:Connect(function(newState: string)
		if newState == "Launching" then
			launchDuck()
		end
		setMusicState(if FLIGHT_STATES[newState] then "Flight" else "Hub")
	end)
	S.RunStarted:Connect(function(run: any)
		windLastS = if type(run) == "table" and type(run.S) == "number" then run.S else 0
		windSmooth = 0
	end)
	S.SettingsChanged:Connect(function(settings: any)
		if type(settings) == "table" then
			setVolumes(settings)
			setMusicOn((tonumber(settings.MusicVolume) or 1) > 0)
		end
	end)
	S.Saluted:Connect(function(_source: Player, boosted: boolean)
		play("SaluteClink", if boosted then { Pitch = 1.12 } else nil)
	end)
	S.HubActionResult:Connect(function(action: string, ok: boolean, info: any)
		if not ok then
			if not QUIET_ACTIONS[action] then
				play("UIError")
			end
			return
		end
		local key = OK_SOUNDS[action]
		if not key and (action == "CollectAll" or action == "CollectSlot") and type(info) == "table" then
			key = if (tonumber(info.Collected) or 0) > 0 then "CoinGain" else nil
		end
		if key then
			play(key)
		end
	end)
	local lastEvent: string? = nil
	S.WorldEvent:Connect(function(ev: any)
		local active = if type(ev) == "table" and type(ev.activeEvent) == "string" then ev.activeEvent else nil
		if active and active ~= lastEvent then
			play("EventStart")
		end
		lastEvent = active
	end)
	S.Toast:Connect(function(kind: string)
		if NOTIFY_TOASTS[kind] then
			play("Notify")
		end
	end)

	local ui = Shared:FindFirstChild("UI")
	local themeMS = ui and ui:FindFirstChild("UITheme")
	local okTheme: boolean, UITheme: any = false, nil
	if themeMS and themeMS:IsA("ModuleScript") then
		okTheme, UITheme = pcall(require, themeMS)
	end
	if okTheme and type(UITheme) == "table" then
		(UITheme :: any).sfx = function(name: string)
			play(if name == "click" then "UIClick" else name)
		end
	else
		warnOnce("theme", "UITheme not loaded: UI clicks fall back to HUDController's hook")
	end

	setVolumes(State.Settings)
	musicOn = (tonumber(State.Settings.MusicVolume) or 1) > 0
	RunService.Heartbeat:Connect(c.PerfStats.Wrap("AudioController", step))
end

function AudioController.Start(_c: any)
	if loops.AmbienceHub == nil and Sounds.AmbienceHub and Sounds.AmbienceHub.Id ~= "" then
		play("AmbienceHub")
	end
	resumeOrStart(musicState)
	local preload: { Instance } = {}
	for _, pool in pools do
		table.insert(preload, pool[1])
	end
	local ok, err = pcall(function()
		ContentProvider:PreloadAsync(preload)
	end)
	if not ok then
		warnOnce("preload", "PreloadAsync failed: " .. tostring(err))
	end
end

return AudioController
