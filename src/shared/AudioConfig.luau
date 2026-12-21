--!strict
-- AudioConfig (S6 from Wave 3): every sound key game code may play.
-- Client code never creates Sounds directly: it calls ClientState.PlaySfx(key, opts) and AudioController plays it.
-- Id "" = not sourced (AudioController skips it silently). Two-element rule (GDD 6E): impacts list a Body and a
-- Chime key; AudioController plays both. Group = SoundGroup name. Volume 0..1. Jitter = PlaybackSpeed range for repeats.
-- Pitch = fixed PlaybackSpeed (a reused asset made distinct), Climb = pentatonic-ish +5.5% per quick repeat (streaks).
-- MaxSeconds = the longest we accept it to sound, TimeLength / Pitch (tools/check_sound_lengths.py fails above + 0.05 s).
-- Every pick (creator, name, duration, why) is logged in assets/audio/PICKS.md; only Roblox, ProSoundEffects,
-- APMOfficial and DistrokidOfficial uploads are used (licence-safe creators).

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
}

local AudioConfig = {}

AudioConfig.Groups = { Music = 0.45, SFX = 0.8, UI = 0.65, Ambience = 0.5 }
AudioConfig.DuckDb = -6
AudioConfig.DuckRelease = 0.25
AudioConfig.MusicRestGap = { 18, 35 } -- seconds of silence between music tracks
-- Music playlist per state; AudioController pauses one state's track and resumes the other on launch / return.
AudioConfig.Playlists = {
	Hub = { "MusicHub", "MusicHub2" },
	Flight = { "MusicFlight", "MusicFlight2" },
}

local J = { 0.93, 1.09 }

local function id(n: string): string
	return "rbxassetid://" .. n
end

