--!strict
-- ProfileTemplate (FROZEN CONTRACT, Wave 0): DataStore schema 1 for ProfileStore (ProfileManager reconciles every load).
-- Union of master prompt 3.4 and V1 Tech Spec 5. Every field has a non-nil default so Reconcile fills old saves.
-- Autonomous decisions (docs/OVERNIGHT_BUILD_LOG.md): MaxPedestals starts at 4 (GDD), 1 Active Equip Slot (GDD),
-- profile key "WingTier" (tech spec spelling, = replicated attribute) instead of the master prompt's "WingsTier".

return {
	Schema = 1,

	-- currencies / power
	Stardust = 0,
	StardustLifetime = 0, -- all money ever earned, bought packs not counted (the board Total Cash; an older save: Shared/BoardRules.Begin)
	WingPower = 0, -- the balance: flights and training add it, the Wing Workshop spends it
	WingPowerLifetime = 0, -- all Wing Power ever earned, never spent; Wing Power luck and the board Total Power read it (old saves: their balance)

	-- wings (deterministic tiers 1..6): WingTier = highest owned, EquippedWingTier = flown with (<= WingTier)
	WingTier = 1,
	EquippedWingTier = 1,
	-- Wing Workshop: levels 0..16 bought with Wing Power
	Workshop = { WingSize = 0, TopSpeed = 0, Glide = 0 },
	WorkshopFxOff = {}, -- [effectId] = true: a WorkshopConfig.Effects effect the player switched off

	-- capacities
	MultiPetTier = 1, -- pets per landing: 1 base -> 2 (Section 5 milestone) -> +2 MultiPet pass; with PetsConfig.RescueOffer: pets saved from a landing's 3 (the pass saves all 3)
	BagCapacity = 50, -- 50 -> 100 (Stardust upgrade) -> +100 (pass, future)
	MaxPedestals = 4, -- 4 -> 10 (milestones S2/S4/S6, first index clear, Stardust upgrade, VIP)

	-- pets: OwnedPets[uid] = { SpeciesId, Rarity, SizeTier, SizeMult, MutMod, Level, AcquiredUnix, Locked, OneIn (Day 11: the roll's "1 in N"; absent on granted, merged and older pets), Zone (the section it was caught in, when that is a later one than its own), Serial (its number, only on a limited pet: "No. 27 of 1,000") }
	OwnedPets = {},
	PetUidCounter = 0,
	EquippedPets = {}, -- { uid } (V1: max 1 Active Equip Slot)
	UnlockedIndexIds = {}, -- [speciesId] = true
	IndexBest = {}, -- [speciesId] = { OneIn, SizeTier, MutMod, Zone }: the rarest roll of that species (Day 11)
	ClaimedIndexRewards = {}, -- [zoneId as string] = true (section clear rewards)
	AutoDeleteRarities = {}, -- [rarity] = true
	AutoDeleteUnlocked = false, -- unlocked by the Section 3 breakthrough

	-- plots: PlotSlots[slot 1..10] = { PetUid = string ("" = empty), PendingStardust = number, LastTickUnix = number }
	PlotSlots = {},

	RarestRoll = 0, -- the rarest pet he has ever rolled and saved, its "1 in N" and which one as one number (BoardRules.PackPet)
	RollHistory = {}, -- ring buffer, cap 50: { ZoneId, SpeciesId, Rarity, Unix }
	GuaranteedMinTier = 0, -- > 0: next landing roll restricted to rarities with Tier >= this (Section 3 breakthrough)

	-- purchases (idempotent ProcessReceipt): Receipts[purchaseId] = { ProductId, Unix }; ReceiptOrder FIFO cap 100
	Receipts = {},
	ReceiptOrder = {},
	SaveAllCredits = 0, -- paid "Save All 3" (ShopConfig SaveAllThree) not used yet: each makes one landing save all 3 pets
	PassLent = {}, -- [pass key] = true: his game said he bought it, he has had it for that once, and Roblox has not said yes yet (MonetizationServer)
	Bundles = {}, -- [product key] = 1, or the number bought out of a limited stock (ShopConfig.Bundles; one of each per player)
	Landings = 0, -- 2026-12-19: rescue landings so far; the first one plays the whole after-fall scene, later ones may skip it

	-- progression
	ClaimedMilestones = {}, -- [zoneId as string] = true (first-time breakthroughs)
	BestZone = 0,
	SeenZone = 0, -- the farthest section ever flown into, landed or not (its film plays once)
	BestDistance = 0,
	SpeedPctBonus = 0, -- permanent (Section 4: +10)
	LuckAddBonus = 0, -- the sections' luck rewards added up (Section 6: +0.25), read by LuckMath.MilestoneX: each is one more on its times number
	Trails = {}, -- [trailId] = true; Snow = Frostfall's Snow Trail: false while its owner has switched it off
	UpgradesBought = {}, -- [upgradeKey] = true: the two single upgrades of Day 1 to 10, read once into Levels
	Levels = {}, -- [ladderKey] = level bought (ShopConfig.Ladders); V2 = 1: counted in the eight big levels of 2027-01-01, V2 = 2: the tree has 16
	TotalFlights = 0,

	-- FTUE / retention
	FtueStep = 0,
	TutorialDone = false,
	FunnelSteps = {}, -- [step name] = true (AnalyticsService onboarding funnel, logged once each)
	PlaytimeSeconds = 0,
	LastLogoutUnix = 0,
	RestedSeconds = 0, -- banked offline seconds (cap EventsConfig.Rested.CapSeconds)
	AwaySeconds = 0, -- offline and AFK seconds the training and the Sky Tree have not paid for yet (same cap; OfflineServer)
	TreeFund = 0, -- growth money saved toward the Sky Tree's next free level
	OfflineDoubles = 0, -- bought "2x" (ShopConfig DoubleOffline) that wait for the next claim
	DailyStreak = 0,
	LastDailyClaimUnix = 0,
	DailyLuckExpiresUnix = 0, -- starts on CLAIM (since 27 December the day's gift is claimed at the first login of the day)
	DailyLuckAdd = 0,
	GiftRow = { Start = 0, Played = 0, Opened = {} }, -- playtime gifts: when the row began (unix), seconds played in it, the numbers of the open ones
	LikedGame = false, -- he said that he liked the game (HubServer "GiftGate"; Roblox tells no game who did)
	FirstGiftOut = false, -- true: his first playtime gift, the one that needs no like and no group, is out
	Codes = {}, -- [code] = unix: used (Core/CodesConfig)
	Asked = {}, -- ["Favorite" | "Notify"] = unix: Roblox's own question has been before him, once in his life (HubServer "Ask")
	IslandChestClaims = {}, -- ["1h" | "6h" | "24h"] = last claim unix
	PotionLuckExpiresUnix = 0, -- 15-min Luck Potion (Developer Product)
	TrainBoostExpiresUnix = 0, -- 15-min 2x Training (Developer Product TrainBoost15, ShopConfig.TrainBoost)
	MoneyBoostExpiresUnix = 0, -- 15-min 2x Money (Developer Product MoneyBoost15, ShopConfig.MoneyBoost)
	PausedBoosts = {}, -- [one of the three fields above, or SaveAllCredits] = the seconds (landings) left of a boost he has paused (ShopConfig.RunBoost)

	-- Frostfall (EventsConfig.Frost, FrostServer)
	Snowflakes = 0,
	FrostGift = 0, -- the visit of Boreas (FrostState.Cycle) whose free gift was taken last
	FrostBought = {}, -- [reward Id] = the visit it was bought in last
	GodLuck = 0, -- Olympus Potions drunk and not used by a rescue yet: one a rescue
	FrostSeen = 0, -- the visit (FrostState.Cycle) in which the season's film played for him

	-- the pet airship (AirshipConfig, AirshipServer): where it sails, the pets aboard, when the trip under way began (unix), the crates in
	-- its hold ({ T = their trip, C = what the crew carried }), its three levels, [Id] = true for a treasure found, whether its card has
	-- stood before him (UI/AirshipCard)
	Airship = { Trip = "Money", Crew = {}, Since = 0, Hold = {}, Speed = 1, Cargo = 1, Cabin = 1, Treasures = {}, Boosts = {}, Seen = false }, -- Boosts = { { M, a perk? } }: the flights to come

	-- the boards in the hub (Shared/BoardRules, LeaderboardServer): [board] = the best place he was told of, BoardRules.Shown or 1; Admin = the maker has changed this
	-- save with his panel: it stands on no board until he starts over
	BoardTold = {},
	Admin = false,

	-- settings (client-requested, server-stored)
	Settings = {}, -- [key] = value, SettingsConfig (ProfileManager fills in what is missing)
}
