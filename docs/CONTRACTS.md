# Constellation V1 — Frozen Contracts (Wave 0, 2026-12-06)

Every subagent codes against this file. The coordinator owns it; a subagent that needs a contract change writes the request in its final report instead of changing a frozen file. "Frozen" files may only be extended by their owner (new fields/functions), never renamed or re-signatured.

Authoritative design: `docs/Constellation_GDD.md`, `docs/Constellation_V1_Tech_Spec.md`, `docs/Constellation_Claude_Master_Prompt.md` (Section 4 = UI art bans), `docs/Constellation_215_Reference_Checklist.md`.

## 1. Repo layout -> Studio (synced by the coordinator only: `python tools/studio.py sync`)

| `src/` path | Studio location | Kind |
|---|---|---|
| `shared/Config/*.luau` | `ReplicatedStorage.Config.*` | ModuleScript |
| `shared/*.luau`, `shared/UI/*.luau` | `ReplicatedStorage.Shared.*`, `ReplicatedStorage.Shared.UI.*` | ModuleScript |
| `server/ServerBootstrap.server.luau`, `server/ProfileStore.luau` | `ServerScriptService.*` | Script / ModuleScript |
| `server/Core/*.luau` | `ServerScriptService.Core.*` | ModuleScript |
| `server/Systems/*.luau` | `ServerScriptService.Systems.*` | ModuleScript |
| `server/Tests/*.luau` | `ServerScriptService.Tests.*` | ModuleScript |
| `server/WorldBuilder/*.luau` | `ServerStorage.WorldBuilder.*` | ModuleScript (run in Edit by the coordinator, never at runtime) |
| `client/*.client.luau` | `StarterPlayer.StarterPlayerScripts.*` | LocalScript |
| `client/*.luau`, `client/UI/*.luau` | `StarterPlayer.StarterPlayerScripts.*` (+ Folder `UI`) | ModuleScript |

Name rule: `X.server.luau` -> Script, `X.client.luau` -> LocalScript, anything else -> ModuleScript, subfolder -> Folder. Assets (meshes, sounds, images) are inserted by the coordinator into `ReplicatedStorage.Assets` (section 9).

## 2. Ownership (disjoint; never edit another owner's file)

| Owner | Files |
|---|---|
| Coordinator | `shared/Config/*`, `shared/{CorridorMath,LuckMath,SpawnPlan,Remotes,Signal,PerfStats}.luau`, `shared/UI/UIAssetIds.luau`, `assets/models/inserted.json`, `server/ServerBootstrap.server.luau`, `server/Core/ProfileTemplate.luau`, `client/{ClientBootstrap.client,ClientState}.luau`, `tools/studio.py`, `tools/gates/*`, `docs/CONTRACTS.md`, `docs/OVERNIGHT_BUILD_LOG.md`, everything in Studio |
| S1 Server & Math | `server/Core/{ProfileManager,RemoteValidator}.luau`, `server/Systems/{HubServer,PetGachaServer,EventServer,MonetizationServer,SaluteServer}.luau`, `server/Tests/LuckChiSquareTest.luau` |
| S2 Flight & Controls | `server/Systems/FlightServer.luau`, `client/{FlightClient,CorridorVFXClient,CutsceneClient,CameraController}.luau` |
| S3 World | `server/WorldBuilder/*.luau` |
| S4 Pets, Wings & VFX | `assets/models/**`, `client/PetVisualController.luau`, `tools/art/**` (Blender scripts) |
| S5 UI & Gacha UX | `shared/UI/UITheme.luau` (v0 API frozen, extend only), `client/{HUDController,DynamicHUDController,TutorialClient}.luau`, `client/UI/*.luau`, `assets/ui/**` |
| S6 Audio, Analytics & QA | `shared/AudioConfig.luau` (from Wave 3), `server/Core/AnalyticsManager.luau` (from Wave 3), `client/AudioController.luau`, `server/Tests/ServerSoakTest.luau`, `assets/audio/**` |

Subagents never call `tools/studio_live.py`, `tools/studio_push.py`, `tools/studio.py`, `tools/img_upload.py`, `save_place` or any Studio MCP tool. Never `git add -A`, never commit (the coordinator commits). Never kill `StudioMCP.exe`, `blender-mcp.exe`, `mcp-for-blender.exe`, `pico-display`.

## 3. Module pattern

Server modules (loaded by `ServerBootstrap` in this order: AnalyticsManager, RemoteValidator, ProfileManager, HubServer, PetGachaServer, FlightServer, EventServer, MonetizationServer, SaluteServer) and client controllers (loaded by `ClientBootstrap`: AudioController, CameraController, PetVisualController, CorridorVFXClient, CutsceneClient, FlightClient, HUDController, DynamicHUDController, TutorialClient) return a table:

```lua
local M = {}
function M.Init(ctx) end   -- synchronous: no yields. Register handlers, build UI, connect signals.
function M.Start(ctx) end  -- own thread, may yield.
return M
```
`ctx.Get("Name")` returns another loaded module or `nil` (a module from a later wave may not exist yet: always nil-check). `ctx.Remotes` = `Shared.Remotes`, `ctx.PerfStats`, client `ctx.State` = `ClientState`. Requiring a module must have NO side effects (gates require them in Edit).

Every per-frame callback (RenderStepped, Heartbeat, Stepped, BindToRenderStep, PreSimulation) is wrapped: `RunService.Heartbeat:Connect(ctx.PerfStats.Wrap("FlightClient", fn))`. Budgets: client total <= 2.0 ms/frame, server < 5.0 ms/frame.

## 4. Remotes (`Shared/Remotes.luau`; server creates them, everyone calls `Remotes.Get(name)`)

Client -> Server (each validated by `RemoteValidator` in this order: rate limit -> typeof/shape -> finite numbers (`x ~= x`, `math.huge`) and string length/charset -> state/ownership -> atomic mutate (no yields between check and write) -> shadow-score rejects; never forward raw client args to `FireAllClients`):

| Remote | Args | Owner (handler) |
|---|---|---|
| `LaunchRequest` (RE) | `powerPct: number [0.10..1.0]`, `timing: "Perfect"\|"Good"\|"Miss"\|number` (signed offset, seconds) | FlightServer (S2) |
| `UpdateFlightTelemetry` (Unreliable RE, <= 15 Hz) | `runId: string <= 48`, `distanceS: number`, `staminaRemaining: number` | FlightServer |
| `PickupClaim` (RE) | `runId: string <= 48`, `pickupId: string <= 48` (SpawnPlan id: rings "R<n>" too) | FlightServer |
| `FlightEnded` (RE) | `runId`, `claimedS: number`, `reason: "Landed"\|"Fallen"\|"ManualReturn"` | FlightServer |
| `HubAction` (RE) | `action: string` (whitelist `Remotes.HubActions`), `payload: table?` | HubServer dispatch (S1) |
| `GetDropRates` (RF) | `key: string` (`"Zone<n>"`) -> `{ rates = {{speciesId, rarity, chance}}, pityRemaining, pityMax, luck, rollHistory }` | PetGachaServer (S1) |

Server -> Client:

| Remote | Args |
|---|---|
| `ProfileSnapshot` | `(snapshot: table, full: boolean?)` — full on join / `RequestSnapshot`, else only changed top-level profile keys |
| `LaunchConfirmed` | `(runId, pickupSeed, maxSpeed, baseMaxS, hardMaxS, staminaSeconds, intro, glideSeconds)`: 8 arguments. `intro` = `{ Intro = true, StartS }` on the Day 17 intro flight, else nil; `glideSeconds` = the Wing Workshop glide-out after stamina 0 (its studs are already in `baseMaxS`, section 11) |
| `LaunchRejected` | `(reason: string)` |
| `PickupResult` | `(runId, pickupId, ok: boolean, effect: { Kind = "Ring"\|"Stardust"\|"RunLuck", Amount, NewMaxS }?)` |
| `PetDropReveal` | `(finalS, zoneId, rolledPets: { RolledPet }, newIndexIds: { string }, breakthroughReward: table?, rewards: { Stardust, WingPower })`. With `PetsConfig.RescueOffer` (section 13): the landing sends empty `rolledPets` / `newIndexIds` and a 7th argument `offer` (`Phase = "Offer"`), and later messages are one table, `({ Phase = "Result", ... })` |
| `WorldEventUpdate` | `({ activeEvent: string?, endsAtUnix, surgeZoneId: number?, surgeEndsAtUnix, personalBoost: { Name, LuckAdd, EndsAtUnix }? })` |
| `PlayerSaluted` | `(sourcePlayer: Player, boosted: boolean)` |
| `Notify` | `(kind: string, data: table)` kinds: `ClosestUpgrade`, `Breakthrough`, `RareDrop` (`{ Name, UserId, SpeciesId, Rarity, SizeTier, MutMod, OneIn }`: to everyone for Legendary+ or 1 in `RareDrop.Server`+, to the roller alone from 1 in `RareDrop.Own`; LuckBanner or a toast), `Error`, `Info`, `Reward`, `WorkshopUpgrade` (`{ Stat, Level }`, to the buyer after a `WorkshopBuy`) |
| `HubActionResult` | `(action, ok, info: table?)` (info.reason on failure) |