AudioConfig.Sounds = {
	-- UI
	UIClick = { Id = id("15675032796"), Group = "UI", Volume = 0.6, Jitter = J, MaxSeconds = 0.4 },
	UIOpen = { Id = id("15675059323"), Group = "UI", Volume = 0.5, MaxSeconds = 0.4 },
	UIClose = { Id = id("15675059323"), Group = "UI", Volume = 0.45, Pitch = 0.82, MaxSeconds = 0.5 },
	UIError = { Id = id("9119717950"), Group = "UI", Volume = 0.5, Pitch = 0.75, MaxSeconds = 0.45 },
	Purchase = { Id = id("9126073318"), Group = "UI", Volume = 0.7, Pair = "CoinGain", MaxSeconds = 1.7 },
	CoinGain = { Id = id("9126076030"), Group = "UI", Volume = 0.5, Pitch = 1.25, Climb = true, MaxSeconds = 1.0 },
	Notify = { Id = id("17208361335"), Group = "UI", Volume = 0.5, MaxSeconds = 2.0 },
	-- the luck banner (Day 11): a bright drop, then a hit when the tag slams on
	BannerDrop = { Id = id("9126072453"), Group = "UI", Volume = 0.55, Pitch = 0.9, MaxSeconds = 1.6 },
	BannerSlam = { Id = id("9040476898"), Group = "UI", Volume = 0.8, Pitch = 1.2, MaxSeconds = 2.2 },
	-- launch
	TimingTick = { Id = id("9119717523"), Group = "SFX", Volume = 0.35, Pitch = 1.35, MaxSeconds = 0.45 },
	TimingPerfect = { Id = id("9126072453"), Group = "SFX", Volume = 0.8, Pair = "LaunchThump", MaxSeconds = 1.5 },
	TimingGood = { Id = id("9126076030"), Group = "SFX", Volume = 0.6, Pitch = 0.9, MaxSeconds = 1.0 },
	TimingMiss = { Id = id("9119718889"), Group = "SFX", Volume = 0.6, Pitch = 0.75, MaxSeconds = 0.8 },
	LaunchThump = { Id = id("9113551901"), Group = "SFX", Volume = 0.9, MaxSeconds = 1.3 },
	LaunchWhoosh = { Id = id("9125805579"), Group = "SFX", Volume = 0.8, MaxSeconds = 1.2 },
	-- flight
	WindLoop = { Id = id("9119413023"), Group = "Ambience", Volume = 0.4, Looped = true, MaxSeconds = 18.5 },
	RingChime = { Id = id("9116394545"), Group = "SFX", Volume = 0.7, Jitter = J, Climb = true, Pair = "RingBody", MaxSeconds = 2.2 },
	RingBody = { Id = id("9113042060"), Group = "SFX", Volume = 0.4, Pitch = 1.35, MaxSeconds = 0.6 },
	PickupChime = { Id = id("9126073001"), Group = "SFX", Volume = 0.8, Jitter = J, Climb = true, Pair = "PickupBody", MaxSeconds = 1.3 },
	PickupBody = { Id = id("9114458645"), Group = "SFX", Volume = 0.4, Pitch = 1.45, Jitter = J, MaxSeconds = 0.6 },
	CloudHit = { Id = id("9114277757"), Group = "SFX", Volume = 0.8, Jitter = J, MaxSeconds = 1.2 },
	CloudShatter = { Id = id("9126229255"), Group = "SFX", Volume = 0.7, Jitter = J, MaxSeconds = 1.3 },
	StaminaSputter = { Id = id("9120749311"), Group = "SFX", Volume = 0.6, MaxSeconds = 2.3 },
	GateShatter = { Id = id("9119913337"), Group = "SFX", Volume = 0.9, MaxSeconds = 1.5 },
	DiveWhoosh = { Id = id("9113080773"), Group = "SFX", Volume = 0.8, MaxSeconds = 2.0 },
	LandingBoom = { Id = id("9113042060"), Group = "SFX", Volume = 1.0, Pitch = 0.65, Pair = "LandingChime", MaxSeconds = 1.4 },
	LandingChime = { Id = id("9116418035"), Group = "SFX", Volume = 0.6, MaxSeconds = 3.4 },
	-- Day 10: wing beats (Flight/WingMotion, one per downstroke; the tier sets the pitch)
	WingFlap = { Id = id("9120778936"), Group = "SFX", Volume = 0.32, MaxSeconds = 0.7 },
	WingFlapBig = { Id = id("9120779671"), Group = "SFX", Volume = 0.38, MaxSeconds = 0.9 },
	WingJet = { Id = id("9113069681"), Group = "SFX", Volume = 0.28, MaxSeconds = 1.0 },
	WingCrystal = { Id = id("9126073001"), Group = "SFX", Volume = 0.16, MaxSeconds = 1.3 },
	-- Day 10: the fall and the wake-up
	FallWind = { Id = id("9119462099"), Group = "SFX", Volume = 0.5, Looped = true, MaxSeconds = 18.5 },
	Heartbeat = { Id = id("9113042060"), Group = "SFX", Volume = 0.6, Pitch = 0.8, MaxSeconds = 1.0 },
	BreathIn = { Id = id("9114554949"), Group = "SFX", Volume = 0.45, Pitch = 1.1, MaxSeconds = 2.0 },
	BodyThud = { Id = id("9114458645"), Group = "SFX", Volume = 0.7, Pitch = 0.85, MaxSeconds = 1.1 },
	PetGreet = { Id = id("9114279576"), Group = "SFX", Volume = 0.35, MaxSeconds = 1.3 },
	WakeChime = { Id = id("9116418035"), Group = "SFX", Volume = 0.4, MaxSeconds = 3.4 },
	-- reveal
	RevealPop = { Id = id("9120442381"), Group = "SFX", Volume = 0.8, Jitter = J, MaxSeconds = 1.3 },
	RevealLegendary = { Id = id("9045294353"), Group = "SFX", Volume = 0.9, MaxSeconds = 5.0 }, -- measured 4.94 s (stinger, full tail kept)
	RevealMythic = { Id = id("1839901345"), Group = "SFX", Volume = 0.9, MaxSeconds = 5.5 },
	RevealSecret = { Id = id("1837997313"), Group = "SFX", Volume = 0.6, MaxSeconds = 8.0 }, -- 0.6: at 1.0 the recorded Secret reveal peaked at +1.3 dBFS for 5 s
	EggCrack = { Id = id("9113959343"), Group = "SFX", Volume = 0.8, Jitter = J, MaxSeconds = 1.2 },
	-- hub / social
	SaluteClink = { Id = id("9113133466"), Group = "SFX", Volume = 0.8, Jitter = J, MaxSeconds = 0.7 },
	OverdriveStart = { Id = id("9116411685"), Group = "SFX", Volume = 0.9, MaxSeconds = 2.5 },
	EventStart = { Id = id("9040476898"), Group = "SFX", Volume = 0.9, MaxSeconds = 2.7 }, -- measured 2.64 s
	-- Day 12 cutscenes (Cinematics): licensed ids reused at another pitch (assets/audio/PICKS.md)
	Fanfare = { Id = id("9040476898"), Group = "SFX", Volume = 0.85, Pitch = 0.94, MaxSeconds = 2.9 }, -- new wings, a section's index complete
	Charge = { Id = id("9116411685"), Group = "SFX", Volume = 0.6, Pitch = 1.2, MaxSeconds = 2.1 }, -- the wing cocoon
	Whirl = { Id = id("9113080773"), Group = "SFX", Volume = 0.6, Pitch = 1.3, MaxSeconds = 1.6 }, -- the merge pull
	-- generated by tools/sfx_synth.py for the Aeolus after-fall cutscene
	StormGust = { Id = id("126714803062529"), Group = "SFX", Volume = 0.6, MaxSeconds = 2.05 },
	WindHiss = { Id = id("84516236445575"), Group = "SFX", Volume = 0.4, Looped = true, MaxSeconds = 4.05 },
	-- the storm clouds' lightning (storyboards v3, 2026-12-20; pitched 1.0 / 1.2 / 1.4 by tier): it takes over from the
	-- retired jar sounds JarRattle, CorkPop and CorkSqueak
	CloudCrackle = { Id = id("96749487900186"), Group = "SFX", Volume = 0.5, MaxSeconds = 0.6 },
	-- Wing Workshop (boards qa/canvas/9-training/v2-02 .. v2-06): the upgrade beats' new sounds and the glide-out's
	WorkshopForge = { Id = id("9113133643"), Group = "SFX", Volume = 0.45, Pitch = 0.7, Pair = "ForgeWhoomph", MaxSeconds = 1.1 }, -- a low anvil ring...
	ForgeWhoomph = { Id = id("9120010349"), Group = "SFX", Volume = 0.3, Pitch = 0.75, MaxSeconds = 3.0 }, -- ...over a fire whoomph
	WingGrow = { Id = id("9125646918"), Group = "SFX", Volume = 0.5, MaxSeconds = 1.9 },
	SpeedRush = { Id = id("9126228457"), Group = "SFX", Volume = 0.45, Pitch = 1.15, MaxSeconds = 1.5 },
	GlideShimmer = { Id = id("9116395089"), Group = "SFX", Volume = 0.45, Pitch = 1.12, MaxSeconds = 3.0 },
	GlideWind = { Id = id("84516236445575"), Group = "SFX", Volume = 0.3, Pitch = 0.75, Looped = true, MaxSeconds = 5.35 }, -- WindHiss's loop, lower
	-- the five Workshop effects' moments (Flight/WingMotion), quiet: "Fx" .. the WorkshopConfig.Effects id
	FxFeatherTrail = { Id = id("9118034980"), Group = "SFX", Volume = 0.18, Pitch = 1.25, MaxSeconds = 2.4 },
	FxFlapBurst = { Id = id("9113702955"), Group = "SFX", Volume = 0.25, Pitch = 1.3, Jitter = J, MaxSeconds = 1.0 },
	FxWingAura = { Id = id("9116394876"), Group = "SFX", Volume = 0.2, Pitch = 0.75, MaxSeconds = 2.7 },
	FxHaloWake = { Id = id("9116418035"), Group = "SFX", Volume = 0.18, Pitch = 1.35, MaxSeconds = 3.4 },
	FxMythicPlumage = { Id = id("9125646705"), Group = "SFX", Volume = 0.2, Pitch = 1.3, MaxSeconds = 2.0 },
	-- music / ambience (music keys are played only by AudioController's playlists)
	MusicHub = { Id = id("104439502290763"), Group = "Music", Volume = 0.5, Looped = false, MaxSeconds = 180 },
	MusicHub2 = { Id = id("99028236719946"), Group = "Music", Volume = 0.5, Looped = false, MaxSeconds = 180 },
	MusicFlight = { Id = id("138889334055886"), Group = "Music", Volume = 0.5, Looped = false, MaxSeconds = 180 },
	MusicFlight2 = { Id = id("1836137248"), Group = "Music", Volume = 0.45, Looped = false, MaxSeconds = 180 },
	AmbienceHub = { Id = id("9112805592"), Group = "Ambience", Volume = 0.3, Looped = true, MaxSeconds = 51 },
} :: { [string]: SoundDef }

return AudioConfig
