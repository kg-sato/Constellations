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
| `LaunchConfirmed` | `(runId, pickupSeed, maxSpeed, baseMaxS, hardMaxS, staminaSeconds)` |
| `LaunchRejected` | `(reason: string)` |
| `PickupResult` | `(runId, pickupId, ok: boolean, effect: { Kind = "Ring"\|"Stardust"\|"RunLuck", Amount, NewMaxS }?)` |
| `PetDropReveal` | `(finalS, zoneId, rolledPets: { RolledPet }, newIndexIds: { string }, breakthroughReward: table?, rewards: { Stardust, WingPower })` |
| `WorldEventUpdate` | `({ activeEvent: string?, endsAtUnix, surgeZoneId: number?, surgeEndsAtUnix, personalBoost: { Name, LuckAdd, EndsAtUnix }? })` |
| `PlayerSaluted` | `(sourcePlayer: Player, boosted: boolean)` |
| `Notify` | `(kind: string, data: table)` kinds: `ClosestUpgrade`, `Breakthrough`, `RareDrop` (`{ Name, UserId, SpeciesId, Rarity, SizeTier, MutMod, OneIn }`: to everyone for Legendary+ or 1 in `RareDrop.Server`+, to the roller alone from 1 in `RareDrop.Own`; LuckBanner or a toast), `Error`, `Info`, `Reward` |
| `HubActionResult` | `(action, ok, info: table?)` (info.reason on failure) |

