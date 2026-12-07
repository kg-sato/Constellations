# Constellation — V1 Engineering, Map Layout & Cutscene Spec

| Spec Field | Details |
| :--- | :--- |
| **Project** | Constellation |
| **Document Scope** | Studio Explorer, Exact Coordinates, Classic Stud vs. Low-Poly Art Rules, Luau Flight Math, 3-Tier Cutscenes & Anti-Cheat |
| **Target** | Roblox Studio — PC & Mobile 60 FPS (`StreamingEnabled = true`) |
| **Date** | 2026-12-06 |

---

## 1. Roblox Studio Explorer Architecture

```text
ReplicatedStorage/
  Config/
    ZonesConfig.luau        -- 6 V1 sections (0..2,700), biome bounds, rarity weights, rewards
    WingsConfig.luau        -- 6 Buyable Wing tiers (speed, stamina, Stardust cost)
    PetsConfig.luau         -- 24 V1 pets, SizeMult weights (1x/1.75x/2.5x), 4 V1 stats
    EventsConfig.luau       -- 3-min Reachable Surge & 15-30m Sky Events (Solar 3x, Storm 5x, Eclipse 8x)
  Shared/
    CorridorMath.luau       -- 20-deg basis vectors, worldPos(), soft clamp, didCrossSphere()
    LuckMath.luau           -- Additive Luck & Wing Power formula shared by server & HUD
  Remotes/
    LaunchRequest           -- C -> S: (powerPct, timingResult)
    LaunchConfirmed         -- S -> C: (runId, pickupSeed, maxSpeed, baseMaxS)
    PickupClaim             -- C -> S: (runId, pickupId)
    FlightEnded             -- S/C: C reports claimedS -> S validates & returns PetDropReveal
    PetDropReveal           -- S -> C: (finalS, zoneId, rolledPets, newIndexIds, breakthroughReward)
    HubAction               -- C -> S: (BuyWing, EquipPet, SetPedestals, ClaimDaily, ActivateOverdrive, ToggleAutoDelete)
  Assets/
    Wings/                  -- 6 smooth low-poly Wing models
    Pets/                   -- 24 smooth low-poly Pet rigs + Solar/Storm/Eclipse overlays
    CorridorProps/          -- StarRing, StormCloud, 6 Pickups, 6 ArchGates

ServerScriptService/
  Core/
    ProfileManager.luau     -- ProfileStore session-locked save data, Bag cap, PetIndex, ClaimedMilestones
    AnalyticsManager.luau   -- Day-1 Onboarding Funnel + committed-balance Economy Events
  Systems/
    FlightServer.luau       -- Server launch budget, pickup clock check, server RNG & BadgeService
    HubServer.luau          -- 8-Plot ownership, Pedestal ticks, Training Pad, Wing Shop, Daily Streak
    EventServer.luau        -- 3-min Reachable Surge & 15-30m Major Sky Event scheduler

StarterPlayer/StarterPlayerScripts/
  FlightClient.luau         -- Power Slider, 1s Timing Bar, Heartbeat CFrame flight, soft clamping
  CorridorVFXClient.luau    -- Altitude sky lerp, FOV zoom (70->92), obstacle shatter
  CutsceneClient.luau       -- 0.7s First-Gate Shatter, 1.5s Fall Dive, Common..Secret (0.8s/3s/5s/7.5s) Reveals
  HUDController.luau        -- Overdrive Bar, Pet Index, Auto-Delete, Daily Streak, Plot Sign UI
  TutorialClient.luau       -- 30s onboarding -> grants 60% Overdrive beginner boost

Workspace/
  HubIsland/                -- 220x4x220 Classic Stud platform, LaunchPad, 8 BasePlots, Shrine, WingShop
  SkyCorridor/
    SectionGates/           -- 6 Arch Gates placed along 20-deg corridor
    FloatingDecor/          -- ~50-70 low-poly floating clusters (NO physics/collisions)
    SpawnMarkers/           -- StarRing, Pickup, StormCloud anchor attachments
  GroundBiomes/             -- 6 Classic Stud floor slabs directly under s = 0..2,700
```