`RolledPet = { Uid: string, SpeciesId: string, Rarity: string, SizeTier: string (a key of `PetsConfig.Sizes`: Normal, Big, Large, Huge, Massive, Gigantic, Gargantuan, Titan, Colossal), Scale: number (1 to 7, that size's `Scale`), MutMod: string, IsNew: boolean, AutoDeleted: boolean, BagFull: boolean, Chance: number?, OneIn: number?, Guaranteed: boolean? }` (the last three since Day 9, landing rolls only: the chance of this species, size and mutation together at the roll's luck, `1 / Chance`, and whether pity or a guaranteed drop restricted the roll) — `Uid == ""` means the pet was not stored (auto-deleted or bag full; bag full pays Stardust instead). `MutMod` is a key of `PetsConfig.Mutations`: "None", a sky event mutation (Solar, Storm, Eclipse) or a variant (Golden, Emerald, Ruby, Diamond, Rainbow, Cosmic; Day 13: each carries `Name`, `Tier` 1..6 and `Color`, so UI reads them from config instead of naming ids). `Notify("RareDrop", { Name, UserId, SpeciesId, Rarity })`: the roller's own client holds its toast until its reveal ends. Payload arrays (e.g. `DeletePet.Uids`) are capped at 32 items by RemoteValidator: chunk larger batches. `ProfileManager.Runtime(player)` times (`SaluteBuffUntil`, `PersonalBoostUntil`) are `os.time()` seconds.

### HubAction payloads (all handled by S1 unless noted; every handler returns via `HubActionResult`)

| Action | Payload |
|---|---|
| `RequestSnapshot` | nil (re-send full ProfileSnapshot) |
| `BuyWing` | `{ Tier: number }` (must be WingTier + 1, Stardust >= cost) |
| `EquipWing` | `{ Tier: number }` (<= WingTier) |
| `PlaceBest` | nil (Day 20: pets are no longer equipped; the unlocked pen spaces take the best earners by `LuckMath.PedestalIncome(pet, stardustPct, indexCount, incomeMult, bestZone)` (a pet that is only sold, `PetsConfig.Exclusives`, earns as if from `bestZone`), best pets already in the pen keep their space; answers `{ Placed }`. A save's old equipped pet moves into the first free pen space on load, else stays in the bag) |
| `SetPedestals` | Day 17, manual pen (`Shared/PedestalPlan` rules): `{ Uid }` first free space, `{ Uid, Slot }` that space (its pet goes back to the bag), `{ Slot, Uid = "" }` empties it |
| `CollectSlot` | `{ Slot: number }` ; `CollectAll`: nil |
| `MergePets` | `{ Uids: { string } }` (3 identical pets -> 1 of the size `PetsConfig.MergeSize` names) |
| `DeletePet` | `{ Uids: { string } }` (locked/equipped/pedestal pets refused) ; `LockPet`: `{ Uid, Locked: boolean }` |
| `ToggleAutoDelete` | `{ Rarity: string, On: boolean }` (needs AutoDeleteUnlocked) |
| `ClaimDaily` | nil ; `ClaimChest` (anywhere in the hub since Day 11): `{ Chest = "1h"\|"6h"\|"24h" }` ; amounts of both = `EventsConfig.Gift(def, BestZone, attribute PenPerSec)` ; `ClaimRestedBonus`: nil (2026-12-23 the bonus for time away, `OfflineServer`; answers `{ Stardust, Seconds, Power, Grown = { { Key, Level } }, Fund, Next?, NextLevel, Cost, Times, Id }`; a second one within 15 s of a paid one gets the same answer, same `Id`, and pays nothing) ; `ClaimIndexReward`: `{ ZoneId: number }` ; `ClaimPlaytime` (Day 12, anywhere): `{ Index = 1..#EventsConfig.Playtime }` or `{}` for every ready gift, answers `{ Opened = { { Index, Kind, Stardust? / Pct? / Minutes? / Pet? } } }`; clock = player attribute `GiftStart` (server time), opened list = attribute `GiftsClaimed` ("1,2,5"); kept for the visit only, no saved key |
| `ActivateOverdrive` | nil (charge must be 100) |
| `BuyLevel` | `{ Key = "Training"\|"Income"\|"Luck"\|"Bag"\|"Space" }` (one level, `ShopConfig.Ladders`) |
| `WorkshopBuy` | `{ Stat = "WingSize"\|"TopSpeed"\|"Glide" }` (Wing Workshop, 2026-12-19; anywhere in the hub): one level for `WorkshopConfig.Cost(stat, level)` Wing Power through `ProfileManager.SpendWingPower`. The next level must be within `WorkshopConfig.Cap(EquippedWingTier)` (= the tier, 1..12). Answers `{ Stat, Level, WingPower }` and Notify `WorkshopUpgrade`; refusals carry `why`: `"state"` (not in the hub), `"stat"` (unknown stat), `"cap"`, `"power"` (also `Cost`). A Wing Size level re-attaches the wings at the new size (`AttachWing`) |
| `WorkshopFx` | `{ Id: string, On: boolean }` (Wing Workshop): switches an unlocked effect (`WorkshopConfig.Unlocked(WingSize + TopSpeed + Glide)`) off or on again; saved in `WorkshopFxOff`, shown to every client by the attribute of that name. Answers `{ Id, On }`, or `reason` `"Bad request"` |
| `FrostGift` | nil (Frostfall, docs/FROSTFALL.md; only during Boreas' visit, once a visit): answers `{ Snowflakes }` |
| `FrostBuy` | `{ Id = "Olympus"\|"Mammoth"\|"Frozen"\|"Luck" }` (`EventsConfig.Frost.Rewards`, paid in Snowflakes, the whole season): answers `{ Id, Minutes?, Pet? }`, or `reason` |
| `TriggerSalute` | `{ Target: number? }` (UserId; nil = nearest within 25 studs) (SaluteServer) |
| `Train` | `{ On: boolean }` (Flap Training; Day 15: within StationRadius of the player's own `WorldConfig.TrainSpot(plot)`, the server's plot, never the client's) |
| `Flap` | none (Day 19, the Star Climb: one wing beat while training; the payload is not read. The server's clock paces paid flaps at `ShopConfig.Training.FlapRate` a second; answer `{ Gain, Pay, Streak, Lift, Gauge, Mega, Jackpot, Stars }`, or `reason` `"Not training"` / `"Too fast"`. Pay never passes 6 x the AFK rate: `ShopConfig.TrainCeiling()`, checked by gate0) |
| `SetFtueStep` | `{ Step: number }` (monotonic, max +1 per call) |
| `SetSettings` | `{ HudMode?, ReducedMotion?, AutoSkip?, MusicOn? }` |
| `TeleportTo` | `{ Station: "WingShop" \| "Train" }` (hub only, one per 2 s; Day 9; Day 15: "Train" = onto the own training vent; Day 19: "WingShop" = 9 studs in front of `WorldConfig.StationCFrame`) |
| `ReturnToHub` | nil (FlightServer, S2). While a rescue offer is open it is the offer's "Skip": the fallback's pets are saved first (section 13) |
| `ChooseRescue` | `{ RunId: string, Slots: { "1"\|"2"\|"3" } }` (FlightServer; section 13): the pets to save from this landing's rescue offer, 1..`MaxPicks` different slots. Slots travel as strings because RemoteValidator's payload arrays carry strings only; answers `{ RunId }`, or `reason` `"Bad request"` / `"Too late"` |
| `PromptPurchase` | `{ Kind = "Pass"\|"Product", Key: string }` (MonetizationServer: policy check, then server-side prompt). `Key = "SaveAllThree"` is the rescue offer's Save All 3 (section 13). No window opens, and `reason` says why, for an item whose `On` is false in `ShopConfig` (`"Not for sale"`), one without an Id (`"Coming soon"`) and a bundle this player cannot buy now (`ShopConfig.BundleBar`: owned, outgrown, later, stock not known, sold out, part of it owned) |

## 5. Replicated attributes (server-written only; clients read)

`Player` (all initialised on PlayerAdded): `GodLuck` (0/1, an Olympus Potion waits for the next rescue), `Stardust`, `WingPower`, `WingTier` (1..12, highest owned), `EquippedWingTier`, `MultiPetTier` (1..4), `BagCapacity`, `MaxPedestals` (4..10), `OverdriveCharge` (0..100), `OverdriveRemaining` (s), `EffectiveLuck` (>= 1), `RandomItemsRestricted` (fail-closed true), `PaidTradingAllowed` (fail-closed false), `AssignedPlotIndex` (1..8), `ActiveState` ("Hub"\|"Flying"\|"Landing"; the server launch check is synchronous, so "Launching" exists only in `ClientState.FlightState`), `PityCounter`, `RestedSeconds`, `AwaySeconds` (2026-12-23: the time away the training and the Sky Tree have not paid for yet), `BestZone` (0..6), `FtueStep`, `DataLoaded` (bool), `PetCount`, `EquippedPetSpecies` (string, "" none), `EquippedPetScale`, `EquippedPetMut`, `SaluteBuffEndsUnix`, `Training` (bool), `VIP` (bool), `PassesOwned` (the owned passes' keys with commas between them; the Shop's OWNED), `CatchReach` (studs the Sky Magnet pass adds to a touch, 0 without it), `Returning` (bool: not this player's first visit), `ShadowScore` (rejected-remote counter, flushed ~0.5 s), `Workshop` (Wing Workshop levels as stored, `"<WingSize>,<TopSpeed>,<Glide>"`, e.g. `"4,3,3"`; readers count each up to `WorkshopConfig.Cap(EquippedWingTier)`), `WorkshopFxOff` (the switched-off effect ids, sorted, comma-separated; `""` none).

`workspace.Plots.Plot_<i>` (Model): `OwnerUserId` (0 = free), `OwnerName`. `Plot_<i>.Pedestal_<k>` (Part): `Unlocked` (bool), `PetSpecies` ("" empty), `PetScale`, `PetSize` (SizeTier), `Bay` (studs of clear floor, baked), `ShownTop` (client-local: how high the shown pet reaches over its `PrimaryPart`), `PetMut`, `PetRarity`, `IncomePerSec`, `Pending` (banked Stardust). HubServer writes; PetVisualController and the billboards read. `PetScale` is the size's own scale (up to 7); how big it is drawn follows from the room in the pen (`PetsConfig.PenScales`, 2026-12-23). `Plot_<i>.PenTop` (client-local, PetVisualController): how high over the grass that pen's pets reach with their names; the owner's sign hangs over it.

`ReplicatedStorage` (server): `Left_<bundle key>` (how many of a limited bundle are left, read from the DataStore every 45 s; missing = not known = not for sale).

`workspace` (server): `ServerReady`, `ServerModules`, `PerfServerAvgMs/P95Ms/MaxMs/Top`. LocalPlayer (client-local): `ClientModules`, `PerfClientAvgMs/P95Ms/MaxMs/Top`.

## 6. Save data (`server/Core/ProfileTemplate.luau`, Schema 1, ProfileStore)

See the file (it is the schema). Key rules: `OwnedPets[uid] = { SpeciesId, Rarity, SizeTier, SizeMult, MutMod, Level, AcquiredUnix, Locked, Serial? }` (`Serial` = the number of a limited pet); `Bundles[key]` = a bundle bought (its number for a limited one, else 1); `PlotSlots` = dense array 1..10 of `{ PetUid ("" empty), PendingStardust, LastTickUnix }` (ProfileManager enforces it on load); `RollHistory` ring buffer cap 50 (`EventsConfig.RollHistoryCap`); `Receipts` + `ReceiptOrder` FIFO cap 100; map keys that are numbers are stored as strings (`ClaimedMilestones["3"]`) so DataStore JSON never turns them into arrays. Load outcomes Ready / Locked / Failed are distinct; a Failed load never writes defaults over saved data; Studio uses an isolated store/mock (`ProfileStore.Mock` or a `_Studio` store name).

Snapshot keys sent to the client (`ProfileManager` `SNAPSHOT_KEYS`; `PushSnapshot` drops any other key): `Snowflakes, FrostGift, FrostBought, GodLuck, Stardust, WingPower, WingTier, EquippedWingTier, MultiPetTier, BagCapacity, MaxPedestals, OwnedPets, EquippedPets, UnlockedIndexIds, IndexBest, ClaimedIndexRewards, AutoDeleteRarities, AutoDeleteUnlocked, PlotSlots, PityCounter, RollHistory, ClaimedMilestones, BestZone, BestDistance, Levels, OverdriveCharge, OverdriveRemaining, FtueStep, TutorialDone, DailyStreak, LastDailyClaimUnix, DailyLuckExpiresUnix, IslandChestClaims, PotionLuckExpiresUnix, RestedSeconds, Settings, Trails, SaveAllCredits, TrainBoostExpiresUnix, MoneyBoostExpiresUnix, Bundles, Workshop, WorkshopFxOff, WingPowerLifetime, Offline`. `Offline` is no save field but what the bonus for time away would pay now (section 7, OfflineServer); it rides along with every snapshot while something is banked.

Wing Workshop fields (2026-12-19, `docs/superpowers/specs/2026-12-19-wing-workshop-design.md`): `WingPower` is a balance the Workshop spends (`ProfileManager.SpendWingPower`). `WingPowerLifetime` counts all Wing Power ever earned and is never spent; the Wing Power luck bonus reads it, so spending never lowers luck, and a load sets it to at least the balance (an old save starts it at its balance). `Workshop = { WingSize, TopSpeed, Glide }`: levels bought, whole numbers 0..12 after a load (a level over the equipped tier's cap stays saved; every reader counts it up to `WorkshopConfig.Cap`). `WorkshopFxOff = { [effectId] = true }`: the unlocked effects the player switched off.

`SaveAllCredits` (whole number, 0 by default, never negative after a load): Save All 3 purchases that found no rescue to apply to. Each one makes one later landing save all three pets (section 13).

## 7. Server-internal APIs (frozen names; implement exactly)

**ProfileManager (S1):** `MaxPedestals(player): number` (saved + VIP bonus, cap 10; the `MaxPedestals` attribute and snapshot carry this value), `GetData(player): table?` (live Data, mutate in place), `WaitForData(player, timeout): table?`, `Runtime(player): table` (unsaved per-session state), `AddStardust(player, n, txType, sku?): number`, `SpendStardust(player, n, txType, sku): boolean`, `AddWingPower(player, n, sku?): number` (adds to the balance and to `WingPowerLifetime`), `SpendWingPower(player, n, sku): boolean` (the balance only; the same refusals as `SpendStardust`: not a number, NaN, infinite, negative or over the balance), `SyncAttributes(player)`, `PushSnapshot(player, keys: {string}?)` (nil = full), `RecomputeLuck(player): number` (sets EffectiveLuck from all parts via `LuckMath.EffectiveLuck`), `SaveNow(player): boolean`, `Loaded: Signal(player, data)`, `Releasing: Signal(player, data)`.

**RemoteValidator (S1):** `Bind(remoteName, handler(player, ...))` for RemoteEvents (does steps 1-3 + shadow scoring from a per-remote schema table inside RemoteValidator; handlers do steps 4-5), `BindFunction(remoteName, handler(player, ...) -> any)`, `Validate(player, remoteName, args: {any}): (boolean, string?)`, `Reject(player, remoteName, reason)` (shadow score).

**HubServer (S1):** `RefreshPedestals(player)` (re-sync plot pedestal unlocks after VIP changes), `RegisterAction(name, handler(player, payload) -> (ok: boolean, info: table?))` (S2 registers `ReturnToHub`; S1 the rest), `AwardBreakthroughs(player, reachedZoneId): table?` (claims every unclaimed `ClaimedMilestones` <= reachedZoneId, applies `ZonesConfig.Breakthrough`, awards badges with BadgeId ~= 0, returns the highest new reward table or nil), `GetPlotIndex(player): number?`, `AttachWing(player)`, `RaiseLevel(player, ladderKey)` (one Sky Tree level and all that follows from it, without a price: `UpgradeSkyTree` after its payment and the time away use it), `Rates(player)` (what the pen earns and the training pays a second, without boosts).

**OfflineServer (2026-12-23):** the bonus for time away, `EventsConfig.Rested`. `ProfileManager` banks the seconds once per load from its own `LastLogoutUnix` (at most `CapSeconds`): `RestedSeconds` waits for a pet in the pen, `AwaySeconds` is what the training and the tree still owe. `Offer(player)` = what a claim would pay now (the snapshot key `Offline`): `{ Seconds, Money, NoPet, MoneySeconds, Power, Growth, Grown, FundBefore, Fund, Next?, NextLevel, Cost, Times, Away, Afk }` (`Away` = seconds of this visit's absence, 0 once claimed; `Afk` = seconds stood still); `Claim(player)` pays it (HubAction `ClaimRestedBonus`); `Double(player): { string }` (the `DoubleOffline` receipt calls it: a claim of the last ten minutes is paid once more, else the next one counts twice; returns the snapshot keys it changed); `Tick(player, busy)` (HubServer's tick: standing still in the lobby for `AfkSeconds` counts as time away for the training and the tree). Saved: `AwaySeconds`, `TreeFund` (what waters the next node; never more than its price), `OfflineDoubles`.

**FrostServer (2026-12-24):** Frostfall's pay, gift and shop, `EventsConfig.Frost` (docs/FROSTFALL.md). `Land(player, stamped, pickups): number` = Snowflakes for a landed flight that began (`stamped`) or ends during a visit, in the reveal's rewards as `Snowflakes`; the actions `FrostGift` and `FrostBuy`. Boreas himself is `EventServer`'s sky event `"Frost"`, started by the clock (`EventsConfig.FrostState`); it also keeps the stand `FrostStall` out of the world while no season runs. The Olympus Potion is the save field and player attribute `GodLuck` (0/1): `PetGachaServer.OfferLanding` rolls one candidate from `LuckMath.GodTable`, marks its slot `God = true`, and clears the field when a pet is saved. Rules checked by `tools/gates/frostfall.luau`.

**PetGachaServer (S1):** `RollLanding(player, zoneId, extraLuck: number, guaranteedMinTier: number?): ({RolledPet}, {string})` (MultiPetTier pets, pity, size, mutation, auto-delete, bag cap, RollHistory, index), `GetRates(player, key): table` (key `Zone<n>`; no eggs since Day 2), `GrantPet(player, speciesId, sizeTier?, mutMod?, paid?): RolledPet?` (daily day-7 pet, the bundles' pets; respects bag cap, unlocks index; `paid` = bought with Robux, saved into a full bag too: `true`, or a limited pet's number, which also locks it). Rescue offers (section 13): `OfferLanding(player, zoneId, extraLuck, runId, starterId?, forced?): maskedOffer?`, `Choose(player, payload): (boolean, table?)`, `ResolveOffer(player, how?)` (the fallback), `SaveAll(player): "Saved" \| "CalledBack" \| nil`, `SaveAllPrompted(player)`, `Resolved: Signal(player, resultMessage)`, and the pure rules `MaxPicks`, `NewOffer`, `MaskOffer`, `CleanPicks`, `TopPicks` that gate0 runs.

**FlightServer (S2):** `GetRun(player): table?`, `IsFlying(player): boolean`, `EndRun(player, reason)`. Owns ActiveState transitions Hub -> Flying -> Landing -> Hub (no server-side "Launching").

**EventServer (S1, Wave 3):** `GetState(): table`, `LuckFor(player, zoneId): (luckAdd: number, stardustMult: number)` — `zoneId == 0`: (active Major event `LuckAdd` or 0, 1), used by `RecomputeLuck`; `zoneId >= 1`: (`Surge.LuckAdd` if that zone is the active Surge zone else 0, `Surge.StardustMult` if so else 1), used by FlightServer at landing (added to RollLanding's extra luck / multiplied into Stardust) — the two never double count. `ActiveMajor(): string?`, `StartMajor(id?: string, seconds?: number)` (used by the Server Sky Event product).

**MonetizationServer (S1):** `HasPass(player, key): boolean` (bought, inside the 2x Bundle, or lent by the timed 2x Money), `OwnsPass(player, key)` (the same without the timed 2x Money: time away pays by it), `PassUnknown(player, key)` (a pass with an Id that Roblox has not answered for yet: nothing that holds it is sold, and the claim for time away waits), `PassPerk(player, key, field): number?`. Limited stock (`ShopConfig.Bundles[key].Stock`): DataStore `Constellation_Limited_v1`, one key a bundle, `{ Sold, By = { [PurchaseId] = number } }`; only a paid receipt raises it, a receipt that comes again finds its number, and a receipt whose number cannot be written asks again for 18 minutes, then, or once its player has left, it is left to Roblox to send again at his next join. A receipt waits for the save (it can be there first). A second receipt of the same bundle (only a cheat tool can open that window) pays its cash and training time alone. Studio, on `ServerStorage`: `TestReceipt = "<ProductKey>:<PurchaseId>"` runs the real receipt path for the first player (answer in `TestReceiptResult`), `TestGrantAllPasses = true`, `TestStockLeft = n` plays n left (Studio never touches the DataStore: unset = a full stock, and a test receipt lowers it).

**SaluteServer (S1, Wave 3):** `IsBuffed(player): boolean`.

**AnalyticsManager (Wave 0 stub, S6 from Wave 3):** `LogFunnel(player, stepName)`, `LogSource(player, currency, amount, balance, txType, sku?)`, `LogSink(...)`, `LogCustom(player, name, value?)`.

## 8. Client APIs

**ClientState** (`client/ClientState.luau`): `Profile` (merged snapshot), `Run`, `FlightState`, `Settings`, `WorldEvent` (the last `WorldEventUpdate`; a joining player's comes before the modules listen, so they read it when they start), `Signals.*` (see file: ProfileChanged, FlightStateChanged, LaunchResolved, RunStarted, PickupCollected, CloudHit, ZoneEntered, StaminaLow, RunEnded, RevealStarted, RevealFinished, Sfx, Toast, OpenScreen, HubActionResult, WorldEvent, Saluted, SettingsChanged, CameraShake, FovPunch), `PlaySfx(key, opts)`, `Toast(kind, data)`, `SetFlightState(state)`.

**LaunchUI** (S5, `client/UI/LaunchUI.luau`; driven by FlightClient S2). REF-174 power card + the launch bar (reworked 2026-12-22):
```lua
local LaunchUI = require(PlayerScripts.UI.LaunchUI)
LaunchUI.Mount(playerGui)                 -- creates ScreenGui "LaunchUI" once
LaunchUI.SetPhase(phase)                  -- "Hidden" | "Aim" (power card, LAUNCH button and the bar, running)
LaunchUI.SetPower(pct)                    -- 0.10..1.00 (also moves the slider thumb)
LaunchUI.SetDestination(zoneId, distanceS)-- "Lands in: <SECTION>" tinted with ZonesConfig accent
LaunchUI.SetMarker(t)                     -- 0 = bottom .. 1 = top of the bar (only the picture bends: the marker stands at t ^ 1.7)
LaunchUI.ShowResult(timing, signedOffset, streak) -- plays the hit after SetPhase("Hidden"): a short freeze, bits fly off the marker, the tube flashes white from the top down, the word under it; all gone after 0.92 s
LaunchUI.PowerChanged  -- Signal(pct) user dragged the slider
LaunchUI.LaunchPressed -- Signal() LAUNCH button, or a click or tap off the buttons and the card
LaunchUI.Cancelled     -- Signal() X button
```
`LaunchUI.BandAt(t) -> (name, index, timing)`: band edges on t (0 bottom .. 1 top) Red < 0.34, Orange < 0.68, Yellow < 0.78, Lime < 0.88, Green otherwise. Added after Wave 1 (S5): `ScreenManager.IsOpen(): boolean`, `HUDController.GetChrome()`, `HUDController.SetMode(mode)`, `HUDController.GetCurrencyRows()`; client-set LocalPlayer attributes `UIModalOpen` (bool) and `HudFlightAreaPct` (number, flight HUD share of the screen, gate <= 12). Toast payloads read `data.Text`, then `data.Reason`, then a per-kind default.
Timing bar bands bottom -> top: Red, Orange, Yellow, Lime, Green (`UITheme.Colors.Timing`). The marker rises bottom -> top in 0.5 s then falls back (1.0 s cycle). Result: marker in Green -> "Perfect" (x1.15), Lime/Yellow -> "Good" (x1.0), Orange/Red -> "Miss" (x0.8). Signed offset < 0 while rising (TOO EARLY), > 0 while falling (TOO LATE).

**PetVisualController** (S4): `BuildPetModel(speciesId, scale, mutMod): Model` (clone of `Assets.Pets.<SpeciesId>` or procedural fallback; PrimaryPart "Root", bottom-centre pivot, faces -Z), `SpawnRevealPets(rolledPets, landingCFrame): {Model}`, `PlayRarityVFX(model, rarity)`, `PlayRevealBurst(position, rarity)`, `BuildWingModel(tier): Model` (clone of `Assets.Wings.<WingId>` or procedural fallback), `CreateViewportPreview(viewportFrame, speciesId, scale?, mutMod?)` and `CreateWingPreview(viewportFrame, tier)` (fill a ViewportFrame with a lit, framed, slowly turning model: `Ambient` (220,220,230), neutral `LightColor`, camera fitted to the bounding box; returns a cleanup function), followers for every player from their `EquippedPet*` attributes, pedestal pets from plot attributes. UI (S5) uses the preview functions through `ctx.Get("PetVisualController")` (nil-safe: show a coloured placeholder tile).

**CameraController** (S2): listens `Signals.FovPunch`, `Signals.CameraShake`; `SetMode("Default"|"Flight"|"Cutscene")`; honours `Settings.ReducedMotion` (no shake/roll/FOV change).

**AudioController** (S6): listens `Signals.Sfx(key, opts)`; keys in `Shared/AudioConfig.luau`; sets `UITheme.sfx`. Nothing turns the music down (owner, 2026-12-22): no ducking, a limiter on the effects only (its own "Effects" group), one track crosses into the next (`From` and `Till` cut a quiet start and end), up to 12 voices per key, and every sound rings out or fades for half a second. Loops go past that limiter. Quiet passages in a piece of music are lifted by a leveller, so it never seems to dim.

**Cinematics** (Day 12, `client/Cinematics.luau`, scenes in `client/Cine/Scenes.luau`, UI in `client/UI/CineUI.luau`): one queue for every hub cutscene. `Request(kind, data, { Toast?, Ttl? }) -> boolean`, `Offer(action, info, toastText) -> boolean` (HUDController.onHubResult hands every successful HubAction here; true = a scene took it and the toast is skipped), `IsPlaying()`, `Skip()`, `Abort()`, `Finished` Signal(kind). Kinds: `Wings { Tier }` (BuyWing), `Merge { Uid, SpeciesId, SizeTier, MutMod }` (MergePets), `Index { ZoneId, Reward, Stardust }` (ClaimIndexReward), `Unbox { Skin = "Gift"|"Grand", Title, Pets, Tiles }` (a playtime pet gift, the day 7 grand reward), `Pop { Title, Icon, Tiles }` (other gifts, daily days, chests: UI only, no camera). Plays only in the hub, alive and on the floor; at most 3 waiting (20 s each); the same kind again within 25 s plays its short form. LocalPlayer attribute `CineState` = the kind playing or "". Reads/writes: `State.CineBusy` (FlightClient holds the launch pad card), `State.CineWings` (WingMotion's wing mode during a scene), `CutsceneClient.SetHud(on)`, `RevealStage.Open(tier, reduced)` (the stage without the fall). Studio seams: LocalPlayer `QACine` (JSON `{Kind, Data}`, or "skip" / "abort"), `QA_CineHold` (seconds to hold the end), `QACineMarks` (beat marks of the last run), `QACineFresh` (no short form); `python tools/cine_clip.py <tag> [case ...]` films them.

**FXKit** (Day 12 additions, `client/Flight/FXKit.luau`): `Global` (one budget, 900 a second and 300 at once, for the corridor, scenes and hub), `DeviceScale` (0.7 on touch-only devices), `SetState(State)`, `calm()` (Reduced Motion or Fewer Effects), `kick(strength, seconds, color)` (bloom and colour lift, once per 0.5 s), `pulse(pos, color, range, seconds)` (2 pooled lights), `pillar(cf, color, length, width, seconds)` (one pooled beam), `recipe.impact / ring / cubes / confetti / stars / embers / smoke / twinkles`, `layers(...)`, Spec `grid`, `inward`, `book = "pick"`. `State.Boost` = os.clock() of the last ring (speed lines and wing trails read it for 0.6 s). `CorridorVFXClient.LaunchFlash(hitStop, timing)`.

**Impact** (Day 12, `client/UI/Impact.luau`): `Hit(power 0..1, color?)` = `Signals.CameraShake` (0.35 + 1.25 power) + a `FovPunch` 3 to 9 degrees in + radial speed lines from the screen edges, at most once per 0.25 s; `Lines(power, color?)` = the lines alone. ScreenGui `ImpactFX` (DisplayOrder 51, over the reveal and scene flashes). Callers: `RevealUI.ShowPet` (by rarity Tier), `RevealUI.ShowMilestone` (1), `CineUI.Pop` (0.55), `HUDController.onHubResult` (BuyLevel and ClaimRestedBonus 0.5, ActivateOverdrive 0.8), Cinematics `st.shake(m)` adds `Lines` when m >= 0.9. Reduced Motion turns all of it off.

## 9. Assets (`ReplicatedStorage.Assets`, inserted by the coordinator from `assets/models/manifest.json`)

`Assets.Pets.<SpeciesId>`, `Assets.Wings.<WingId>` (attribute `AttachCFrame` relative to UpperTorso/Torso), `Assets.CorridorProps.StarRing`, `.StormCloud`, `.Pickup_<PickupKey>` (GoldenFeather, PrismStar, SparkOrb, SolarCell, Moonstone, FallenStar), `.ArchGate_<zoneId>`, `Assets.Props.<Name>` (LaunchPad, Pedestal, Shrine, WingShopArch, DailyChest). Every model: PrimaryPart "Root", SmoothPlastic, faces -Z, grounded = bottom-centre pivot, mid-air = geometric centre. Code must fall back to a primitive placeholder when an asset is missing (assets arrive in later waves).

## 10. Workspace (built in Edit by `ServerStorage.WorldBuilder`, S3)

`workspace.HubIsland` (Day 19 layout: Floor 307.2x4x188.3 at (0,0,-15.85), SpawnLocation (0,2,-26) facing -Z, LaunchPad (0,2,-75), WingShop (42,2,-84.5) and DailyChest (-42,2,-84.5) in `WorldConfig.StationCFrame(name)` (turned `StationTurn` degrees toward the middle); the 8 plots on a half ring round the pad, each facing it: `WorldConfig.PenRing = { Radius, Pitch }`, docs/HUB_SPATIAL_BLUEPRINT.md section 4c. Training (2026-12-21): `WorldConfig.Train` = plot-local Rig, Spot, Ring, Climb, Cam, Look, Upgrade (where the station's Upgrade prompt hangs, part `TrainPrompt`), UpgradeReach (its `MaxActivationDistance`, 5), PadFront and Stages (the Workshop's three looks: `Look`, `At` = the upgrades that show it, `Pad`, `Bar`, `Aim`); `WorldConfig.AtTrainStation(i, pos)` = XZ within `Hub.StationRadius` x 0.95 of `TrainSpot(i)`, where the Workshop's upgrade beat may start; since 2026-12-21 no signs, boards or plot numbers (owner): `Banner` is an invisible part whose `Sign` floats the owner's face, name and `$N/s`; `Plot_<i>.TrainRig` holds the props `Workshop`, `WorkshopHalfway` and `WorkshopMaxed` (one shown, each with a `<Look>Glow` part, the bar) and `TrainPad`; what follows about the pinwheel is the Day 15-17 build), `workspace.Plots.Plot_<1..8>` (Base 44x2x44, Pedestal_<1..10> with Attachment `PetSocket` on top, Banner; Day 15: Flap Training inside the pen by the gate (`WorldConfig.Train` = plot-local Rig, Spot, Turn, Ring, Hub, Cam, Look, Sign, SignWidth; `TrainSpot(i)`, `TrainRig(i)`, `TrainShot(i)`): Model `TrainRig` (pedestal, pole, Model `TrainHead` = hub, four blades with attribute Blade 1/2, cap; WorldPivot = the hub, spun about its Z and coloured from the plot attribute `TrainLevel` by every TrainingClient), Model `TrainRing` (12 neon dashes round the spot: the owner's client sends Train On when its player steps in), `TrainRoot` (BillboardGui Sign, Station "Train": the owner's "+N / FLAP") and the sign on the front fence (`TrainSignFace` with SurfaceGui Sign, Station "TrainBoard", and Prompt Station "TrainUpgrade" under Attachment `PromptAt`, built off and enabled by the owner's TrainingClient only, `MaxActivationDistance` = `Train.SignReach`; it opens the Wing Workshop)), `workspace.SkyCorridor` (SectionGates/Gate_<z>, FloatingDecor/*, StormClouds/<SpawnPlan cloud Id>), `workspace.GroundBiomes.Biome_<z>` (Y = -40, width 160, Attachment `LandingTarget`). Coordinates: `Config/WorldConfig.luau`, `Shared/CorridorMath.luau`, `Config/ZonesConfig.luau`. Entry point: `WorldBuilder/Build.luau` returns `{ Build = function(opts): string }` (idempotent: deletes and rebuilds only the objects it owns, returns a report).

## 11. Flight run lifecycle

1. Hub: player within 18 studs of the LaunchPad -> FlightClient shows LaunchUI "Aim" (FlightState "Aiming").
2. The bar's marker runs up and down while he aims (1.0 s a round). LAUNCH -> timing result -> FlightState "Launching"; the bar plays its hit (`HIT_MOMENT`, 0.30 to 0.46 s, 0.15 s with Reduced Motion), then `LaunchRequest(power, timing)` and `Cine/TakeoffFilm`.
3. Server: ActiveState must be "Hub", pad distance <= 18, cooldown; `LuckMath.FlightBudget(wingTier, powerPct, timing, workshop, speedPct) -> (maxSpeed, baseMaxS, staminaSeconds, glideSeconds)` with wingTier = EquippedWingTier, powerPct clamped to 0.10..1, workshop = the saved `Workshop` levels (each counted up to `WorkshopConfig.Cap(wingTier)`) and speedPct = the pet, milestone and salute speed bonuses: `maxSpeed = min(wing.Speed * (1 + (speedPct + TopSpeed %) / 100), WingsConfig.MAX_SPEED * 1.25)`, `staminaSeconds = wing.StaminaSeconds * powerPct * TIMING_MULT[timing] * (1 + WingSize % / 100)`, `glideSeconds` = the Glide level's glide-out, `baseMaxS = min(maxSpeed * (staminaSeconds + glideSeconds * LuckMath.GLIDE_PACE), ZonesConfig.CORRIDOR_LENGTH)` (GLIDE_PACE 0.7). Wing Power itself no longer lengthens the flight (since the Wing Workshop, 2026-12-19, it buys the levels). Hard cap: `hardMaxS = min(baseMaxS * LuckMath.HARD_MAX_MULT, ZonesConfig.CORRIDOR_LENGTH)` (HARD_MAX_MULT 1.2 since Day 11). New runId (GUID) + pickupSeed; ActiveState "Flying"; `LaunchConfirmed` (8 arguments, section 2).
4. Client flies `s` forward at maxSpeed, steering (ox, oy) with MoveDirection inside `CorridorMath.softClampOffsets`; spawns `SpawnPlan.Build(seed)` rings/pickups + static clouds; swept-sphere hits -> `PickupClaim` (rings add `LuckMath.STAR_RING_STAMINA_SECONDS` stamina client-side at once; clouds -15% stamina); telemetry at 10 Hz. Fast wings help (2026-12-22, by the run's own MaxSpeed, on both sides): everything is drawn at least 2.5 s ahead, from 250 studs/s rings swing in to him (`SpawnPlan.Swing`, up to 14 studs, in `SpawnPlan.HitRadius(item, speed)`), and from `SpawnPlan.WIND_SPEED` (280) his wind blows the storm clouds in his way apart (`CorridorVFXClient.ShatterCloud(item, harmless, speed)`): no hit, no stamina lost.
5. Server PickupClaim: id in plan, unclaimed, `item.S <= maxSpeed * elapsed * 1.15 + 35`; ring -> `CurrentMaxS = min(CurrentMaxS + maxSpeed * LuckMath.STAR_RING_STAMINA_SECONDS, hardMaxS)` (0.4 s since Day 11); pickups -> run Stardust / run luck.
6. Stamina 0 -> `FlightEnded(runId, s, "Landed")` -> 1.5 s dive to `CorridorMath.landingPoint(s, ox)`. Server: `finalS = clamp(claimedS, 0, min(CurrentMaxS, maxSpeed * elapsed * 1.15 + 35))`, zone, Stardust/WingPower rewards, `PetGachaServer.RollLanding` (if loaded), `HubServer.AwardBreakthroughs`, Overdrive charge, `PetDropReveal`; ActiveState "Landing" (Overdrive countdown paused).
7. Client reveal (0.8 / 3 / 5 / 7.5 s by top rarity; SKIP only if species already in index) -> `HubAction("ReturnToHub")` -> server teleports to `WorldConfig.ReturnPoint`, ActiveState "Hub". Server auto-returns after the longest reveal + 4 s if the client never asks.

With `PetsConfig.RescueOffer` on, steps 6 and 7 change as section 13 says: the landing rolls an offer instead of saving pets, the player rescues some (`HubAction("ChooseRescue")`), and the auto-return counts from the result.

## 11b. Wave 1 additions (frozen 2026-12-06 23:30)

**Flight rewards (FlightServer, S2), computed once at landing:** `zone = ZonesConfig.Get(ZonesConfig.ZoneAt(finalS))`; `Stardust = floor(finalS * zone.StardustPerStud * stardustMult)` where `stardustMult` = `EventServer.LuckFor(player, zoneId)` 2nd return (nil-safe 1) x 2 with the `DoubleStardust` pass; `WingPower = floor(finalS * zone.WingPowerPerStud * WingsConfig.List[EquippedWingTier].WingPowerMult * (EventsConfig.Overdrive.WingPowerMult if OverdriveRemaining > 0) * (2 with DoubleWingPower) * (1 + equipped pet WingPowerPct/100))`. Pickup Stardust is paid at once on a valid `PickupClaim` (`AddStardust(player, Amount, "Gameplay", "Pickup_<Id>")`); pickup `RunLuck` adds to the run's extra luck passed to `RollLanding`. Overdrive charge `+EventsConfig.Overdrive.PerFlight` per landing (cap 100). `TotalFlights += 1`, `BestDistance = max`. Funnel `FirstTimingLaunch` on the first confirmed launch. Server-written Player attributes for tests and HUD: `LastRunFinalS`, `LastRunZone`, `LastRunPickups`, `LastRunStardust`, `LastRunWingPower`, `RunsCompleted` (session count).

**AutoTest hook (FlightClient, S2):** when the LocalPlayer attribute `AutoTest` (server-set string `"<powerPct>:<Perfect|Good|Miss>"`, e.g. `"1:Perfect"`) appears while the character is on the LaunchPad, FlightClient runs the whole launch path without input (it presses by itself when the marker is in the given band), auto-steers toward the next reachable ring/pickup, lands, auto-continues the reveal after its minimum time, sends `ReturnToHub`, then clears nothing on the server (the coordinator clears `AutoTest`). Client-local LocalPlayer attributes: `AutoTestState` ("Idle"|"Launching"|"Flying"|"Landing"|"Done"|"Failed:<why>"), `AutoTestPickups`, `AutoTestFinalS`.

**RevealUI** (S5, `client/UI/RevealUI.luau`; driven by CutsceneClient S2):
```lua
RevealUI.Mount(playerGui)                       -- ScreenGui "RevealUI" once
RevealUI.ShowPet(rolledPet, i, n)               -- rarity banner, name, size/mutation tags, NEW! badge, pop-in
RevealUI.ShowSummary(rewards, breakthroughReward, newIndexIds) -- +Stardust / +Wing Power, BREAKTHROUGH banner, "Tap to continue"
RevealUI.SetSkipVisible(visible)                -- the "Tap anywhere to skip" sign in the bottom letterbox bar (only when every pet is already in the index)
RevealUI.Hide()
RevealUI.SkipPressed      -- Signal()
RevealUI.ContinuePressed  -- Signal() (tap/click/ButtonA anywhere once the summary shows)
```

**UI image ids:** S5 writes PNGs to `assets/ui/*.png` (+ `assets/ui/manifest.json` = `[{ "file", "name", "use" }]`); the coordinator uploads them with `tools/img_upload.py` and writes `src/shared/UI/UIAssetIds.luau` (coordinator-owned, `return { [name] = "rbxassetid://<id>" }`). UI code reads `UIAssetIds[name]` and MUST fall back to procedural styling (gradient + stroke + corner) when the id is missing or the image has not loaded.

**World interaction (S3 builds, S5/S1 use):** every station has a `ProximityPrompt` named `Prompt` with attributes `Station` (`"WingShop"|"Train"|"TrainUpgrade"|"DailyChest"|"Pedestal"|"LaunchPad"|"Index"`) plus `ZoneId` (eggs) or `PlotIndex`/`Slot` (pedestals), `RequiresLineOfSight = false`, `MaxActivationDistance` 12 (TrainUpgrade: `WorldConfig.Train.UpgradeReach`, 8; LaunchPad: no prompt, FlightClient uses distance <= 18). Clients open screens on `ProximityPromptService.PromptTriggered`; server actions still go through `HubAction`. Every station and pedestal has a `BillboardGui` named `Sign` (`MaxDistance` 65, `AlwaysOnTop = false`, `LightInfluence = 0`) holding TextLabels `Title` and `Sub` (FredokaOne, black UIStroke) that S3 creates and S5's `client/UI/WorldBillboards.luau` updates at most 2x/s (pedestal: pet name + `+N/s`; chest: timer; egg: price; shrine: Wing Power/s).

## 12. Luau rules (from the vault gotchas)

`--!strict` where practical; explicit `WaitForChild(name, 10)` timeouts; never `local a, b = cond and f()`; never a trailing `--` comment on a line that is only `end`, `})` or `,`; tag async work with tokens (`runToken`, `cutsceneToken`) so stale `task.delay` callbacks exit; never rely on `GetChildren()` order (use names/tags); `Activated` not `MouseButton1Click`; scripts < 200,000 chars and < 200 locals per function; no `wait()`/`spawn()` (use `task.*`); no `while true` without `task.wait`; no infinite yields.

Day 9, ground reveal: `PetsConfig.RevealPlunge` (seconds, 1.6) is the fall to the landing isle before the reveal; `FlightServer.revealSeconds` adds it to the server's wait, and 0 plays the old mid-air reveal. Client modules: `Pets/LandingGround` (`Show`, `Hide`) and `Pets/GroundReveal` (`New`, `Hide`).

Day 10, wake-up landing: `PetsConfig.RevealStyle` picks the landing: `"Wake"` (default), `"Ground"` (Day 9) or `"Aerial"` (Day 3). `PetsConfig.Wake` has the beat lengths, `Rarities[r].WakeSeconds` the time from stamina 0 to the summary for one pet; `FlightServer.revealSeconds` uses them and also streams in `WorldConfig.WakeSpot(plotIndex)`, the place's frame far behind the hub (origin = where the player lies, -Z = pets and background). `CutsceneClient.BeginFall(landingCF)` starts the fall at stamina 0 without the run's data, `PlayReveal` hands the data over; `FlightClient` aborts it after `REVEAL_WAIT` seconds without data. Modules: `Pets/WakeReveal` (the scene: `New(env)` -> `Step`, `Pose`, `Run`, `QATap`, `CallBack`, `Wipe`, `Stop`), `Pets/WakeSets` (the crash site: `Show`, `Site`, `Step`, `Clear`, `Hide`), `Pets/StormClouds` (the three storm clouds: lightning, swipes, the clear; `Pets/WindJars` until 2026-12-20), `Pets/CutsceneArt` (hands out `Assets.Cutscene.<Name>`: the storm, his hand, the small storm clouds, the films' clouds and props), and since 2026-12-21 `Pets/FallFilm` (the fall as one film), `Pets/FallStage` (its set and light), `Pets/Meteors` (what burns in it) and `Pets/RevealFilm` with `Pets/RevealWorlds/*` (the pet's reveal). `CameraController` shots take `Drive: () -> (CFrame, fov)`, which hands the camera to the caller. `RevealUI`: `Veil(alpha, color?)`, `Lids(open)`, `ShowOdds(pet, seconds, count?)`, `HideOdds(seconds)`, `TapSkips(on)`. `State.WakePose` (`"lie"`, `"shake"`, `"idle"`, nil) steers the wings. Studio seams on the LocalPlayer: `QA_RevealStyle`, `QA_RevealDelay` (seconds until the data comes, 60 or more = never), `QA_RevealHold` (holds the last beat), `QAWakeSet` (shows one place).

Day 9, skies and voxel props: `Flight/SkyMotion.luau` owns everything that moves in the sky. `EventSky` calls `SkyMotion.Start(State, sky)` once and `SkyMotion.SetLook(lookName)` on every sky swap. It sways the skybox, drifts ten `CorridorProps.FlatCumulus` clones 1,200 to 1,700 studs round the camera on the cloudy looks and twinkles on a 2,000 stud dome on the others; Reduced Motion stops the sway and the drift. `Lighting.ConstellationAtmosphere.Haze` is 0 since 2026-12-22 (`WorldBuilder/Lighting`): any haze lays one flat colour over the sky below the horizon and hides the ground painted there; distance fades by `Density`. `PartSpec.Voxel = true` in `WorldBuilder/Util.Part` draws a Ball or Cylinder of 3 studs or more with `CorridorProps.VoxBall` or `VoxDisc` (the corridor sets it, the hub does not). Meshes use `RenderFidelity.Automatic`: `Performance` melts stepped voxel meshes. Studio seams: the LocalPlayer attribute `QARevealAt` (Vector3) starts a staged reveal at that point.

2026-12-21, sky events (skies repainted 2026-12-22, `tools/section_sky.py Solar Storm Eclipse`: sun and black sun stand at (0, 0.466, -1), up the valley): a Major event that begins while the player is there comes in through `Flight/EventArrival.luau` (`Play(id, o)`, called by `EventSky` only; `HIT[id]` = seconds until the event's own sky appears). It changes nothing the server knows, takes no camera and removes everything it made. A player who stands free in the hub gets it as a film: `EventSky` first runs `Cine/EventFilm.luau` through `FlightFilm` (FilmName `SkyEvent`; he flies up and lands on the spot he left; nil = not now) and hands the arrival the film's clock as `o.Clock`. Reduced Motion, Fewer Effects, late joiners and the event's end get the old dip of light. `EventSky` waits while any other film runs (attributes `FilmShot`, `FilmName`) and plays `EventStart` at the hit; the HUD's event banner comes 0.8 s after it. `SkyMotion.Still = true` eases the sky's sway to nothing.

Day 10, motion: `Flight/BodyPose` is the only module that poses a character (`Get`, `Bind`, `Mix`, `Apply`, `Ground`, `Release`); it writes `Transform` in PreSimulation on `Motor6D` joints and on the `AnimationConstraint` joints of upgraded avatars. FlightClient, CutsceneClient and `Flight/BodyMotion` (other players in the air) call it. Client state: `State.Tilt = { Roll, Yaw, Pitch }` in radians, `State.Beat = { f, w, amp }` from WingMotion (`WingMotion.BeatOf(player)` for anybody) and `State.BodyPosed` while the wake-up has the body.

Day 10, pets: legs are `LegFL/FR/HL/HR` with `ShinFL/FR/HL/HR` below, or `LegL` and `LegR`; `tools/art/limb_contract.py` checks the models. `Pets/PetGait` turns the ground a pet covers into steps (`New`, `Stride`, `Speed`, `Pose`, `Step`, `Solve`), `Pets/PenWalk` is the pen schedule every client computes alone, and `WorldConfig.Pen` holds the pen's size. Reveal pets are driven by `PetVisualController.SetRevealPose`, `SetRevealLook`, `RevealWalkTo`, `RevealArrive` and `StepReveal`. Studio-only: `QASteerX`, `QASteerY`, and `PetVisualController.QAGait` for `tools/pet_gait_probe.py`.

## 13. Fly & Save Pets: the rescue offer (2026-12-18; `PetsConfig.RescueOffer = true` since the client landed)

`PetsConfig.RescueOffer = false`: everything above is unchanged (a paid landing rolls and saves its pets, `PetGachaServer.RollLanding`). `true`: a paid landing saves nothing. The server rolls an offer of three pets, shows the client a masked copy, and saves only the pets the player rescues. Constants: `PetsConfig.Rescue = { Slots = 3, Seconds = 43, CallBack = 20 }` (CallBack was 8: the reveal plays inside the window; Seconds was 30 until 2026-12-19, when the after-fall scene's 8.7 s before the jars moved inside it so the pick keeps 30 s, and 39 until 2026-12-20, when the storm clouds' scene made that 12.8 s).

**The offer (server only).** `PetGachaServer.OfferLanding` rolls three candidates with a landing's odds (zone table, luck, event mutation, the profile's `GuaranteedMinTier` and pity) and changes nothing in the save. Pity is read as three rolls of one landing would see it, so a counter at `PityMax` forces one candidate, not all three. The three are shuffled, so the guaranteed or pity pet is not always slot 1. `MaxPicks = clamp(MultiPetTier, 1, 3)`, 3 with the MultiPet pass ("Always Save All 3"), and 3 when `SaveAllCredits > 0` and it would be less (the credit is taken when the offer is settled, in the step that saves the pets). The offer is kept per player with the run's id until the next landing.

**Landing message.** `PetDropReveal(finalS, zoneId, {}, {}, breakthroughReward, rewards, offer)`. The pet lists are empty. `offer` is the masked offer, or absent when the landing has no pets (not a paid landing):

```lua
offer = {
	Phase = "Offer", RunId = "<the run's id>", MaxPicks = 1, -- 1..3
	SaveAllOffered = true, -- false when MaxPicks is 3, in the tutorial, or where paid random items are restricted
	Tutorial = false, Expires = 39, -- seconds left; the clock starts at the landing, before the fall and the crash
	Slots = { { Slot = 1, SpeciesId = "SkyChick", SizeTier = "Normal", Scale = 1, Tier = 3 }, { Slot = 2, ... }, { Slot = 3, ... } },
	Landing = 4, -- the profile's saved Landings count with this one (OfferLanding adds it; MaskOffer stays pure)
}
```

Nothing else is in it before the result: no rarity name, variant, odds, banner or snapshot (gate0 checks the keys and the values). `SpeciesId` (Day 21) and `Tier` (2026-12-19, the honest glow; since 2026-12-20 each storm cloud's lightning and glow show its pet's rarity colour) are the only things the client knows of a pet before it picks. The "1 in N" teaser (`TeaserOneIn`) is gone.

**Pick.** `HubAction("ChooseRescue", { RunId = offer.RunId, Slots = { "2" } })`: 1..`MaxPicks` different slots, as the strings `"1"`, `"2"`, `"3"` (RemoteValidator drops a payload array of numbers before any handler sees it; the handler itself also takes whole numbers, for `HubServer.RunAction`). Accepted only while the run is in its landing and its offer is open. `HubActionResult("ChooseRescue", true, { RunId })`; `false` with `reason = "Bad request"` (anything else in the payload; the offer stays open) or `"Too late"` (no open offer: answered, skipped or timed out already). On an offer that a credit made a Save All, any valid pick saves all three.

**Result.** Sent every time pets of an offer are saved, whatever saved them:

```lua
PetDropReveal({
	Phase = "Result", RunId = "<run id>",
	Saved = { 2 }, -- the slots THIS message saved, ascending
	How = "Pick", -- "Pick" | "Timeout" | "Skip" | "SaveAll" | "CallBack"
	CalledBack = nil, -- true on the second result of a landing (How = "CallBack")
	NewIds = { "CloudPuppy" }, -- species this message added to the index
	Pets = { -- all three, in slot order, now in full
		{ Saved = false, Uid = "", SpeciesId = "SkyChick", Rarity = "Common", SizeTier = "Normal", Scale = 1, MutMod = "None",
			IsNew = false, AutoDeleted = false, BagFull = false, OneIn = 7.6, Chance = 0.131, Guaranteed = false },
		{ Saved = true, Uid = "p12", ... }, { Saved = false, ... },
	},
})
```

`Pets[i].Saved` is true for every pet saved so far. A saved pet has the fields of a `RolledPet` (`Uid == ""` when it was auto-deleted or the bag was full). A pet that ran away has `Uid = ""`, and its `IsNew` says whether the index still lacks it. Only saved pets go through the save rules: pity (per saved pet in slot order: the section's rare rung or better resets it, anything else adds 1, so a pity pet that runs away leaves the counter at `PityMax`), `GuaranteedMinTier` (cleared once a saved pet meets it), the index, `IndexBest`, auto-delete, the bag and its Stardust, `RollHistory`, and the `RareDrop` banner. A saved pet goes to the first free pen space (`PlotSlots`, as `SetPedestals { Uid }` picks it) and stays in the bag when the pen is full; HubServer's tick shows it on the plot within a second.

**Fallbacks: an offer is always settled.** The fallback saves the best `MaxPicks` candidates, by rarity, then by `OneIn`, then the lower slot (`PetGachaServer.TopPicks`):

| Trigger | `How` | What happens next |
|---|---|---|
| `Rescue.Seconds` (68; the fall film plays inside it) after the landing with no pick | `"Timeout"` | the reveal's time, then the automatic return |
| `HubAction("ReturnToHub")` while the offer is open (refused in the first 1.5 s, as before) | `"Skip"` | the result first, then the return at once |
| The character dies or respawns in the landing, or `FlightServer.EndRun` | `"Skip"` | state `Hub` |
| The player leaves (`ProfileManager.Releasing`, before the final save) | none (no message) | the pets are in the final save |

The automatic return no longer starts at the landing. It starts at each result: `1 + revealSeconds(the pets that result saved) + the section card's 2.5 s + 4` seconds, so a call-back gets the same time for its second reveal. A client that never picks and never asks to return is back in the hub at most `Rescue.Seconds + that` seconds after the landing.

**Tutorial.** The first landing of a new profile (the intro flight, or the first paid landing when the intro never ran: `IntroDone == false`) gets `Tutorial = true`, `MaxPicks = 1`, `SaveAllOffered = false` and three staged pets of section 1, all Normal with no variant and `Guaranteed = true`: FlightServer's `STARTER_PET` (Balloon Piglet, a Legendary) and two different Common or Uncommon pets. The pick is saved like a granted pet (no pity, roll history or banner) and `IntroDone` is set in the same step, so the player owns a pet after the pick or after the fallback (which takes the starter). A Save All 3 receipt never applies to a tutorial offer.

**Save All 3.** Developer product `ShopConfig.Products` `SaveAllThree` ("Save All 3", 19 Robux, `Id = 0` until it exists on Creator Hub, `RandomLuck = true`). The client prompts it with `HubAction("PromptPurchase", { Kind = "Product", Key = "SaveAllThree" })`. Its receipt (`MonetizationServer` `GRANTS.SaveAllThree`, once per `PurchaseId`, `PurchaseGranted` only after a confirmed save) does the first of these that applies:

1. The player's offer is open and saves fewer than three: it is settled with all three (`How = "SaveAll"`).
2. The player's last offer is settled, pets ran away, and the purchase was asked for in time: they are saved and a second result is sent (`How = "CallBack"`, `CalledBack = true`, `Saved` = the slots called back). In time means the receipt arrives within `Rescue.CallBack` (66; the reveal plays inside it) seconds of the result, or the `PromptPurchase` for it was accepted while the offer was open or within those seconds; then the receipt may come as late as Roblox's purchase window takes, even after the return to the hub (the client shows that result as a toast). The newest prompt decides, so a later one from the shop is not a call-back.
3. Otherwise `SaveAllCredits += 1`, so a paid receipt always ends in three pets.

**Analytics** (`AnalyticsManager.LogCustom`): `RescueOfferShown`, `RescuePicked` (value = pets picked), `RescueTimeout`, `SaveAllBought` (next to the usual `Purchase_SaveAllThree`), `RescueCalledBack` (value = pets called back). Funnel steps `FirstLandingPetDrop` (the first result) and `FirstPedestalEquip` (the first pet the server puts in the pen).

**Studio seams.** `ServerStorage` attribute `TestRoll = "SpeciesId[:SizeTier[:MutMod]],..."`: with the flag on, the listed pets are the offer's first candidates in that order (no shuffle) and a rescued one is saved for real. `TestReceipt = "SaveAllThree:<id>"` runs the receipt for the first player. `TestGrantAllPasses = true` makes `MaxPicks` 3.

**Client.** `FlightClient` puts the offer on the reveal payload (`Offer`, `OfferAt = os.clock()`) and hands every `Phase = "Result"` message to `CutsceneClient.RescueResult`. The after-fall scene is `Pets/WakeReveal`. Out of stamina, the player sees the film `Pets/FallFilm` (38 s; landings from the 4th on, in a section already seen, get a 13 s cut that a tap skips): three wild sky pets (the offer's species) fly with them, the storm drags the pets off and knocks the player out of the sky, and everybody burns down to the section's plain (`Pets/WakeSets`), where the pets lie in three small storm clouds (`Pets/StormClouds`). Each cloud's lightning and glow show its slot's `Tier` colour (faint at rest, bright under the hover); the clouds' strain is the fuse (`OfferAt + Expires`). A tap picks a cloud and sends `ChooseRescue` (`MaxPicks` 2: two clouds; the pass or a banked Save All: the tapped one is opened, all three are sent); a picked cloud sends itself 0.6 s before the fuse ends, and with no pick the server's timeout result opens its top cloud. The pick is never skipped. Then `Pets/RevealFilm` reveals each saved pet: knocks from inside the cloud that climb one rarity colour at a time and never past the real one, then a world of the pet's tier (`Pets/RevealWorlds/<Tier>`); whole for the first pet of a species, short after that. The wind takes the other clouds, and when `SaveAllOffered` (never in the tutorial) "CALL THEM BACK!" beside them stays for what is left of `Rescue.CallBack` after the result; a `CallBack` result brings them back down beside the player, or as a toast after the return. Then the greeting (money, distance, "NEW BEST!" over `Rewards.PrevBest`) and the tailwind home under a wind wipe: no summary card and no captions. While the `AutoTest` attribute is set the client picks cloud 1 after 2.5 s and its swipes come by themselves. Client seams (Studio): `QARescueResult` (a JSON result, as if from the server), `QARescueTap` (`"<n>"`, `"double:<n>"`, `"hover:<n>"`, `"swipe"`, `"skip"`) and `QA_FakeOut` (true/false forces the fake-out); `tools/save_shots.py` films the beats from them.
