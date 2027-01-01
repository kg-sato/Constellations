--!strict
-- AudioController (S6, Wave 3): plays every sound key in Shared/AudioConfig (CONTRACTS 8, GDD 6E).
-- Listens State.Signals.Sfx(key, opts) (= ClientState.PlaySfx); sets UITheme.sfx so UI presses
-- play UIClick. SoundGroups Music / SFX / UI / Ambience under SoundService with AudioConfig.Groups volumes.
--   opts.Stop = true   stops a key (it fades out: FlightClient stops WindLoop on touchdown / abort)
--   opts.Volume / opts.Pitch override the configured volume / PlaybackSpeed for that play (the films' keys: see below)
--   opts.At = BasePart plays it in 3D: it goes where that part goes, and rings out where it was if the part is destroyed
-- Per key: pooled Sounds, max 6 at once or the key's Most (then the oldest fades out), Jitter / fixed Pitch / Climb (streak pitch steps),
-- Pair key played with it, as loud and as far away (two-element rule). WindLoop volume and pitch follow the flight speed (State.Run.S).
-- Music: one playlist per state (Flight = Launching/Flying/Diving, else Hub; PlaySfx("Boreas") = he is there: his festive one, in the
-- hub and in flight, until PlaySfx("Boreas", { Stop = true })); switching state pauses one state's track and resumes the other's; a track near its end crosses into the next one; the Settings sliders set each
-- group (MusicVolume 0 stops the music). The flight's tracks grow with the player (AudioConfig.Chapters): a new chapter's come in at
-- the next launch or where a track ends, and only one chapter's are loaded, two while they change.
-- The music keeps one level (owner, 2026-12-22): nothing turns it down for another sound, the limiter is on the effects alone, one
-- piece always crosses into the next, and a leveller lifts what a recording itself plays softly (AudioConfig.Level).
-- What rings out is never cut (owner, 2026-12-22: "certain audios are being cutoff"): a held breath lets it die away like an echo, and
-- what goes on sounding (the groups Loop, Bed and Ambience) stays out of the limiter, where every hit pulled it down by up to 12 dB.
-- One sound leads and one supports it (owner, 2026-12-27: "sfx clutter"): what would come on top of them does not start, by the rules of
-- its kind in AudioConfig.Kinds. A sound that has started is never cut for another one.
-- Two copies of one recording a few ms apart would phase: one voice plays both, as loud as the two. A key that two parts of the game ask
-- for in one moment sounds once.
-- Films (2026-12-21, docs/FILM_PLAN.md): the same PlaySfx with more options. Each is also a field a key can have in
-- AudioConfig; an option given with the call wins.
--   opts.Volume, opts.Pitch   for the keys of AudioConfig.Films these are factors: 1 (or left out) = as set there, 0.5 = half as
--                        loud, 0.8 = slower and lower. All of a key's layers follow. opts.Speed is the same as opts.Pitch
--   opts.From = 2        starts 2 s into the sound
--   opts.For = 3         sounds for 3 s, the last FadeOut seconds of them fading
--   opts.Within = 2      all of it is over in 2 s: what is longer fades out over the last 0.9 s before that (Pets/CreatureMoves)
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
--   PlaySfx("Hush", { For = 0.8, To = 0.03 })   the held breath: the effects, beds and ambience die away to near silence like an
--                        echo, in 0.6 s, the music, the UI and what is Over go on. A hit (AudioConfig Break, at Volume 0.4
--                        or more) brings it all back in the same frame, so does Stop = true or For running out
--   PlaySfx("FilmEnd")   for a skip: everything the film started fades out in 0.35 s (opts.FadeOut), and what still waits does not start
-- Loops, beds, cues and risers a film starts end by themselves when it does (attribute FilmShot, set by Cine/Film), skipped or not.
-- Self-check: tools/audio_check.py (Play), which also records and measures what the players hear.
-- Moments no other module plays (other modules must not also PlaySfx these): Purchase / CoinGain / UIError on Signals.HubActionResult, Notify on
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
local PreRoll = require(Shared:WaitForChild("PreRoll", 10) :: ModuleScript) :: any
local EventsConfig = require(ReplicatedStorage:WaitForChild("Config", 10):WaitForChild("EventsConfig", 10) :: ModuleScript) :: any

local MAX_VOICES = 6 -- of one key; what comes many times a second has its own number (AudioConfig Most), at which the oldest has rung out
local TOP_SPEED = 250 -- WingsConfig.MAX_SPEED: wind volume / pitch scale against it (tier 1 = quieter wind)
local CLIMB_WINDOW = 1.5 -- s: a repeat inside this window climbs one pitch step
local CLIMB_STEP = 0.055
local CLIMB_MAX = 6
local PERFECT_STEP = 0.06 -- +6% per consecutive Perfect (GDD 6B)
local MUSIC_CROSS = 1.5 -- s: one piece of music over into the next. Both fades take this long: a quicker way out leaves a hole
local FROST_CROSS = 4 -- s: the same into Boreas' music and out of it: nothing else changes in that moment that would cover it
local CUE_IN = 0.8 -- s: how the music before a cue goes: a cue comes in at once, on its big moment
local CUE_GRACE = 1.2 -- s a cue goes on after its film, for the next film to take over from it
local FADE_OUT = 1.2 -- s: how a loop, a bed or a riser goes when it is stopped, when its film ends and when another bed takes over
local WITHIN_FADE = 0.9 -- s: how what is longer than its creature's move dies away (Within)
local TRIM_FADE = 0.5 -- s: the end of a sound that is let play only in part (For)
local SKIP_FADE = 0.35 -- s: a skipped film may go quiet fast
local FULL_HIT = 0.4 -- a hit played softer than this (far thunder, a ticking clock) does not end a held breath
local HUSH = { To = 0.03, Down = 0.6, For = 1, Longest = 15 } -- the held breath: -30 dB, going like an echo does (in 0.3 s, most of it in
--                      the last tenth, it cut off what was ringing); Longest in case the hit never comes
local HUSHED = { SFX = true, Loop = true, Ambience = true, Bed = true }
local SLIDER: { [string]: string } = { Bed = "Ambience", Over = "SFX", Loop = "SFX" } -- these groups follow another one's Settings slider
local GIVE_WAY = 0.2 -- s: how the oldest voice goes when a key sounds more often at once than it may
local FAR = 40 -- studs: a 3D sound from farther off is 10 dB down: it takes no room from what happens here
local TWICE = 0.04 -- s: the same key asked for again this soon, no louder, is the same moment seen by two parts of the game
local SAME = 0.012 -- s: two copies of a recording this close together only phase: one voice plays both, as loud as the two
local LONG = 10 -- s: a recording longer than this is streamed: it fills its buffer after Play and sounds 40 to 110 ms late (measured 2026-12-22)
local STREAM = 0.12 -- s: by then it has
local SEEK = 0.3 -- s: and at another place of it than its start, now and then only by then (0.25 measured, 2026-12-23)
local LIFT_BACK = 0.3 -- s: how a cue's Lift goes back
local LOAD_TOGETHER = 16 -- sounds asked for at a time: one by one the last came over a minute after joining (measured 2026-12-22)
local WIND_LOW = 0.3 -- WindLoop's share of its volume when the flight stands still
local FLIGHT_STATES = { Launching = true, Flying = true, Diving = true }
local QUIET_ACTIONS = { RequestSnapshot = true, SetFtueStep = true, SetSettings = true, Train = true, ReturnToHub = true, Flap = true }
local OK_SOUNDS: { [string]: string } = {
	BuyWing = "Purchase",
	BuyLevel = "Purchase",
	AirshipUpgrade = "Purchase", AirshipTrip = "UIClick",
	WorkshopBuy = "Purchase",
	ClaimDaily = "ClaimGift",
	ClaimChest = "ClaimGift",
	ClaimPlaytime = "ClaimGift",
	ClaimRestedBonus = "ClaimGift",
	ClaimIndexReward = "ClaimGift",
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
local lifts: { [Sound]: { number } } = {} -- and its Lift
local loops: { [string]: Sound } = {}
local fading: { [string]: boolean } = {} -- looped key fading out (step must not touch its volume)
local fades: { [Instance]: Tween } = {} -- the running volume fade of a Sound or a SoundGroup: one at a time
local stops: { [string]: number } = {} -- per key: goes up with every stop, so a part still waiting its turn does not start
local filmSounds: { [Sound]: string } = {} -- what the running film started -> its key
local copies: { [string]: { Sound } } = {} -- recording -> all its voices, whichever key they belong to
local origin: { [Sound]: number } = {} -- os.clock() at which second 0 of the recording it plays would have sounded
local aim: { [Sound]: number } = {} -- the volume a voice was started for: it may still be fading in to it
local ends: { [Sound]: number } = {} -- os.clock() of the end it was given, math.huge = it plays to its end, 0 = it is on its way out
local long: { [Sound]: number } = {} -- the voices of long recordings that have to come at once -> where in the recording they start
local held: { [Sound]: number } = {} -- those of them that stand there at speed 0, ready to go
local filmShot = 0 -- the running film's shot, 0 = no film
local filmEnded = 0 -- os.clock() of the last film's end: what it left waiting does not start any more
local filmCut = 0 -- and of the last skip: then not even a hit that still waits
local bed: string? = nil
local cue: Sound? = nil
local lastCue: Sound? = nil -- the same one until it has faded out
local lift = 1 -- how much louder it plays its own quiet place just now
local drawn: { [string]: { At: number, By: number } } = {} -- per key: its last Jitter
local lately: { [string]: { At: number, Loud: number, Pitch: any } } = {} -- per key: its last play
local fresh: { { At: number, Key: string, Light: boolean? } } = {} -- the effects that have just begun, or are about to
local climbStep: { [string]: number } = {}
local climbAt: { [string]: number } = {}
local warned: { [string]: boolean } = {}
local perfectStreak = 0

-- music
local tracks: { [string]: Sound } = {}
local keyOf: { [Sound]: string } = {}
local current: { [string]: Sound? } = {} -- per music state: the track in progress (paused while the other state plays)
local nextIndex: { [string]: number } = { Hub = 0, Flight = 0, Frost = 0 }
local musicState = "Hub"
local ground = "Hub" -- where the player is: Hub or Flight
local boreas = false -- he is there: his playlist, wherever the player is
local musicOn = true
local chapter = 0 -- whose flight tracks play, a number of AudioConfig.Chapters; 0 = none yet
local opened = 0 -- the player's own, by the farthest section he has landed in: its tracks load first; 0 = his save has not loaded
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
-- it). Sine out in, Sine in out: two of them crossing keep the same loudness. echo = down without a drop at the end.
local function fade(inst: any, seconds: number, volume: number, after: (() -> ())?, echo: boolean?)
	clearFade(inst)
	if seconds <= 0 then
		inst.Volume = volume
		if after then
			after()
		end
		return
	end
	local dir = if volume > inst.Volume or echo then Enum.EasingDirection.Out else Enum.EasingDirection.In
	local style = if echo then Enum.EasingStyle.Quad else Enum.EasingStyle.Sine
	local tw = TweenService:Create(inst, TweenInfo.new(seconds, style, dir), { Volume = volume })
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
	for name, g in groups do
		if name == "Cue" then
			continue -- step sets it (Lift)
		elseif hushTo and HUSHED[name] then -- a held breath keeps its own pace: a new bed just before it would slow it down
			fade(g, HUSH.Down, groupVolume(name), nil, true)
		else
			fade(g, seconds, groupVolume(name))
		end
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
	till[s], lifts[s] = def.Till, def.Lift
	if def.Looped and def.Till then -- it goes round between these two: a recording that fades in and out leaves a hole at every turn
		s.PlaybackRegionsEnabled = true
		s.LoopRegion = NumberRange.new(def.From or 0, def.Till)
	end
	return s
end

local function loopVoice(name: string, part: any, group: string): Sound
	local s = loops[name] or newSound(name, { Id = part.Id, Looped = true, From = part.From, Till = part.Till }, group)
	loops[name] = s
	return s
end

-- the SoundGroup a key plays in. A cue stays a cue whatever it was called with: no breath takes music down, and two pieces never overlap
local function groupOf(def: any, over: any?): string
	return if (def.Over or over) and def.Group ~= "Cue" then "Over" elseif def.Looped and def.Group == "SFX" then "Loop" else def.Group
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
		local now, last = os.clock(), drawn[key]
		if not last or now - last.At > SAME then -- twice at once: the same pitch, so that one voice plays both (twinOf)
			last = { At = now, By = rng:NextNumber(def.Jitter[1], def.Jitter[2]) }
			drawn[key] = last
		end
		p *= last.By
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

local resumeOrStart: (state: string, seconds: number?) -> ()
local setBoreas: (on: boolean) -> ()
local pauseTrack: (s: Sound?, seconds: number) -> ()
local dropCues: (before: number, seconds: number) -> ()

local function silence(s: Sound, seconds: number)
	if held[s] then
		return -- it is not heard, it only waits
	end
	filmSounds[s], ends[s], started[s] = nil, 0, nil -- (without started, nothing that still waits to set it going does so)
	if s == cue then -- the playlist comes back while the cue goes (and the one before it, if this one never loaded)
		cue = nil
		dropCues(math.huge, seconds)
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

-- one piece of film music at a time: every cue asked for before that moment goes, also one that still loads
function dropCues(before: number, seconds: number)
	for key, def in Sounds do
		for _, v in if def.Group == "Cue" then pools[key] or {} else {} do
			if (started[v] or math.huge) < before then
				silence(v, seconds)
			end
		end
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

-- one more voice for a part. The 3D ones have a pool of their own, each on its own point of the world: a Sound inside the part itself
-- would restart at the part's next sound and be cut off with the part
local function addVoice(name: string, part: any, group: string, at: BasePart?): Sound
	local key = if at then name .. "@" else name
	local v = newSound(name, part, group)
	if at then
		v.RollOffMode = Enum.RollOffMode.InverseTapered
		v.RollOffMinDistance, v.RollOffMaxDistance = 12, 90
		local spot = Instance.new("Attachment")
		spot.Name = v.Name
		spot.Parent = workspace.Terrain
		v.Parent = spot
	end
	pools[key] = pools[key] or {}
	table.insert(pools[key], v)
	copies[part.Id] = copies[part.Id] or {}
	table.insert(copies[part.Id], v)
	long[v] = part.From or 0 -- (step forgets it again when the recording turns out to be a short one)
	if group == "Cue" then
		v.Ended:Connect(function() -- played out: the playlist's turn again, also while the next cue still loads
			local alone = v ~= cue and started[v]
			silence(v, 0)
			if alone then
				resumeOrStart(musicState)
			end
		end)
	end
	return v
end

-- a voice that is free. One more is always kept ready behind it: a new Sound takes a frame or more to load, so a second play of a key
-- would come late and its layers apart
local function freeVoice(name: string, part: any, group: string, at: BasePart?, most: number): Sound
	local free: Sound?, oldest: Sound?, spare, busy = nil, nil, false, 0
	for _, v in pools[if at then name .. "@" else name] or {} do
		if v.IsPlaying and not held[v] then
			busy += 1
			if not fades[v] and (not oldest or (started[v] or 0) < (started[oldest] or 0)) then
				oldest = v
			end
		elseif free then
			spare = true
			free = if held[v] and not held[free] then v else free
		else
			free = v
		end
	end
	if busy >= most and oldest then
		silence(oldest, GIVE_WAY)
	end
	local v = free or addVoice(name, part, group, at)
	if not spare and group ~= "Cue" then -- cues come one at a time
		addVoice(name, part, group, at)
	end
	return v
end

-- it sounds for `last` seconds from now (nil = to its end); playing it again counts anew
local function endAfter(s: Sound, last: number?, fadeOut: number): number
	local now = os.clock()
	started[s], ends[s] = now, if last then now + last else math.huge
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

-- puts a voice at a place of its recording. With tries, a long one stands there at speed 0 until it can sound, further on by as much
local function enter(s: Sound, from: number, pitch: number, now: number, tries: number, fadeIn: number)
	if tries > 0 and s.TimeLength > LONG then
		local wait = if long[s] then math.clamp(fadeIn / 5, STREAM, SEEK) else STREAM -- (a piece of music that comes in slowly has the time)
		from += wait * pitch
		s.PlaybackSpeed = 0
		local due = os.clock() + wait
		task.delay(wait, function()
			local late = os.clock() - due
			if started[s] ~= now then
				return
			elseif late > 0.04 and tries > 1 then -- the first picture of a film takes long to draw: once more
				enter(s, from + late * pitch, pitch, now, tries - 1, 0)
			else
				s.PlaybackSpeed = pitch
			end
		end)
	end
	s.TimePosition = from
end

-- starts a voice now. from = seconds into the asset, last = seconds it sounds
local function start(s: Sound, volume: number, pitch: number, from: number, last: number?, fadeIn: number, fadeOut: number)
	if from > 0 and fadeIn <= 0 then
		fadeIn = 0.015 -- a sound entered part way clicks
	end
	clearFade(s)
	local now = endAfter(s, last, fadeOut)
	aim[s], origin[s] = volume, now - from / pitch
	s.Volume = if fadeIn > 0 then 0 else volume
	s.PlaybackSpeed = pitch
	if held[s] ~= from then
		-- a hit from its start on is rather late than without its attack
		enter(s, from, pitch, now, if fadeIn > STREAM or (long[s] and long[s] ~= from) then 2 else 0, fadeIn)
		s:Play()
	end
	held[s] = nil
	if not s.IsLoaded then
		s.Loaded:Once(function() -- a long one that came late joins in where it should be by now
			if started[s] == now and s.TimeLength > 4 then
				enter(s, from + (os.clock() - now) * pitch, pitch, now, 2, 0)
			end
		end)
	end
	if fadeIn > 0 then
		fade(s, fadeIn, volume)
	end
end

local function playCue(s: Sound, seconds: number)
	cue = s
	local function takeOver(before: number)
		dropCues(before, seconds)
		pauseTrack(current[musicState], seconds)
	end
	if s.IsLoaded then
		takeOver(math.huge)
	else
		s.Loaded:Once(function() -- a phone loads most cues when they are first wanted: until then the music before it plays on
			if started[s] then
				takeOver(started[s])
			end
		end)
	end
end

-- the voice that sounds the same recording at the same place already, for this key or another
local function twinOf(id: string, at: BasePart?, rate: number, begun: number): Sound?
	for _, v in copies[id] or {} do
		if v.IsPlaying and not held[v] and ends[v] > 0 and follow[v] == at and math.abs(v.PlaybackSpeed / rate - 1) < 0.04 and math.abs(origin[v] - begun) < SAME then
			return v
		end
	end
	return nil
end

local endFilm: (all: boolean?, seconds: number?, newer: number?) -> ()

-- whether one more effect of this kind may begin at that second (AudioConfig.Kinds, Room); if so it takes its place
local function takeRoom(key: string, kind: any, at: number): boolean
	local now, busy, counted = os.clock(), 0, {}
	for i = #fresh, 1, -1 do
		local f = fresh[i]
		if now - f.At > AudioConfig.Fresh then
			table.remove(fresh, i)
		elseif math.abs(at - f.At) < AudioConfig.Fresh and f.Key ~= key and (kind.Light or not f.Light) and not counted[f.Key] then
			counted[f.Key] = true
			busy += 1
		end
	end
	if busy >= kind.Room then
		return false
	end
	table.insert(fresh, { At = at, Key = key, Light = kind.Light })
	return true
end

local function play(key: string, opts: any?, isPair: boolean?)
	local o: any = opts or {}
	if key == "Hush" then
		hush(o)
		return
	elseif key == "FilmEnd" then
		table.clear(lately)
		endFilm(true, tonumber(o.FadeOut) or SKIP_FADE)
		return
	elseif key == "Boreas" then
		setBoreas(o.Stop ~= true)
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
		lately[key] = nil
		stopKey(key, tonumber(o.FadeOut) or def.FadeOut or FADE_OUT)
		return
	end
	local loud = if type(o.Volume) ~= "number" then 1 elseif AudioConfig.Films[key] then o.Volume else o.Volume / math.max(def.Volume, 1e-3)
	if def.Break and loud >= FULL_HIT then
		hush({ Stop = true })
	end
	if not (def.Looped or def.Group == "Bed" or def.Group == "Cue") then
		local kind = AudioConfig.Kinds[if def.Kind == "Big" and loud < FULL_HIT then "Small" else def.Kind]
		local now, last = os.clock(), if o.At or o.Land then nil else lately[key]
		if last and (now - last.At < (kind.Every or 0) or now - last.At < TWICE and loud <= last.Loud and (o.Pitch or o.Speed) == last.Pitch) then
			return
		end
		local far = o.At and (o.At.Position - workspace.CurrentCamera.CFrame.Position).Magnitude > FAR
		if kind.Room and not isPair and not far and not takeRoom(key, kind, now + math.max((tonumber(o.Land) or 0) - (def.Hit or 0), 0)) then
			return
		end
		if not (o.At or o.Land) then
			lately[key] = { At = now, Loud = loud, Pitch = o.Pitch or o.Speed }
		end
	end
	if def.Pair and not isPair then
		play(def.Pair, { Volume = Sounds[def.Pair].Volume * loud, At = o.At }, true) -- as loud and as far away as its partner
	end
	if def.Id == "" then
		return
	end
	if key == "WindLoop" then
		loud *= WIND_LOW -- step takes it from there: its first frame would be at full volume
	end
	local group = groupOf(def, o.Over)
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
		local last: number? = tonumber(o.For) or if part.For then part.For / speed else nil -- (a part of the recording: played faster, it is over sooner)
		local wait = (part.Wait or 0) + shift
		if wait < 0 then
			begin -= wait * rate
			last = if last then math.max(last + wait, 0) else nil
			wait = 0
		end
		local fadeIn, fadeOut = tonumber(o.FadeIn) or part.FadeIn or 0, tonumber(o.FadeOut) or part.FadeOut or TRIM_FADE
		if o.Within and (last or math.huge) > o.Within - wait then
			last, fadeOut = math.max(o.Within - wait, 0.1), WITHIN_FADE
		end
		local cross = math.min(lead, MUSIC_CROSS) -- a cue that comes in before its big moment crosses with the music before it
		local function go()
			local s: Sound
			local owner = if endsWithFilm or (filmShot > 0 and not o.Keep) then key else nil
			if def.Looped then
				s = loopVoice(name, part, group)
				fading[name] = nil
			else
				local twin = twinOf(part.Id, o.At, rate, os.clock() - begin / rate)
				if twin then
					aim[twin] += volume -- as long as the longer of the two
					fade(twin, math.max(fadeIn, 0.015), aim[twin])
					if os.clock() + (last or math.huge) > ends[twin] then
						endAfter(twin, last, fadeOut)
					end
					filmSounds[twin] = owner
					return
				end
				s = freeVoice(name, part, group, o.At, def.Most or MAX_VOICES)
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
					playCue(s, math.max(fadeIn, CUE_IN, cross))
				end
				start(s, volume, rate, begin, last, math.max(fadeIn, cross), fadeOut)
			end
			filmSounds[s] = owner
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
	userVolume.Score, userVolume.Ambience = tonumber(settings.MusicVolume) or 1, tonumber(settings.AmbienceVolume) or 1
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

-- The flight's music becomes that of the player's chapter once a track of it has loaded. Asked only at a launch and where a track ends:
-- no flight changes its music half way because a section begins. The tracks of the chapter before then go from memory
local function settleChapter()
	for key, def in Sounds do
		local t = def.Chapter == opened and tracks[key]
		if t and (t.IsLoaded or chapter == 0) then
			chapter = opened
		end
	end
	for key, t in tracks do
		if chapter == opened and (Sounds[key].Chapter or chapter) ~= chapter then
			current.Flight = if current.Flight == t then nil else current.Flight
			if not t.IsPlaying then -- (one that still fades out goes the next time)
				tracks[key], keyOf[t], till[t] = nil, nil, nil
				t:Destroy()
			end
		end
	end
end

local function startNext(state: string, seconds: number)
	settleChapter()
	local list = AudioConfig.Playlists[state] or {}
	local s: Sound?, place = nil, 0
	for n = 0, #list - 1 do -- the next one in order, or the first after it that has loaded: music that has to load leaves a hole
		local i = (nextIndex[state] + n) % #list + 1
		local due = Sounds[list[i]]
		local out = due.Season and not EventsConfig.FrostState(workspace:GetServerTimeNow()).Live or (due.Chapter or chapter) ~= chapter
		local t = if out then nil else tracks[list[i]]
		local ready = t and t.IsLoaded and not t.IsPlaying
		if t and (ready or not s) then
			s, place = t, i
		end
		if ready then
			break
		end
	end
	if not s then
		return
	end
	local track, def = s, Sounds[list[place]]
	nextIndex[state], current[state] = place, track
	clearFade(track)
	track.TimePosition = def.From or 0
	track.Volume = 0
	track:Play()
	if track.IsLoaded then
		fade(track, seconds, def.Volume)
	else
		track.Loaded:Once(function() -- it fades in from when it sounds, not from when it was asked for
			if current[state] == track and track.IsPlaying and not fades[track] then
				fade(track, MUSIC_CROSS, def.Volume)
			end
		end)
	end
end

function resumeOrStart(state: string, seconds: number?)
	if not musicOn or state ~= musicState or cue and cue.IsLoaded then -- (while a cue still loads, the playlist plays on)
		return
	end
	local s = current[state]
	if s then
		s:Resume()
		fade(s, seconds or MUSIC_CROSS, Sounds[keyOf[s]].Volume)
	else
		startNext(state, seconds or MUSIC_CROSS)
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

-- the tracks of Frostfall's three weeks take memory only then, those of a chapter only when the player has come to it
local function addTracks(season: boolean)
	for key, def in Sounds do
		if def.Group == "Music" and def.Id ~= "" and not tracks[key] and (def.Season or stateOfTrack(key) == "Frost") == season and (def.Chapter or opened) == opened then
			local s = newSound(key, def, "Music")
			tracks[key] = s
			keyOf[s] = key
			local state = stateOfTrack(key)
			s.Ended:Connect(function()
				onTrackEnded(state, s)
			end)
		end
	end
end

local function addSeason()
	if boreas or EventsConfig.FrostState(workspace:GetServerTimeNow()).Live then
		addTracks(true)
	end
end

local function openChapter()
	local me = Players.LocalPlayer
	if me and me:GetAttribute("DataLoaded") == true then -- (until then BestZone is 0 for everyone)
		local best = tonumber(me:GetAttribute("BestZone")) or 0
		opened = 1
		for i, first in AudioConfig.Chapters do
			opened = if best >= first then i else opened
		end
		addTracks(false)
	end
end

-- the playlist that is due now. One that still loads takes over when it can: until then the one before it plays on
local function settleMusic()
	local state = if boreas then "Frost" else ground
	if state == musicState then
		return
	end
	local old, ready = current[musicState], false
	settleChapter()
	for _, key in AudioConfig.Playlists[state] do
		ready = ready or tracks[key] ~= nil and tracks[key].IsLoaded
	end
	if old and old.IsPlaying and not ready then
		task.delay(0.5, settleMusic)
		return
	end
	local seconds = if state == "Frost" or musicState == "Frost" then FROST_CROSS else MUSIC_CROSS
	pauseTrack(old, seconds)
	musicState = state
	resumeOrStart(state, seconds)
end

function setBoreas(on: boolean)
	boreas = on
	addSeason()
	settleMusic()
end

local function setGround(state: string)
	if state == ground then
		return
	end
	ground = state
	settleMusic()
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
	elseif before > 0 and shot == 1 then -- (also after a film of one shot: the attribute went by nil, or this would not have been called)
		endFilm(false, nil, 0.5) -- one film straight into the next; its first cues fire just before its first picture
	end
end

-- A long recording comes late, however long it has been loaded, and after a Pause as well. A voice that stands at its start at speed 0 has
-- filled its buffer: it comes at once, together with the short ones of its hit (measured 2026-12-22: 0 ms instead of 43 to 99)
local function hold()
	for v, from in long do
		if v.IsLoaded and v.TimeLength <= LONG then
			long[v] = nil
		elseif v.IsLoaded and not v.IsPlaying then
			held[v] = from
			v.Volume, v.PlaybackSpeed, v.TimePosition = 0, 0, from
			v:Play()
		end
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
	hold()
	lastCue = if cue and cue.IsLoaded then cue else lastCue
	local l, want = lastCue and lastCue.IsPlaying and lifts[lastCue], 1
	if l then
		local at = (lastCue :: Sound).TimePosition
		want = l[3] ^ math.clamp(if at < l[2] then (at - l[1]) / (l[2] - l[1]) else 1 - (at - l[2]) / LIFT_BACK, 0, 1)
	end
	if lift ~= want then
		lift = want
		groups.Cue.Volume = AudioConfig.Groups.Cue * lift
	end
	local piece = if cue and cue.IsLoaded then cue else current[musicState]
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
	s.Volume = Sounds.WindLoop.Volume * (WIND_LOW + (1 - WIND_LOW) * windSmooth)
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
	-- Master > Score > Level > Music, Cue: the slider is outside the leveller, or turning it down would only make the music flatter
	--        > Effects (limiter) > SFX, UI, Over: a film stacks many sounds, their peak is caught here instead of clipping
	--        > Loop, Bed, Ambience: what goes on sounding stays out of the limiter, which would pull it down under every loud hit
	local function group(name: string, parent: Instance, volume: number): SoundGroup
		local g = SoundService:FindFirstChild(name)
		if not (g and g:IsA("SoundGroup")) then
			g = Instance.new("SoundGroup")
		end
		(g :: SoundGroup).Name, (g :: SoundGroup).Volume, (g :: SoundGroup).Parent = name, volume, parent
		return g :: SoundGroup
	end
	local function squeeze(on: SoundGroup, how: any)
		local effect: any = Instance.new("CompressorSoundEffect")
		for prop, v in how do
			effect[prop] = v
		end
		effect.Parent = on
	end
	local master = group("Master", SoundService, 1)
	if PreRoll.Playing(Players.LocalPlayer) then -- not over the ad's own sound
		master.Volume = 0
		task.spawn(function()
			PreRoll.Wait(Players.LocalPlayer)
			TweenService:Create(master, TweenInfo.new(0.8), { Volume = 1 }):Play()
		end)
	end
	local effects = group("Effects", master, 1)
	local level = group("Level", master, 1)
	local parents: { [string]: SoundGroup } = { Music = level, Cue = level, SFX = effects, UI = effects, Over = effects }
	for name, volume in AudioConfig.Groups do
		groups[name] = group(name, parents[name] or master, volume)
	end
	level.Parent = groups.Score
	squeeze(level, AudioConfig.Level)
	squeeze(effects, AudioConfig.Limiter)
	for key, def in Sounds do
		if def.Id ~= "" then
			if def.Group ~= "Music" and not def.Looped and not AudioConfig.Films[key] then
				addVoice(key, def, groupOf(def))
			end
		end
	end
	addTracks(false)
	openChapter()
	addSeason()
	workspace:GetAttributeChangedSignal("FrostStart"):Connect(addSeason) -- (the server may learn the season's first day after this)

	local S = State.Signals
	S.Sfx:Connect(function(key: string, opts: any)
		play(key, if type(opts) == "table" then opts else nil)
	end)
	S.LaunchResolved:Connect(function(timing: string, _offset: number, streak: number)
		perfectStreak = if timing == "Perfect" and type(streak) == "number" then streak else 0
	end)
	S.FlightStateChanged:Connect(function(newState: string)
		if newState ~= "Revealing" then -- the fall's film brings its own music: the hub's would only sound for a moment before it
			setGround(if FLIGHT_STATES[newState] then "Flight" else "Hub")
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
		me:GetAttributeChangedSignal("DataLoaded"):Connect(openChapter)
		me:GetAttributeChangedSignal("BestZone"):Connect(openChapter)
		-- Roblox's own sounds of his body (steps, jump, fall) belong to no group, so no slider reached them; and what loops goes on in
		-- flight, where PlatformStand holds the body
		local body = group("Body", groups.SFX, 1)
		local function onCharacter(char: Model)
			local root, hum = char:WaitForChild("HumanoidRootPart", 10), char:WaitForChild("Humanoid", 10) :: any
			if not (root and hum) then
				return
			end
			local function own(s: Instance)
				if s:IsA("Sound") then
					s.SoundGroup = body
				end
			end
			local function settle()
				body.Volume = if hum.PlatformStand then 0 else 1
			end
			root.ChildAdded:Connect(own)
			for _, s in root:GetChildren() do
				own(s)
			end
			hum:GetPropertyChangedSignal("PlatformStand"):Connect(settle)
			settle()
		end
		me.CharacterAdded:Connect(onCharacter)
		if me.Character then
			task.spawn(onCharacter, me.Character)
		end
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
	-- the films' sounds and the older keys' layers, behind everything else: a hit that has to load when it is wanted comes too late,
	-- each of its layers by another delay, and music that has to load leaves a hole
	local short, long = {}, {}
	for key, def in Sounds do
		if def.Group ~= "Music" and def.Id ~= "" then
			table.insert(if def.Looped or def.Group == "Cue" then long else short, key)
		end
	end
	local phone = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
	local batch: { Instance } = {}
	local function load(least: number)
		if #batch >= least then
			pcall(ContentProvider.PreloadAsync, ContentProvider, batch)
			batch = {}
		end
	end
	for _, list in { AudioConfig.LoadFirst, AudioConfig.Playlists.Flight, AudioConfig.Playlists.Hub, short, AudioConfig.LoadMusic, AudioConfig.Playlists.Frost, if phone then {} else long } do
		for _, key in list do
			local def = Sounds[key]
			for n = 1, if def.Group == "Music" and not tracks[key] then 0 else 1 + #(def.Layers or {}) do
				local name, part = partName(key, n), (if n == 1 then def else def.Layers[n - 1]) :: any
				table.insert(batch, if def.Looped then loopVoice(name, part, groupOf(def)) else tracks[key] or (pools[name] or {})[1] or addVoice(name, part, groupOf(def)))
				load(LOAD_TOGETHER)
			end
		end
	end
	load(1)
end

return AudioController