`RolledPet = { Uid: string, SpeciesId: string, Rarity: string, SizeTier: "Normal"\|"Giant"\|"Colossal", Scale: number, MutMod: string, IsNew: boolean, AutoDeleted: boolean, BagFull: boolean, Chance: number?, OneIn: number?, Guaranteed: boolean? }` (the last three since Day 9, landing rolls only: the chance of this species, size and mutation together at the roll's luck, `1 / Chance`, and whether pity or a guaranteed drop restricted the roll) — `Uid == ""` means the pet was not stored (auto-deleted or bag full; bag full pays Stardust instead). `MutMod` is a key of `PetsConfig.Mutations`: "None", a sky event mutation (Solar, Storm, Eclipse) or a variant (Golden, Emerald, Ruby, Diamond, Rainbow, Cosmic; Day 13: each carries `Name`, `Tier` 1..6 and `Color`, so UI reads them from config instead of naming ids). `Notify("RareDrop", { Name, UserId, SpeciesId, Rarity })`: the roller's own client holds its toast until its reveal ends. Payload arrays (e.g. `DeletePet.Uids`) are capped at 32 items by RemoteValidator: chunk larger batches. `ProfileManager.Runtime(player)` times (`SaluteBuffUntil`, `PersonalBoostUntil`) are `os.time()` seconds.

### HubAction payloads (all handled by S1 unless noted; every handler returns via `HubActionResult`)

| Action | Payload |
|---|---|
| `RequestSnapshot` | nil (re-send full ProfileSnapshot) |
| `BuyWing` | `{ Tier: number }` (must be WingTier + 1, Stardust >= cost) |
| `EquipWing` | `{ Tier: number }` (<= WingTier) |
| `EquipPet` / `UnequipPet` | `{ Uid: string }` (V1: 1 Active Equip Slot) |
| `EquipBest` | nil (best Role-weighted pet into the equip slot; a pen pet it picks leaves its space) |
| `SetPedestals` | Day 17, manual pen (`Shared/PedestalPlan` rules): `{ Uid }` first free space, `{ Uid, Slot }` that space (its pet goes back to the bag), `{ Slot, Uid = "" }` empties it |
| `CollectSlot` | `{ Slot: number }` ; `CollectAll`: nil |
| `MergePets` | `{ Uids: { string } }` (3 identical Normal -> 1 Giant; 3 Giant -> 1 Colossal) |
| `DeletePet` | `{ Uids: { string } }` (locked/equipped/pedestal pets refused) ; `LockPet`: `{ Uid, Locked: boolean }` |
| `ToggleAutoDelete` | `{ Rarity: string, On: boolean }` (needs AutoDeleteUnlocked) |
| `ClaimDaily` | nil ; `ClaimChest` (anywhere in the hub since Day 11): `{ Chest = "1h"\|"6h"\|"24h" }` ; amounts of both = `EventsConfig.Gift(def, BestZone, attribute PenPerSec)` ; `ClaimRestedBonus`: nil ; `ClaimIndexReward`: `{ ZoneId: number }` ; `ClaimPlaytime` (Day 12, anywhere): `{ Index = 1..#EventsConfig.Playtime }` or `{}` for every ready gift, answers `{ Opened = { { Index, Kind, Stardust? / Pct? / Minutes? / Pet? } } }`; clock = player attribute `GiftStart` (server time), opened list = attribute `GiftsClaimed` ("1,2,5"); kept for the visit only, no saved key |
| `ActivateOverdrive` | nil (charge must be 100) |
| `BuyLevel` | `{ Key = "Training"\|"Income"\|"Luck"\|"Bag"\|"Space" }` (one level, `ShopConfig.Ladders`) |
| `TriggerSalute` | `{ Target: number? }` (UserId; nil = nearest within 25 studs) (SaluteServer) |
| `Train` | `{ On: boolean }` (Flap Training; Day 15: within StationRadius of the player's own `WorldConfig.TrainSpot(plot)`, the server's plot, never the client's) |
| `Flap` | none (Day 19, the Star Climb: one wing beat while training; the payload is not read. The server's clock paces paid flaps at `ShopConfig.Training.FlapRate` a second; answer `{ Gain, Pay, Streak, Lift, Gauge, Mega, Jackpot, Stars }`, or `reason` `"Not training"` / `"Too fast"`. Pay never passes 6 x the AFK rate: `ShopConfig.TrainCeiling()`, checked by gate0) |
| `SetFtueStep` | `{ Step: number }` (monotonic, max +1 per call) |
| `SetSettings` | `{ HudMode?, ReducedMotion?, AutoSkip?, MusicOn? }` |
| `TeleportTo` | `{ Station: "WingShop" \| "Train" }` (hub only, one per 2 s; Day 9; Day 15: "Train" = onto the own training vent; Day 19: "WingShop" = 9 studs in front of `WorldConfig.StationCFrame`) |
| `ReturnToHub` | nil (FlightServer, S2) |
| `PromptPurchase` | `{ Kind = "Pass"\|"Product", Key: string }` (MonetizationServer: policy check, then server-side prompt) |

## 5. Replicated attributes (server-written only; clients read)

`Player` (all initialised on PlayerAdded): `Stardust`, `WingPower`, `WingTier` (1..6, highest owned), `EquippedWingTier`, `MultiPetTier` (1..4), `BagCapacity`, `MaxPedestals` (4..10), `OverdriveCharge` (0..100), `OverdriveRemaining` (s), `EffectiveLuck` (>= 1), `RandomItemsRestricted` (fail-closed true), `PaidTradingAllowed` (fail-closed false), `AssignedPlotIndex` (1..8), `ActiveState` ("Hub"\|"Flying"\|"Landing"; the server launch check is synchronous, so "Launching" exists only in `ClientState.FlightState`), `PityCounter`, `RestedSeconds`, `BestZone` (0..6), `FtueStep`, `DataLoaded` (bool), `PetCount`, `EquippedPetSpecies` (string, "" none), `EquippedPetScale`, `EquippedPetMut`, `SaluteBuffEndsUnix`, `Training` (bool), `VIP` (bool), `ShadowScore` (rejected-remote counter, flushed ~0.5 s).

`workspace.Plots.Plot_<i>` (Model): `OwnerUserId` (0 = free), `OwnerName`. `Plot_<i>.Pedestal_<k>` (Part): `Unlocked` (bool), `PetSpecies` ("" empty), `PetScale`, `PetSize` (SizeTier), `Bay` (studs of clear floor, baked), `ShownTop` (client-local), `PetMut`, `PetRarity`, `IncomePerSec`, `Pending` (banked Stardust). HubServer writes; PetVisualController and the billboards read.

`workspace` (server): `ServerReady`, `ServerModules`, `PerfServerAvgMs/P95Ms/MaxMs/Top`. LocalPlayer (client-local): `ClientModules`, `PerfClientAvgMs/P95Ms/MaxMs/Top`.

## 6. Save data (`server/Core/ProfileTemplate.luau`, Schema 1, ProfileStore)

See the file (it is the schema). Key rules: `OwnedPets[uid] = { SpeciesId, Rarity, SizeTier, SizeMult, MutMod, Level, AcquiredUnix, Locked }`; `PlotSlots` = dense array 1..10 of `{ PetUid ("" empty), PendingStardust, LastTickUnix }` (ProfileManager enforces it on load); `RollHistory` ring buffer cap 50 (`EventsConfig.RollHistoryCap`); `Receipts` + `ReceiptOrder` FIFO cap 100; map keys that are numbers are stored as strings (`ClaimedMilestones["3"]`) so DataStore JSON never turns them into arrays. Load outcomes Ready / Locked / Failed are distinct; a Failed load never writes defaults over saved data; Studio uses an isolated store/mock (`ProfileStore.Mock` or a `_Studio` store name).

Snapshot keys sent to the client: `Stardust, WingPower, WingTier, EquippedWingTier, MultiPetTier, BagCapacity, MaxPedestals, OwnedPets, EquippedPets, UnlockedIndexIds, ClaimedIndexRewards, AutoDeleteRarities, AutoDeleteUnlocked, PlotSlots, PityCounter, RollHistory, ClaimedMilestones, BestZone, BestDistance, UpgradesBought, OverdriveCharge, OverdriveRemaining, FtueStep, TutorialDone, DailyStreak, LastDailyClaimUnix, DailyLuckExpiresUnix, IslandChestClaims, PotionLuckExpiresUnix, RestedSeconds, Settings, Trails`.

## 7. Server-internal APIs (frozen names; implement exactly)

**ProfileManager (S1):** `MaxPedestals(player): number` (saved + VIP bonus, cap 10; the `MaxPedestals` attribute and snapshot carry this value), `GetData(player): table?` (live Data, mutate in place), `WaitForData(player, timeout): table?`, `Runtime(player): table` (unsaved per-session state), `AddStardust(player, n, txType, sku?): number`, `SpendStardust(player, n, txType, sku): boolean`, `AddWingPower(player, n)`, `SyncAttributes(player)`, `PushSnapshot(player, keys: {string}?)` (nil = full), `RecomputeLuck(player): number` (sets EffectiveLuck from all parts via `LuckMath.EffectiveLuck`), `SaveNow(player): boolean`, `Loaded: Signal(player, data)`, `Releasing: Signal(player, data)`.

**RemoteValidator (S1):** `Bind(remoteName, handler(player, ...))` for RemoteEvents (does steps 1-3 + shadow scoring from a per-remote schema table inside RemoteValidator; handlers do steps 4-5), `BindFunction(remoteName, handler(player, ...) -> any)`, `Validate(player, remoteName, args: {any}): (boolean, string?)`, `Reject(player, remoteName, reason)` (shadow score).

**HubServer (S1):** `RefreshPedestals(player)` (re-sync plot pedestal unlocks after VIP changes), `RegisterAction(name, handler(player, payload) -> (ok: boolean, info: table?))` (S2 registers `ReturnToHub`; S1 the rest), `AwardBreakthroughs(player, reachedZoneId): table?` (claims every unclaimed `ClaimedMilestones` <= reachedZoneId, applies `ZonesConfig.Breakthrough`, awards badges with BadgeId ~= 0, returns the highest new reward table or nil), `GetPlotIndex(player): number?`, `AttachWing(player)`.

**PetGachaServer (S1):** `RollLanding(player, zoneId, extraLuck: number, guaranteedMinTier: number?): ({RolledPet}, {string})` (MultiPetTier pets, pity, size, mutation, auto-delete, bag cap, RollHistory, index), `GetRates(player, key): table` (key `Zone<n>`; no eggs since Day 2), `GrantPet(player, speciesId, sizeTier?, mutMod?): RolledPet?` (daily day-7 pet, Starter Bundle; respects bag cap, unlocks index).

**FlightServer (S2):** `GetRun(player): table?`, `IsFlying(player): boolean`, `EndRun(player, reason)`. Owns ActiveState transitions Hub -> Flying -> Landing -> Hub (no server-side "Launching").

**EventServer (S1, Wave 3):** `GetState(): table`, `LuckFor(player, zoneId): (luckAdd: number, stardustMult: number)` — `zoneId == 0`: (active Major event `LuckAdd` or 0, 1), used by `RecomputeLuck`; `zoneId >= 1`: (`Surge.LuckAdd` if that zone is the active Surge zone else 0, `Surge.StardustMult` if so else 1), used by FlightServer at landing (added to RollLanding's extra luck / multiplied into Stardust) — the two never double count. `ActiveMajor(): string?`, `StartMajor(id?: string, seconds?: number)` (used by the Server Sky Event product).

**MonetizationServer (S1):** `HasPass(player, key): boolean`, `PassPerk(player, key, field): number?`.

**SaluteServer (S1, Wave 3):** `IsBuffed(player): boolean`.

**AnalyticsManager (Wave 0 stub, S6 from Wave 3):** `LogFunnel(player, stepName)`, `LogSource(player, currency, amount, balance, txType, sku?)`, `LogSink(...)`, `LogCustom(player, name, value?)`.

## 8. Client APIs

**ClientState** (`client/ClientState.luau`): `Profile` (merged snapshot), `Run`, `FlightState`, `Settings`, `Signals.*` (see file: ProfileChanged, FlightStateChanged, LaunchResolved, RunStarted, PickupCollected, CloudHit, ZoneEntered, StaminaLow, RunEnded, RevealStarted, RevealFinished, Sfx, Duck, Toast, OpenScreen, HubActionResult, WorldEvent, Saluted, SettingsChanged, CameraShake, FovPunch), `PlaySfx(key, opts)`, `Toast(kind, data)`, `SetFlightState(state)`.

**LaunchUI** (S5, `client/UI/LaunchUI.luau`; driven by FlightClient S2). REF-174 power card + REF-175 vertical timing bar:
```lua
local LaunchUI = require(PlayerScripts.UI.LaunchUI)
LaunchUI.Mount(playerGui)                 -- creates ScreenGui "LaunchUI" once
LaunchUI.SetPhase(phase)                  -- "Hidden" | "Aim" (power card + LAUNCH button) | "Timing" (bar visible)
LaunchUI.SetPower(pct)                    -- 0.10..1.00 (also moves the slider thumb)
LaunchUI.SetDestination(zoneId, distanceS)-- "Lands in: <SECTION>" tinted with ZonesConfig accent
LaunchUI.SetMarker(t)                     -- 0 = bottom .. 1 = top of the timing bar
LaunchUI.ShowResult(timing, signedOffset, streak) -- "PERFECT!" | "TOO EARLY!" (offset < 0) | "TOO LATE!" (offset > 0) pop
LaunchUI.PowerChanged  -- Signal(pct) user dragged the slider
LaunchUI.LaunchPressed -- Signal() LAUNCH button / tap during Aim, TAP during Timing
LaunchUI.Cancelled     -- Signal() X button
```
`LaunchUI.BandAt(t) -> (name, index, timing)`: band edges on t (0 bottom .. 1 top) Red < 0.34, Orange < 0.68, Yellow < 0.78, Lime < 0.88, Green otherwise. Added after Wave 1 (S5): `ScreenManager.IsOpen(): boolean`, `HUDController.GetChrome()`, `HUDController.SetMode(mode)`, `HUDController.GetCurrencyRows()`; client-set LocalPlayer attributes `UIModalOpen` (bool) and `HudFlightAreaPct` (number, flight HUD share of the screen, gate <= 12). Toast payloads read `data.Text`, then `data.Reason`, then a per-kind default.
Timing bar bands bottom -> top: Red, Orange, Yellow, Lime, Green (`UITheme.Colors.Timing`). The marker rises bottom -> top in 0.5 s then falls back (1.0 s cycle). Result: marker in Green -> "Perfect" (x1.15), Lime/Yellow -> "Good" (x1.0), Orange/Red -> "Miss" (x0.8). Signed offset < 0 while rising (TOO EARLY), > 0 while falling (TOO LATE).

**PetVisualController** (S4): `BuildPetModel(speciesId, scale, mutMod): Model` (clone of `Assets.Pets.<SpeciesId>` or procedural fallback; PrimaryPart "Root", bottom-centre pivot, faces -Z), `SpawnRevealPets(rolledPets, landingCFrame): {Model}`, `PlayRarityVFX(model, rarity)`, `PlayRevealBurst(position, rarity)`, `BuildWingModel(tier): Model` (clone of `Assets.Wings.<WingId>` or procedural fallback), `CreateViewportPreview(viewportFrame, speciesId, scale?, mutMod?)` and `CreateWingPreview(viewportFrame, tier)` (fill a ViewportFrame with a lit, framed, slowly turning model: `Ambient` (220,220,230), neutral `LightColor`, camera fitted to the bounding box; returns a cleanup function), followers for every player from their `EquippedPet*` attributes, pedestal pets from plot attributes. UI (S5) uses the preview functions through `ctx.Get("PetVisualController")` (nil-safe: show a coloured placeholder tile).

**CameraController** (S2): listens `Signals.FovPunch`, `Signals.CameraShake`; `SetMode("Default"|"Flight"|"Cutscene")`; honours `Settings.ReducedMotion` (no shake/roll/FOV change).

**AudioController** (S6): listens `Signals.Sfx(key, opts)` and `Signals.Duck(on)`; keys in `Shared/AudioConfig.luau`; sets `UITheme.sfx`.

**Cinematics** (Day 12, `client/Cinematics.luau`, scenes in `client/Cine/Scenes.luau`, UI in `client/UI/CineUI.luau`): one queue for every hub cutscene. `Request(kind, data, { Toast?, Ttl? }) -> boolean`, `Offer(action, info, toastText) -> boolean` (HUDController.onHubResult hands every successful HubAction here; true = a scene took it and the toast is skipped), `IsPlaying()`, `Skip()`, `Abort()`, `Finished` Signal(kind). Kinds: `Wings { Tier }` (BuyWing), `Merge { Uid, SpeciesId, SizeTier, MutMod }` (MergePets), `Index { ZoneId, Reward, Stardust }` (ClaimIndexReward), `Unbox { Skin = "Gift"|"Grand", Title, Pets, Tiles }` (a playtime pet gift, the day 7 grand reward), `Pop { Title, Icon, Tiles }` (other gifts, daily days, chests: UI only, no camera). Plays only in the hub, alive and on the floor; at most 3 waiting (20 s each); the same kind again within 25 s plays its short form. LocalPlayer attribute `CineState` = the kind playing or "". Reads/writes: `State.CineBusy` (FlightClient holds the launch pad card), `State.CineWings` (WingMotion's wing mode during a scene), `CutsceneClient.SetHud(on)`, `RevealStage.Open(tier, reduced)` (the stage without the fall). Studio seams: LocalPlayer `QACine` (JSON `{Kind, Data}`, or "skip" / "abort"), `QA_CineHold` (seconds to hold the end), `QACineMarks` (beat marks of the last run), `QACineFresh` (no short form); `python tools/cine_clip.py <tag> [case ...]` films them.

**FXKit** (Day 12 additions, `client/Flight/FXKit.luau`): `Global` (one budget, 900 a second and 300 at once, for the corridor, scenes and hub), `DeviceScale` (0.7 on touch-only devices), `SetState(State)`, `calm()` (Reduced Motion or Fewer Effects), `kick(strength, seconds, color)` (bloom and colour lift, once per 0.5 s), `pulse(pos, color, range, seconds)` (2 pooled lights), `pillar(cf, color, length, width, seconds)` (one pooled beam), `recipe.impact / ring / cubes / confetti / stars / embers / smoke / twinkles`, `layers(...)`, Spec `grid`, `inward`, `book = "pick"`. `State.Boost` = os.clock() of the last ring (speed lines and wing trails read it for 0.6 s). `CorridorVFXClient.LaunchFlash(hitStop, timing)`.

**Impact** (Day 12, `client/UI/Impact.luau`): `Hit(power 0..1, color?)` = `Signals.CameraShake` (0.35 + 1.25 power) + a `FovPunch` 3 to 9 degrees in + radial speed lines from the screen edges, at most once per 0.25 s; `Lines(power, color?)` = the lines alone. ScreenGui `ImpactFX` (DisplayOrder 51, over the reveal and scene flashes). Callers: `RevealUI.ShowPet` (by rarity Tier), `RevealUI.ShowMilestone` (1), `CineUI.Pop` (0.55), `HUDController.onHubResult` (BuyLevel and ClaimRestedBonus 0.5, ActivateOverdrive 0.8), Cinematics `st.shake(m)` adds `Lines` when m >= 0.9. Reduced Motion turns all of it off.

## 9. Assets (`ReplicatedStorage.Assets`, inserted by the coordinator from `assets/models/manifest.json`)

`Assets.Pets.<SpeciesId>`, `Assets.Wings.<WingId>` (attribute `AttachCFrame` relative to UpperTorso/Torso), `Assets.CorridorProps.StarRing`, `.StormCloud`, `.Pickup_<PickupKey>` (GoldenFeather, PrismStar, SparkOrb, SolarCell, Moonstone, FallenStar), `.ArchGate_<zoneId>`, `Assets.Props.<Name>` (LaunchPad, Pedestal, Shrine, WingShopArch, DailyChest). Every model: PrimaryPart "Root", SmoothPlastic, faces -Z, grounded = bottom-centre pivot, mid-air = geometric centre. Code must fall back to a primitive placeholder when an asset is missing (assets arrive in later waves).

## 10. Workspace (built in Edit by `ServerStorage.WorldBuilder`, S3)

`workspace.HubIsland` (Day 19 layout: Floor 307.2x4x188.3 at (0,0,-15.85), SpawnLocation (0,2,-26) facing -Z, LaunchPad (0,2,-75), WingShop (42,2,-84.5) and DailyChest (-42,2,-84.5) in `WorldConfig.StationCFrame(name)` (turned `StationTurn` degrees toward the middle); the 8 plots on a half ring round the pad, each facing it: `WorldConfig.PenRing = { Radius, Pitch }`, docs/HUB_SPATIAL_BLUEPRINT.md section 4c. Day 19 training: `WorldConfig.Train` = plot-local Rig, Spot, Turn, Ring, Climb, Cam, Look, Sign, SignWidth; `Plot_<i>.TrainRig` is the prop `TrainTower` (`TrainTowerFan`, `TrainTowerPrize`, `TrainTowerStar1Glow..5`, `TrainTowerGlow`, `TrainTowerTint`); what follows about the pinwheel is the Day 15-17 build), `workspace.Plots.Plot_<1..8>` (Base 44x2x44, Pedestal_<1..10> with Attachment `PetSocket` on top, Banner; Day 15: Flap Training inside the pen by the gate (`WorldConfig.Train` = plot-local Rig, Spot, Turn, Ring, Hub, Cam, Look, Sign, SignWidth; `TrainSpot(i)`, `TrainRig(i)`, `TrainShot(i)`): Model `TrainRig` (pedestal, pole, Model `TrainHead` = hub, four blades with attribute Blade 1/2, cap; WorldPivot = the hub, spun about its Z and coloured from the plot attribute `TrainLevel` by every TrainingClient), Model `TrainRing` (12 neon dashes round the spot: the owner's client sends Train On when its player steps in), `TrainRoot` (BillboardGui Sign, Station "Train": the owner's "+N / FLAP") and the sign on the front fence (`TrainSignFace` with SurfaceGui Sign, Station "TrainBoard", and Prompt Station "TrainUpgrade" under Attachment `PromptAt`, built off and enabled by the owner's TrainingClient only)), `workspace.SkyCorridor` (SectionGates/Gate_<z>, FloatingDecor/*, StormClouds/<SpawnPlan cloud Id>), `workspace.GroundBiomes.Biome_<z>` (Y = -40, width 160, Attachment `LandingTarget`). Coordinates: `Config/WorldConfig.luau`, `Shared/CorridorMath.luau`, `Config/ZonesConfig.luau`. Entry point: `WorldBuilder/Build.luau` returns `{ Build = function(opts): string }` (idempotent: deletes and rebuilds only the objects it owns, returns a report).

## 11. Flight run lifecycle

1. Hub: player within 18 studs of the LaunchPad -> FlightClient shows LaunchUI "Aim" (FlightState "Aiming").
2. LAUNCH -> "Timing" (1.0 s ping-pong marker). Tap -> timing result -> `LaunchRequest(power, timing)` -> FlightState "Launching" (hit-stop 50-70 ms, FOV 70 -> 66 -> 80+).
3. Server: ActiveState must be "Hub", pad distance <= 18, cooldown; `LuckMath.FlightBudget(EquippedWingTier, power, timing, WingPower, speedPct)` -> `maxSpeed, baseMaxS, staminaSeconds`; `hardMaxS = min(baseMaxS * 1.35, 2700)`; new runId (GUID) + pickupSeed; ActiveState "Flying"; `LaunchConfirmed`.
4. Client flies `s` forward at maxSpeed, steering (ox, oy) with MoveDirection inside `CorridorMath.softClampOffsets`; spawns `SpawnPlan.Build(seed)` rings/pickups + static clouds; swept-sphere hits -> `PickupClaim` (rings add `LuckMath.STAR_RING_STAMINA_SECONDS` stamina client-side at once; clouds -15% stamina); telemetry at 10 Hz.
5. Server PickupClaim: id in plan, unclaimed, `item.S <= maxSpeed * elapsed * 1.15 + 35`; ring -> `CurrentMaxS = min(CurrentMaxS + maxSpeed * 0.6, hardMaxS)`; pickups -> run Stardust / run luck.
6. Stamina 0 -> `FlightEnded(runId, s, "Landed")` -> 1.5 s dive to `CorridorMath.landingPoint(s, ox)`. Server: `finalS = clamp(claimedS, 0, min(CurrentMaxS, maxSpeed * elapsed * 1.15 + 35))`, zone, Stardust/WingPower rewards, `PetGachaServer.RollLanding` (if loaded), `HubServer.AwardBreakthroughs`, Overdrive charge, `PetDropReveal`; ActiveState "Landing" (Overdrive countdown paused).
7. Client reveal (0.8 / 3 / 5 / 7.5 s by top rarity; SKIP only if species already in index) -> `HubAction("ReturnToHub")` -> server teleports to `WorldConfig.ReturnPoint`, ActiveState "Hub". Server auto-returns after the longest reveal + 4 s if the client never asks.

## 11b. Wave 1 additions (frozen 2026-12-06 23:30)

**Flight rewards (FlightServer, S2), computed once at landing:** `zone = ZonesConfig.Get(ZonesConfig.ZoneAt(finalS))`; `Stardust = floor(finalS * zone.StardustPerStud * stardustMult)` where `stardustMult` = `EventServer.LuckFor(player, zoneId)` 2nd return (nil-safe 1) x 2 with the `DoubleStardust` pass; `WingPower = floor(finalS * zone.WingPowerPerStud * WingsConfig.List[EquippedWingTier].WingPowerMult * (EventsConfig.Overdrive.WingPowerMult if OverdriveRemaining > 0) * (2 with DoubleWingPower) * (1 + equipped pet WingPowerPct/100))`. Pickup Stardust is paid at once on a valid `PickupClaim` (`AddStardust(player, Amount, "Gameplay", "Pickup_<Id>")`); pickup `RunLuck` adds to the run's extra luck passed to `RollLanding`. Overdrive charge `+EventsConfig.Overdrive.PerFlight` per landing (cap 100). `TotalFlights += 1`, `BestDistance = max`. Funnel `FirstTimingLaunch` on the first confirmed launch. Server-written Player attributes for tests and HUD: `LastRunFinalS`, `LastRunZone`, `LastRunPickups`, `LastRunStardust`, `LastRunWingPower`, `RunsCompleted` (session count).

**AutoTest hook (FlightClient, S2):** when the LocalPlayer attribute `AutoTest` (server-set string `"<powerPct>:<Perfect|Good|Miss>"`, e.g. `"1:Perfect"`) appears while the character is on the LaunchPad, FlightClient runs the whole launch path without input (LaunchUI phases shown, timing forced to the given result), auto-steers toward the next reachable ring/pickup, lands, auto-continues the reveal after its minimum time, sends `ReturnToHub`, then clears nothing on the server (the coordinator clears `AutoTest`). Client-local LocalPlayer attributes: `AutoTestState` ("Idle"|"Launching"|"Flying"|"Landing"|"Done"|"Failed:<why>"), `AutoTestPickups`, `AutoTestFinalS`.

**RevealUI** (S5, `client/UI/RevealUI.luau`; driven by CutsceneClient S2):
```lua
RevealUI.Mount(playerGui)                       -- ScreenGui "RevealUI" once
RevealUI.ShowPet(rolledPet, i, n)               -- rarity banner, name, size/mutation tags, NEW! badge, pop-in
RevealUI.ShowSummary(rewards, breakthroughReward, newIndexIds) -- +Stardust / +Wing Power, BREAKTHROUGH banner, "Tap to continue"
RevealUI.SetSkipVisible(visible)                -- SKIP pill (only when every pet is already in the index)
RevealUI.Hide()
RevealUI.SkipPressed      -- Signal()
RevealUI.ContinuePressed  -- Signal() (tap/click/ButtonA anywhere once the summary shows)
```

**UI image ids:** S5 writes PNGs to `assets/ui/*.png` (+ `assets/ui/manifest.json` = `[{ "file", "name", "use" }]`); the coordinator uploads them with `tools/img_upload.py` and writes `src/shared/UI/UIAssetIds.luau` (coordinator-owned, `return { [name] = "rbxassetid://<id>" }`). UI code reads `UIAssetIds[name]` and MUST fall back to procedural styling (gradient + stroke + corner) when the id is missing or the image has not loaded.

**World interaction (S3 builds, S5/S1 use):** every station has a `ProximityPrompt` named `Prompt` with attributes `Station` (`"WingShop"|"Train"|"TrainUpgrade"|"DailyChest"|"Pedestal"|"LaunchPad"|"Index"`) plus `ZoneId` (eggs) or `PlotIndex`/`Slot` (pedestals), `RequiresLineOfSight = false`, `MaxActivationDistance` 12 (LaunchPad: no prompt, FlightClient uses distance <= 18). Clients open screens on `ProximityPromptService.PromptTriggered`; server actions still go through `HubAction`. Every station and pedestal has a `BillboardGui` named `Sign` (`MaxDistance` 65, `AlwaysOnTop = false`, `LightInfluence = 0`) holding TextLabels `Title` and `Sub` (FredokaOne, black UIStroke) that S3 creates and S5's `client/UI/WorldBillboards.luau` updates at most 2x/s (pedestal: pet name + `+N/s`; chest: timer; egg: price; shrine: Wing Power/s).

## 12. Luau rules (from the vault gotchas)

`--!strict` where practical; explicit `WaitForChild(name, 10)` timeouts; never `local a, b = cond and f()`; never a trailing `--` comment on a line that is only `end`, `})` or `,`; tag async work with tokens (`runToken`, `cutsceneToken`) so stale `task.delay` callbacks exit; never rely on `GetChildren()` order (use names/tags); `Activated` not `MouseButton1Click`; scripts < 200,000 chars and < 200 locals per function; no `wait()`/`spawn()` (use `task.*`); no `while true` without `task.wait`; no infinite yields.

Day 9, ground reveal: `PetsConfig.RevealPlunge` (seconds, 1.6) is the fall to the landing isle before the reveal; `FlightServer.revealSeconds` adds it to the server's wait, and 0 plays the old mid-air reveal. Client modules: `Pets/LandingGround` (`Show`, `Hide`) and `Pets/GroundReveal` (`New`, `Hide`).

Day 10, wake-up landing: `PetsConfig.RevealStyle` picks the landing: `"Wake"` (default), `"Ground"` (Day 9) or `"Aerial"` (Day 3). `PetsConfig.Wake` has the beat lengths, `Rarities[r].WakeSeconds` the time from stamina 0 to the summary for one pet; `FlightServer.revealSeconds` uses them and also streams in `WorldConfig.WakeSpot(plotIndex)`, the place's frame far behind the hub (origin = where the player lies, -Z = pets and background). `CutsceneClient.BeginFall(landingCF)` starts the fall at stamina 0 without the run's data, `PlayReveal` hands the data over; `FlightClient` aborts it after `REVEAL_WAIT` seconds without data. Modules: `Pets/WakeReveal` (the scene: `New(env)` -> `Step`, `Run`, `Settle`, `Cover`, `Stop`), `Pets/WakeSets` (the six places: `Prepare`, `Show`, `Step`, `Hide`). `CameraController` shots take `Drive: () -> (CFrame, fov)`, which hands the camera to the caller. `RevealUI`: `Veil(alpha, color?)`, `Lids(open)`, `ShowOdds(pet, seconds, count?)`, `HideOdds(seconds)`, `TapSkips(on)`. `State.WakePose` (`"lie"`, `"shake"`, `"idle"`, nil) steers the wings. Studio seams on the LocalPlayer: `QA_RevealStyle`, `QA_RevealDelay` (seconds until the data comes, 60 or more = never), `QA_RevealHold` (holds the last beat), `QAWakeSet` (shows one place).

Day 9, skies and voxel props: `Flight/SkyMotion.luau` owns everything that moves in the sky. `EventSky` calls `SkyMotion.Start(State, sky)` once and `SkyMotion.SetLook(lookName)` on every sky swap. It sways the skybox, drifts ten `CorridorProps.FlatCumulus` clones 1,200 to 1,700 studs round the camera on the cloudy looks and twinkles on a 2,000 stud dome on the others; Reduced Motion stops the sway and the drift. `PartSpec.Voxel = true` in `WorldBuilder/Util.Part` draws a Ball or Cylinder of 3 studs or more with `CorridorProps.VoxBall` or `VoxDisc` (the corridor sets it, the hub does not). Meshes use `RenderFidelity.Automatic`: `Performance` melts stepped voxel meshes. Studio seams: the LocalPlayer attribute `QARevealAt` (Vector3) starts a staged reveal at that point.

Day 10, motion: `Flight/BodyPose` is the only module that poses a character (`Get`, `Bind`, `Mix`, `Apply`, `Ground`, `Release`); it writes `Transform` in PreSimulation on `Motor6D` joints and on the `AnimationConstraint` joints of upgraded avatars. FlightClient, CutsceneClient and `Flight/BodyMotion` (other players in the air) call it. Client state: `State.Tilt = { Roll, Yaw, Pitch }` in radians, `State.Beat = { f, w, amp }` from WingMotion (`WingMotion.BeatOf(player)` for anybody) and `State.BodyPosed` while the wake-up has the body.

Day 10, pets: legs are `LegFL/FR/HL/HR` with `ShinFL/FR/HL/HR` below, or `LegL` and `LegR`; `tools/art/limb_contract.py` checks the models. `Pets/PetGait` turns the ground a pet covers into steps (`New`, `Stride`, `Speed`, `Pose`, `Step`, `Solve`), `Pets/PenWalk` is the pen schedule every client computes alone, and `WorldConfig.Pen` holds the pen's size. Reveal pets are driven by `PetVisualController.SetRevealPose`, `SetRevealLook`, `RevealWalkTo`, `RevealArrive` and `StepReveal`. Studio-only: `QASteerX`, `QASteerY`, and `PetVisualController.QAGait` for `tools/pet_gait_probe.py`.
