--!strict
-- AudioConfig (S6 from Wave 3): every sound key game code may play.
-- Client code never creates Sounds directly: it calls ClientState.PlaySfx(key, opts) and AudioController plays it.
-- Id "" = not sourced (AudioController skips it silently). Two-element rule (GDD 6E): impacts list a Body and a
-- Chime key; AudioController plays both. Group = SoundGroup name. Volume 0..1 (a film's layer goes over 1
-- where the library's recording is a quiet one; Roblox takes up to 10). Jitter = PlaybackSpeed range for repeats.
-- Pitch = fixed PlaybackSpeed (a reused asset made distinct), Climb = pentatonic-ish +5.5% per quick repeat (streaks).
-- MaxSeconds = the longest we accept it to sound, TimeLength / Pitch (tools/check_sound_lengths.py fails above + 0.05 s).
-- Every pick (creator, name, duration, why) is logged in assets/audio/PICKS.md; only Roblox, ProSoundEffects,
-- APMOfficial and DistrokidOfficial uploads are used (licence-safe creators), or our own from tools/sfx_synth.py and film_synth.py.
-- The films' fields (the Films table below; the options of PlaySfx they stand for are in AudioController's header):
--   From, For = the part of the asset that sounds: its start in seconds, how long (nil = to the end). FadeIn, FadeOut in seconds.
--     Many recordings begin with silence: without a From past it the sound always comes after its picture (film_mix.py holes finds them).
--   Layers = up to three more sounds at once, each { Id, Volume, Pitch, Wait, From, For, FadeIn, FadeOut }: a big hit is a low
--     boom, a body and a bright edge. Wait = seconds after the start.
--   Hit = seconds from the key's start to its big moment, as heard (PlaySfx's Land aims it). Lead (cues) = how many seconds of
--     build-up lie before From, for Land to use: only the part that is less than 5 dB under the hub's music, or the music dims
--   Break = a hit: ends a held breath. Over = heard through a held breath.
--   Gain = lifts a quiet recording or lowers a loud one: every volume of the key is multiplied by it, the ones that calls ask for too.
--   Kind = its row of AudioConfig.Kinds, worked out at the end of this file.
--   Most = how many of it sound at once, then the oldest fades out: for what comes many times a second (its kind is Small, then).
--   Season (music) = it takes its turn only while Frostfall's season runs.
--   Chapter (music) = it takes its turn only while the player is in that one of AudioConfig.Chapters.
--   Film = ends with the film (loops and risers). Groups Bed and Cue always do.
--   Lift (cues) = { from, to, times }: a quiet place in the recording, in its seconds. The volume grows to that many times itself by
--     `to` and is back 0.3 s later, or the music would dim there.
--   Till (music) = the second of the recording by which the next piece has taken over, where it dies away before its end.
--   Till (loops) = the second at which it goes back to From: a recording that fades in and out leaves a hole at every turn.

export type SoundDef = {
	Id: string,
	Group: string,
	Volume: number,
	MaxSeconds: number,
	Looped: boolean?,
	Jitter: { number }?,
	Pair: string?,
	Pitch: number?,
	Climb: boolean?,
	From: number?,
	Lead: number?,
	Lift: { number }?,
	Till: number?,
	For: number?,
	FadeIn: number?,
	FadeOut: number?,
	Layers: { Layer }?,
	Gain: number?,
	Kind: string?,
	Most: number?,
	Season: boolean?,
	Chapter: number?,
	Hit: number?,
	Break: boolean?,
	Over: boolean?,
	Film: boolean?,
}
export type Layer = {
	Id: string,
	Volume: number,
	Pitch: number?,
	Wait: number?,
	From: number?,
	For: number?,
	FadeIn: number?,
	FadeOut: number?,
	Till: number?,
}

local AudioConfig = {}