---

## 1B. Exact Map Coordinates & Classic Stud vs. Low-Poly Art Spec (For Claude + Blender MCP)

### World Coordinate Blueprint (Exact Studs)

| World Region | Position / Size (Studs) | Key Components & Placement |
| :--- | :--- | :--- |
| **Hub Floor (`HubIsland.Floor`)** | Center `(0, 0, 0)`, Size `220 x 4 x 220` | Flat Classic Stud square (`Y = 0` top at `+2`). Spawn at `(0, 2, +20)` facing `-Z`. |
| **Launch Pad & Corridor Origin** | Pad at `(0, 2, -75)`; Origin `(0, 12, -90)` | Runway points straight `-Z`. Player enters `CorridorMath` climbing `20°` toward `-Z` & `+Y`. |
| **Left Plots (`Plots 1–4`)** | `X = -85`, `Z = -55, -3, +49, +101` | Each `44 x 2 x 44` Classic Stud slab with `Pedestal_1..10` sockets + Owner Banner sign. |
| **Right Plots (`Plots 5–8`)** | `X = +85`, `Z = -55, -3, +49, +101` | Mirror layout; max `8` players/server guarantees every joiner owns an edge plot. |
| **Hub Stations** | Shrine `(-35, 2, -25)`, WingShop `(+35, 2, -25)`, DailyChest `(0, 2, +45)` | All grounded at `Y = 2` inside quick walking distance of Spawn & Launch Pad. |
| **Ground Biome Strip (`Zones 1–6`)** | `X = 0`, `Y = -40`, Width `160`, `Z_end = -90 - (s * cos(20°))` | `6` flat Classic Stud slabs directly beneath the flight path (`Z ≈ -90` down to `-2,627`); each holds a `LandingTarget` Attachment for `1.5s` fall dives. |

### Material & Blender MCP Rule Split

- **Build in Roblox Studio with Native Classic Studs (`Enum.Material.Plastic` + Top Stud Surface/Texture):** Hub island floor slab, 8 player plot bases, 6 Ground Biome slabs (`Breeze Valley -> Zodiac Nebula`), stepped biome borders, and section trim dividers.
- **Build/Modify via Blender MCP in Smooth Stylized Low-Poly (`Enum.Material.SmoothPlastic`, zero PBR normal/roughness maps):** All `24` Pets (`< 1,500` tris), `6` Wing pairs (`< 2,000` tris), `6` Section Arch Gates (`< 2,500` tris), `FloatingDecor` clusters (`< 2,500` tris), Star Rings/Pickups/Storm Clouds (`< 500` tris), Launch Pad, Pedestal model, Training Shrine, Wing Shop Arch.
- **Blender MCP Export Contract:** Every mesh faces **`-Z` forward**. Grounded pieces set pivot at **bottom-center (`Y = 0`)**. Mid-air props set pivot at **geometric center**. Decorative corridor meshes must set `CanCollide = false`, `CanTouch = false`, `CanQuery = false`, `CastShadow = false`, `RenderFidelity = Performance`.

---

## 2. Diagonal Corridor Math & PC/Mobile Flight (`CorridorMath.luau`)

Do not use `BodyForce`/`BodyVelocity` or separate mobile Up/Down buttons. Advance `s` automatically along the `20°` climb while player `MoveDirection` shifts clamped tunnel offsets `(ox, oy)`.

