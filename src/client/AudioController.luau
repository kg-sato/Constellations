--!strict
-- AudioController (S6, Wave 3): plays every sound key in Shared/AudioConfig (CONTRACTS 8, GDD 6E).
-- Listens State.Signals.Sfx(key, opts) (= ClientState.PlaySfx); sets UITheme.sfx so UI presses
-- play UIClick. SoundGroups Music / SFX / UI / Ambience under SoundService with AudioConfig.Groups volumes.
--   opts.Stop = true   stops a key (it fades out: FlightClient stops WindLoop on touchdown / abort)
--   opts.Volume / opts.Pitch override the configured volume / PlaybackSpeed for that play (the films' keys: see below)
--   opts.At = BasePart plays it in 3D: it goes where that part goes, and rings out where it was if the part is destroyed
-- Per key: pooled Sounds, max 12 at once (the oldest is stolen), Jitter / fixed Pitch / Climb (streak pitch steps),
-- Pair key played with it, as loud and as far away (two-element rule). WindLoop volume and pitch follow the flight speed (State.Run.S).
-- Music: one playlist per state (Flight = Launching/Flying/Diving, else Hub); switching state pauses one state's
-- track and resumes the other's; a track near its end crosses into the next one; the Settings sliders set each
-- group (MusicVolume 0 stops the music).
-- The music keeps one level (owner, 2026-12-22): nothing turns it down for another sound, the limiter is on the effects alone, and
-- one piece always crosses into the next. A hit is heard over it because of AudioConfig's levels.
-- Films (2026-12-21, docs/FILM_PLAN.md): the same PlaySfx with more options. Each is also a field a key can have in
-- AudioConfig; an option given with the call wins.
--   opts.Volume, opts.Pitch   for the keys of AudioConfig.Films these are factors: 1 (or left out) = as set there, 0.5 = half as
--                        loud, 0.8 = slower and lower. All of a key's layers follow. opts.Speed is the same as opts.Pitch
--   opts.From = 2        starts 2 s into the sound
--   opts.For = 3         sounds for 3 s, the last FadeOut seconds of them fading
--   opts.FadeIn = 0.5, opts.FadeOut = 1    seconds. Without FadeOut, For fades over its last 0.5 s and Stop = true over 1.2 s: a
--                        shorter one sounds cut, unless a hit covers it
--   opts.Land = 2.5      its big moment (AudioConfig Hit: a riser's top, a whoosh's pass, a cue's payoff) comes 2.5 s from now: it
--                        starts later or part way in to make that so. Real seconds: a slow-motion beat on the way adds to them.
--                        A cue begins on its big moment without Land; with it, up to Lead seconds of its build-up come first
--   opts.Keep = true     a loop or a cue that goes on after the film
--   Layers               a key plays up to four parts at once: its own Id and up to three Layers, each Wait seconds after the start
--   Beds (group Bed)     one at a time: a new one crossfades from the last. Cues (group Cue) are film music, one at a time too: the
--                        playlist fades out under a cue and crosses back in when it is stopped, or the film ends and no other film
--                        begins at once. A cue shorter than its film starts over
--   PlaySfx("Hush", { For = 0.8, To = 0.03 })   the held breath: the effects, beds and ambience drop to near silence in 0.3 s; the
--                        music, the UI and keys with Over go on. A hit (AudioConfig Break, at Volume 0.4 or more) brings it all back
--                        in the same frame, so does Stop = true, or For running out
--   PlaySfx("FilmEnd")   for a skip: everything the film started fades out in 0.35 s (opts.FadeOut), and what still waits does not start
-- Loops, beds, cues and risers a film starts end by themselves when it does (attribute FilmShot, set by Cine/Film), skipped or not.
-- Self-check: tools/audio_check.py (Play), which also records and measures what the players hear.
-- Moments no other module plays (other modules must not also PlaySfx these): SaluteClink on Signals.Saluted,
-- Purchase / OverdriveStart / CoinGain / UIError on Signals.HubActionResult, Notify on
-- ClosestUpgrade toasts. (EventStart is Flight/EventSky's: it comes with the hit of the event's arrival.)
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared", 10) :: Instance
local AudioConfig = require(Shared:WaitForChild("AudioConfig", 10) :: ModuleScript) :: any

local MAX_VOICES = 12 -- rings come up to 6 a second and sound for 1.5 s: with fewer, the next one cuts one that is still heard
local TOP_SPEED = 250 -- WingsConfig.MAX_SPEED: wind volume / pitch scale against it (tier 1 = quieter wind)
local CLIMB_WINDOW = 1.5 -- s: a repeat inside this window climbs one pitch step
local CLIMB_STEP = 0.055
local CLIMB_MAX = 6
local PERFECT_STEP = 0.06 -- +6% per consecutive Perfect (GDD 6B)
local MUSIC_CROSS = 1.5 -- s: one piece of music over into the next. Both fades take this long: a quicker way out leaves a hole
local CUE_IN = 0.8 -- s: how the music before a cue goes: a cue comes in at once, on its big moment
local CUE_BUILD = 3 -- s: the same where the cue comes in on its build-up, which is quiet at first
local CUE_GRACE = 1.2 -- s a cue goes on after its film, for the next film to take over from it
local FADE_OUT = 1.2 -- s: how a loop, a bed or a riser goes when it is stopped, when its film ends and when another bed takes over
local TRIM_FADE = 0.5 -- s: the end of a sound that is let play only in part (For)
local SKIP_FADE = 0.35 -- s: a skipped film may go quiet fast
local FULL_HIT = 0.4 -- a hit played softer than this (far thunder, a ticking clock) does not end a held breath
local HUSH = { To = 0.03, Down = 0.3, For = 1, Longest = 15 } -- the held breath: -30 dB; Longest in case the hit never comes
local HUSHED = { SFX = true, Ambience = true, Bed = true }
local SLIDER = { Cue = "Music", Bed = "Ambience", Over = "SFX" } -- the film groups follow these groups' Settings sliders
local FLIGHT_STATES = { Launching = true, Flying = true, Diving = true }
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

local AudioController = {}

local State: any = nil
local rng = Random.new()
local groups: { [string]: SoundGroup } = {}
local pools: { [string]: { Sound } } = {}
local started: { [Sound]: number } = {} -- os.clock() of each voice's last Play
local follow: { [Sound]: BasePart } = {} -- a sounding 3D voice -> the part it stays with
local till: { [Sound]: number } = {} -- AudioConfig's Till of the music that has one
local loops: { [string]: Sound } = {}
local fading: { [string]: boolean } = {} -- looped key fading out (step must not touch its volume)
local fades: { [Instance]: Tween } = {} -- the running volume fade of a Sound or a SoundGroup: one at a time
local stops: { [string]: number } = {} -- per key: goes up with every stop, so a part still waiting its turn does not start
local filmSounds: { [Sound]: string } = {} -- what the running film started -> its key
local filmShot = 0 -- the running film's shot, 0 = no film
local filmEnded = 0 -- os.clock() of the last film's end: what it left waiting does not start any more
local filmCut = 0 -- and of the last skip: then not even a hit that still waits
local bed: string? = nil
local cue: Sound? = nil
local climbStep: { [string]: number } = {}
local climbAt: { [string]: number } = {}
local warned: { [string]: boolean } = {}
local perfectStreak = 0

-- music
local tracks: { [string]: Sound } = {}
local keyOf: { [Sound]: string } = {}
local current: { [string]: Sound? } = {} -- per music state: the track in progress (paused while the other state plays)
local nextIndex: { [string]: number } = { Hub = 0, Flight = 0 }
local musicState = "Hub"
local musicOn = true
local userVolume: { [string]: number } = {} -- SoundGroup name -> the Settings slider (0 to 1)

-- the held breath
local hushTo: number? = nil
local hushToken = 0

-- wind
local windLastS = 0
local windSmooth = 0

local function warnOnce(key: string, msg: string)
	if not warned[key] then
		warned[key] = true
		warn("[AudioController] " .. msg)
	end
end

local function clearFade(inst: Instance)
	local tw = fades[inst]
	if tw then
		fades[inst] = nil
		tw:Cancel()
	end
end

-- the only way a volume moves: it takes over from the fade already running on that Sound or SoundGroup (a plain write would lose to
-- it). Sine out in, Sine in out: two of them crossing keep the same loudness.
local function fade(inst: any, seconds: number, volume: number, after: (() -> ())?)
	clearFade(inst)
	if seconds <= 0 then
		inst.Volume = volume
		if after then
			after()
		end
		return
	end
	local dir = if volume > inst.Volume then Enum.EasingDirection.Out else Enum.EasingDirection.In
	local tw = TweenService:Create(inst, TweenInfo.new(seconds, Enum.EasingStyle.Sine, dir), { Volume = volume })
	fades[inst] = tw
	tw.Completed:Once(function(how: Enum.PlaybackState)
		if how == Enum.PlaybackState.Completed and fades[inst] == tw then
			fades[inst] = nil
			if after then
				after()
			end
		end
	end)
	tw:Play()
end

local function groupVolume(name: string): number
	local v = (AudioConfig.Groups[name] :: number) * (userVolume[SLIDER[name] or name] or 1)
	if bed and name == "Ambience" then
		v = 0 -- a film's bed takes the place of the hub's birds and the flight's wind
	end
	if hushTo and HUSHED[name] then
		v *= hushTo
	end
	return v
end

local function settleGroups(seconds: number)
	if hushTo then -- a held breath keeps its own pace: a new bed just before it would slow it down
		seconds = math.min(seconds, HUSH.Down)
	end
	for name, g in groups do
		fade(g, seconds, groupVolume(name))
	end
end

local function newSound(key: string, def: any, group: string): Sound
	local s = Instance.new("Sound")
	s.Name = "Sfx_" .. key
	s.SoundId = def.Id
	s.Volume = def.Volume or 1
	s.Looped = def.Looped == true
	s.SoundGroup = groups[group] or groups.SFX
	s.Parent = SoundService
	till[s] = def.Till
	return s
end

-- PlaybackSpeed for one play: opts.Pitch, else fixed Pitch x (climb step or jitter) x Perfect streak. A film's key: all of them.
local function pitchFor(key: string, def: any, opts: any?): number
	local given = opts and tonumber(opts.Pitch or opts.Speed)
	if given and not AudioConfig.Films[key] then
		return given
	end
	local p = (def.Pitch or 1) * (given or 1)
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

-- the held breath ----------------------------------------------------------------------------------------------------

local function hush(opts: any?)
	hushToken += 1
	if opts and opts.Stop == true then
		if hushTo then
			hushTo = nil
			settleGroups(0) -- at once: the hit it ends on must have its whole attack
		end
		return
	end
	hushTo = math.clamp(tonumber(opts and opts.To) or HUSH.To, 0, 1)
	settleGroups(HUSH.Down)
	local token = hushToken
	task.delay(math.clamp(tonumber(opts and opts.For) or HUSH.For, 0, HUSH.Longest), function()
		if hushToken == token then
			hush({ Stop = true })
		end
	end)
end

-- voices ------------------------------------------------------------------------------------------------------------

local resumeOrStart: (state: string) -> ()
local pauseTrack: (s: Sound?, seconds: number) -> ()

local function silence(s: Sound, seconds: number)
	filmSounds[s] = nil
	if s == cue then -- the playlist comes back while the cue goes
		cue = nil
		resumeOrStart(musicState)
	elseif bed and s == loops[bed] then
		bed = nil
		settleGroups(FADE_OUT)
	end
	if s.IsPlaying then
		fade(s, seconds, 0, function()
			s:Stop()
		end)
	else
		s:Stop() -- one still loading must not start later
	end
end

local function stopLoop(name: string, seconds: number)
	local s = loops[name]
	if s and s.IsPlaying then
		fading[name] = true
		silence(s, seconds)
	end
end

local function partName(key: string, n: number): string
	return if n == 1 then key else key .. "#" .. n
end

local function stopKey(key: string, seconds: number)
	stops[key] = (stops[key] or 0) + 1
	for n = 1, 1 + #(Sounds[key].Layers or {}) do
		local name = partName(key, n)
		stopLoop(name, seconds)
		for _, v in pools[name] or {} do
			silence(v, seconds)
		end
	end
end

-- a free voice of the part's pool, else a new one, else the one that started longest ago. The 3D ones have a pool of their own, each
-- on its own point of the world: a Sound inside the part itself would restart at the part's next sound and be cut off with the part
local function freeVoice(name: string, part: any, group: string, at: BasePart?): Sound
	local key = if at then name .. "@" else name
	local pool = pools[key]
	if not pool then
		pool = {}
		pools[key] = pool
	end
	for _, v in pool do
		if not v.IsPlaying then
			return v
		end
	end
	if #pool < MAX_VOICES then
		local v = newSound(name, part, group)
		if at then
			v.RollOffMode = Enum.RollOffMode.InverseTapered
			v.RollOffMinDistance, v.RollOffMaxDistance = 12, 90
			local spot = Instance.new("Attachment")
			spot.Name = v.Name
			spot.Parent = workspace.Terrain
			v.Parent = spot
		end
		table.insert(pool, v)
		if group == "Cue" then
			v.Ended:Connect(function()
				silence(v, 0) -- played out: the playlist's turn again
			end)
		end
		return v
	end
	local oldest = pool[1]
	for _, v in pool do
		if (started[v] or 0) < (started[oldest] or 0) then
			oldest = v
		end
	end
	return oldest
end

-- it sounds for `last` seconds from now (nil = to its end); playing it again counts anew
local function endAfter(s: Sound, last: number?, fadeOut: number): number
	local now = os.clock()
	started[s] = now
	if last then
		local out = math.min(fadeOut, last)
		task.delay(last - out, function()
			if started[s] == now then
				silence(s, out)
			end
		end)
	end
	return now
end

-- starts a voice now. from = seconds into the asset, last = seconds it sounds
local function start(s: Sound, volume: number, pitch: number, from: number, last: number?, fadeIn: number, fadeOut: number)
	if from > 0 and fadeIn <= 0 then
		fadeIn = 0.015 -- a sound entered part way clicks
	end
	clearFade(s)
	s.PlaybackSpeed = pitch
	s.Volume = if fadeIn > 0 then 0 else volume
	s.TimePosition = from
	s:Play()
	local now = endAfter(s, last, fadeOut)
	if not s.IsLoaded then
		s.Loaded:Once(function() -- a long one that came late joins in where it should be by now
			if started[s] == now and s.TimeLength > 4 then
				s.TimePosition = from + (os.clock() - now) * pitch
			end
		end)
	end
	if fadeIn > 0 then
		fade(s, fadeIn, volume)
	end
end

local function playCue(s: Sound, seconds: number)
	local old = cue
	cue = s
	local function takeOver()
		if old and old ~= s then
			silence(old, seconds)
		end
		if cue == s then
			pauseTrack(current[musicState], seconds)
		end
	end
	if s.IsLoaded then
		takeOver()
	else
		s.Loaded:Once(takeOver) -- a phone loads most cues when they are first wanted: until then the music before it plays on
	end
end

local endFilm: (all: boolean?, seconds: number?, newer: number?) -> ()

local function play(key: string, opts: any?, isPair: boolean?)
	local o: any = opts or {}
	if key == "Hush" then
		hush(o)
		return
	elseif key == "FilmEnd" then
		endFilm(true, tonumber(o.FadeOut) or SKIP_FADE)
		return
	end
	local def = Sounds[key]
	if not def then
		warnOnce(key, "unknown sound key " .. tostring(key))
		return
	end
	if def.Group == "Music" then
		return -- music keys belong to the playlists below
	end
	if o.Stop == true then
		stopKey(key, tonumber(o.FadeOut) or def.FadeOut or FADE_OUT)
		return
	end
	local loud = if type(o.Volume) ~= "number" then 1 elseif AudioConfig.Films[key] then o.Volume else o.Volume / math.max(def.Volume, 1e-3)
	if def.Break and loud >= FULL_HIT then
		hush({ Stop = true })
	end
	if def.Pair and not isPair then
		play(def.Pair, { Volume = Sounds[def.Pair].Volume * loud, At = o.At }, true) -- as loud and as far away as its partner
	end
	if def.Id == "" then
		return
	end
	local group = if def.Over or o.Over then "Over" else def.Group
	if group == "Bed" then
		if bed and bed ~= key then
			stopKey(bed, FADE_OUT)
		end
		bed = key
		settleGroups(FADE_OUT)
	end
	local pitch = pitchFor(key, def, opts)
	local speed = pitch / (def.Pitch or 1) -- opts.Pitch, jitter and climb move every part alike
	local from = tonumber(o.From) or def.From or 0
	-- Land: how long to wait before starting or, below 0, how far in to begin, for the big moment to come when it is wanted
	local shift, lead = 0, 0
	if type(o.Land) == "number" and def.Hit then
		shift = o.Land - (def.Hit * (def.Pitch or 1) - from + (def.From or 0)) / pitch
		lead = math.clamp(shift, 0, def.Lead or 0) -- time to spare: as much of a cue's build-up as fits
		shift -= lead
		from -= lead * pitch
	end
	local endsWithFilm = (def.Film or group == "Bed" or group == "Cue") and not o.Keep
	stops[key] = stops[key] or 0
	local token, asked = stops[key], os.clock()
	for n = 1, 1 + #(def.Layers or {}) do
		local part = if n == 1 then def else def.Layers[n - 1]
		local name = partName(key, n)
		local rate = (part.Pitch or 1) * speed
		local volume = (part.Volume or 1) * loud * (def.Gain or 1)
		local begin = if n == 1 then from else part.From or 0
		local last: number? = tonumber(o.For) or part.For
		local wait = (part.Wait or 0) + shift
		if wait < 0 then
			begin -= wait * rate
			last = if last then math.max(last + wait, 0) else nil
			wait = 0
		end
		local fadeIn, fadeOut = tonumber(o.FadeIn) or part.FadeIn or 0, tonumber(o.FadeOut) or part.FadeOut or TRIM_FADE
		local function go()
			local s: Sound
			if def.Looped then
				s = loops[name] or newSound(name, { Id = part.Id, Looped = true }, group)
				loops[name] = s
				fading[name] = nil
			else
				s = freeVoice(name, part, group, o.At)
				s.SoundGroup = groups[group] or groups.SFX -- opts.Over may differ from the voice's last play
				if o.At then
					follow[s] = o.At;
					(s.Parent :: Attachment).WorldPosition = o.At.Position
				end
			end
			if def.Looped and s.IsPlaying then
				s.PlaybackSpeed = rate
				fade(s, fadeIn, volume)
				endAfter(s, last, fadeOut)
			else
				if group == "Cue" then
					playCue(s, math.max(fadeIn, CUE_IN, math.min(lead, CUE_BUILD)))
				end
				start(s, volume, rate, begin, last, fadeIn, fadeOut)
			end
			filmSounds[s] = if endsWithFilm or (filmShot > 0 and not o.Keep) then key else nil
		end
		if wait > 0 then
			task.delay(wait, function()
				if stops[key] == token and (asked > filmEnded or not endsWithFilm) and (asked > filmCut or o.Keep) then
					go()
				end
			end)
		else
			go()
		end
	end
end

-- the three Settings sliders: Music, Sound Effects (game sounds and buttons) and Ambience
local function setVolumes(settings: any)
	local sfx = tonumber(settings.SfxVolume) or 1
	userVolume.Music, userVolume.Ambience = tonumber(settings.MusicVolume) or 1, tonumber(settings.AmbienceVolume) or 1
	userVolume.SFX, userVolume.UI = sfx, sfx
	settleGroups(0.1)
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
			clearFade(s)
			s.TimePosition = Sounds[key].From or 0
			s.Volume = 0
			s:Play()
			fade(s, MUSIC_CROSS, Sounds[key].Volume)
			return
		end
	end
end

function resumeOrStart(state: string)
	if not musicOn or state ~= musicState or cue then
		return
	end
	local s = current[state]
	if s then
		s:Resume()
		fade(s, MUSIC_CROSS, Sounds[keyOf[s]].Volume)
	else
		startNext(state)
	end
end

function pauseTrack(s: Sound?, seconds: number)
	if s and s.IsPlaying then
		-- a quick switch back takes over the fade, so the track is never paused then
		fade(s, seconds, 0, function()
			s:Pause()
		end)
	end
end

local function onTrackEnded(state: string, s: Sound)
	if current[state] == s then
		current[state] = nil
		resumeOrStart(state)
	end
end

local function setMusicState(state: string)
	if state == musicState then
		return
	end
	pauseTrack(current[musicState], MUSIC_CROSS)
	musicState = state
	resumeOrStart(state)
	local amb = loops.AmbienceHub
	if amb then
		if state == "Hub" then
			play("AmbienceHub", { FadeIn = 1 })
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
		pauseTrack(current[musicState], MUSIC_CROSS)
	end
end

-- films --------------------------------------------------------------------------------------------------------------

-- a film is over: its loops, bed and risers fade out, its cue waits for the next film's (onFilmShot) and the rest rings out; cut
-- short (all), all of it fades out.
-- newer = leave alone what started less than this many seconds ago: the next film's
function endFilm(all: boolean?, seconds: number?, newer: number?)
	filmEnded = os.clock() - (newer or 0)
	if all then
		filmCut = os.clock()
	end
	if hushTo then
		hush({ Stop = true })
	end
	for s, key in table.clone(filmSounds) do
		local def = Sounds[key]
		if newer and (started[s] or 0) > filmEnded then
			continue
		elseif def.Group == "Cue" then
			if all then
				silence(s, MUSIC_CROSS)
			end
		elseif def.Film or def.Group == "Bed" or (all and not def.Looped) then
			silence(s, seconds or FADE_OUT)
		else
			filmSounds[s] = nil
		end
	end
end

local function onFilmShot()
	local shot = tonumber(Players.LocalPlayer:GetAttribute("FilmShot")) or 0
	local before = filmShot
	filmShot = shot
	if before > 0 and shot == 0 then
		endFilm(false, nil, 0.1)
		local was = cue
		task.delay(CUE_GRACE, function()
			if was and was == cue and filmSounds[was] and filmShot == 0 then
				silence(was, MUSIC_CROSS)
			end
		end)
	elseif before > 1 and shot == 1 then
		endFilm(false, nil, 0.5) -- one film straight into the next; its first cues fire just before its first picture
	end
end

-- per-frame: 3D voices stay with their parts, music near its end hands over while it still sounds, and WindLoop follows the flight
-- speed (no allocations; early out when the wind is not playing)
local function step(dt: number)
	for v, part in follow do
		if v.IsPlaying or not v.IsLoaded then
			(v.Parent :: Attachment).WorldPosition = part.Position
		else
			follow[v] = nil
		end
	end
	local piece = cue or current[musicState]
	if piece and piece.IsPlaying and piece.TimeLength > 0 and ((till[piece] or piece.TimeLength) - piece.TimePosition) / piece.PlaybackSpeed < MUSIC_CROSS then
		local again = filmShot > 0 and piece == cue and filmSounds[piece]
		if again then -- a film longer than its cue hears it once more
			play(again, { FadeIn = MUSIC_CROSS, Volume = piece.Volume / Sounds[again].Volume })
		else
			silence(piece, MUSIC_CROSS)
			onTrackEnded(musicState, piece)
		end
	end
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
	local master = Instance.new("SoundGroup")
	master.Name = "Master"
	master.Volume = 1
	master.Parent = SoundService
	local effects = Instance.new("SoundGroup") -- all but the music: the limiter would pull it down under every loud hit
	effects.Name = "Effects"
	effects.Volume = 1
	effects.Parent = master
	local limiter = Instance.new("CompressorSoundEffect") -- the peak of a film stacks many sounds: caught here instead of clipping
	for prop, v in AudioConfig.Limiter do
		(limiter :: any)[prop] = v
	end
	limiter.Parent = effects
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
		g.Parent = if name == "Music" or name == "Cue" then master else effects
		groups[name] = g
	end
	for key, def in Sounds do
		if def.Id ~= "" then
			if def.Group == "Music" then
				local s = newSound(key, def, "Music")
				tracks[key] = s
				keyOf[s] = key
				local state = stateOfTrack(key)
				s.Ended:Connect(function()
					onTrackEnded(state, s)
				end)
			elseif not def.Looped and not AudioConfig.Films[key] then
				pools[key] = { newSound(key, def, if def.Over then "Over" else def.Group) }
			end
		end
	end

	local S = State.Signals
	S.Sfx:Connect(function(key: string, opts: any)
		play(key, if type(opts) == "table" then opts else nil)
	end)
	S.LaunchResolved:Connect(function(timing: string, _offset: number, streak: number)
		perfectStreak = if timing == "Perfect" and type(streak) == "number" then streak else 0
	end)
	S.FlightStateChanged:Connect(function(newState: string)
		if newState ~= "Revealing" then -- the fall's film brings its own music: the hub's would only sound for a moment before it
			setMusicState(if FLIGHT_STATES[newState] then "Flight" else "Hub")
		end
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
	local me = Players.LocalPlayer
	if me then
		me:GetAttributeChangedSignal("FilmShot"):Connect(onFilmShot)
	end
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
	-- the films' sounds and the older keys' layers, one after another behind everything else: a hit that has to load when it is
	-- wanted comes too late, and music that has to load leaves a hole
	local short, long = {}, {}
	for key, def in Sounds do
		if def.Group ~= "Music" and def.Id ~= "" then
			table.insert(if def.Looped or def.Group == "Cue" then long else short, key)
		end
	end
	local phone = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
	for _, list in { AudioConfig.LoadFirst, AudioConfig.Playlists.Flight, AudioConfig.Playlists.Hub, short, AudioConfig.LoadMusic, if phone then {} else long } do
		for _, key in list do
			local def = Sounds[key]
			for n = 1, 1 + #(def.Layers or {}) do
				local name, part = partName(key, n), if n == 1 then def else def.Layers[n - 1]
				local s: Sound
				if def.Looped then
					s = loops[name] or newSound(name, { Id = part.Id, Looped = true }, def.Group)
					loops[name] = s
				else
					s = tracks[key] or freeVoice(name, part, if def.Over then "Over" else def.Group)
				end
				pcall(ContentProvider.PreloadAsync, ContentProvider, { s })
			end
		end
	end
end

return AudioController