-- HOW LOUD THE GAME IS, all of it here (owner, 2026-12-27: "way too loud", "alot of volume / sfx clutter in alot of the game sections"; the
-- reasons, the sources and what was measured are in docs/SOUND_MIX.md).
-- Loudness turns everything up or down together, in dB. The music's middle is heard at -29 LUFS with -6, and that is the reference.
AudioConfig.Loudness = -6
-- A row for every kind of sound. Level = dB, so that the kind keeps its place to the music; behind it how far the loudest of its keys may
-- stand over the music's middle, as heard (`python tools/film_mix.py levels` checks it).
--   Room = it does not start when so many other keys have begun within Fresh seconds of it: one sound leads, one supports it.
--   Light = the others do not count it: a whoosh or a wing beat keeps nothing that matters from sounding.
--   Every = the least seconds between two plays of one key.
AudioConfig.Fresh = 0.3
AudioConfig.Kinds = {
	Music = { Level = 0 },
	Cue = { Level = 0 }, -- a film's music: lower, and it would dim where a film begins (owner, 2026-12-22)
	Star = { Level = -3, Room = 99, Keys = { "PetYelp", "PetJoy", "CrowdPets", "SpiritCall", "MonsterBreath", "Fanfare", "RevealLegendary", "RevealMythic", "RevealSecret", "EventStart" } }, -- +3: a pet's voice, a prize: these always come
	Big = { Level = -3, Room = 3, Keys = { "LandingBoom", "LaunchThump", "TimingPerfect", "GateShatter", "ChoirSwell" } }, -- +4: these and every hit (Break)
	Action = { Level = -3, Room = 2 }, -- +2.5: every effect that is in no other row
	Small = { Level = -1, Room = 2, Every = 0.12 }, -- 0: what has a Most, and a hit asked for softly
	Beat = { Level = -1, Room = 2, Every = 0.12, Light = true, Keys = { "TimingTick", "WingFlap", "WingFlapBig", "WingJet", "WingCrystal", "WingLeather", "WingDry", "WingSoft", "WingCloth", "WingPaper", "WingGlass", "WingMetal", "FxFeatherTrail", "FxFlapBurst", "FxWingAura", "FxHaloWake", "FxMythicPlumage" } }, -- 0: ticks and wing beats
	Air = { Level = -8, Room = 1, Every = 0.3, Light = true, Keys = { "WhooshFast", "WhooshBig", "WhooshLow", "WhooshBy", "WhipPan", "ClothRush", "FeatherFlutter", "RockDebris", "LeafRush", "StormGust", "SpeedRush", "DiveWhoosh", "Whirl", "GiftFall", "FireWings", "WingSlam", "WingUnfurl", "ShadowStep" } }, -- -2: the wind and the dust of a movement
	UI = { Level = 0, Every = 0.07 }, -- 0: buttons and money
	Loop = { Level = -12 }, -- -10: rain, wind, embers
	Bed = { Level = -7 }, -- -8: the air of a place
	Ambience = { Level = -3 }, -- -8: the hub's birds, the flight's wind
}
AudioConfig.Groups = { Score = 1, Music = 0.5, Cue = 0.5, SFX = 0.8, UI = 0.65, Over = 0.8, Loop = 0.8, Bed = 0.6, Ambience = 0.5 }
-- (Score holds Music and Cue and follows the music slider; Loop: the SFX keys that are Looped)
-- On the music, tracks and cues as one (owner, 2026-12-22: "the music dims at certain points"): it lifts what a piece plays softly, so a
-- dip of 8 dB in the recording is heard as 3. Without it most cues sank by 6 to 20 dB somewhere, and so would the next one we pick.
-- The makeup is what the loudest moment of any piece loses in it: none is softer than without it (4 dB more than the numbers before it say:
-- Roblox's compressor takes that much more, measured in Studio's own recording 2026-12-23).
AudioConfig.Level = { Threshold = -34, Ratio = 2.5, Attack = 0.05, Release = 0.6, GainMakeup = 13.5 }
-- on what rings out. The biggest moments come out just over the music's own peaks (assets/audio/LEVELS.md); at -9 they stood 2 dB higher
AudioConfig.Limiter = { Threshold = -11, Ratio = 20, Attack = 0.0015, Release = 0.12, GainMakeup = 0 }
AudioConfig.FilmGain = 0.75 -- every effect of the films by as much, so that they keep their places to each other (owner, 2026-12-26: "sfx arent way too loud")
-- (Groups, the two thresholds and every key's Gain stand here as they were before the Kinds: the end of this file adds Loudness and Level.)
-- What loads ahead, 16 sounds at a time once the game runs: what a new player's opening film plays, every other short sound, and
-- the music of the films each run shows. A computer then loads the rest too, the loops and the other cues (26 minutes of sound, some
-- 60 MB); a phone loads those when a film first plays them, and they join in where they should be by then.
-- (In the order the opening plays them, except that its music waits for the first short ones: music that is late joins in, a hit that is late is lost.)
AudioConfig.LoadFirst = {
	"WhooshLow", "RiserShort", "WingUnfurl", "LaunchThump", "LaunchWhoosh", "CueEpic", "RingBody", "HarpGliss", "GlideWind", "WingFlapBig",
	"SparkleRise", "WhooshBy", "CloudCrackle", "StormGust", "HitThunder1", "FallWind", "BreathIn", "WhooshBig", "HitCrater", "HitBoom",
	"RockDebris", "FireWings", "CloudHit", "ChoirSwell", "DiveWhoosh", "HitSub", "ChoirHit", "FeatherFlutter",
}
AudioConfig.LoadMusic = { "CueHome", "CueCalm", "CueDread", "CueChase", "CueHero", "CueAftermath" }
-- Music playlist per state; AudioController pauses one state's track and resumes the other on launch / return. Frost: while Boreas is
-- there, in the hub and in flight. At least two tracks
-- each: a track near its end crosses into the next one. Every track's Volume is set so that its middle loudness as heard is the same,
-- -25.5 LUFS (the cues: -26 to -23), and a track must not dim by itself: From skips a quiet start, Till a quiet end.
-- `python tools/film_mix.py MusicHub` shows both.
AudioConfig.Playlists = {
	Hub = { "MusicHub", "MusicHub2", "MusicHub3", "MusicHub4", "MusicWinter" },
	Flight = { "MusicFlight", "MusicFlight2", "MusicStars1", "MusicStars2", "MusicSpace1", "MusicSpace2", "MusicMyth1", "MusicMyth2", "MusicDawn1", "MusicDawn2" },
	Frost = { "MusicFrost1", "MusicFrost2", "MusicFrost3", "MusicFrost4" },
}
-- The flight's music grows with the player (owner, 2026-12-26: the same four pieces for two hours): the first section of each chapter, by the
-- farthest one he has landed in. Sky adventure, stars, deep space, myth, dawn: two tracks each, and only his chapter's are loaded.
AudioConfig.Chapters = { 1, 4, 7, 11, 14 }

local J = { 0.93, 1.09 }

local function id(n: string): string
	return "rbxassetid://" .. n
end

AudioConfig.Sounds = {
	-- UI
	UIClick = { Id = id("9112751731"), Group = "UI", Volume = 0.6, Gain = 1.84, For = 0.2, FadeOut = 0.06, Jitter = J, Most = 3, MaxSeconds = 0.3 }, -- until 28 December: { 15675032796, Group = "UI", Volume = 0.6, Jitter = J, Most = 3, MaxSeconds = 0.4 }
	UIOpen = { Id = id("15675059323"), Group = "UI", Volume = 0.5, MaxSeconds = 0.4 },
	UIClose = { Id = id("15675059323"), Group = "UI", Volume = 0.45, Pitch = 0.82, MaxSeconds = 0.5 },
	UIError = { Id = id("9119717950"), Group = "UI", Volume = 0.5, Pitch = 0.75, MaxSeconds = 0.45 },
	Purchase = { Id = id("9113728625"), Group = "UI", Volume = 0.7, Gain = 0.344, For = 0.3, FadeOut = 0.06, Most = 3, MaxSeconds = 1.3, Layers = { { Id = id("9117042092"), Volume = 1.37, Pitch = 1.26, Wait = 0.12, From = 0.14, For = 0.9, FadeOut = 0.6 }, { Id = id("9117042092"), Volume = 1.38, Pitch = 2, Wait = 0.24, From = 0.14, For = 0.9, FadeOut = 0.6 } } }, -- until 28 December: { 9126073318, Group = "UI", Volume = 0.7, Pair = "CoinGain", From = 0.11, Most = 3, MaxSeconds = 1.7 }
	CoinGain = { Id = id("9117042092"), Group = "UI", Volume = 0.5, Gain = 1.13, From = 0.14, For = 0.9, FadeOut = 0.6, Climb = true, Most = 4, MaxSeconds = 1 }, -- until 28 December: { 9126076030, Group = "UI", Volume = 0.5, Pitch = 1.25, Climb = true, Gain = 4, Most = 4, MaxSeconds = 1.0 }
	ClaimGift = { Id = id("9112751731"), Group = "UI", Volume = 0.5, Gain = 0.709, Pitch = 1.1, For = 0.2, FadeOut = 0.06, MaxSeconds = 1.4, Layers = { { Id = id("9117042092"), Volume = 0.584, Wait = 0.08, From = 0.14, For = 0.9, FadeOut = 0.6 }, { Id = id("9117042092"), Volume = 0.594, Pitch = 1.498, Wait = 0.2, From = 0.14, For = 0.9, FadeOut = 0.6 }, { Id = id("9117042092"), Volume = 0.704, Pitch = 2, Wait = 0.32, From = 0.14, For = 0.9, FadeOut = 0.6 } } }, -- until 28 December: CoinGain
	Notify = { Id = id("17208361335"), Group = "UI", Volume = 0.5, MaxSeconds = 2.0 },
	-- the luck banner (Day 11): a bright drop, then a hit when the tag slams on
	BannerDrop = { Id = id("9126072453"), Group = "UI", Volume = 0.55, Pitch = 0.9, From = 0.28, MaxSeconds = 1.6 },
	BannerSlam = { Id = id("9040476898"), Group = "UI", Volume = 0.8, Pitch = 1.2, From = 0.045, Gain = 0.65, MaxSeconds = 2.2 },
	-- launch
	TimingTick = { Id = id("9119717523"), Group = "SFX", Volume = 0.35, Pitch = 1.35, Gain = 1.5, Most = 3, MaxSeconds = 0.45 },
	TimingPerfect = { Id = id("9125648137"), Group = "SFX", Volume = 0.8, Gain = 0.771, From = 0.1, For = 0.7, FadeOut = 0.1, MaxSeconds = 1.2, Layers = { { Id = id("1846545157"), Volume = 0.406, Pitch = 1.15, Wait = 0.12, From = 0.45, For = 0.9, FadeOut = 0.2 } } }, -- until 28 December: { 9126072453, Group = "SFX", Volume = 0.8, Pair = "LaunchThump", From = 0.28, MaxSeconds = 1.5 }
	TimingGood = { Id = id("9126076030"), Group = "SFX", Volume = 0.6, Pitch = 0.9, MaxSeconds = 1.0 },
	TimingMiss = { Id = id("9119718889"), Group = "SFX", Volume = 0.6, Pitch = 0.75, From = 0.23, MaxSeconds = 0.8 },
	LaunchThump = { Id = id("9113551901"), Group = "SFX", Volume = 0.9, MaxSeconds = 1.6, Layers = { { Id = id("1837829309"), Volume = 0.5, For = 1.6, FadeOut = 1 } } },
	LaunchWhoosh = { Id = id("9125805579"), Group = "SFX", Volume = 0.8, From = 0.07, MaxSeconds = 1.2 },
	-- flight
	WindLoop = { Id = id("9119413023"), Group = "Ambience", Volume = 1, Looped = true, MaxSeconds = 18.5 },
	RingChime = { Id = id("9116394545"), Group = "SFX", Volume = 0.7, Jitter = J, Climb = true, Pair = "RingBody", Gain = 5, Most = 5, MaxSeconds = 2.2 },
	RingBody = { Id = id("9113042060"), Group = "SFX", Volume = 0.4, Pitch = 1.35, From = 0.05, Gain = 2, Most = 3, MaxSeconds = 0.6 },
	PickupChime = { Id = id("9126073001"), Group = "SFX", Volume = 0.8, Jitter = J, Climb = true, Pair = "PickupBody", From = 0.11, Most = 4, MaxSeconds = 1.3 },
	PickupBody = { Id = id("9114458645"), Group = "SFX", Volume = 0.4, Pitch = 1.45, Jitter = J, Gain = 4, Most = 3, MaxSeconds = 0.6 },
	TrainNote = { Id = id("9120917813"), Group = "SFX", Volume = 0.5, Gain = 2.71, For = 0.3, FadeOut = 0.06, Most = 4, MaxSeconds = 0.4 }, -- a wood block that climbs with the notes caught in the Wind Tunnel; until 28 December: PickupChime with CoinGain
	CloudHit = { Id = id("9114277757"), Group = "SFX", Volume = 0.8, Jitter = J, MaxSeconds = 1.2 },
	CloudShatter = { Id = id("9126229255"), Group = "SFX", Volume = 0.7, Jitter = J, From = 0.05, Gain = 0.7, Most = 4, MaxSeconds = 1.3 },
	StaminaSputter = { Id = id("9120749311"), Group = "SFX", Volume = 0.6, From = 0.165, MaxSeconds = 2.3 },
	GateShatter = { Id = id("9119913337"), Group = "SFX", Volume = 0.9, From = 0.028, Gain = 0.35, MaxSeconds = 1.5 },
	DiveWhoosh = { Id = id("9113080773"), Group = "SFX", Volume = 0.8, From = 0.17, MaxSeconds = 2.0 },
	LandingBoom = { Id = id("9113042060"), Group = "SFX", Volume = 1.0, Pitch = 0.65, Pair = "LandingChime", From = 0.05, MaxSeconds = 1.4, Layers = { { Id = id("9125965053"), Volume = 1.2, From = 0.095, For = 0.4, FadeOut = 0.15 } } },
	LandingChime = { Id = id("9116418035"), Group = "SFX", Volume = 0.6, From = 0.75, MaxSeconds = 3.4 },
	-- Day 10: wing beats (Flight/WingMotion, one per downstroke; the tier sets the pitch)
	WingFlap = { Id = id("9119705410"), Group = "SFX", Volume = 0.32, Gain = 16.6, From = 0.03, For = 0.35, FadeOut = 0.06, Most = 4, MaxSeconds = 0.4 }, -- until 28 December: { 9120778936, Group = "SFX", Volume = 0.32, From = 0.03, Gain = 2.2, Most = 4, MaxSeconds = 0.7 }
	WingFlapBig = { Id = id("9120779671"), Group = "SFX", Volume = 0.38, From = 0.09, Gain = 2.2, Most = 4, MaxSeconds = 0.9 },
	WingJet = { Id = id("9113069681"), Group = "SFX", Volume = 0.28, Gain = 2.2, Most = 4, MaxSeconds = 1.0 },
	WingCrystal = { Id = id("9126073001"), Group = "SFX", Volume = 0.16, From = 0.11, Gain = 2.2, Most = 4, MaxSeconds = 1.3 },
	-- 2026-12-27: the beat of the folding pairs, by what they are made of (Flight/WingMotion); all of them softer than the flight's wind (WindLoop), and all from
	-- recordings we had. Leather, dry, soft, cloth and the whirr are docs/SOUND_MIX.md's proposal
	WingLeather = { Id = id("9120772681"), Group = "SFX", Volume = 0.024, Pitch = 0.85, From = 0.1, For = 0.34, FadeOut = 0.15, Gain = 2.2, Most = 4, MaxSeconds = 0.6 }, -- a dragon's: deep
	WingDry = { Id = id("9120778936"), Group = "SFX", Volume = 0.2, Pitch = 1.15, From = 0.03, Gain = 2.2, Most = 4, MaxSeconds = 0.6 }, -- a falcon's: short
	WingSoft = { Id = id("9114461411"), Group = "SFX", Volume = 0.62, Pitch = 0.8, For = 0.7, FadeOut = 0.2, Gain = 2.2, Most = 4, MaxSeconds = 1.1 }, -- a moth's
	WingCloth = { Id = id("9113716768"), Group = "SFX", Volume = 0.055, Pitch = 0.8, From = 0.38, For = 0.5, FadeOut = 0.2, Gain = 2.2, Most = 4, MaxSeconds = 0.9 }, -- a cloak in slow wind
	WingPaper = { Id = id("9114461411"), Group = "SFX", Volume = 0.5, Pitch = 1.15, For = 0.5, FadeOut = 0.2, Gain = 2.2, Most = 4, MaxSeconds = 0.8 }, -- the moth's, lighter (the whirr went with the hummingbird's beat)
	WingGlass = { Id = id("9114619221"), Group = "SFX", Volume = 0.15, Pitch = 0.9, From = 0.1, For = 0.9, FadeOut = 0.5, Gain = 2.2, Most = 4, MaxSeconds = 1.2 }, -- panes that touch
	WingMetal = { Id = id("9113069681"), Group = "SFX", Volume = 0.078, Pitch = 0.75, Gain = 2.2, Most = 4, MaxSeconds = 1.3 }, -- a short burst of air, low, as over hard plates
	-- Day 10: the fall and the wake-up
	FallWind = { Id = id("9119462099"), Group = "SFX", Volume = 0.5, Looped = true, Gain = 3, MaxSeconds = 18.5 },
	Heartbeat = { Id = id("138232461248150"), Group = "SFX", Volume = 0.6, Pitch = 0.8, Over = true, MaxSeconds = 1.0 }, -- what a held breath leaves
	BreathIn = { Id = id("9114554949"), Group = "SFX", Volume = 0.45, Pitch = 1.1, Over = true, Gain = 8, MaxSeconds = 2.0 },
	BodyThud = { Id = id("9114458645"), Group = "SFX", Volume = 0.7, Pitch = 0.85, Gain = 8, MaxSeconds = 1.1 },
	PetGreet = { Id = id("9114279576"), Group = "SFX", Volume = 0.35, Gain = 3.5, From = 0.035, Most = 4, MaxSeconds = 1.3 },
	WakeChime = { Id = id("9116418035"), Group = "SFX", Volume = 0.4, From = 0.75, Gain = 1.6, MaxSeconds = 3.4 },
	-- reveal
	RevealPop = { Id = id("9120442381"), Group = "SFX", Volume = 0.8, Jitter = J, From = 0.16, Gain = 3.2, Most = 4, MaxSeconds = 1.3 },
	RevealLegendary = { Id = id("9045119921"), Group = "SFX", Volume = 0.9, Gain = 1.32, From = 0.04, For = 3.6, FadeOut = 0.6, MaxSeconds = 3.7, Layers = { { Id = id("9112751731"), Volume = 0.982, Pitch = 0.9, For = 0.2, FadeOut = 0.06 } } }, -- until 28 December: { 9045294353, Group = "SFX", Volume = 0.9, From = 0.08, Gain = 0.78, MaxSeconds = 5.0 }
	RevealMythic = { Id = id("1839901345"), Group = "SFX", Volume = 0.9, From = 0.27, MaxSeconds = 5.5 },
	RevealSecret = { Id = id("1837997313"), Group = "SFX", Volume = 0.6, Gain = 0.85, MaxSeconds = 8.0 }, -- 0.6: at 1.0 the recorded Secret reveal peaked at +1.3 dBFS for 5 s
	EggCrack = { Id = id("9113959343"), Group = "SFX", Volume = 0.8, Jitter = J, From = 0.16, MaxSeconds = 1.2 },
	EggPick = { Id = id("9112752910"), Group = "SFX", Volume = 0.5, Gain = 1.34, Pitch = 1.25, From = 0.03, For = 0.4, FadeOut = 0.06, MaxSeconds = 1.4, Layers = { { Id = id("9117042092"), Volume = 0.421, Pitch = 1.498, Wait = 0.28, From = 0.14, For = 0.9, FadeOut = 0.6 }, { Id = id("9117042092"), Volume = 0.418, Pitch = 2.245, Wait = 0.38, From = 0.14, For = 0.9, FadeOut = 0.6 } } }, -- until 28 December: UIClick with CloudCrackle
	-- hub / social
	PowerUp = { Id = id("9116411685"), Group = "SFX", Volume = 0.9, From = 0.48, MaxSeconds = 2.5 },
	EventStart = { Id = id("9040476898"), Group = "SFX", Volume = 0.9, From = 0.045, Gain = 0.78, MaxSeconds = 2.7 }, -- measured 2.64 s
	-- Day 12 cutscenes (Cinematics): licensed ids reused at another pitch (assets/audio/PICKS.md)
	Fanfare = { Id = id("9040476898"), Group = "SFX", Volume = 0.85, Pitch = 0.994, From = 0.045, Gain = 0.75, MaxSeconds = 2.9 }, -- new wings, a section's index complete; in D, which fits every film cue
	Charge = { Id = id("9116411685"), Group = "SFX", Volume = 0.6, Pitch = 1.2, From = 0.48, MaxSeconds = 2.1 }, -- the wing cocoon
	Whirl = { Id = id("9113080773"), Group = "SFX", Volume = 0.6, Pitch = 1.3, From = 0.17, MaxSeconds = 1.6 }, -- the merge pull
	-- generated by tools/sfx_synth.py for the Aeolus after-fall cutscene
	StormGust = { Id = id("126714803062529"), Group = "SFX", Volume = 0.6, From = 0.04, MaxSeconds = 2.05 },
	WindHiss = { Id = id("84516236445575"), Group = "SFX", Volume = 0.4, Looped = true, Film = true, MaxSeconds = 4.05 },
	-- the storm clouds' lightning (storyboards v3, 2026-12-20; pitched 1.0 / 1.2 / 1.4 by tier): it takes over from the
	-- retired jar sounds JarRattle, CorkPop and CorkSqueak
	CloudCrackle = { Id = id("96749487900186"), Group = "SFX", Volume = 0.5, MaxSeconds = 0.6 },
	-- Wing Workshop (boards qa/canvas/9-training/v2-02 .. v2-06): the upgrade beats' new sounds and the glide-out's
	ForgeWhoomph = { Id = id("9120010349"), Group = "SFX", Volume = 0.3, Pitch = 0.75, From = 0.17, Gain = 2, MaxSeconds = 3.0 }, -- ...over a fire whoomph
	WingGrow = { Id = id("9125646918"), Group = "SFX", Volume = 0.5, Gain = 3.5, From = 0.09, MaxSeconds = 1.9 },
	SpeedRush = { Id = id("9126228457"), Group = "SFX", Volume = 0.45, Pitch = 1.15, From = 0.24, MaxSeconds = 1.5 },
	GlideShimmer = { Id = id("9116395089"), Group = "SFX", Volume = 0.45, Pitch = 1.12, Gain = 3, MaxSeconds = 3.0 },
	GlideWind = { Id = id("84516236445575"), Group = "SFX", Volume = 0.3, Pitch = 0.75, Looped = true, Film = true, MaxSeconds = 5.35 }, -- WindHiss's loop, lower
	-- the five Workshop effects' moments (Flight/WingMotion), quiet: "Fx" .. the WorkshopConfig.Effects id
	FxFeatherTrail = { Id = id("9118034980"), Group = "SFX", Volume = 0.18, Pitch = 1.25, From = 0.075, MaxSeconds = 2.4 },
	FxFlapBurst = { Id = id("9113702955"), Group = "SFX", Volume = 0.25, Pitch = 1.3, Jitter = J, Most = 3, MaxSeconds = 1.0 },
	FxWingAura = { Id = id("9116394876"), Group = "SFX", Volume = 0.2, Pitch = 0.75, MaxSeconds = 2.7 },
	FxHaloWake = { Id = id("9116418035"), Group = "SFX", Volume = 0.18, Pitch = 1.35, From = 0.39, MaxSeconds = 3.4 },
	FxMythicPlumage = { Id = id("9125646705"), Group = "SFX", Volume = 0.2, Pitch = 1.3, From = 0.3, MaxSeconds = 2.0 },
	-- music / ambience (music keys are played only by AudioController's playlists)
	MusicHub = { Id = id("108473305806813"), Group = "Music", Volume = 1.06, Till = 68.5, Looped = false, MaxSeconds = 180 }, -- calm, few drums; until 28 December: 9043322996, Volume = 0.9, From = 6, Till = 100.5
	MusicHub2 = { Id = id("9043323481"), Group = "Music", Volume = 1.04, From = 5, Till = 108.5, Looped = false, MaxSeconds = 180 },
	MusicHub3 = { Id = id("1839924352"), Group = "Music", Volume = 1.25, From = 57.5, Till = 157, Looped = false, MaxSeconds = 180 },
	MusicHub4 = { Id = id("9042074537"), Group = "Music", Volume = 1.55, Till = 86, Looped = false, MaxSeconds = 180 },
	MusicFlight = { Id = id("1837824805"), Group = "Music", Volume = 0.51, Till = 115, Chapter = 1, Looped = false, MaxSeconds = 180 },
	MusicFlight2 = { Id = id("1842036004"), Group = "Music", Volume = 0.97, From = 6, Till = 122.5, Chapter = 1, Looped = false, MaxSeconds = 180 },
	MusicStars1 = { Id = id("9043541619"), Group = "Music", Volume = 1.28, Till = 164, Chapter = 2, Looped = false, MaxSeconds = 180 },
	MusicStars2 = { Id = id("1842186397"), Group = "Music", Volume = 1.3, Till = 148, Chapter = 2, Looped = false, MaxSeconds = 180 },
	MusicSpace1 = { Id = id("9042799548"), Group = "Music", Volume = 0.75, From = 54, Till = 135, Chapter = 3, Looped = false, MaxSeconds = 180 },
	MusicSpace2 = { Id = id("9043467624"), Group = "Music", Volume = 0.76, Till = 139.5, Chapter = 3, Looped = false, MaxSeconds = 180 },
	MusicMyth1 = { Id = id("9042798478"), Group = "Music", Volume = 0.63, From = 1.5, Till = 60, Chapter = 4, Looped = false, MaxSeconds = 180 },
	MusicMyth2 = { Id = id("9043657042"), Group = "Music", Volume = 0.78, Till = 135, Chapter = 4, Looped = false, MaxSeconds = 180 },
	MusicDawn1 = { Id = id("9042798921"), Group = "Music", Volume = 0.67, From = 27.5, Till = 113.5, Chapter = 5, Looped = false, MaxSeconds = 180 },
	MusicDawn2 = { Id = id("9045286084"), Group = "Music", Volume = 1.1, From = 45.5, Till = 141, Chapter = 5, Looped = false, MaxSeconds = 180 },
	-- Frostfall: strings, piano, glockenspiel and bells of one album (Kosinus, Christmas Adventure), in the versions without brass and choir.
	MusicFrost1 = { Id = id("9038460626"), Group = "Music", Volume = 1.4, Till = 73, Looped = false, MaxSeconds = 180 },
	MusicFrost2 = { Id = id("9038459639"), Group = "Music", Volume = 1.14, Till = 93.5, Looped = false, MaxSeconds = 180 },
	MusicFrost3 = { Id = id("9038460178"), Group = "Music", Volume = 1.84, Till = 94, Looped = false, MaxSeconds = 180 },
	MusicFrost4 = { Id = id("9038460863"), Group = "Music", Volume = 2.96, Till = 94, Looped = false, MaxSeconds = 180 },
	MusicWinter = { Id = id("9038462201"), Group = "Music", Volume = 1.63, Till = 73, Season = true, Looped = false, MaxSeconds = 180 },
	AmbienceHub = { Id = id("9112805592"), Group = "Ambience", Volume = 0.3, Looped = true, MaxSeconds = 51 },
} :: { [string]: SoundDef }

-- the films' sounds (docs/FILM_PLAN.md section 4)
AudioConfig.Films = {
	-- risers: they stop dead where the hit lands
	RiserShort = { Id = id("1837834284"), Group = "SFX", Volume = 0.45, From = 2.5, FadeIn = 0.35, Film = true, Hit = 1.5, MaxSeconds = 1.6, Layers = {
		{ Id = id("9043343896"), Volume = 0.8, From = 0.56, FadeIn = 0.2 },
		{ Id = id("9046338511"), Volume = 0.7, From = 0.081, For = 1.5, FadeIn = 0.2, FadeOut = 0.05 },
	} },
	RiserLong = { Id = id("1837834390"), Group = "SFX", Volume = 0.4, Film = true, Hit = 4, MaxSeconds = 4.15, Layers = {
		{ Id = id("1837834284"), Volume = 0.4 },
		{ Id = id("9043343295"), Volume = 0.6, From = 0.051 },
	} },
	RiserReverse = { Id = id("9125626856"), Group = "SFX", Volume = 0.45, From = 1.068, FadeIn = 0.3, Film = true, Hit = 2, MaxSeconds = 2.5, Layers = {
		{ Id = id("1843029045"), Volume = 0.9, From = 3.178, FadeIn = 0.3 },
		{ Id = id("9118159373"), Volume = 0.6, From = 0.774, FadeIn = 0.1 },
	} },
	-- hits: a low boom, a body, a bright edge
	HitSub = { Id = id("1843027363"), Group = "SFX", Volume = 0.5, For = 2.6, FadeOut = 1, Break = true, MaxSeconds = 2.6, Layers = {
		{ Id = id("100032818568787"), Volume = 0.48, From = 0.222, For = 2, FadeOut = 1 },
		{ Id = id("9125965053"), Volume = 1.4, Wait = 0.02, From = 0.095, For = 0.4, FadeOut = 0.15 }, -- a dull stomp: a phone's speaker plays nothing of the two above
	} },
	-- (it dies away over 2.6 s: whole, it rolled on for almost 6, and in most films it was what covered the music; docs/SOUND_MIX.md)
	HitBoom = { Id = id("9126102402"), Group = "SFX", Volume = 0.62, Gain = 0.8, For = 2.6, FadeOut = 2, Break = true, MaxSeconds = 2.6, Layers = {
		{ Id = id("1843023298"), Volume = 0.38, For = 2.6, FadeOut = 2 },
		{ Id = id("1837829309"), Volume = 0.35, For = 2.6, FadeOut = 2 },
	} },
	HitBraam = { Id = id("96452453858384"), Group = "SFX", Volume = 0.6, From = 0.016, For = 5, FadeOut = 3.5, Break = true, MaxSeconds = 5, Layers = {
		{ Id = id("132341177310178"), Volume = 0.22, From = 0.055, For = 4, FadeOut = 2.7 },
		{ Id = id("99314407106997"), Volume = 0.45, From = 0.155, For = 4, FadeOut = 2.7 },
		{ Id = id("1843023298"), Volume = 0.2, For = 4, FadeOut = 2 },
	} },
	HitMetal = { Id = id("1837829481"), Group = "SFX", Volume = 0.44, Break = true, MaxSeconds = 6.9, Layers = {
		{ Id = id("9113445305"), Volume = 0.88, Pitch = 0.4 },
		{ Id = id("9114225758"), Volume = 0.53, From = 0.298, For = 4, FadeOut = 1.5 },
		{ Id = id("9116892160"), Volume = 0.31, From = 0.7, For = 3.5, FadeOut = 1.5 },
	} },
	HitGlass = { Id = id("9118763343"), Group = "SFX", Volume = 0.44, From = 0.716, Break = true, MaxSeconds = 3.6, Layers = {
		{ Id = id("9114590297"), Volume = 0.7, From = 0.776 },
		{ Id = id("9114589178"), Volume = 0.6, From = 0.511 },
	} },
	HitThunder1 = { Id = id("9120021540"), Group = "SFX", Volume = 1.21, Jitter = J, From = 0.1, For = 6, FadeOut = 3, Break = true, MaxSeconds = 6.5, Layers = {
		{ Id = id("9126083117"), Volume = 0.83, From = 0.08, For = 3, FadeOut = 1.5 },
	} },
	HitThunder2 = { Id = id("9120021794"), Group = "SFX", Volume = 1.21, Jitter = J, From = 0.31, For = 5, FadeOut = 1.5, Break = true, MaxSeconds = 5.4, Layers = {
		{ Id = id("9126082854"), Volume = 1.06, From = 0.12, FadeOut = 1 },
	} },
	HitCrater = { Id = id("9118614717"), Group = "SFX", Volume = 0.81, From = 0.093, Break = true, MaxSeconds = 5, Layers = {
		{ Id = id("9114221261"), Volume = 1.21, From = 0.05 },
		{ Id = id("9113220677"), Volume = 0.94, From = 0.15 },
		{ Id = id("1843023298"), Volume = 0.38 },
	} },
	HitMagic = { Id = id("9116384485"), Group = "SFX", Volume = 0.81, From = 0.108, Break = true, MaxSeconds = 4.6, Layers = {
		{ Id = id("9116384473"), Volume = 0.47, Wait = 0.09, From = 0.24 },
		{ Id = id("9116395085"), Volume = 5.4, FadeIn = 0.05 },
	} },
	Whack = { Id = id("9113564874"), Group = "SFX", Volume = 0.7, From = 0.034, Break = true, MaxSeconds = 0.75, Layers = {
		{ Id = id("9113513328"), Volume = 1.7, From = 0.376, For = 0.3, FadeOut = 0.1 },
		{ Id = id("9125965053"), Volume = 1.4, From = 0.095, For = 0.3, FadeOut = 0.12 },
		{ Id = id("9126198627"), Volume = 1.8, From = 0.12, For = 0.4, FadeOut = 0.15 },
	} },
	-- air
	WhooshFast = { Id = id("9120716440"), Group = "SFX", Volume = 0.6, Jitter = J, From = 0.13, Hit = 0.15, MaxSeconds = 1.9, Layers = {
		{ Id = id("9126229488"), Volume = 0.33, From = 0.09 },
		{ Id = id("9120704978"), Volume = 2, From = 0.01 },
	} },
	WhooshBig = { Id = id("9040280289"), Group = "SFX", Volume = 0.42, Jitter = J, From = 0.22, Hit = 0.85, MaxSeconds = 4, Layers = {
		{ Id = id("1837068165"), Volume = 0.45, From = 0.5, FadeOut = 1 },
		{ Id = id("9114888034"), Volume = 0.4, Wait = 0.1, From = 0.2 },
	} },
	WhooshLow = { Id = id("9120704346"), Group = "SFX", Volume = 0.48, Jitter = J, From = 0.08, Hit = 0.55, MaxSeconds = 3.6, Layers = {
		{ Id = id("107073250463751"), Volume = 0.42, From = 0.03 },
	} },
	WhooshBy = { Id = id("9114159112"), Group = "SFX", Volume = 0.64, Jitter = J, From = 0.14, Hit = 0.36, MaxSeconds = 2.2, Layers = {
		{ Id = id("9126231262"), Volume = 1.27, From = 1.45, For = 1.4, FadeOut = 0.6 },
	} },
	WhipPan = { Id = id("9126013382"), Group = "SFX", Volume = 0.85, Jitter = J, From = 0.05, Hit = 0.07, MaxSeconds = 0.5, Layers = {
		{ Id = id("9120704522"), Volume = 2.54, From = 0.02 },
	} },
	-- voices
	MonsterBreath = { Id = id("9113984056"), Group = "SFX", Volume = 4.5, Gain = 1.3, Pitch = 0.8, From = 0.15, MaxSeconds = 6.6, Layers = {
		{ Id = id("9125357316"), Volume = 1.5, From = 0.3, FadeIn = 0.1 },
	} },
	PetYelp = { Id = id("9113952398"), Group = "SFX", Volume = 2.6, Gain = 2, Pitch = 1.9, Jitter = J, Over = true, From = 0.27, For = 0.15, FadeOut = 0.03, MaxSeconds = 0.8, Layers = {
		{ Id = id("9113952398"), Volume = 1.5, Pitch = 1.75, Wait = 0.19, From = 0.56, For = 0.6, FadeOut = 0.4 },
	} },
	PetJoy = { Id = id("9114684818"), Group = "SFX", Volume = 1, Pitch = 0.7, Jitter = J, From = 0.36, For = 0.62, FadeOut = 0.06, MaxSeconds = 1.95, Layers = {
		{ Id = id("9114684818"), Volume = 0.85, Pitch = 0.8, Wait = 0.46, From = 1.14, For = 0.5, FadeOut = 0.06 },
		{ Id = id("9113984347"), Volume = 1.2, Pitch = 1.35, Wait = 0.85, From = 0.17 },
	} },
	SpiritCall = { Id = id("9113907064"), Group = "SFX", Volume = 1.1, Pitch = 0.55, From = 1.1, FadeIn = 0.15, For = 5.6, FadeOut = 1.5, MaxSeconds = 6.1, Layers = {
		{ Id = id("9042735551"), Volume = 1.3, Pitch = 0.8, From = 0.15, FadeIn = 0.2 },
		{ Id = id("9113802327"), Volume = 2, Pitch = 0.7, Wait = 0.2, From = 0.35, FadeIn = 0.2 },
	} },
	-- bodies and things
	FeatherFlutter = { Id = id("9120769684"), Group = "SFX", Volume = 0.6, Pitch = 1.1, Jitter = J, From = 0.5, For = 1.4, FadeOut = 0.5, MaxSeconds = 2, Layers = {
		{ Id = id("9116380049"), Volume = 5, From = 0.52, For = 2, FadeOut = 0.8 },
		{ Id = id("9113993321"), Volume = 0.5, From = 0.55, For = 0.8, FadeOut = 0.2 },
	} },
	WingUnfurl = { Id = id("9117235622"), Group = "SFX", Volume = 0.8, From = 0.53, Hit = 0.5, MaxSeconds = 2.2, Layers = {
		{ Id = id("9119069259"), Volume = 5, From = 0.02 },
		{ Id = id("9113716768"), Volume = 1, Wait = 0.2, From = 0.3, For = 0.6, FadeOut = 0.2 },
	} },
	WingSlam = { Id = id("9120772394"), Group = "SFX", Volume = 0.38, From = 0.16, For = 1.2, FadeOut = 0.6, MaxSeconds = 1.3, Layers = {
		{ Id = id("9120773590"), Volume = 0.3, From = 0.09, For = 0.6, FadeOut = 0.4 },
		{ Id = id("9120776257"), Volume = 1.2, From = 0.18, For = 0.45, FadeOut = 0.15 },
	} },
	ClothRush = { Id = id("9114461836"), Group = "SFX", Volume = 0.8, Pitch = 1.25, Jitter = J, From = 0.5, MaxSeconds = 3.3, FadeIn = 0.03, Layers = {
		{ Id = id("9114461312"), Volume = 6, From = 0.3, FadeIn = 0.03, FadeOut = 1, For = 3 },
	} },
	RockDebris = { Id = id("9114034463"), Group = "SFX", Volume = 0.7, Jitter = J, From = 0.69, MaxSeconds = 4.1, Layers = {
		{ Id = id("9118657619"), Volume = 0.8, From = 0.25, FadeOut = 1 },
		{ Id = id("9119049816"), Volume = 0.8, Pitch = 0.8, From = 0.062 },
	} },
	ChainRattle = { Id = id("9114793035"), Group = "SFX", Volume = 0.45, Pitch = 0.75, Jitter = J, From = 0.07, MaxSeconds = 4, Layers = {
		{ Id = id("9113764229"), Volume = 0.12, Pitch = 0.6, From = 0.07 },
	} },
	MoltenPour = { Id = id("9116316301"), Group = "SFX", Volume = 2, For = 4.5, FadeIn = 0.2, FadeOut = 1.5, MaxSeconds = 4.5, Layers = {
		{ Id = id("9118884046"), Volume = 0.4, From = 0.5 },
		{ Id = id("9112822943"), Volume = 0.5, Pitch = 1.2, From = 6, For = 4.5, FadeIn = 0.4, FadeOut = 1.5 },
	} },
	StoneRise = { Id = id("9113807062"), Group = "SFX", Volume = 0.9, Pitch = 0.62, From = 0.33, FadeIn = 0.2, FadeOut = 1, MaxSeconds = 7.2, Layers = {
		{ Id = id("9113223222"), Volume = 2, FadeIn = 0.1, FadeOut = 1 },
		{ Id = id("9118667548"), Volume = 1.4, Pitch = 0.8, Wait = 0.3, From = 0.45, FadeOut = 1 },
	} },
	-- beds: the air of a place, looping under the whole scene
	BedStorm = { Id = id("9118748093"), Group = "Bed", Volume = 1.2, FadeIn = 0.25, Looped = true, MaxSeconds = 45.2, Layers = {
		{ Id = id("9113286969"), Volume = 7, Pitch = 0.82, From = 3, Till = 33.254, FadeIn = 0.25 },
	} },
	BedSky = { Id = id("9114057128"), Group = "Bed", Volume = 9, From = 8, Till = 91.229, FadeIn = 0.25, Looped = true, MaxSeconds = 92.1, Layers = {
		{ Id = id("9125728315"), Volume = 0.13, Pitch = 0.6, FadeIn = 0.25 },
		{ Id = id("9119462099"), Volume = 0.45, Pitch = 1.15, FadeIn = 0.25 },
	} },
	BedForge = { Id = id("9112822943"), Group = "Bed", Volume = 0.25, FadeIn = 0.25, Looped = true, MaxSeconds = 49.1, Layers = {
		{ Id = id("9112780561"), Volume = 1.6, FadeIn = 0.25 },
		{ Id = id("9116316315"), Volume = 0.65, Pitch = 0.8, FadeIn = 0.25 },
	} },
	BedTemple = { Id = id("9114792221"), Group = "Bed", Volume = 0.5, Pitch = 0.927, FadeIn = 0.5, Looped = true, MaxSeconds = 76.9, Layers = {
		{ Id = id("9125601729"), Volume = 0.14, Pitch = 0.875, FadeIn = 1.5 },
		{ Id = id("9112795571"), Volume = 0.6, FadeIn = 0.5 },
	} },
	BedVoid = { Id = id("9112795571"), Group = "Bed", Volume = 0.8, FadeIn = 0.25, Looped = true, MaxSeconds = 76.9, Layers = {
		{ Id = id("9125440167"), Volume = 0.8, From = 0.5, Till = 41.064, FadeIn = 0.25 },
		{ Id = id("9119392620"), Volume = 1.1, FadeIn = 0.25 },
	} },
	-- the rain is not for the pets' reveals: on a phone it was 6 dB louder than the music there, and like a hiss (owner, 2026-12-27)
	RainLoop = { Id = id("9112793875"), Group = "SFX", Volume = 2.2, FadeIn = 0.15, Film = true, Looped = true, MaxSeconds = 67.3, Layers = {
		{ Id = id("9112855479"), Volume = 1.2, FadeIn = 0.15 },
	} },
	EmbersLoop = { Id = id("84505057446001"), Group = "SFX", Volume = 2.2, From = 3, Till = 136.966, FadeIn = 0.15, Film = true, Looped = true, MaxSeconds = 140.2, Layers = {
		{ Id = id("9112780561"), Volume = 0.8, FadeIn = 0.15 },
	} },
	TornadoLoop = { Id = id("9126232239"), Group = "SFX", Volume = 0.5, From = 1.3, Till = 22.439, FadeIn = 0.15, Film = true, Looped = true, MaxSeconds = 24.7, Layers = {
		{ Id = id("9125742111"), Volume = 0.8, From = 0.2, Till = 16.948, FadeIn = 0.15 },
		{ Id = id("118622078248534"), Volume = 0.3, FadeIn = 0.15 },
	} },
	-- music cues: film music, one at a time, on its big statement from the first moment (or on it at Land, its build-up before)
	CueCalm = { Id = id("9042189669"), Group = "Cue", Volume = 1.5, From = 93.95, Till = 119.6, Lead = 15, Hit = 0.35, FadeIn = 0.2, MaxSeconds = 29.7 },
	CueDread = { Id = id("1845196851"), Group = "Cue", Volume = 0.9, From = 10.5, Till = 28, Hit = 7.1, FadeIn = 0.15, MaxSeconds = 20.2 },
	CueChase = { Id = id("9040161364"), Group = "Cue", Volume = 0.8, From = 0.1, Till = 32.3, Hit = 0.05, MaxSeconds = 80.1 },
	CueAftermath = { Id = id("9045879216"), Group = "Cue", Volume = 1.8, From = 1.2, Till = 27.5, Hit = 1.3, FadeIn = 0.3, MaxSeconds = 28.7 },
	CueForge = { Id = id("91966072704700"), Group = "Cue", Volume = 1.7, Pitch = 0.889, From = 29.96, Lead = 25, Hit = 0.08, MaxSeconds = 156.3 },
	CueHero = { Id = id("128146142461588"), Group = "Cue", Volume = 0.72, From = 0.8, Till = 27.9, Hit = 0.17, FadeIn = 0.05, MaxSeconds = 29.2 },
	CueWonder = { Id = id("1835881576"), Group = "Cue", Volume = 0.59, From = 10.65, Till = 29.2, Lead = 10.6, Hit = 0.15, FadeIn = 0.12, MaxSeconds = 23.4 },
	CueMagic = { Id = id("1842186397"), Group = "Cue", Volume = 1.3, From = 0.05, Till = 96, Hit = 9, FadeIn = 0.5, MaxSeconds = 155 }, -- nine seconds of bells alone, then plucked strings with them; no drum in it
	CueEpic = { Id = id("1847791599"), Group = "Cue", Volume = 0.66, Pitch = 0.944, From = 105.9, Lead = 40, Lift = { 102, 104.3, 3 }, Hit = 0.26, FadeIn = 0.05, MaxSeconds = 41.5 },
	CueLegendary = { Id = id("9038841123"), Group = "Cue", Volume = 0.85, From = 20.82, Till = 44, Lead = 20, Hit = 0.08, FadeIn = 0.05, MaxSeconds = 26.4 },
	CueMythic = { Id = id("1841703872"), Group = "Cue", Volume = 1, From = 31.75, Till = 57.7, Lead = 24, Hit = 0.3, FadeIn = 0.1, MaxSeconds = 29.3 },
	CueSecret = { Id = id("9038328601"), Group = "Cue", Volume = 0.74, Pitch = 1.0595, From = 31.6, Till = 108, Lead = 29, Hit = 0.09, FadeIn = 0.1, MaxSeconds = 84.7 },
	CueFusion = { Id = id("1845429840"), Group = "Cue", Volume = 0.82, From = 12.1, Till = 29, Lead = 12, Hit = 0.6, FadeIn = 0.1, MaxSeconds = 18.8 },
	CueGift = { Id = id("119189558851212"), Group = "Cue", Volume = 0.9, From = 91.05, Till = 118, Lead = 14, Hit = 0.07, FadeIn = 0.03, MaxSeconds = 36.5 },
	CueHome = { Id = id("111665810991747"), Group = "Cue", Volume = 0.94, From = 7.85, Lead = 5.6, Hit = 0.1, FadeIn = 0.1, MaxSeconds = 130 },
	-- bodies and things
	RibbonUnwrap = { Id = id("9119069259"), Group = "SFX", Volume = 6, Pitch = 0.85, Jitter = J, From = 0.02, MaxSeconds = 2.9, Layers = {
		{ Id = id("9120081373"), Volume = 1.9, Pitch = 0.9, Wait = 0.3, From = 0.05, For = 2.4, FadeOut = 0.8 },
		{ Id = id("9120080336"), Volume = 0.7, Pitch = 0.8, From = 0.045 },
	} },
	GiftFall = { Id = id("9125445731"), Group = "SFX", Volume = 0.27, From = 0.25, FadeIn = 1.6, For = 3.35, FadeOut = 0.35, Hit = 3, MaxSeconds = 3.4, Layers = {
		{ Id = id("9120704341"), Volume = 1.15, From = 0.1, For = 3.35, FadeOut = 0.35 },
		{ Id = id("9114428748"), Volume = 0.6, Pitch = 1.1, From = 0.38, For = 3.35, FadeIn = 1.5, FadeOut = 0.35 },
	} },
	CrowdPets = { Id = id("9114684964"), Group = "SFX", Volume = 2, From = 1.14, MaxSeconds = 3.1, Layers = {
		{ Id = id("9114684964"), Volume = 2, Pitch = 0.8, From = 0.47, For = 3, FadeOut = 1 },
		{ Id = id("9117236946"), Volume = 1.35, Pitch = 0.85, From = 0.22 },
		{ Id = id("9114684660"), Volume = 0.5, Pitch = 0.9, Wait = 0.9, From = 1.36, For = 0.58, FadeOut = 0.06 },
	} },
	-- magic
	SparkleRise = { Id = id("122308667980873"), Group = "SFX", Volume = 0.62, From = 0.02, MaxSeconds = 4.4, Layers = {
		{ Id = id("9125635650"), Volume = 0.22, Wait = 0.6, From = 0.15, FadeIn = 0.2 },
	} },
	ChoirHit = { Id = id("9040287613"), Group = "SFX", Volume = 0.6, From = 0.27, Break = true, MaxSeconds = 5.6, Layers = {
		{ Id = id("9040287976"), Volume = 0.48, From = 0.14 },
		{ Id = id("1848177419"), Volume = 0.35, From = 1.04 },
		{ Id = id("1841760097"), Volume = 1.4, From = 0.13, For = 3.8, FadeOut = 2 },
	} },
	ChoirSwell = { Id = id("1841760097"), Group = "SFX", Volume = 1.4, From = 0.12, FadeIn = 0.15, MaxSeconds = 7.5, Layers = {
		{ Id = id("1841724780"), Volume = 1.2, Pitch = 0.9, From = 2.2, FadeIn = 0.4, For = 7.4, FadeOut = 2.5 },
	} },
	HarpGliss = { Id = id("87374708139079"), Group = "SFX", Volume = 0.62, MaxSeconds = 3.3 },
	BellToll = { Id = id("112960929695096"), Group = "SFX", Volume = 0.72, MaxSeconds = 7.1, Layers = {
		{ Id = id("1836918964"), Volume = 1.9, Pitch = 1.03 },
		{ Id = id("1835336539"), Volume = 0.24, Pitch = 1.19, From = 0.16 },
	} },
	CrystalRing = { Id = id("118248425837230"), Group = "SFX", Volume = 0.45, MaxSeconds = 3.5, Layers = {
		{ Id = id("9114619221"), Volume = 3, Pitch = 1.35, From = 0.1 },
	} },
	TimeStop = { Id = id("113507793432579"), Group = "SFX", Volume = 0.6, Gain = 0.67, Over = true, MaxSeconds = 2.8, Layers = {
		{ Id = id("9120059060"), Volume = 0.75 },
	} },
	TimeResume = { Id = id("108077175099712"), Group = "SFX", Volume = 0.85, Gain = 0.7, Hit = 0.3, Break = true, MaxSeconds = 4.5, Layers = {
		{ Id = id("9126102402"), Volume = 0.3, Wait = 0.3, For = 4, FadeOut = 2 },
		{ Id = id("9120716440"), Volume = 0.6, Wait = 0.15, From = 0.13 },
	} },
	FireWings = { Id = id("9125616715"), Group = "SFX", Volume = 1.3, Pitch = 0.7, Jitter = J, From = 0.01, MaxSeconds = 4.2, Layers = {
		{ Id = id("9114444126"), Volume = 0.9, Pitch = 0.8, From = 0.26 },
		{ Id = id("9114446277"), Volume = 0.85, Pitch = 0.85, Wait = 0.35, From = 0.19 },
		{ Id = id("9114428748"), Volume = 0.65, From = 0.4, For = 3.8, FadeIn = 0.1, FadeOut = 2 },
	} },
	-- a film of its own for each pair of wings (docs/SET_FILMS.md section 6; the sounds of one film are its own)
	-- Rainbow (HarpNote is an A, the keynote of its music: Pitch 1, 1.12, 1.26, 1.33, 1.5, 1.68, 1.89 is its scale)
	CueRainbow = { Id = id("9042207810"), Group = "Cue", Volume = 1.2, From = 21.92, Lead = 12, Till = 143, Hit = 0.1, FadeIn = 0.05, MaxSeconds = 127.4 },
	HarpNote = { Id = id("95246433148695"), Group = "SFX", Volume = 0.68, MaxSeconds = 2.8 },
	SurfRide = { Id = id("9120591281"), Group = "SFX", Volume = 0.89, From = 7.1, For = 7.3, FadeIn = 0.25, FadeOut = 0.6, Film = true, MaxSeconds = 7.3, Layers = {
		{ Id = id("9126173729"), Volume = 1.1, From = 0.3, For = 7.3, FadeIn = 0.25, FadeOut = 0.6 },
		{ Id = id("9113548779"), Volume = 0.89, From = 4.3, For = 7.3, FadeIn = 0.25, FadeOut = 0.6 },
	} },
	WaterSplash = { Id = id("9120585252"), Group = "SFX", Volume = 1, Jitter = J, From = 0.12, For = 2.4, FadeOut = 0.9, MaxSeconds = 2.4, Layers = {
		{ Id = id("9120650742"), Volume = 1.4, From = 1.45, For = 1.2, FadeOut = 0.6 },
	} },
	-- Thunder
	CueThunder = { Id = id("9043171221"), Group = "Cue", Volume = 0.55, From = 91.04, Lead = 12, Lift = { 89, 90.8, 12 }, Till = 103, Hit = 0.05, FadeIn = 0.05, MaxSeconds = 24 },
	BoltStrike = { Id = id("9126066473"), Group = "SFX", Volume = 1.4, Jitter = J, From = 0.425, For = 1.6, Hit = 0.02, FadeOut = 0.8, Break = true, MaxSeconds = 1.6, Layers = {
		{ Id = id("9116277729"), Volume = 0.32, From = 0.05, For = 0.4, FadeOut = 0.3 },
		{ Id = id("9126069487"), Volume = 1.2, From = 0.165, For = 1.4, FadeOut = 0.7 },
	} },
	BoltHold = { Id = id("9119992841"), Group = "SFX", Volume = 1.5, From = 0.09, For = 4, FadeOut = 0.25, Film = true, MaxSeconds = 4, Layers = {
		{ Id = id("9114237736"), Volume = 0.52, From = 0.39, For = 4, FadeOut = 0.25 },
	} },
	ZapDash = { Id = id("9125518871"), Group = "SFX", Volume = 1.4, Jitter = J, From = 0.03, MaxSeconds = 1.3, Layers = {
		{ Id = id("9118068265"), Volume = 1.4, From = 0.14, For = 0.5, FadeOut = 0.2 },
	} },
	-- Jets
	BedHangar = { Id = id("9112796614"), Group = "Bed", Volume = 1.7, FadeIn = 0.25, Looped = true, MaxSeconds = 44.6, Layers = {
		{ Id = id("9112740168"), Volume = 2.7, FadeIn = 0.25 },
	} },
	CueJets = { Id = id("9045934083"), Group = "Cue", Volume = 1.2, From = 36, Lead = 16, Till = 129.5, Hit = 0.1, FadeIn = 0.05, MaxSeconds = 100.8 },
	RobotArm = { Id = id("9118329245"), Group = "SFX", Volume = 1.7, From = 1.51, Hit = 0.55, MaxSeconds = 0.9, Layers = {
		{ Id = id("9125925349"), Volume = 0.58, From = 0.1, For = 0.85, FadeOut = 0.4 },
	} },
	ClampLock = { Id = id("9116673678"), Group = "SFX", Volume = 0.36, For = 0.8, FadeOut = 0.35, MaxSeconds = 1.3, Layers = {
		{ Id = id("9116728377"), Volume = 1.2 },
		{ Id = id("9118478749"), Volume = 0.36, From = 0.055, For = 0.5, FadeOut = 0.2 },
	} },
	TurbineSpool = { Id = id("9119612428"), Group = "SFX", Volume = 0.94, From = 1.2, For = 4, Hit = 3.2, FadeOut = 0.6, MaxSeconds = 4, Layers = {
		{ Id = id("9125772427"), Volume = 0.66, From = 1.6, For = 4, FadeOut = 0.6 },
	} },
	CountBeep = { Id = id("90961854725682"), Group = "SFX", Volume = 0.32, MaxSeconds = 0.5 },
	-- Moon (CrystalPing is an A, the keynote of its music)
	BedMoon = { Id = id("9112777512"), Group = "Bed", Volume = 1.1, FadeIn = 0.25, Looped = true, MaxSeconds = 144.1, Layers = {
		{ Id = id("9125602541"), Volume = 0.45, Pitch = 0.25, FadeIn = 0.25 },
	} },
	CueMoon = { Id = id("9044924006"), Group = "Cue", Volume = 2.9, From = 12.5, Lead = 10, Till = 101.5, Hit = 0.1, FadeIn = 0.05, MaxSeconds = 98 },
	MoonStep = { Id = id("9125965076"), Group = "SFX", Volume = 1.1, Jitter = J, From = 0.535, For = 0.6, FadeOut = 0.25, MaxSeconds = 1.1, Layers = {
		{ Id = id("9113246174"), Volume = 0.95, For = 1.1, FadeOut = 0.5 },
	} },
	CrystalPing = { Id = id("83454718164715"), Group = "SFX", Volume = 0.48, MaxSeconds = 3.2 },
	CrystalGrow = { Id = id("9125611291"), Group = "SFX", Volume = 0.39, From = 0.28, For = 5, FadeIn = 0.2, FadeOut = 1.2, Film = true, MaxSeconds = 5.1, Layers = {
		{ Id = id("9125611312"), Volume = 0.39, Pitch = 0.7, From = 0.2, For = 5, FadeOut = 1.2 },
		{ Id = id("9114618930"), Volume = 2.4, Pitch = 0.8, From = 0.05 },
	} },
	-- Stars (StarPing is an F, the keynote of its music)
	BedStars = { Id = id("9125602729"), Group = "Bed", Volume = 0.6, Pitch = 0.5, FadeIn = 0.25, Looped = true, MaxSeconds = 79.1, Layers = {
		{ Id = id("9120749909"), Volume = 2.4, From = 3.8, Till = 42.21, FadeIn = 0.25 },
	} },
	CueStars = { Id = id("1840017377"), Group = "Cue", Volume = 1.8, From = 42.6, Lead = 12, Till = 123, Hit = 0.1, FadeIn = 0.05, MaxSeconds = 127.2 },
	StarPing = { Id = id("97308967610273"), Group = "SFX", Volume = 0.49, MaxSeconds = 2.4 },
	StarLine = { Id = id("9125635667"), Group = "SFX", Volume = 0.77, From = 0.15, FadeOut = 0.8, Film = true, MaxSeconds = 9, Layers = {
		{ Id = id("9125635649"), Volume = 0.77, From = 0.1, Wait = 1.9 },
		{ Id = id("9125635247"), Volume = 0.77, From = 0.1, Wait = 3.8 },
		{ Id = id("9125635442"), Volume = 0.77, From = 0.1, Wait = 5.6 },
	} },
	-- Phoenix
	BedIce = { Id = id("9113732233"), Group = "Bed", Volume = 1.6, FadeIn = 0.25, Looped = true, MaxSeconds = 43, Layers = {
		{ Id = id("9120526768"), Volume = 0.61, From = 1.8, Till = 28.5, FadeIn = 0.25 },
		{ Id = id("9112903101"), Volume = 0.7, From = 2.8, Till = 19.46, FadeIn = 0.25 },
	} },
	CuePhoenix = { Id = id("1837460166"), Group = "Cue", Volume = 1.2, From = 49.53, Lead = 16, Till = 75, Hit = 0.1, FadeIn = 0.05, MaxSeconds = 44.3 },
	IceCrack = { Id = id("9114858588"), Group = "SFX", Volume = 0.94, Jitter = J, From = 0.31, For = 0.9, FadeOut = 0.35, MaxSeconds = 0.9, Layers = {
		{ Id = id("9114856749"), Volume = 0.94, From = 0.465, For = 0.5, FadeOut = 0.2 },
	} },
	IceBurst = { Id = id("9114856215"), Group = "SFX", Volume = 1.3, From = 0.325, For = 1.5, FadeOut = 0.5, Break = true, MaxSeconds = 3.5, Layers = {
		{ Id = id("9114858605"), Volume = 0.57, From = 0.93, For = 1.1, FadeOut = 0.6 },
		{ Id = id("9114863531"), Volume = 0.67, From = 0.42, For = 3.4, Wait = 0.06, FadeOut = 1.4 },
	} },
	IceBreath = { Id = id("9113802218"), Group = "SFX", Volume = 2.4, From = 1.76, MaxSeconds = 2, Layers = {
		{ Id = id("9113045715"), Volume = 0.85, Pitch = 0.75, From = 0.03, For = 1.3, FadeOut = 1.1 },
	} },
	PhoenixChirp = { Id = id("139670743092849"), Group = "SFX", Volume = 0.38, Jitter = J, MaxSeconds = 1.1 },
	PhoenixCry = { Id = id("9117889959"), Group = "SFX", Volume = 2.3, From = 0.15, MaxSeconds = 4, Layers = {
		{ Id = id("9125598512"), Volume = 0.82, From = 0.17, For = 1.3, FadeOut = 0.4 },
	} },
	-- Arcade (ArcadeCoin is a C, the keynote of its music)
	BedArcade = { Id = id("9112889325"), Group = "Bed", Volume = 3, Gain = 3, FadeIn = 0.25, Looped = true, MaxSeconds = 52.5, Layers = {
		{ Id = id("9112889082"), Volume = 3, Pitch = 2, FadeIn = 0.25 },
	} },
	CueArcade = { Id = id("9045964744"), Group = "Cue", Volume = 0.9, From = 50.6, Lead = 12, Till = 91, Hit = 0.1, FadeIn = 0.05, MaxSeconds = 64.3 },
	ArcadeJump = { Id = id("81164860564229"), Group = "SFX", Volume = 0.57, Jitter = J, MaxSeconds = 0.3 },
	ArcadeCoin = { Id = id("79396549862108"), Group = "SFX", Volume = 0.34, MaxSeconds = 0.5 },
	ArcadePower = { Id = id("80767869446522"), Group = "SFX", Volume = 0.63, MaxSeconds = 0.9 },
	-- Ravens
	BedRavens = { Id = id("9114228774"), Group = "Bed", Volume = 1.3, FadeIn = 0.25, Looped = true, MaxSeconds = 36.1, Layers = {
		{ Id = id("9125440168"), Volume = 8, From = 0.2, Till = 34.1, FadeIn = 0.25 },
	} },
	CueRavens = { Id = id("1837116989"), Group = "Cue", Volume = 1, From = 31.9, Lead = 12, Till = 124, Hit = 0.1, FadeIn = 0.05, MaxSeconds = 108.1 },
	RavenCaw = { Id = id("9118066675"), Group = "SFX", Volume = 1.6, Jitter = J, From = 0.17, For = 0.9, FadeOut = 0.3, MaxSeconds = 0.9 },
	RavenFlock = { Id = id("9125738421"), Group = "SFX", Volume = 3, From = 0.57, For = 4.2, FadeOut = 1.5, MaxSeconds = 4.2, Layers = {
		{ Id = id("9118067223"), Volume = 0.67, From = 0.31 },
		{ Id = id("9125386819"), Volume = 4, From = 0.2, For = 3.6, FadeOut = 1.2 },
	} },
	EyeOpen = { Id = id("9117326506"), Group = "SFX", Volume = 1.1, From = 0.21, For = 3, FadeOut = 1.2, MaxSeconds = 3, Layers = {
		{ Id = id("9114365483"), Volume = 1.5, From = 0.75, For = 1.3, FadeOut = 0.3 },
	} },
	ShadowStep = { Id = id("9113080102"), Group = "SFX", Volume = 1, Jitter = J, From = 0.44, For = 1.4, FadeOut = 0.6, MaxSeconds = 1.6, Layers = {
		{ Id = id("9125404609"), Volume = 3.1, From = 0.17, For = 1.6, FadeOut = 0.8 },
	} },
	-- Olympus (TrumpetCall is a D, the keynote of its music)
	BedOlympus = { Id = id("9112832297"), Group = "Bed", Volume = 9.3, FadeIn = 0.25, Looped = true, MaxSeconds = 70.8, Layers = {
		{ Id = id("9113444532"), Volume = 8.8, FadeIn = 0.25 },
	} },
	CueOlympus = { Id = id("9043656044"), Group = "Cue", Volume = 0.8, From = 11.98, Lead = 11.9, Till = 30.4, Hit = 0.1, FadeIn = 0.05, MaxSeconds = 107.4 },
	TrumpetCall = { Id = id("140040910991452"), Group = "SFX", Volume = 0.76, MaxSeconds = 2.6 },
	StoneTurn = { Id = id("9118656994"), Group = "SFX", Volume = 1.4, From = 1.05, For = 3, FadeOut = 0.8, MaxSeconds = 3, Layers = {
		{ Id = id("9125883658"), Volume = 1.4, From = 0.75, For = 3, FadeOut = 0.8 },
	} },
	SwordTouch = { Id = id("9119747138"), Group = "SFX", Volume = 0.96, Jitter = J, From = 0.055, For = 0.55, FadeOut = 0.2, MaxSeconds = 2.3, Layers = {
		{ Id = id("9116224192"), Volume = 0.48, From = 0 },
	} },
	FireBowl = { Id = id("9117984812"), Group = "SFX", Volume = 1.1, From = 0.23, MaxSeconds = 3.6, Layers = {
		{ Id = id("9114447022"), Volume = 1.1, From = 0.1 },
		{ Id = id("9114432358"), Volume = 0.64, From = 0.375, For = 3.6, FadeOut = 1.6 },
	} },
	-- Glass
	BedGlass = { Id = id("1840048588"), Group = "Bed", Volume = 0.85, From = 17.8, Till = 55.8, FadeIn = 0.25, Looped = true, MaxSeconds = 66.3 },
	CueGlass = { Id = id("9038549837"), Group = "Cue", Volume = 2, From = 71.95, Lead = 12, Lift = { 70.2, 71.6, 3 }, Till = 115.5, Hit = 0.1, FadeIn = 0.05, MaxSeconds = 66.9 },
	GlassCrash = { Id = id("9118763010"), Group = "SFX", Volume = 1.5, From = 0.82, For = 3.8, FadeOut = 1.6, Break = true, MaxSeconds = 3.8, Layers = {
		{ Id = id("9114615186"), Volume = 1, From = 0.165 },
		{ Id = id("9114590265"), Volume = 0.89, From = 0.032, For = 3.4, FadeOut = 1 },
	} },
	GlassStep = { Id = id("9114597147"), Group = "SFX", Volume = 1.8, Jitter = J, From = 0.064, MaxSeconds = 0.7, Layers = {
		{ Id = id("9114610597"), Volume = 2.9, From = 0.087 },
	} },
	GlassGather = { Id = id("73107199211205"), Group = "SFX", Volume = 0.9, Hit = 2.25, MaxSeconds = 3.6 },
	-- Sandglass
	BedTomb = { Id = id("9118747524"), Group = "Bed", Volume = 1.3, FadeIn = 0.25, Looped = true, MaxSeconds = 36.1, Layers = {
		{ Id = id("9114057104"), Volume = 10, From = 3.73, Till = 30.21, FadeIn = 0.25 },
	} },
	CueTomb = { Id = id("1840486625"), Group = "Cue", Volume = 1.2, From = 63.86, Lead = 12, Till = 147.5, Hit = 0.1, FadeIn = 0.05, MaxSeconds = 92.3 },
	SandPour = { Id = id("9118770932"), Group = "SFX", Volume = 1.9, Jitter = J, From = 0.38, For = 2.4, FadeOut = 1.7, MaxSeconds = 2.4, Layers = {
		{ Id = id("9118029577"), Volume = 3.6, From = 1, For = 2.4, FadeOut = 1.7 },
	} },
	CogTurn = { Id = id("9119077661"), Group = "SFX", Volume = 0.35, From = 0.34, For = 2.2, FadeOut = 0.8, MaxSeconds = 2.2, Layers = {
		{ Id = id("9116221175"), Volume = 1.3, From = 2.78, For = 2.2, FadeOut = 0.8 },
		{ Id = id("9114577367"), Volume = 3, Pitch = 1.3, From = 4.4, For = 2.2, FadeOut = 1 },
	} },
	-- World Tree
	BedGrove = { Id = id("9112810704"), Group = "Bed", Volume = 9, FadeIn = 0.25, Looped = true, MaxSeconds = 56.1, Layers = {
		{ Id = id("9113996155"), Volume = 1.1, From = 2, Till = 24, FadeIn = 0.25 },
	} },
	CueGrove = { Id = id("1840218247"), Group = "Cue", Volume = 1.7, From = 71.62, Lead = 12, Till = 83.6, Hit = 0.1, FadeIn = 0.05, MaxSeconds = 17.5 },
	MushroomDrum = { Id = id("126941153454766"), Group = "SFX", Volume = 0.7, Pitch = 1.25, MaxSeconds = 0.7, Layers = {
		{ Id = id("126941153454766"), Volume = 0.45, Pitch = 2.5 },
		{ Id = id("97308967610273"), Volume = 0.2, Pitch = 0.63, For = 0.7, FadeOut = 0.6 },
	} },
	LightChirp = { Id = id("139670743092849"), Group = "SFX", Volume = 0.3, Pitch = 1.33, MaxSeconds = 0.9, Layers = {
		{ Id = id("97308967610273"), Volume = 0.2, Pitch = 2.52, For = 0.8, FadeOut = 0.6 },
	} },
	LeafRush = { Id = id("9120957949"), Group = "SFX", Volume = 1.2, Jitter = J, From = 0.42, MaxSeconds = 1.9, Layers = {
		{ Id = id("9114576499"), Volume = 1.6, From = 1.22 },
	} },
	-- Starsea
	BedLagoon = { Id = id("9120571364"), Group = "Bed", Volume = 1.7, From = 5.05, Till = 48.34, FadeIn = 0.25, Looped = true, MaxSeconds = 52.8, Layers = {
		{ Id = id("9113592145"), Volume = 0.5, FadeIn = 0.25 },
	} },
	CueLagoon = { Id = id("9039987814"), Group = "Cue", Volume = 1, From = 88.4, Lead = 14, Lift = { 85, 87.5, 4 }, Till = 119.5, Hit = 0.1, FadeIn = 0.05, MaxSeconds = 39.7 },
	BubbleRise = { Id = id("9125409816"), Group = "SFX", Volume = 1.2, Jitter = J, From = 0.42, For = 1.9, FadeOut = 1, MaxSeconds = 1.9, Layers = {
		{ Id = id("9125408740"), Volume = 0.6, From = 0.36, For = 1.9, FadeOut = 1 },
	} },
	FishCall = { Id = id("9125456190"), Group = "SFX", Volume = 0.9, Pitch = 0.75, From = 0.18, MaxSeconds = 2.9, Layers = {
		{ Id = id("9113906939"), Volume = 2, Pitch = 0.9, From = 0.6, For = 2.6, FadeOut = 1.2 },
	} },
	-- First Light
	BedDawn = { Id = id("9114574159"), Group = "Bed", Volume = 3.4, FadeIn = 0.25, Looped = true, MaxSeconds = 21.7 },
	CueDawn = { Id = id("1845206779"), Group = "Cue", Volume = 0.95, From = 23.4, Lead = 13, Lift = { 20, 23.2, 4.5 }, Till = 43.2, Hit = 0.1, FadeIn = 0.05, MaxSeconds = 57.4 },
	RopePull = { Id = id("9118720191"), Group = "SFX", Volume = 0.8, From = 0.7, MaxSeconds = 1.9, Layers = {
		{ Id = id("9118709226"), Volume = 1.3, From = 0.04 },
	} },
	-- end of the wing films
	-- the small sounds of the new cutscenes (assets/audio/PICKS.md, its last section): the most of them our own, tools/film_synth.py
	HueSplat = { Id = id("80945482981816"), Group = "SFX", Volume = 0.65, Jitter = J, MaxSeconds = 0.4 },
	HairFizz = { Id = id("102413072002727"), Group = "SFX", Volume = 1.3, MaxSeconds = 0.9 },
	MoonBoing = { Id = id("124110131283929"), Group = "SFX", Volume = 0.9, MaxSeconds = 0.8 },
	TeethChatter = { Id = id("113720482138429"), Group = "SFX", Volume = 1.1, MaxSeconds = 1.4 },
	StoneSkip = { Id = id("77199330622799"), Group = "SFX", Volume = 1, MaxSeconds = 0.4 },
	DizzyStars = { Id = id("117708727759216"), Group = "SFX", Volume = 0.4, MaxSeconds = 1.8 },
	SmallCough = { Id = id("73343361921732"), Group = "SFX", Volume = 0.9, MaxSeconds = 0.3 },
	StarWhistle = { Id = id("134066061377999"), Group = "SFX", Volume = 0.33, Hit = 1.85, MaxSeconds = 2.2 },
	CeremonyDrum = { Id = id("126941153454766"), Group = "SFX", Volume = 0.65, Jitter = { 0.97, 1.03 }, MaxSeconds = 0.6 },
	IceSkate = { Id = id("90278378630299"), Group = "SFX", Volume = 0.4, MaxSeconds = 2.4 },
	FingerFlick = { Id = id("84398010678616"), Group = "SFX", Volume = 1.3, MaxSeconds = 0.2 },
	WoodCreak = { Id = id("131618385684225"), Group = "SFX", Volume = 0.33, MaxSeconds = 0.5 },
	GiantSneeze = { Id = id("77286971264334"), Group = "SFX", Volume = 1.15, Hit = 1.08, MaxSeconds = 2 },
	TeethClack = { Id = id("89435681533922"), Group = "SFX", Volume = 1.5, MaxSeconds = 0.4 },
	HeelSkid = { Id = id("106240532686765"), Group = "SFX", Volume = 0.6, MaxSeconds = 0.6 },
	MetalNod = { Id = id("136159471099259"), Group = "SFX", Volume = 0.58, MaxSeconds = 1.1 },
	GlassTap = { Id = id("9119918673"), Group = "SFX", Volume = 2.6, From = 2.235, MaxSeconds = 1 }, -- one knuckle, once
	PillowPat = { Id = id("9113384704"), Group = "SFX", Volume = 1.6, Jitter = J, From = 2.035, For = 0.3, FadeOut = 0.08, MaxSeconds = 0.3 },
	FeatherPat = { Id = id("9113384704"), Group = "SFX", Volume = 1.9, Pitch = 1.3, Jitter = J, From = 2.035, For = 0.2, MaxSeconds = 0.2 },
	BreathPuff = { Id = id("9113702955"), Group = "SFX", Volume = 3, MaxSeconds = 1 },
	Pfff = { Id = id("9113702955"), Group = "SFX", Volume = 3.3, Pitch = 1.35, MaxSeconds = 0.8 },
	MeadowBed = { Id = id("9113444532"), Group = "Bed", Volume = 8, From = 24.9, FadeIn = 0.15, Looped = true, MaxSeconds = 70.8 },
	CloudTrot = { Id = id("132471390786282"), Group = "SFX", Volume = 0.9, MaxSeconds = 1 }, -- thirteen pats, at the beats Cine/HomeWays' cloud bounces at
	WetDogShake = { Id = id("99936295804138"), Group = "SFX", Volume = 0.9, MaxSeconds = 0.6 },
	SighOut = { Id = id("9113702955"), Group = "SFX", Volume = 3.2, Pitch = 0.8, Over = true, MaxSeconds = 1.2 },
	SlideWhistleDown = { Id = id("75191891383225"), Group = "SFX", Volume = 0.37, Over = true, Hit = 0.33, MaxSeconds = 0.4 },
	SwellRush = { Id = id("108061024380708"), Group = "SFX", Volume = 0.9, Hit = 1.5, MaxSeconds = 1.7 },
	BalloonPop = { Id = id("83465973990825"), Group = "SFX", Volume = 0.5, MaxSeconds = 0.3 },
	PawStep = { Id = id("76668779546179"), Group = "SFX", Volume = 0.45, MaxSeconds = 0.5 },
	BoxSlam = { Id = id("132452955091143"), Group = "SFX", Volume = 1.3, MaxSeconds = 0.8 },
	-- Frostfall's, and the last ones the sky events and the scenes after a reveal wished for
	GiantInhale = { Id = id("123393412225548"), Group = "SFX", Volume = 0.75, Hit = 2.1, MaxSeconds = 2.3 },
	GiantBlow = { Id = id("71955637473127"), Group = "SFX", Volume = 0.72, MaxSeconds = 3.6 },
	SnowBurst = { Id = id("136813971427530"), Group = "SFX", Volume = 1.15, MaxSeconds = 0.9 },
	SnowStep = { Id = id("93537390790441"), Group = "SFX", Volume = 0.6, Jitter = J, MaxSeconds = 0.4 },
	Hiccup = { Id = id("121584428782019"), Group = "SFX", Volume = 0.55, MaxSeconds = 0.4 },
	Gulp = { Id = id("136606399773849"), Group = "SFX", Volume = 0.85, MaxSeconds = 0.5 },
	CorkSqueak = { Id = id("115471814968217"), Group = "SFX", Volume = 0.3, MaxSeconds = 0.4 },
	CorkPop = { Id = id("106986702609502"), Group = "SFX", Volume = 0.75, MaxSeconds = 0.3 },
	BoyGiggle = { Id = id("86352752113153"), Group = "SFX", Volume = 0.31, MaxSeconds = 0.9 },
	FlameCatch = { Id = id("87255978517908"), Group = "SFX", Volume = 0.9, MaxSeconds = 1.3 },
	CandleOut = { Id = id("81605609764796"), Group = "SFX", Volume = 0.9, MaxSeconds = 0.5 },
	Purr = { Id = id("122512866774817"), Group = "SFX", Volume = 1, MaxSeconds = 1.8 },
	-- end of the small sounds
	-- the creatures' voices in their signature moves (Pets/Moves): each as loud as the music's middle at Volume 1
	VoiceHowl = { Id = id("9120790124"), Group = "SFX", Volume = 0.44, From = 0.2, MaxSeconds = 2.4 }, -- a wolf
	VoiceElephant = { Id = id("9114300941"), Group = "SFX", Volume = 1.2, From = 0.74, MaxSeconds = 2.4 }, -- two blasts of a trunk
	VoiceLion = { Id = id("9116302323"), Group = "SFX", Volume = 1, MaxSeconds = 1.4 },
	VoiceTiger = { Id = id("9120039885"), Group = "SFX", Volume = 6.5, From = 0.1, MaxSeconds = 1.3 }, -- a growl
	VoiceBear = { Id = id("9117733732"), Group = "SFX", Volume = 0.72, From = 0.26, MaxSeconds = 1.9 },
	VoiceDragon = { Id = id("9113985604"), Group = "SFX", Volume = 1.4, From = 0.03, For = 2.2, FadeOut = 0.5, MaxSeconds = 2.7 }, -- a roar of many animals
	VoiceGrowl = { Id = id("9116291139"), Group = "SFX", Volume = 1.65, From = 0.3, MaxSeconds = 1.8 },
	VoiceBull = { Id = id("9113636724"), Group = "SFX", Volume = 6.2, MaxSeconds = 0.9 },
	VoiceSeal = { Id = id("9118876144"), Group = "SFX", Volume = 2.3, From = 0.58, For = 1.2, FadeOut = 0.5, MaxSeconds = 1.3 },
	VoiceRam = { Id = id("9119065845"), Group = "SFX", Volume = 0.64, From = 1.5, MaxSeconds = 1.7 },
	VoiceScreech = { Id = id("9125474870"), Group = "SFX", Volume = 1.2, From = 0.04, MaxSeconds = 1.3 }, -- a flying lizard's
	VoiceHiss = { Id = id("9125475729"), Group = "SFX", Volume = 3.4, MaxSeconds = 1.5 },
	VoiceCroak = { Id = id("9114688047"), Group = "SFX", Volume = 6.9, From = 0.45, MaxSeconds = 0.8 },
	VoiceMonkey = { Id = id("9113718194"), Group = "SFX", Volume = 3.9, From = 0.62, MaxSeconds = 1.4 },
} :: { [string]: SoundDef }
for key, def in AudioConfig.Films do
	if def.Group == "SFX" and not def.Looped then
		def.Gain = (def.Gain or 1) * AudioConfig.FilmGain
	end
	AudioConfig.Sounds[key] = def
end
-- every key's kind, and Loudness and Level on top of the numbers above
local function times(dB: number): number
	return 10 ^ (dB / 20)
end
for key, def in AudioConfig.Sounds :: { [string]: SoundDef } do
	if def.Group ~= "SFX" then
		def.Kind = def.Group
	elseif def.Looped then
		def.Kind = "Loop"
	else
		def.Kind = if def.Break then "Big" elseif def.Most then "Small" else "Action"
		for name, kind in AudioConfig.Kinds :: { [string]: any } do
			def.Kind = if kind.Keys and table.find(kind.Keys, key) then name else def.Kind
		end
		def.Gain = (def.Gain or 1) * times((AudioConfig.Kinds :: any)[def.Kind].Level)
	end
end
for name, volume in AudioConfig.Groups :: { [string]: number } do
	local kind = (AudioConfig.Kinds :: any)[name]
	AudioConfig.Groups[name] = if name == "Score" then volume else volume * times(AudioConfig.Loudness + (if kind then kind.Level else 0))
end
AudioConfig.Level.Threshold += AudioConfig.Loudness -- so the leveller and the limiter work on the same moments as before, whatever Loudness is
AudioConfig.Limiter.Threshold += AudioConfig.Loudness

return AudioConfig