```lua
-- ReplicatedStorage/Shared/CorridorMath.luau
local CorridorMath = {}

CorridorMath.ORIGIN = Vector3.new(0, 12, -90)
CorridorMath.SLOPE_RAD = math.rad(20)
CorridorMath.DIR = (CFrame.Angles(CorridorMath.SLOPE_RAD, 0, 0) * Vector3.new(0, 0, -1)).Unit
CorridorMath.RIGHT = Vector3.new(1, 0, 0)
CorridorMath.UP = CorridorMath.RIGHT:Cross(CorridorMath.DIR).Unit

CorridorMath.HALF_WIDTH = 65   -- 130-stud playable tunnel width
CorridorMath.HALF_HEIGHT = 35  -- 70-stud vertical window

function CorridorMath.worldPos(s: number, ox: number, oy: number): Vector3
    return CorridorMath.ORIGIN + CorridorMath.DIR * s + CorridorMath.RIGHT * ox + CorridorMath.UP * oy
end

function CorridorMath.softClampOffsets(ox: number, oy: number, vx: number, vy: number, dt: number)
    local clampedX = math.clamp(ox, -CorridorMath.HALF_WIDTH, CorridorMath.HALF_WIDTH)
    local clampedY = math.clamp(oy, -CorridorMath.HALF_HEIGHT, CorridorMath.HALF_HEIGHT)
    if math.abs(ox) > CorridorMath.HALF_WIDTH - 10 then vx -= math.sign(ox) * 140 * dt end
    if math.abs(oy) > CorridorMath.HALF_HEIGHT - 6 then vy -= math.sign(oy) * 110 * dt end
    return clampedX, clampedY, vx, vy
end

-- Eliminates .Touched tunneling at 150-250 studs/sec
function CorridorMath.didCrossSphere(prevPos: Vector3, currPos: Vector3, center: Vector3, radius: number): boolean
    local seg = currPos - prevPos
    local lenSq = seg:Dot(seg)
    if lenSq < 1e-6 then return (currPos - center).Magnitude <= radius end
    local t = math.clamp((center - prevPos):Dot(seg) / lenSq, 0, 1)
    return ((prevPos + seg * t) - center).Magnitude <= radius
end

return CorridorMath
```

---

## 3. 6-Section V1 Corridor & Ground Biome Spec (`0 – 2,700` Studs)

| # | Section Name | Corridor `s` | Ground `Z` Range (`Y = -40`) | Wing Speed | Flight Time | Obstacles | First-Time Breakthrough Reward (`BadgeService`) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | **Breeze Valley** | `0 – 300` | `-90 to -372` | `60 s/s` | `~5.0s` | **None** | Starter Section (`60%` Tutorial Overdrive) |
| **2** | **Rainbow Cloudlands** | `300 – 650` | `-372 to -701` | `100 s/s` | `~6.5s` | Storm Clouds (`-15%` stamina if frontier) | `+1` Pedestal Slot + `+25%` Overdrive |
| **3** | **Thunder Spire** | `650 – 1,050` | `-701 to -1,077` | `140 s/s` | `~7.5s` | Storm Clouds | Guaranteed Rare+ Storm Pet + Auto-Delete |
| **4** | **Starlight Orbit** | `1,050 – 1,550` | `-1,077 to -1,547` | `180 s/s` | `~8.6s` | Storm Clouds | `+1` Pedestal Slot + `+10%` Wing Speed |
| **5** | **Lunar Crater** | `1,550 – 2,100` | `-1,547 to -2,063` | `220 s/s` | `~9.5s` | Storm Clouds + wider ring gaps | Free `+1 Pet Per Drop` (`2` Pets/Drop) |
| **6** | **Zodiac Nebula** | `2,100 – 2,700` | `-2,063 to -2,627` | `250 s/s` | `~10.0s` | Cosmic Storm Clouds (shattered if maxed) | `+1` Pedestal Slot + `+25%` Luck + Pioneer Trail |

---

## 4. Server Anti-Cheat & 3-Tier Cutscene Spec (`FlightServer` + `CutsceneClient`)

### Server-Authoritative Flight Handshake

