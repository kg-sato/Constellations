--!strict
-- AudioController (S6, Wave 3): plays every sound key in Shared/AudioConfig (CONTRACTS 8, GDD 6E).
-- Listens State.Signals.Sfx(key, opts) (= ClientState.PlaySfx); sets UITheme.sfx so UI presses
-- play UIClick. SoundGroups Music / SFX / UI / Ambience under SoundService with AudioConfig.Groups volumes.
--   opts.Stop = true   stops a key (it fades out: FlightClient stops WindLoop on touchdown / abort)
--   opts.Volume / opts.Pitch override the configured volume / PlaybackSpeed for that play (the films' keys: see below)
--   opts.At = BasePart plays it in 3D: it goes where that part goes, and rings out where it was if the part is destroyed
-- Per key: pooled Sounds, max 6 at once or the key's Most (then the oldest fades out), Jitter / fixed Pitch / Climb (streak pitch steps),
-- Pair key played with it, as loud and as far away (two-element rule). WindLoop volume and pitch follow the flight speed (State.Run.S).
-- Music: one tune at a time (AudioConfig.Tunes): the hub's, the flight's from the launch to the crash, the reveals' from the pick on
-- (PlaySfx("MusicReveal")). Films keep the tune that plays; a rare pet or a boss brings the reveals' whole orchestra on its big moment:
-- PlaySfx("MusicReveal", { Land = seconds from now }). In a film in the hub the hub's tune comes back after it.
-- Every change crosses over 1.2 s, both equally loud, on a beat of the one that plays (owner, 2027-01-01: "when the user decides to skip a part of
-- it the transition isnt the smoothest"): a skip never stops or restarts a tune. The hub's and the flight's go on where they were left.
-- The first one starts as the loading screen's clouds open (attribute CloudsOpen). MusicVolume 0 stops the music.
-- The music keeps one level (owner, 2026-12-22): nothing turns it down for another sound, the limiter is on the effects alone, and a leveller
-- lifts what a recording itself plays softly (AudioConfig.Level).
-- What rings out is never cut (owner, 2026-12-22: "certain audios are being cutoff"): a held breath lets it die away like an echo, and
-- what goes on sounding (the groups Loop, Bed and Ambience) stays out of the limiter, where every hit pulled it down by up to 12 dB.
-- One sound leads (owner, 2026-12-27: "sfx clutter"): what would come on top of it does not start, and every effect is over soon, by the
-- rules of its kind in AudioConfig.Kinds. A sound that has started is never cut for another one.
-- Two copies of one recording a few ms apart would phase: one voice plays both, as loud as the two. A key that two parts of the game ask
-- for in one moment sounds once.
-- Films (2026-12-21, docs/FILM_PLAN.md): the same PlaySfx with more options. Each is also a field a key can have in
-- AudioConfig; an option given with the call wins.
--   opts.Big = true      this is the crash, a rare pet, a new section or a purchase: the only four that may be loud and last up to 1.8 s
--   opts.Volume, opts.Pitch   for the keys of AudioConfig.Films these are factors: 1 (or left out) = as set there, 0.5 = half as
--                        loud, 0.8 = slower and lower. All of a key's layers follow. opts.Speed is the same as opts.Pitch
--   opts.From = 2        starts 2 s into the sound
--   opts.For = 3         sounds for 3 s, the last FadeOut seconds of them fading
--   opts.Within = 2      all of it is over in 2 s: what is longer fades out over the last 0.9 s before that (Pets/CreatureMoves)
--   opts.FadeIn = 0.5, opts.FadeOut = 1    seconds. Without FadeOut, For fades over its last 0.5 s and Stop = true over 1.2 s: a
--                        shorter one sounds cut, unless a hit covers it
--   opts.Land = 2.5      its big moment (AudioConfig Hit: a riser's top, a whoosh's pass) comes 2.5 s from now: it
--                        starts later or part way in to make that so. Real seconds: a slow-motion beat on the way adds to them
--   opts.Keep = true     a loop that goes on after the film
--   Layers               a key plays up to four parts at once: its own Id and up to three Layers, each Wait seconds after the start
--   Beds (group Bed)     one at a time: a new one crossfades from the last
--   PlaySfx("Hush", { For = 0.8, To = 0.03 })   the held breath: the effects, beds and ambience die away to near silence like an
--                        echo, in 0.6 s, the music, the UI and what is Over go on. A hit (AudioConfig Break, at Volume 0.4
--                        or more) brings it all back in the same frame, so does Stop = true or For running out
--   PlaySfx("FilmEnd")   for a skip: every effect that sounds fades out in 0.2 s (opts.FadeOut), and what still waits does not start
-- Loops, beds and risers a film starts end by themselves when it does (attribute FilmShot, set by Cine/Film), skipped or not.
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

local MAX_VOICES = 6 -- of one key; what comes many times a second has its own number (AudioConfig Most), at which the oldest has rung out
local TOP_SPEED = 250 -- WingsConfig.MAX_SPEED: wind volume / pitch scale against it (tier 1 = quieter wind)
local CLIMB_WINDOW = 1.5 -- s: a repeat inside this window climbs one pitch step
local CLIMB_STEP = 0.055
local CLIMB_MAX = 6
local PERFECT_STEP = 0.06 -- +6% per consecutive Perfect (GDD 6B)
local AFTER_FILM = 1.2 -- s a tune that a film in the hub has brought goes on after it, in case the next film begins at once
local FADE_OUT = 1.2 -- s: how a loop, a bed or a riser goes when it is stopped, when its film ends and when another bed takes over
local WITHIN_FADE = 0.9 -- s: how what is longer than its creature's move dies away (Within)
local TRIM_FADE = 0.5 -- s: the end of a sound that is let play only in part (For)
local SKIP_FADE = 0.2 -- s: a skipped film goes quiet at once (owner, 2027-01-01)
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
local RISE = 0.3 -- s: how the reveals' orchestra comes in before its big moment
local FADING = 0.6 -- the share of its time (Kinds Long) over which an effect dies away
local READY_BY = 20 -- s: then AudioReady is set, whatever has not come
local LOAD_TOGETHER = 16 -- sounds asked for at a time: one by one the last came over a minute after joining (measured 2026-12-22)
local WIND_LOW = 0.3 -- WindLoop's share of its volume when the flight stands still
local FLIGHT_STATES = { Launching = true, Flying = true, Diving = true }
local QUIET_ACTIONS = { RequestSnapshot = true, Note = true, SetFtueStep = true, SetSettings = true, Train = true, ReturnToHub = true, Flap = true, Ask = true }
local OK_SOUNDS: { [string]: string } = {
	BuyWing = "Purchase",
	BuyLevel = "Purchase",
	AirshipUpgrade = "Purchase", AirshipTrip = "UIClick",
	ClaimDaily = "ClaimGift",
	ClaimChest = "ClaimGift",
	ClaimPlaytime = "ClaimGift",
	UseCode = "ClaimGift",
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
local drawn: { [string]: { At: number, By: number } } = {} -- per key: its last Jitter
local lately: { [string]: { At: number, Loud: number, Pitch: any } } = {} -- per key: its last play
local fresh: { { At: number, Key: string, Rank: number } } = {} -- the effects that have just begun, or are about to
local climbStep: { [string]: number } = {}
local climbAt: { [string]: number } = {}
local warned: { [string]: boolean } = {}
local perfectStreak = 0

-- music
local tunes: { [string]: { Sound } } = {} -- each in two voices: it crosses into itself where it starts over
local keyOf: { [Sound]: string } = {}
local left: { [string]: number } = {} -- the second at which a tune was left: there it goes on
local playing: Sound? = nil
local nextOne: Sound? = nil -- stands at its place at speed 0 until its beat
local change = 0 -- goes up with every change asked for: an older one still on its way gives way
local wanted = AudioConfig.Tunes.Hub
local ground = "Hub" -- where the player is: Hub, Flight, or Reveal (the fall and what comes after it)
local opened = false -- the loading screen's clouds are open
local musicOn = true
local rising: thread? = nil -- the reveals' orchestra is on its way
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
		if hushTo and HUSHED[name] then -- a held breath keeps its own pace: a new bed just before it would slow it down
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

-- the SoundGroup a key plays in
local function groupOf(def: any, over: any?): string
	return if def.Over or over then "Over" elseif def.Looped and def.Group == "SFX" then "Loop" else def.Group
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

local function silence(s: Sound, seconds: number)
	if held[s] then
		return -- it is not heard, it only waits
	end
	filmSounds[s], ends[s], started[s] = nil, 0, nil -- (without started, nothing that still waits to set it going does so)
	if bed and s == loops[bed] then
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
	if not spare then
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
		local wait = if long[s] then math.clamp(fadeIn / 5, STREAM, SEEK) else STREAM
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
		elseif math.abs(at - f.At) < AudioConfig.Fresh and f.Key ~= key and f.Rank >= kind.Rank and not counted[f.Key] then
			counted[f.Key] = true
			busy += 1
		end
	end
	if busy >= kind.Room then
		return false
	end
	table.insert(fresh, { At = at, Key = key, Rank = kind.Rank })
	return true
end

local reveal: (land: number?) -> ()

local function play(key: string, opts: any?, isPair: boolean?)
	local o: any = opts or {}
	if key == "Hush" then
		hush(o)
		return
	elseif key == "FilmEnd" then
		table.clear(lately)
		endFilm(true, tonumber(o.FadeOut) or SKIP_FADE)
		return
	elseif key == AudioConfig.Tunes.Reveal then
		reveal(tonumber(o.Land))
		return
	end
	local def = Sounds[key]
	if not def then
		warnOnce(key, "unknown sound key " .. tostring(key))
		return
	end
	if def.Group == "Music" then
		return -- the other tunes come by themselves, below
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
	local kind = if def.Looped or def.Group == "Bed" then nil else AudioConfig.Kinds[if o.Big then "Big" elseif def.Kind == "Hit" and loud < FULL_HIT then "Small" else def.Kind]
	if kind then
		if o.Big then
			loud *= 10 ^ ((kind.Level - AudioConfig.Kinds[def.Kind].Level) / 20)
		end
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
	local shift = 0
	if type(o.Land) == "number" and def.Hit then
		shift = o.Land - (def.Hit * (def.Pitch or 1) - from + (def.From or 0)) / pitch
	end
	local endsWithFilm = (def.Film or group == "Bed") and not o.Keep
	stops[key] = stops[key] or 0
	local token, asked = stops[key], os.clock()
	for n = 1, 1 + #(def.Layers or {}) do
		local part = if n == 1 then def else def.Layers[n - 1]
		local name = partName(key, n)
		local rate = (part.Pitch or 1) * speed
		local volume = (part.Volume or 1) * loud * (def.Gain or 1)
		local begin = if n == 1 then from else part.From or 0
		local last: any = tonumber(o.For) or if part.For then part.For / speed else nil -- (a part of the recording: played faster, it is over sooner)
		local wait = (part.Wait or 0) + shift
		local dies: number? = nil -- over how long it fades because its kind may not go on longer
		if kind and kind.Long then
			local most = (def.Hit or 0) / speed + kind.Long - (part.Wait or 0)
			if most < 0.15 then
				continue -- a layer that would only come when the rest is over
			elseif most < (last or math.huge) then
				last, dies = most, math.min(FADING * kind.Long, most)
			end
		end
		if wait < 0 then
			begin -= wait * rate
			last = if last then math.max(last + wait, 0) else nil
			wait = 0
		end
		local fadeIn, fadeOut = tonumber(o.FadeIn) or part.FadeIn or 0, dies or tonumber(o.FadeOut) or part.FadeOut or TRIM_FADE
		if o.Within and (last or math.huge) > o.Within - wait then
			last, fadeOut = math.max(o.Within - wait, 0.1), WITHIN_FADE
		end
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
				start(s, volume, rate, begin, last, fadeIn, fadeOut)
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

-- which of the flight's tunes is his, by the farthest section he has landed in
local function chapter(): number
	local best, n = tonumber(Players.LocalPlayer:GetAttribute("BestZone")) or 0, 1
	for i, first in AudioConfig.Chapters do
		n = if best >= first then i else n
	end
	return n
end

local function voicesOf(key: string): { Sound }
	local pair = tunes[key]
	if not pair then
		pair = { newSound(key, Sounds[key], "Music"), newSound(key, Sounds[key], "Music") }
		keyOf[pair[1]], keyOf[pair[2]], tunes[key] = key, key, pair
	end
	return pair
end

-- from here on this voice is the music (nil = none), and the one before it goes
local function takeOver(v: Sound?, fadeIn: number)
	local old = playing
	playing, nextOne = v, nil
	if v then
		fade(v, fadeIn, Sounds[keyOf[v]].Volume)
	end
	if old then
		left[keyOf[old]] = old.TimePosition
		fade(old, AudioConfig.Cross, 0, function()
			old:Stop()
		end)
	end
end

-- this voice from that second of its recording on, `after` seconds from now, and the one that plays goes. Until then it stands there at
-- speed 0: a recording this long comes up to 0.3 s late otherwise
local function enterTune(v: Sound, from: number, after: number, fadeIn: number)
	local mine = change
	nextOne = v
	clearFade(v)
	v.Volume, v.PlaybackSpeed, v.TimePosition = 0, 0, from
	v:Play()
	task.delay(after, function()
		if change ~= mine or nextOne ~= v then
			if playing ~= v and nextOne ~= v then
				v:Stop() -- another change came first
			end
			return
		end
		v.PlaybackSpeed = 1
		takeOver(v, fadeIn)
	end)
end

-- seconds until the next beat of the tune that plays, and never sooner than another one can stand ready
local function toBeat(): number
	local p = playing
	local beat = p and Sounds[keyOf[p]].Beat
	return if p and beat then SEEK + (beat[2] - p.TimePosition - SEEK) % beat[1] else 0
end

-- over to that tune. from = second of its recording (nil = where it was left), after = seconds from now (nil = on the next beat)
local function cross(key: string, from: number?, after: number?, fadeIn: number?)
	if wanted == key and (nextOne or playing) then
		return -- it plays, or it is on its way
	end
	change += 1
	wanted, nextOne = key, nil
	if not (musicOn and opened) or playing and keyOf[playing] == key then
		return
	end
	local pair = voicesOf(key)
	for _, v in pair do
		if fades[v] and not from then -- it is still on its way out: back up, and nobody has noticed
			takeOver(v, AudioConfig.Cross)
			return
		end
	end
	local v = if pair[1].IsPlaying then pair[2] else pair[1]
	if not v.IsLoaded then -- until it has come the one before it plays on
		local mine, asked = change, os.clock()
		v.Loaded:Once(function()
			if change == mine then
				wanted = ""
				cross(key, from, after and math.max(after - (os.clock() - asked), 0), fadeIn)
			end
		end)
		return
	end
	enterTune(v, from or left[key] or Sounds[key].From, after or toBeat(), fadeIn or AudioConfig.Cross)
end

local function notYet()
	if rising then
		task.cancel(rising)
		rising = nil
	end
end

-- the tune of where he is
local function settleTune()
	notYet()
	if ground == "Hub" then
		cross(AudioConfig.Tunes.Hub)
	elseif ground == "Flight" then
		cross(AudioConfig.Tunes.Flight[chapter()])
	end
end

-- the reveals' tune from its calm beginning. land = its whole orchestra, on a big moment that many seconds from now
function reveal(land: number?)
	local calm, full = AudioConfig.Tunes.Reveal, AudioConfig.Tunes.Rise
	notYet()
	if wanted == full then
		return
	elseif land and land > 1 then
		rising = task.delay(land - 1, function()
			rising = nil
			reveal(1)
		end)
	elseif land then
		local lead = math.min(RISE, math.max(land, 0.02))
		cross(full, Sounds[full].Hit - lead, land - lead, lead)
	elseif wanted ~= calm then
		cross(calm, Sounds[calm].From)
	end
end

local function setGround(to: string)
	if to == ground then
		return
	end
	ground = to
	settleTune()
	if opened then
		if to == "Hub" then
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
	local key = wanted
	change += 1
	wanted = ""
	if on then
		cross(key)
	else
		takeOver(nil, 0)
		wanted = key
	end
end

-- films --------------------------------------------------------------------------------------------------------------

-- a film is over: its loops, bed and risers fade out and the rest rings out; cut short (all), every effect that sounds fades out.
-- newer = leave alone what started less than this many seconds ago: the next film's
function endFilm(all: boolean?, seconds: number?, newer: number?)
	filmEnded = os.clock() - (newer or 0)
	if all then
		filmCut = os.clock()
		if rising then -- a skipped reveal: its big moment is now. A skipped film in the hub does without
			notYet()
			if ground == "Reveal" then
				reveal(0.6)
			end
		end
	end
	if hushTo then
		hush({ Stop = true })
	end
	for s, key in table.clone(filmSounds) do
		local def = Sounds[key]
		if newer and (started[s] or 0) > filmEnded then
			continue
		elseif def.Film or def.Group == "Bed" then
			silence(s, seconds or FADE_OUT)
		else
			filmSounds[s] = nil
		end
	end
	for _, pool in if all then pools else {} do
		for _, v in pool do
			if v.IsPlaying and v.SoundGroup ~= groups.UI then -- also one that is dying away by itself: that may take a second
				silence(v, seconds or FADE_OUT)
			end
		end
	end
end

local function onFilmShot()
	local shot = tonumber(Players.LocalPlayer:GetAttribute("FilmShot")) or 0
	local before = filmShot
	filmShot = shot
	if before > 0 and shot == 0 then
		endFilm(false, nil, 0.1)
		task.delay(AFTER_FILM, function()
			if filmShot == 0 and ground == "Hub" then
				settleTune()
			end
		end)
	elseif before > 0 and shot == 1 then -- (also after a film of one shot: the attribute went by nil, or this would not have been called)
		endFilm(false, nil, 0.5) -- one film straight into the next; its first sounds come just before its first picture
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

-- per-frame: 3D voices stay with their parts, a tune near its end crosses into its beginning, and WindLoop follows the flight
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
	local p = playing
	if p and not nextOne then
		local def = Sounds[keyOf[p]]
		if not p.IsPlaying or p.TimePosition > def.Till - SEEK then
			local pair = voicesOf(keyOf[p])
			enterTune(if pair[1] == p then pair[2] else pair[1], def.From, if p.IsPlaying then math.max(def.Till - p.TimePosition, 0) else 0, AudioConfig.Cross)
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
	-- Master > Score > Level > Music: the slider is outside the leveller, or turning it down would only make the music flatter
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
	local parents: { [string]: SoundGroup } = { Music = level, SFX = effects, UI = effects, Over = effects }
	for name, volume in AudioConfig.Groups do
		groups[name] = group(name, parents[name] or master, volume)
	end
	level.Parent = groups.Score
	squeeze(level, AudioConfig.Level)
	squeeze(effects, AudioConfig.Limiter)
	voicesOf(AudioConfig.Tunes.Hub) -- asked for before anything else

	local S = State.Signals
	S.Sfx:Connect(function(key: string, opts: any)
		play(key, if type(opts) == "table" then opts else nil)
	end)
	S.LaunchResolved:Connect(function(timing: string, _offset: number, streak: number)
		perfectStreak = if timing == "Perfect" and type(streak) == "number" then streak else 0
	end)
	S.FlightStateChanged:Connect(function(newState: string)
		setGround(if FLIGHT_STATES[newState] then "Flight" elseif newState == "Revealing" then "Reveal" else "Hub") -- (the fall keeps the flight's tune)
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
		me:GetAttributeChangedSignal("BestZone"):Connect(function() -- it has loaded by the next launch
			if opened then
				voicesOf(AudioConfig.Tunes.Flight[chapter()])
			end
		end)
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

-- the music and the birds begin as the loading screen's clouds open (owner, 2027-01-01: "there was no audio"), or at once without one
local function open()
	local me = Players.LocalPlayer
	local gui = me:WaitForChild("PlayerGui")
	while me:GetAttribute("CloudsOpen") ~= true and gui:FindFirstChild("LoadingScreen") do
		task.wait()
	end
	opened = true
	local key = wanted
	wanted = ""
	cross(key)
	if ground == "Hub" then
		play("AmbienceHub")
	end
end

-- Until 2027-01-01 the first voices of 66 keys were made and asked for before the music: it was the last to come
function AudioController.Start(_c: any)
	local me = Players.LocalPlayer
	task.spawn(open)
	local batch: { Instance } = {}
	local function load(least: number)
		if #batch >= least then
			local ok, err = pcall(ContentProvider.PreloadAsync, ContentProvider, batch)
			if not ok then
				warnOnce("preload", "PreloadAsync failed: " .. tostring(err))
			end
			batch = {}
		end
	end
	local function ask(key: string)
		local def = Sounds[key]
		for n = 1, 1 + #(def.Layers or {}) do
			local name, part = partName(key, n), (if n == 1 then def else def.Layers[n - 1]) :: any
			table.insert(batch, if def.Looped then loopVoice(name, part, groupOf(def)) else (pools[name] or {})[1] or addVoice(name, part, groupOf(def)))
			load(LOAD_TOGETHER)
		end
	end
	task.delay(READY_BY, me.SetAttribute, me, "AudioReady", true)
	local first, from = voicesOf(AudioConfig.Tunes.Hub)[1], os.clock()
	batch = { first }
	load(1)
	for _, key in AudioConfig.Common do
		ask(key)
	end
	load(1)
	while not first.IsLoaded and os.clock() - from < READY_BY do -- (PreloadAsync also returns when it has given up)
		task.wait()
	end
	me:SetAttribute("AudioReady", true) -- the loading screen waits for this
	batch = { voicesOf(AudioConfig.Tunes.Flight[chapter()])[1], voicesOf(AudioConfig.Tunes.Reveal)[1], voicesOf(AudioConfig.Tunes.Rise)[1] }
	load(1)
	-- the films' sounds, behind everything else: a hit that has to load when it is wanted comes too late, each of its layers by another delay
	for _, key in AudioConfig.LoadFirst do
		ask(key)
	end
	local phone = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
	for _, looped in if phone then { false } else { false, true } do
		for key, def in Sounds do
			if def.Group ~= "Music" and def.Id ~= "" and (def.Looped == true) == looped then
				ask(key)
			end
		end
	end
	load(1)
end

return AudioController
