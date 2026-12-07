--!strict
-- AudioConfig (Wave 0 stub; Subagent 6 owns it from Wave 3): every sound key game code may play.
-- Client code never creates Sounds directly: it calls ClientState.PlaySfx(key, opts) and AudioController plays it.
-- Id "" = not sourced yet (AudioController skips it silently). Two-element rule (GDD 6E): impacts list a Body and a
-- Chime key; AudioController plays both. Group = SoundGroup name. Volume 0..1. Pitch jitter range for repeats.

export type SoundDef = { Id: string, Group: string, Volume: number, Looped: boolean?, Jitter: { number }?, Pair: string? }

local AudioConfig = {}

AudioConfig.Groups = { Music = 0.45, SFX = 0.8, UI = 0.65, Ambience = 0.5 }
AudioConfig.DuckDb = -6
AudioConfig.DuckRelease = 0.25
AudioConfig.MusicRestGap = { 18, 35 } -- seconds of silence between music tracks

local J = { 0.93, 1.09 }

AudioConfig.Sounds = {
	-- UI
	UIClick = { Id = "", Group = "UI", Volume = 0.6, Jitter = J },
	UIOpen = { Id = "", Group = "UI", Volume = 0.5 },
	UIClose = { Id = "", Group = "UI", Volume = 0.5 },
	UIError = { Id = "", Group = "UI", Volume = 0.5 },
	Purchase = { Id = "", Group = "UI", Volume = 0.7, Pair = "CoinGain" },
	CoinGain = { Id = "", Group = "UI", Volume = 0.5, Jitter = J },
	Notify = { Id = "", Group = "UI", Volume = 0.5 },
	-- launch
	TimingTick = { Id = "", Group = "SFX", Volume = 0.35 },
	TimingPerfect = { Id = "", Group = "SFX", Volume = 0.8, Pair = "LaunchThump" },
	TimingGood = { Id = "", Group = "SFX", Volume = 0.6 },
	TimingMiss = { Id = "", Group = "SFX", Volume = 0.6 },
	LaunchThump = { Id = "", Group = "SFX", Volume = 0.9 },
	LaunchWhoosh = { Id = "", Group = "SFX", Volume = 0.8 },
	-- flight
	WindLoop = { Id = "", Group = "Ambience", Volume = 0.4, Looped = true },
	RingChime = { Id = "", Group = "SFX", Volume = 0.7, Jitter = J, Pair = "RingBody" },
	RingBody = { Id = "", Group = "SFX", Volume = 0.5 },
	PickupChime = { Id = "", Group = "SFX", Volume = 0.8, Jitter = J, Pair = "PickupBody" },
	PickupBody = { Id = "", Group = "SFX", Volume = 0.5 },
	CloudHit = { Id = "", Group = "SFX", Volume = 0.8 },
	CloudShatter = { Id = "", Group = "SFX", Volume = 0.7 },
	StaminaSputter = { Id = "", Group = "SFX", Volume = 0.6 },
	GateShatter = { Id = "", Group = "SFX", Volume = 0.9 },
	DiveWhoosh = { Id = "", Group = "SFX", Volume = 0.8 },
	LandingBoom = { Id = "", Group = "SFX", Volume = 1.0, Pair = "LandingChime" },
	LandingChime = { Id = "", Group = "SFX", Volume = 0.6 },
	-- reveal
	RevealPop = { Id = "", Group = "SFX", Volume = 0.8, Jitter = J },
	RevealLegendary = { Id = "", Group = "SFX", Volume = 0.9 },
	RevealMythic = { Id = "", Group = "SFX", Volume = 0.9 },
	RevealSecret = { Id = "", Group = "SFX", Volume = 1.0 },
	EggCrack = { Id = "", Group = "SFX", Volume = 0.8 },
	-- hub / social
	SaluteClink = { Id = "", Group = "SFX", Volume = 0.8 },
	OverdriveStart = { Id = "", Group = "SFX", Volume = 0.9 },
	EventStart = { Id = "", Group = "SFX", Volume = 0.9 },
	-- music / ambience
	MusicHub = { Id = "", Group = "Music", Volume = 0.5, Looped = false },
	MusicFlight = { Id = "", Group = "Music", Volume = 0.5, Looped = false },
	AmbienceHub = { Id = "", Group = "Ambience", Volume = 0.35, Looped = true },
} :: { [string]: SoundDef }

return AudioConfig