1. **`LaunchRequest(powerPct, timingResult)`:** Server validates `IdleHub`, clamps `powerPct ∈ [0.1, 1.0]`, maps `timingResult -> {Perfect=1.15, Good=1.0, Miss=0.8}`, calculates `baseMaxS` and `hardMaxS = baseMaxS * 1.35`, logs `launchTime = os.clock()`, replies `LaunchConfirmed`.
2. **`PickupClaim(runId, pickupId)`:** Server verifies unclaimed `pickupId` and clock feasibility (`pickup.s <= maxSpeed * elapsed * 1.15 + 35`), adds `staminaGainS` (clamped at `hardMaxS`) or `runLuckBonus` / `stardustBonus`.
3. **`FlightEnded(runId, claimedS)`:** Server clamps `finalS` to `[0, currentMaxS]`, resolves `zoneId` (`1..6`), rolls `1..4` pets using tightened base rarity odds (`Common 55% .. Secret 0.05%`), additive Luck, `SizeMult` (`Normal 88% / Giant 10.5% / Colossal 1.5%`), and Event Modifier (`20%` chance during event). Evaluates Auto-Delete, awards first-time `ClaimedMilestones[zoneId]` + `BadgeService:AwardBadge`, updates `PetIndex` + `OverdriveCharge`, and sends `PetDropReveal`.

### 3-Tier High-Rarity Reveal Cutscenes (*Tap Simulator REBORN* Style)

| Trigger Condition | Duration | Visual Sequence & Audio | Skip & Timer Rules |
| :--- | :--- | :--- | :--- |
| **First-Time Gate Cross** *(mid-flight)* | `0.7s` | `0.35x` slow-mo barrier shatter + section color flash + top banner + `1.5s` grace invulnerability | Plays once per section |
| **Common – Epic Drop** | `0.8s` | `1.5s` fall dive -> ground shockwave -> pets pop directly above floor target | Instant continue |
| **Legendary Drop (`1.6%`)** | `3.0s` | `60%` screen dim -> gold vertical pillar + spin burst -> `0.6s` zoom flash | `SKIP` if already in `PetIndex` |
| **Mythic Drop (`0.35%`)** | `5.0s` | `85%` dark sky -> `2.0s` pulsing colored runes + rising chime -> triple burst + `360°` orbit | `SKIP` if already in `PetIndex` |
| **Secret Drop (`0.05%`)** | `7.5s` | Full blackout + star-crack animation (`2.5s`) -> thunder boom + massive beam + server banner | `SKIP` if already in `PetIndex` |

*Overdrive Pause Rule:* Server freezes `OverdriveRemaining` countdown strictly during fall/reveal cutscenes; timer runs normally during flights and hub menus.

---

## 5. DataStore Schema (`ProfileStore`) & Luck Formula

```lua
local DEFAULT_PROFILE = {
    Stardust = 0,
    WingPower = 0,
    WingTier = 1,               -- 1..6 deterministic Buyable Wings
    MultiPetTier = 1,           -- 1 base -> 2 (Sec 5 milestone) -> 3..4 (Game Pass)
    BagCapacity = 50,           -- 50 base -> 100 Stardust -> +100 Game Pass
    MaxPedestals = 4,           -- 4 base -> max 10
    EquippedPetId = nil,        -- 1 Role-Locked Active Equip Slot (4 stats max)
    PedestalPetIds = {},
    Pets = {},                  -- [uid] = { id, rarity, modifier, sizeMult, attrs = {stardust, power, speed, luck} }
    AutoDeleteRarities = {},
    PetIndex = {},
    ClaimedMilestones = {},     -- [zoneId] = true
    OverdriveCharge = 0,        -- 0..100 (Tutorial completion sets to 60)
    OverdriveRemaining = 0,     -- Max 120s of 4x Wing Power + +100% Additive Luck
    TutorialDone = false,
    DailyStreak = 0,
    LastDailyClaimUnix = 0,     -- 48h grace window
    DailyLuckExpiresUnix = 0,   -- Starts on CLAIM, never on join
    IslandChestClaims = {},
}
```

**Additive Luck Formula (Never Multiplicative):** `totalLuck = 1 + equippedPetLuck + indexLuck + overdriveLuck + skyEventLuck + dailyLuck + passLuck + runPickupLuck`.

---

## 6. Day-1 `AnalyticsService` Instrumentation (`AnalyticsManager.luau`)

