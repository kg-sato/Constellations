--!strict
-- EventsConfig (FROZEN CONTRACT, Wave 0): 3-min Reachable Surge, 15-30 min Major Sky Events, Creator Rewards 480s/660s
-- personal boosts, Overdrive, Daily Streak, Island Chests, Rested Bonus, Salute. GDD sections 2 + 6.

local EventsConfig = {}

-- Reachable Surge: every CycleSeconds the server picks a zone players can reach (1..min(best zone of players)+1, max 6)
-- and boosts it for ActiveSeconds: landings in that zone get +LuckAdd additive luck and x StardustMult flight Stardust.
EventsConfig.Surge = { CycleSeconds = 180, ActiveSeconds = 60, LuckAdd = 0.5, StardustMult = 2, Ref = "REF-171" }

-- Major Sky Events: one every 15..30 min, lasting DurationSeconds. While active: +LuckAdd luck for everyone and each rolled
-- pet has ModifierRollChance to get the event mutation (PetsConfig.Mutations[Id]).
EventsConfig.MajorIntervalMin = 15 * 60
EventsConfig.MajorIntervalMax = 30 * 60
EventsConfig.MajorDurationSeconds = 180
EventsConfig.ModifierRollChance = 0.20
EventsConfig.Major = {
	{ Id = "Solar", Name = "SOLAR FLARE", Mult = 3, LuckAdd = 0.25, Sky = "REF-022", Shader = "REF-164", Color = Color3.fromRGB(255, 170, 40), Weight = 50 },
	{ Id = "Storm", Name = "ZEUS STORM", Mult = 5, LuckAdd = 0.40, Sky = "REF-023", Shader = "REF-165", Color = Color3.fromRGB(60, 220, 255), Weight = 35 },
	{ Id = "Eclipse", Name = "ECLIPSE", Mult = 8, LuckAdd = 0.60, Sky = "REF-024", Shader = "REF-166", Color = Color3.fromRGB(140, 60, 220), Weight = 15 },
}

-- Creator Rewards curve: personal "Lucky Gust" boosts at these session seconds (GDD 6A: minute 7-8 and minute 11).
EventsConfig.PersonalBoosts = {
	{ AtSeconds = 480, LuckAdd = 0.5, DurationSeconds = 90, Name = "LUCKY GUST" },
	{ AtSeconds = 660, LuckAdd = 0.75, DurationSeconds = 90, Name = "STARFALL BOOST" },
}

-- Overdrive (0..100 charge). Active: 120 s of x4 Wing Power + +1.0 additive luck. Pauses during reveal cutscenes only.
EventsConfig.Overdrive = {
	Max = 100,
	TutorialGrant = 60,
	PerFlight = 3, -- charge per completed flight
	PerSecondOnline = 0.06, -- passive charge while in the server (~28 min AFK to full)
	DurationSeconds = 120,
	WingPowerMult = 4,
	LuckAdd = 1.0,
}

-- Daily Streak: 7 days, claim window resets after GraceHours. Luck starts on CLAIM (never on join).
EventsConfig.Daily = {
	GraceHours = 48,
	CooldownHours = 20,
	Rewards = {
		{ Day = 1, Stardust = 100, LuckAdd = 0.10, LuckMinutes = 15 },
		{ Day = 2, Stardust = 300, LuckAdd = 0.10, LuckMinutes = 15 },
		{ Day = 3, Stardust = 800, LuckAdd = 0.15, LuckMinutes = 20 },
		{ Day = 4, Stardust = 2000, LuckAdd = 0.15, LuckMinutes = 20 },
		{ Day = 5, Stardust = 5000, LuckAdd = 0.20, LuckMinutes = 25 },
		{ Day = 6, Stardust = 12000, LuckAdd = 0.25, LuckMinutes = 30 },
		{ Day = 7, Stardust = 30000, LuckAdd = 0.50, LuckMinutes = 30, PetSpeciesId = "GoldenRobin" },
	},
}

-- Island Chests (HubAction "ClaimChest", payload { Chest = "1h" | "6h" | "24h" }): Stardust = BestZone multiplier x Base.
EventsConfig.Chests = {
	["1h"] = { CooldownSeconds = 3600, BaseStardust = 150, OverdrivePct = 5 },
	["6h"] = { CooldownSeconds = 6 * 3600, BaseStardust = 900, OverdrivePct = 15 },
	["24h"] = { CooldownSeconds = 24 * 3600, BaseStardust = 4000, OverdrivePct = 40 },
}
EventsConfig.ChestZoneMult = { 1, 3, 8, 20, 50, 120 }

-- Rested Bonus: offline time banks RestedSeconds (cap 24 h); ClaimRestedBonus pays pedestal income for
-- RestedSeconds x RestedRate (positively framed, never a penalty).
EventsConfig.Rested = { CapSeconds = 24 * 3600, Rate = 0.25 }

-- Plot passive income tick: banked into PlotSlots[i].PendingStardust; offline delta capped.
EventsConfig.PlotTickSeconds = 1
EventsConfig.PlotOfflineCapSeconds = 0 -- offline earnings come only through the Rested Bonus

-- Sky Salute / Wing Clink ([G]): reply within WindowSeconds -> both get BuffSeconds of +LuckAdd luck and +SpeedPct speed.
EventsConfig.Salute = { WindowSeconds = 2.5, BuffSeconds = 15, LuckAdd = 0.10, SpeedPct = 10, CooldownSeconds = 20, RemoteCooldownSeconds = 12 }

-- First-join hazard grace (storm clouds visible but harmless).
EventsConfig.FirstJoinHazardGraceSeconds = 90

-- Pity: non-expiring. After PityMax rolls without Legendary+, the next roll in a zone that has Legendary+ pets is
-- restricted to Legendary+ (weights renormalised among those rarities).
EventsConfig.PityMax = 400
EventsConfig.PityMinRarityTier = 5 -- Legendary

EventsConfig.RollHistoryCap = 50
EventsConfig.ReceiptOrderCap = 100
EventsConfig.LuckCap = 10 -- EffectiveLuck never exceeds this (UI shows luck boosts Disabled at cap)

return EventsConfig