```lua
local AnalyticsService = game:GetService("AnalyticsService")
local AnalyticsManager = {}

AnalyticsManager.FunnelSteps = {
    [1] = "SpawnJoined",
    [2] = "FirstFlightLaunched",
    [3] = "TutorialOverdrive60Awarded",
    [4] = "FirstOverdriveActivated",
    [5] = "Zone2RainbowCloudlandsReached",
}

function AnalyticsManager.logOnboardingStep(player: Player, step: number)
    local name = AnalyticsManager.FunnelSteps[step]
    if name then AnalyticsService:LogOnboardingFunnelStepEvent(player, step, name) end
end

function AnalyticsManager.logCurrencySource(player: Player, currency: string, amount: number, committedBalance: number, txType: string, sku: string?)
    if amount <= 0 then return end
    AnalyticsService:LogEconomyEvent(player, Enum.AnalyticsEconomyFlowType.Source, currency, amount, committedBalance, txType, sku)
end

function AnalyticsManager.logCurrencySink(player: Player, currency: string, amount: number, committedBalance: number, txType: string, sku: string)
    if amount <= 0 then return end
    AnalyticsService:LogEconomyEvent(player, Enum.AnalyticsEconomyFlowType.Sink, currency, amount, committedBalance, txType, sku)
end

return AnalyticsManager
```

---

## 7. 4-Milestone Build Order

| Milestone | Scope | Exit Gate |
| :--- | :--- | :--- |
| **1 (Days 1–3): Graybox Flight** | `220x220` stud Hub + `6` flat biome slabs + `CorridorMath` + Slider + `1s` Bar + `didCrossSphere` + `1.5s` fall | Stable 60 FPS and crisp steering on **both PC and mobile emulator** before any shop/UI work. |
| **2 (Days 4–6): Economy & Plots** | `ProfileStore`, 8-Plot pedestal slots, 1 Equip Slot, Buyable Wings `1–6`, Training Pad, server RNG + `ScaleTo` | Full `Launch -> Fly -> Reveal -> Place -> Buy Wing 2` loop with zero DataStore errors. |
| **3 (Days 7–10): Events & Cutscenes** | `60%` Tutorial Overdrive, `3s/5s/7.5s` Rarity Cutscenes, 3m Surge, 15–30m Events, Pet Index, Daily Streak, `AnalyticsService` | All 5 funnel steps verified in Creator Hub *"View Events"* + BadgeService milestone tests pass. |
| **4 (Days 11–14): Blender MCP Swap & QA** | Swap graybox parts with `REF-001..215` Blender MCP low-poly meshes + Stud map pass, mobile FPS check, trailer + 50 screenshots | Zero console errors, `>= 50` pre-launch photos, Minute `3.5–4.0` first Overdrive verified by playtesters. |

---

## 8. Monetization, `PolicyService` & DataStore Safety (`MonetizationServer` + `ProfileManager`)

### `ProfileManager.luau` Hardening (`ProfileStore`)
- **Schema & Versioning:** Include integer `Schema = 1`, immutable ordered migrations, deep-copied per-player `DEFAULT_PROFILE` (`Receipts = {}`, `ReceiptOrder = {}` capped at `100` IDs, `PityCounter = 0`, `RollHistory = {}` capped at `50` entries, `LastLogoutUnix = 0`), and isolated Studio test keys/store.
- **3 Distinct Load Outcomes:** Strictly separate `Ready`, `Locked`, and `Failed`. Create default new-player data **ONLY when load succeeded AND returned `nil`**. A `Failed` load must **never** initialize/overwrite saved data.
- **Persistence & Shutdown:** Staggered dirty-gated autosave (`< 90s` session lock lease) + `PlayerRemoving` lease release + parallel `game:BindToClose` save completing strictly inside Roblox's `30s` shutdown cap.

### `MonetizationServer.luau` Rules
- **Single `ProcessReceipt` Handler:** Assign `MarketplaceService.ProcessReceipt` in exactly **one** script; startup `assert` every configured Product ID has a handler. **Never** grant items inside `PromptProductPurchaseFinished`.
- **Atomic Receipt Ordering:** Reject unknown product / missing player / active `inFlight[purchaseId]` lock with `NotProcessedYet`. If `Receipts[purchaseId]` already exists in profile, ensure saved and return `PurchaseGranted`. Otherwise execute non-yielding grant + push `purchaseId` into `Receipts` & `ReceiptOrder` -> **call `SaveNowAsync()` and await success BEFORE returning `PurchaseGranted`** (return `NotProcessedYet` if save fails). Log `AnalyticsService:LogEconomyEvent` using `receiptInfo.CurrencySpent` inside `pcall`.
- **Game Passes & Dynamic Prices:** Server ownership cache (never cache `false` on API failure; reapply pass perks on character spawn). Client fetches displayed Robux prices via session-cached `MarketplaceService:GetProductInfoAsync` (config price = fallback only).
- **`PolicyService` & Flattened Odds:** Fetch `GetPolicyInfoForPlayerAsync(player)` on join (`3x` retry, fail-closed `RandomItemsRestricted = true`), replicate attributes for UI, and enforce on server prompt/boost remotes (plus Studio debug flag). Expose `LuckMath.FlattenOdds(zoneId, profile, activeEvent)` for both server rolls and `"Odds"` / `"Rates"` UI modals, verified offline with a **`1,000,000`-roll Chi-Square test (`chi/dof <= 2.0`)**.

---

## 9. Remote Security & Anti-Exploit Validation Order

- **State in Attributes, Moments in Remotes:** Create all remotes from one manifest in `ReplicatedStorage/Remotes`. Never use `RemoteFunction:InvokeClient`. `UnreliableRemoteEvent` strictly for `< 1,000`-byte telemetry/VFX.
- **Mandatory 6-Step Validation Order inside every Server Remote:**
  1. Per-player sliding rate limit (`1.5–2x` legit max rate).
  2. Exact argument shape & `typeof()` check.
  3. Reject `NaN` (`x ~= x`), `math.huge`, out-of-range numbers, oversized UTF-8 strings, invalid Instance ancestry/ownership.
  4. Verify game context (`IdleHub` vs `Flying`, unlocked zone, sufficient balance).
  5. **Zero yields between validation check and state mutation** (atomic lock prevents duplication glitches).
  6. Silently shadow-score rejected probes before any enforcement; never forward raw client args to `FireAllClients`.

---

## 10. Cutscene, Lighting, 3D Blender MCP & UI Build Conventions (Vault Traps)

### Cutscenes & Lighting Traps (`CutsceneClient.luau`, `CorridorVFXClient.luau`)
- **Darken World via `Lighting` Only:** Shift `Lighting` (`Ambient` / `ClockTime` / `ColorCorrection`) for Mythic/Secret reveals—**never** use a full-screen 2D black UI scrim (it dims 3D additive glow). Pre-build far cutscene stage `PointLight`s at join (avoids Roblox's ~3s dark-light bug after camera teleports).
- **Blur & Flash Limits:** Parent `BlurEffect` only to `workspace.CurrentCamera` and destroy on cleanup (cap `<= 8` when pet must read; max `12` desktop / `10` touch / `8` Reduced Motion; clear via `Quad Out` over `0.8s`). Keep `BloomEffect.Threshold >= 1.0`, `Intensity 0.35–0.50`, `Neon <= 10%` screen area, WCAG flash cap `<= 3/sec` (`+0.25` max full-screen luminance lift), and destroy `Highlight` immediately after flash (`255` global limit includes disabled Highlights).
- **Material Spec for Matte vs. Glossy:** `SmoothPlastic` takes sun specular and rejects `MaterialVariant`—for true matte pastel pets use `SurfaceAppearance` with a solid white `RoughnessMap`; for glossy gems/metal use `EnvironmentSpecularScale = 1` + `Sky` + `Roughness 0.12–0.35`. Never use `Glass` overlay shells (`1.012x`) or put `ParticleEmitter`/`Beam`/`Trail` inside a `ViewportFrame`.

### Blender MCP 3D Asset & Image Upload Pipeline
- **Blender MCP Invocation & Conventions:** Binary `tools/blender_mcp/.venv/Scripts/mcp-for-blender.exe`; pass `--factory-startup` for headless `blender -b` runs. Export `1 unit = 1 stud`, **Y-up, `-Z` forward**, `1 UV` + `1 Material`, bottom-center pivots for grounded props, rigid `Motor6D` parts for pets/wings (`Body, Head, WingL/R, Tail`), and audit tris with `python tools/audit_tris.py`.
- **6-View Isolated Pet Grading Gate:** Before accepting any V1 pet mesh, render isolated on neutral mid-slate (`RGB 58, 56, 68` — zero bloom/particles) from Front `0°`, 3/4 `35°`, Side `90°`, **Back `180°`** (most-seen gameplay angle), 45° Top-Down, plus a `160×160` `#000000` silhouette blackout + R15 avatar scale.
- **Correct Image Upload Script:** Always upload 2D UI sprites/icons (`<= 256 px` minor, `<= 512 px` HUD, white-tintable) via **`python tools/img_upload.py`** (Studio `upload_image` returning true `ImageLabel` IDs). **Never** use `tools/upload_asset.py` for UI (Decal IDs fail in `ImageLabel`).

### UI Build Conventions (`UIMotion.luau`, `UIValidate.luau`)
- **Geometry vs. Pictures:** Use `Texture`, `Decal`, `MaterialVariant`, `ImageLabel` (9-slice / sprite sheet) for all flat detail—zero Part loops or Frame loops.
- **Layout & Control Traps:** Scale-only + `AnchorPoint (0.5, 0.5)` + `UIAspectRatioConstraint` + `UIListLayout` + `UIPadding`; run `UIValidate.luau` expecting **`0` errors**. Use `Activated` everywhere (never `MouseButton1Click`). Set `UIStroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border` on buttons; never tween `UIStroke.Thickness` on text. Never combine `TextScaled` with `AutomaticSize` (use `UITextSizeConstraint MinTextSize >= 12`). Keep round minimap/radar `CanvasGroup`s at fixed size & `Rotation = 0` (rotate inner Frame), wrap panels in `CanvasGroup` only during fades, set `Visible = false` at `Transparency = 1`, and keep bottom corners free for mobile controls (`>= 44–48 px` tap targets, `>= 8 px` gaps).

---

## 11. Performance Budgets & Studio MCP Verification Gates

- **60 FPS Mobile Frame Budget:** Client scripts **`<= 2.0 ms`** (`debug.profilebegin` MicroProfiler check over 30–90 frames), Server Heartbeat **`< 5.0 ms`**, Render `8–10 ms`, `<= 25` particles per burst (`< 400` active), `StreamingEnabled = true`, zero console errors/warnings.
- **Automated Studio Testing (`tools/studio_live.py` / Studio MCP):**
  - **Serialize Studio MCP Calls:** Execute one Studio MCP call at a time (concurrent calls risk ~300s hang).
  - **Screen Capture Rule:** Foreground Studio with `python tools/studio_window.py 9` before `screen_capture`; wait `~2s` in Play mode for async UI fonts; keep cutscene camera logic in game scripts (MCP resets `CurrentCamera` when `execute_luau` returns). Record/restore `SavedQualityLevel` if changed.
  - **Multi-Client & Mobile Matrix:** Run `StudioTestService:ExecuteMultiplayerTestAsync(2)` (via `task.spawn` -> Attribute) for Hub plot ownership & save isolation, and sweep `StudioDeviceSimulatorService` across Desktop (`1920x1080`), Laptop (`1280x720`), Tablet, and Phone Portrait/Landscape (`667x375` + notched safe areas).
  - **Mandatory Autosave:** Call `save_place` in Edit mode after every script/world edit and verify `.rbxl` mtime. Never create git worktrees or kill `StudioMCP.exe`, `blender-mcp.exe`, or `pico-display`.
