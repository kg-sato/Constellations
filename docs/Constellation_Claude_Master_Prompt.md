# Constellation (Sky Launchers) — Master Multi-Agent Build Prompt

> **How to use (UNATTENDED OVERNIGHT AUTONOMOUS RUN):** Paste this prompt (or launch message) into Claude Code at workspace root `C:\Users\kgsat\Documents\Roblox` (working in `Games\Constellation\`). **The user is asleep.** Execute continuously as the **Coordinator Agent** from **Wave 0 straight through Milestone 4 (`M4`)** until finished V1 is complete, verified, and saved via `save_place`. **NEVER pause between milestones to ask for permission or check-ins.** Enforce shared contracts first, fan out the **6 Specialized Subagents** in parallel waves, keep all Studio MCP / `tools/studio_live.py` / `tools/studio_push.py` / `save_place` writes serialized on yourself, resolve blockers using **Section 7**, and log every milestone checkpoint, metric, autonomous decision, and morning follow-up item in `Games/Constellation/docs/OVERNIGHT_BUILD_LOG.md`.

---

## 1. Locked Authority, Scope & Non-Negotiable Rules

1. **Authoritative Design & Technical Docs (Read First):**
   - Game Design & Retention: `Games/Constellation/docs/Constellation_GDD.md`
   - V1 Technical Architecture: `Games/Constellation/docs/Constellation_V1_Tech_Spec.md`
   - Complete 215-Asset Reference Sheet: `Games/Constellation/docs/Constellation_215_Reference_Checklist.md`
   - Reference Images Root (`215` sliced `.png` assets): `Games/Constellation/References/` (`A_Map_Studs`, `B_Hub_Wings_Props`, `C_Sections_1_6`, `D_V1_24_Pets`, `E_Cutscenes_VFX`, `F_UI_Icons_Thumbs`, plus `G_Future_7_12`)
   - Workspace & Repo Instructions: `CLAUDE.md` and `Games/Constellation/CLAUDE.md`
   - Starter Templates Already in Repo: `Games/Constellation/src/server/ProfileStore.luau`, `Games/Constellation/src/shared/UI/UIMotion.luau`, `Games/Constellation/src/shared/UI/UIValidate.luau`
2. **Strict V1 Scope Boundary:**
   - Implement **Sections 1–6** (`Breeze Valley` through `Zodiac Nebula`, `0–2,700` Studs), **`6` Buyable Wing Tiers**, **`24` Base V1 Pets** (`4` per section × `6` sections), **`8` Player Plots**, **Hub Island**, and V1 Sky Events/Shops/Retention systems.
   - `Games/Constellation/References/G_Future_7_12/` (`REF-198..215`, `Sections 7–12` future concepts) is **V2 reference only** — do NOT build `S7–S12` geometry, pets, or UI into V1 runtime.
3. **Environment & Infrastructure Safety:**
   - **No git worktrees:** Do NOT isolate subagents via git worktrees; `StudioMCP` serves a single Studio place. Subagents own strictly disjoint file trees under `Games/Constellation/`.
   - **Never kill background bridge processes:** Do NOT terminate `StudioMCP.exe`, `blender-mcp.exe`, `mcp-for-blender.exe`, or `pico-display`.
   - **Serialized Studio Writes:** Subagents NEVER call `tools/studio_live.py`, `tools/studio_push.py`, `save_place`, or Roblox Studio MCP write tools (`execute_luau`, `multi_edit`, `start_stop_play`). Only the **Coordinator** runs Studio writes, Live Sync pushes, playtests, and `save_place`.
   - **Mandatory Saves:** Call `save_place` immediately after every verified milestone push (`M1`, `M2`, `M3`, `M4`).
   - **Hardware Baseline:** Windows 11, RTX 4060 Ti 8 GB, 32 GB RAM.

---

## 2. Verified Obsidian Vault Map, `.claude/skills/` & CLI Tool Belt

Every agent MUST read its assigned vault guidelines and `.claude/skills/<name>/SKILL.md` files **before** designing modules, writing Luau, generating UI, or building 3D meshes. Every path below is verified on disk under `C:\Users\kgsat\Documents\Roblox\`:

| Agent Role | Required `.claude/skills/` | Vault Research & `Roblox Dev/Library/LihFolk/` Guides | CLI Tools (`tools/` & `Blender/`) |
| :--- | :--- | :--- | :--- |
| **Coordinator** (Architect, Pusher, QA Gate) | `roblox-studio-mcp`, `roblox-tooling`, `roblox-publish-checklist`, `roblox-collaboration-mode` | `Roblox Dev/Library/LihFolk/ROUTER.md`, `Roblox Dev/Research/Process and Tools/Tool Connections.md`, `Roblox Dev/Research/Process and Tools/Roblox Build Conventions (2026-12-01).md`, `Roblox Dev/Research/Process and Tools/Studio MCP and Testing APIs (2026-11-21).md`, `Roblox Dev/Research/Process and Tools/Dev Process Playbook.md` | `tools/studio_live.py`, `tools/studio_push.py`, `tools/studio_window.py`, `tools/script_sizes.py`, `tools/rbxl_tree.py` |
| **Subagent 1** (Server, Data, Security & Economy) | `roblox-luau-core`, `roblox-luau-patterns`, `roblox-luau-types`, `roblox-data`, `roblox-server-data`, `roblox-networking`, `roblox-monetization` | `Roblox Dev/Library/LihFolk/Skill - Roblox DataStore Safety.md`, `Roblox Dev/Library/LihFolk/Skill - Roblox Secure Remotes.md`, `Roblox Dev/Library/LihFolk/Skill - Roblox Anti-Exploit Review.md`, `Roblox Dev/Library/LihFolk/Skill - Roblox Monetization Compliance.md`, `Roblox Dev/Library/LihFolk/Skill - Roblox System Builder.md` | `Games/Constellation/src/server/ProfileStore.luau`, `tools/perf_probe.luau` |
| **Subagent 2** (Flight, Launch Timing & Controls) | `roblox-physics`, `roblox-camera`, `roblox-input`, `roblox-networking`, `roblox-luau-patterns` | `Roblox Dev/Research/Roblox Engine/Server Authority Netcode (2026-11-21).md`, `Roblox Dev/Research/Roblox Engine/First-Person Feel, Mobile Touch and Cross-Tier Lighting (2026-11-20).md`, `Roblox Dev/Research/Roblox Engine/Engine and Studio Gotchas (2026-11-21).md`, `Roblox Dev/Research/Game Design/Timing Minigame Juice (2026-11-16).md`, `Roblox Dev/Research/Game Design/Ride and Runner Minigame Design (2026-11-09).md` | `tools/perf_probe.luau`, `tools/record_window.py`, `tools/video_sheets.py` |
| **Subagent 3** (Hub, Plots, Sky Corridor & Biomes) | `roblox-building`, `roblox-lighting`, `roblox-cloud`, `roblox-npc-ai` | `Roblox Dev/Research/Process and Tools/Roblox Build Conventions (2026-12-01).md`, `Roblox Dev/Research/Roblox Engine/Fog haze and volumetric light in Roblox.md`, `Roblox Dev/Research/Roblox Engine/Mobile performance limits.md`, `Roblox Dev/Research/3D and Art/Soft Pastel Cartoon Look (2026-11-16).md` | `tools/asset_budget.py`, `tools/audit_tris.py`, `tools/free_ids.py` |
| **Subagent 4** (Blender Pets, Wings, Shards & VFX) | `roblox-animation-vfx`, `animate-character`, `roblox-building` | `Roblox Dev/Library/LihFolk/Skill - Roblox Asset Import.md`, `Roblox Dev/Research/3D and Art/Pet Models and Icon Craft Audit (2026-11-24).md`, `Roblox Dev/Research/3D and Art/3D Model Grading.md`, `Roblox Dev/Research/3D and Art/3D Model Workflow.md`, `Roblox Dev/Research/3D and Art/Glossy Finish Recipe.md`, `Roblox Dev/Research/3D and Art/Voxel Creature Power Proportions (2026-11-18).md`, `Roblox Dev/Research/3D and Art/Roblox Limits Context for Claude Design (2026-11-09).md`, `Roblox Dev/Research/VFX and Animation/Magical Roll Animation Playbook.md`, `Roblox Dev/Research/VFX and Animation/Reveal Juice - motionbykrit (2026-11-08).md`, `Roblox Dev/Research/VFX and Animation/Smooth Motion and Blur Playbook.md`, `Roblox Dev/Research/VFX and Animation/Beam and Impact VFX Recipes.md`, `Roblox Dev/Research/VFX and Animation/Animation and Juice Playbook.md`, `Roblox Dev/Research/VFX and Animation/How Top Games Animate (2026-11-09).md`, `Roblox Dev/Research/VFX and Animation/Transitions and VFX Quality (2026-11-08).md` | `Blender/bbox_report.py`, `Blender/inspect_glb.py`, `Blender/live_export.py`, `Blender/turntable.py`, `tools/audit_tris.py`, `tools/fx_quality.py`, `tools/rbxl_emitters.py` |
| **Subagent 5** (UI, HUD, Egg Gacha & Studio Controls) | `roblox-gui`, `roblox-localization`, `roblox-player-psychology`, `roblox-game-design`, `roblox-growth-design` | `Roblox Dev/Library/LihFolk/Skill - Roblox UI Builder.md`, `Roblox Dev/Research/UI/Why Ours Looks Lower Quality.md`, `Roblox Dev/Research/UI/UI Quality Bar.md`, `Roblox Dev/Research/UI/UI Design Playbook.md`, `Roblox Dev/Research/UI/Non-Distracting HUD and Feature Inspirations (2026-11-20).md`, `Roblox Dev/Research/UI/Accessibility guidelines for our game.md`, `Roblox Dev/Research/UI/Gacha Pull Beats (2026-11-03).md`, `Roblox Dev/Research/UI/HUD Collection Results Boards.md`, `Roblox Dev/Research/UI/Viral Game HUDs (2026-11-10).md`, `Roblox Dev/Research/UI/Loading and Reveal Spec.md`, `Roblox Dev/Research/Game Design/FTUE, Co-Op Chemistry and Economy Pacing (2026-11-20).md`, `Roblox Dev/Research/Game Design/Gacha Retention Study.md` | `Games/Constellation/src/shared/UI/UIMotion.luau`, `Games/Constellation/src/shared/UI/UIValidate.luau`, `tools/img_upload.py` (**NOT** `upload_asset.py`!), `tools/look_quality.py` |
| **Subagent 6** (Audio, Analytics, QA & Soak Testing) | `roblox-audio`, `roblox-analytics`, `roblox-publish-checklist`, `roblox-monetization` | `Roblox Dev/Library/LihFolk/Skill - Roblox Debugging.md`, `Roblox Dev/Library/LihFolk/Skill - Roblox Performance Audit.md`, `Roblox Dev/Library/LihFolk/Skill - Roblox Vault Research.md`, `Roblox Dev/Research/Audio/Subterranean Soundscapes and Dynamic Audio (2026-11-20).md`, `Roblox Dev/Research/Audio/Music in tower defense.md` | `tools/check_sound_lengths.py`, `tools/perf_probe.luau`, `tools/free_ids.py` |

### Critical Vault Traps (Do Not Repeat Past Mistakes)
1. **UI Image Uploads:** Always use `tools/img_upload.py` for ImageLabels / spritesheets. NEVER use `upload_asset.py` (it creates Decal assets instead of clean Image assets and breaks `UIValidate.luau` / `ImageLabel` loading).
2. **Blender Startup:** Always pass `--factory-startup` when automating Blender headless/MCP (`Blender/live_export.py`, `Blender/turntable.py`). Never bind Blender MCP by killing `mcp-for-blender.exe`.
3. **Studio Window & Capture:** Use `tools/studio_window.py 9` to focus/frame Studio before captures; watch out for `TextScaled` + `UIStroke` clipping, `ViewportFrame` camera bounds, and `CanvasGroup` circular clipping (keep `Rotation = 0` on clipped `CanvasGroup`s).
4. **Audio Reverb Trap:** Keep `SoundService.AcousticSimulationEnabled = false` to avoid unintentional phase-y reverb distortion over two-element SFX + ducking.
5. **UI Quality Bar (`look_quality.py`):** Per `Why Ours Looks Lower Quality.md`, keep palette cohesion tight per surface and avoid sterile untextured flat `Frame` rectangles — apply subtle stud/stripe micro-textures, clean gradients, and glossy highlights as specified in **Section 4**.

---

## 3. Shared Interface Contracts (Zero Integration Drift)

The **Coordinator** freezes `Games/Constellation/src/shared/` and `ReplicatedStorage/Config/` contract modules in **Wave 0** before any gameplay subagent codes against them.

### 3.1 Explorer & `src/` File Mapping
- `Workspace`:
  - `HubIsland` (`220 x 4 x 220` Classic Stud floor centered at `(0, 0, 0)`, `SpawnLocation` at `(0, 2, +20)` facing `-Z`, `LaunchPad` at `(0, 2, -75)`, `Shrine` at `(-35, 2, -25)`, `WingShop` at `(+35, 2, -25)`, `DailyChest` at `(0, 2, +45)`)
  - `Plots` (`Plot_1..Plot_8`: `44 x 2 x 44` Classic Stud slabs at `X = ±85`, `Z = -55, -3, +49, +101`, each with `Pedestal_1..10` sockets + Owner Banner sign)
  - `SkyCorridor` (`SectionGates/` `6` Arch Gates, `FloatingDecor/` `~50–70` low-poly floating clusters, `SpawnMarkers/` StarRing, Pickup & StormCloud anchors along `CorridorMath`)
  - `GroundBiomes` (`6` Classic Stud slabs at `Y = -40`, width `W = 160`, spanning `Z = -90 .. -2627`, each holding a `LandingTarget` Attachment)
  - `Pets` (runtime client/server visual followers + plot pedestal rigs)
- `ReplicatedStorage`:
  - `Config/` (`ZonesConfig.luau`, `WingsConfig.luau`, `PetsConfig.luau`, `EventsConfig.luau`, `ShopConfig.luau`)
  - `Shared/` (`CorridorMath.luau`, `LuckMath.luau`, `AudioConfig.luau`, `UI/UIMotion.luau`, `UI/UIValidate.luau`, `UI/UITheme.luau`)
  - `Remotes/` (`RemoteEvent` & `RemoteFunction` manifest below)
  - `Assets/` (`Wings/` `6` models, `Pets/` `24` rigs + Solar/Storm/Eclipse overlays, `CorridorProps/` StarRing, StormCloud, `6` Pickups, `6` ArchGates, `Eggs/`, `VFX/`, `Sounds/`)
- `ServerScriptService`:
  - `Core/` (`ProfileManager.luau`, `AnalyticsManager.luau`, `RemoteValidator.luau`)
  - `Systems/` (`FlightServer.luau`, `HubServer.luau`, `EventServer.luau`, `PetGachaServer.luau`, `MonetizationServer.luau`, `SaluteServer.luau`)
  - `Tests/` (`LuckChiSquareTest.luau`, `ServerSoakTest.luau`)
- `StarterPlayer/StarterPlayerScripts`:
  - `ClientBootstrap.client.luau`, `FlightClient.luau`, `CorridorVFXClient.luau`, `CutsceneClient.luau`, `CameraController.luau`, `PetVisualController.luau`, `HUDController.luau`, `TutorialClient.luau`, `DynamicHUDController.luau`, `AudioController.luau`
- `StarterGui/MainUI/` (built programmatically or synced cleanly in Scale with `AnchorPoint (0.5, 0.5)`, `UIAspectRatioConstraint`, `MinTextSize >= 12`, touch targets `>= 44–48 px`, styled strictly per **Section 4**).

### 3.2 `ReplicatedStorage/Remotes` Manifest & Exact Signatures
All Client → Server remotes pass through `RemoteValidator.Validate(player, remoteName, args)` in strict 6-step order: `1. typeof check` → `2. finite number (not NaN / ±inf)` → `3. string length/charset` → `4. state/ownership check` → `5. per-player cooldown` → `6. monotonic/bounded change`.

**Client → Server (`RemoteEvents`):**
- `LaunchRequest(powerPct: number, timingResult: string | number)` — `powerPct` clamped `[0.10..1.0]`, valid only while `ActiveState == "Hub"` & player within `18` studs of `LaunchPad`.
- `UpdateFlightTelemetry(runId: string, distanceS: number, staminaRemaining: number)` — rate-limited (`<= 15 Hz`), monotonic distance envelope checked against `CorridorMath` + `WingTier` + `Overdrive`.
- `PickupClaim(runId: string, pickupId: string)` — validates string `<= 48` chars, deterministic `pickupSeed` ownership, distance envelope along `CorridorMath.worldPos(s)`.
- `FlightEnded(runId: string, claimedS: number, reason: "Landed" | "Fallen" | "ManualReturn")` — server validates `claimedS`, rolls/banks Stardust & zone pets, awards milestone breakthrough, triggers `PetDropReveal`.
- `HubAction(action: string, payload: table?)` — strict whitelist (`"BuyWing"`, `"EquipWing"`, `"EquipPet"`, `"UnequipPet"`, `"MergePets"`, `"SetPedestals"`, `"CollectSlot"`, `"CollectAll"`, `"ClaimDaily"`, `"ActivateOverdrive"`, `"ToggleAutoDelete"`, `"ClaimRestedBonus"`, `"TriggerSalute"`, `"BuyEgg"`, `"ClaimIndexReward"`). Enforces bag cap, `MaxPedestals`, `RandomItemsRestricted`, cooldowns (`Salute` `1 / 12s`), `PityCounter`, and `50`-roll `RollHistory`.

**Server → Client (`RemoteEvents`):**
- `ProfileSnapshot(snapshotTable)` — initial hydration & delta sync (`OwnedPets`, `EquippedPets`, `PlotSlots`, `RollHistory`, `FtueStep`, `UnlockedIndexIds`).
- `LaunchConfirmed(runId: string, pickupSeed: number, maxSpeed: number, baseMaxS: number)`
- `PetDropReveal(finalS: number, zoneId: number, rolledPets: table, newIndexIds: {string}, breakthroughReward: table?)`
- `WorldEventUpdate(eventState: {activeEvent: string?, endsAtUnix: number, surgeZoneId: number?, surgeEndsAtUnix: number?})`
- `PlayerSaluted(sourcePlayer: Player, boosted: boolean)`

**Client → Server (`RemoteFunctions`):**
- `GetDropRates(zoneIdOrEggId: string): {rates: {{speciesId: string, rarity: string, chance: number}}, pityRemaining: number}` — drives mandatory October 2026 Paid Random Items "View Odds" modal.

### 3.3 Replicated Player Attributes (Read-Only on Client; Server-Written Only)
Every `Player` instance gets these exact Attributes initialized on `PlayerAdded`:
- `Stardust` (`number`)
- `WingPower` (`number`)
- `WingTier` (`number`, `1..6`)
- `MultiPetTier` (`number`, `1..4`)
- `BagCapacity` (`number`, `50..100+`)
- `MaxPedestals` (`number`, `2..10`)
- `OverdriveCharge` (`number`, `0..100`, tutorial starts/grants `60`)
- `OverdriveRemaining` (`number`, seconds)
- `EffectiveLuck` (`number`, additive multiplier >= `1.0`)
- `RandomItemsRestricted` (`boolean`, fail-closed `true` until `PolicyService:GetPolicyInfoForPlayerAsync` confirms allowed)
- `PaidTradingAllowed` (`boolean`, fail-closed `false`)
- `AssignedPlotIndex` (`number`, `1..8`)
- `ActiveState` (`string`: `"Hub" | "Launching" | "Flying" | "Landing"`)
- `PityCounter` (`number`)
- `RestedSeconds` (`number`)

### 3.4 `ProfileManager` DataStore Schema (`Schema = 1`)
Built directly on `Games/Constellation/src/server/ProfileStore.luau`:
- `Schema = 1`
- `Stardust = 0`
- `WingsTier = 1`
- `MultiPetTier = 1`
- `BagCapacity = 50`
- `MaxPedestals = 2`
- `OwnedPets = {}` (`[petUid] = { SpeciesId, Rarity, SizeMult, MutMod, Level, AcquiredUnix, Locked }`)
- `EquippedPets = {}` (`{ petUid1, ... }`)
- `UnlockedIndexIds = {}` (`[speciesId] = true`)
- `AutoDeleteRarities = {}` (`[rarity] = boolean`)
- `PlotSlots = {}` (`[1..10] = { PetUid = string?, PendingStardust = number, LastTickUnix = number }`)
- `PityCounter = 0`
- `RollHistory = {}` (ring buffer capped at **50** entries: `{ ZoneId, SpeciesId, Rarity, Unix }`)
- `Receipts = {}` (`[purchaseId] = true`) & `ReceiptOrder = {}` (FIFO capped at **100** keys to keep `ProcessReceipt` idempotent without unbounded profile bloat)
- `LastLogoutUnix = 0`
- `FtueStep = 0`
- `PlaytimeSeconds = 0`

### 3.5 World Coordinates, `CorridorMath` & Additive `LuckMath` Contracts
- **Hub Island:** `220 x 4 x 220` Classic Stud floor centered at `(0, 0, 0)` (top at `Y = +2`). Spawn `(0, 2, +20)` facing `-Z`. LaunchPad `(0, 2, -75)`. Stations: Shrine `(-35, 2, -25)`, WingShop `(+35, 2, -25)`, DailyChest `(0, 2, +45)`.
- **8 Plots:** `Plot_1..4` at `X = -85`, `Z = -55, -3, +49, +101`; `Plot_5..8` at `X = +85`, `Z = -55, -3, +49, +101` (`44 x 2 x 44` Classic Stud slabs facing inward toward `X = 0`).
- **Sky Corridor (`CorridorMath.luau`):**
  - Origin `O = Vector3.new(0, 12, -90)`, pitch angle `20°` upward toward `-Z` (`dir = Vector3.new(0, math.sin(math.rad(20)), -math.cos(math.rad(20))).Unit`).
  - Both Server validation and Client flight/biome placement use `CorridorMath.worldPos(s, xOffset, yOffset)` and `CorridorMath.getZoneAt(s)` across `0..2,700` Studs matching `Constellation_V1_Tech_Spec.md`.
- **6 Ground Biomes (`GroundBiomes`):** `6` Classic Stud slabs beneath the corridor at `Y = -40`, width `W = 160`, `Z = -90 .. -2627`.
- **Additive Luck (`LuckMath.FlattenOdds`):**
  - Never multiply base probabilities naively past `1.0`. Implement additive/flattening rarity weight scaling (`LuckMath.FlattenOdds(baseWeights, effectiveLuck)`) so higher `EffectiveLuck` compresses common weights and boosts rare/secret tiers while staying normalized (`sum == 1.0`). Must pass the `1,000,000`-roll Chi-Square verification (`chi/dof <= 2.0`).

---

## 4. UI Art Style Spec & Guardrails (`Throw Food For Animals × Steal an Egg`)

**Visual North Star:** Every UI screen, HUD pill, shop card, index modal, launch gauge, and 3D world billboard MUST match the chunky, bright, glossy cartoon Roblox simulator aesthetic of **Throw Food For Animals** (`REF-174`, `REF-175`, `REF-184`) and **Steal an Egg** (`REF-182`). Inspect `Games/Constellation/References/F_UI_Icons_Thumbs/REF-174.png` through `REF-185.png` before writing a single `GuiObject`.

### 4.1 Hard Visual Bans (Immediate QA Fail)
- **NO** dark fantasy / Xianxia / Guofeng ink-wash UI, parchment, filigree corner brackets, or gold hairline borders.
- **NO** serif or thin geometric fonts (`Montserrat`, `Merriweather`, `RobotoMono`, etc. are banned for primary UI).
- **NO** translucent minimalist glassmorphism frames or `1 px` thin gray/gold borders.
- **NO** un-outlined floating text over the 3D world (`UIStroke` is mandatory on every HUD number, banner, and label).
- **NO** tweening `UIStroke.Thickness` directly (causes Roblox flicker/stutter; tween `UIScale` instead).

### 4.2 Signature Chassis, Stud/Stripe Textures & Typography (`REF-174`, `REF-179`, `REF-182`, `REF-184`)
1. **Modal Chassis:**
   - Outer Container: Deep charcoal-slate (`#151822`–`#1E222F`) rounded container (`UICorner` `12–16 px` on modals, `8–10 px` on sub-cards), bordered by a thick solid black `UIStroke` (`3–4 px`, `Enum.LineJoinMode.Round`).
   - Header Bar: Saturated top header strip separated from body by a `3 px` black border — sky blue (`#359CFF -> #1E7CF5`), bright cyan (`#3CC8FF -> #1796E6`), or bubblegum magenta (`#E942CE -> #C624A9`) — overlaid with **subtle `45°` lighter diagonal stripes (`8–12%` white tile)**.
   - Close Button (`X`): Chunky square cherry-red button (`#EB2A2A` → `#C61818`, `3 px` black stroke, bold white `X`) pinned at the top-right corner (`REF-174`, `REF-182`, `REF-184`).
   - Interior Stud Micro-Texture (`REF-182` Steal an Egg): Tile a subtle classic Roblox square-stud image (`6–10%` white/light-slate opacity) inside dark modal interiors and inside green/blue progress bar fills so panels share the same toy-like tactile surface as the Classic Stud ground.
2. **Typography & Strokes:**
   - Primary Font: **`Enum.Font.FredokaOne`** across ALL buttons, headers, numbers, rarity tags, and world billboards (`GothamBlack` only as fallback for unsupported Unicode glyphs).
   - Mandatory Solid `#000000` `UIStroke` (`LineJoinMode.Round`): `3–4 px` on top-level headers, launch prompts & HUD counters; `1.5–2.5 px` on card stats, button captions & badges.
   - Text Colors: Crisp White (`#FFFFFF`) for titles/actions; Bright Cash Green (`#4DFF3B`) for Stardust/income; Sky Cyan (`#33C2FF`) for Wing Power/speed; Sunny Gold (`#FFE033`) for multipliers/tier crests.
3. **Candy Button System & Locked Semantic Color Coding:**
   - Every interactive button uses: thick `2.5–3 px` `#000000` outer stroke + vertical top-to-bottom saturation `UIGradient` + soft top `35%` white gloss sheen (`~18–22%` alpha) + `UIMotion.luau` press feedback (`UIScale` squash to `0.92` over `0.10s`, `Back Out`, `Scale = 1.0` on release + snappy click SFX).
   - **Buy / Upgrade / Claim / Shop / Equip Best:** Vivid Lime-Emerald (`#6BF536` → `#34C718`)
   - **Price / Coin / Robux / Featured Sale CTA:** Warm Amber-Gold (`#FFC928` → `#FF9500`)
   - **Index / Details / View Odds / Secondary Info:** Bright Sky Blue (`#45C2FF` → `#1A86F5`)
   - **Close (`X`) / Delete / Cancel / Alert Dot (`!`):** Cherry Red (`#FF3B3B` → `#CC1818`)
   - **Equipped / Owned / Max / Disabled:** Cool Slate (`#5A606E` → `#434854`)

### 4.3 Exact Screen-by-Screen UI Blueprint (`REF-174..185` Parity)
- **Bottom-Left Floating Currency Readouts (`REF-174`, `REF-182`, `REF-184`):**
  - NO heavy background frames around persistent currencies! Render large, crisp glossy 2D/3D-rendered icons (`Wing Power`, `Stardust`) paired directly with oversized bold `FredokaOne` numbers (`Wing Power` `#33C2FF`, `Stardust` `#4DFF3B`) with thick `3.5 px` black strokes, positioned cleanly above safe-area bottom-left edges.
- **Left-Edge Compact Sidebar Stack (`REF-182`):**
  - Tightly spaced rounded candy pills (`Shop` green, `Wings` purple/gold, `Index` sky blue, `Pets` orange/cyan, `Daily` red/pink) with crisp illustrated icons + bold short uppercase labels + red `!` notification pills where rewards are ready (steady or gentle pop only on ready state — never strobe endlessly). Include compact toggle pill switches (e.g. `Dynamic HUD`, `Auto-Skip` styled like `Slow Mode` in `REF-182`).
- **Launch Power Slider Card (`REF-174`):**
  - Compact dark charcoal rounded card (`3 px` black stroke) anchored bottom-left above currency numbers when standing on `LaunchPad`: `[Wing Icon] LAUNCH POWER <num> MAX [X]`, segmented bright-blue horizontal track (`REF-174`) with dark vertical tick marks, circular white thumb knob with sky-blue center dot, and bottom live destination readout (`Lands in: <CURRENT MAX SECTION>` tinted in the target section's accent color).
- **Center `1.0s` Vertical Launch Timing Bar (`REF-175`):**
  - Centered beside the player avatar on launch prep: tall vertical capsule (`4 px` black stroke) split by crisp black horizontal lines into 5 stacked color bands grading bottom-to-top Red `#FF4A3D` → Orange `#FF9C33` → Yellow `#FFE438` → Lime `#8BF538` → Bright Green `#3CE83C`, traversed by a wide white black-outlined horizontal marker pill + floating `+Power` readout + bold black-stroked `TAP TO LAUNCH!` (`TOO EARLY!` / `TOO LATE!` / `PERFECT!` pops).
- **Deterministic Wing / Upgrade Shop (`REF-184`):**
  - Dark outer window (`3–4 px` black stroke) + magenta/cyan diagonal-striped header + top-right red `X` + horizontal scrolling row of 3 visible tall portrait cards (`UICorner` `10 px`). Each card uses a luminous pastel-to-vibrant gradient (`#8BE8FF` → `#E59CFF`), bold white black-stroked item title + subtitle, crisp 3D `ViewportFrame` preview (`LightColor` neutral white, properly framed FOV), dark plum tier pill (`Tier 2` with green text), and a full-width bottom action button (`EQUIPPED` slate or amber-gold `$Stardust` cost). Currently equipped card gets a `3 px` neon-lime `#5CFF4A` highlight border.
- **Pet Index Screen (`REF-182`):**
  - Dark stud-textured body + striped cyan header + external right-side tab pills (`World` / `Limited`). Each section row shows a tall vertical illustrated biome banner on the left, a `2x2` (4 V1 pets) rarity-colored pet tile grid in the center (locked pets render as solid `#181A22` dark silhouettes labeled `???` on colored rarity gradient; unlocked pets show full-color render + pet name), a thick green stud-textured completion bar (`1/4`), and a right-side preview panel with a green `Rewards:` box and lime `CLAIM!` button.
- **Pet Bag & Stat Inspection Card (`REF-179`):**
  - Rounded charcoal grid with rarity-bordered square tiles (`UIAspectRatioConstraint`), top-left Lock icon, top-right `RAINBOW`/`GOLD`/`DIAMOND` angled ribbon + equipped green paw badge, bottom-center `Equip Best` lime CTA + Trash/Auto-Delete/Lock quick toggles + `Equipped X/4` & `Bag X/50` pills, plus a floating right-side Inspection Card showing big 3D `ViewportFrame`, star rank, weight/size (`1x` / `1.75x` / `2.5x`), rarity badge, `4` clean stat rows, and lime `Equip` + cherry-red `Delete` buttons.
- **Boost / Sky Event / Odds Pills (`REF-175`, `REF-182`, `REF-185`):**
  - Top-right `Luck` / `Surge` pill: purple-to-magenta gradient pill with an overlapping glossy clover/star icon breaking slightly outside the top-left border, dark price/timer chip, and crisp blue `DETAILS` / `VIEW ODDS` button (opens live `GetDropRates` odds modal + `PityCounter` + `50`-roll `RollHistory`). Bottom-right compact Event countdown (`<Moon/Storm Icon> in 4m 46s`, `#FFFFFF` `FredokaOne` + `3 px` black stroke).
- **3D World `BillboardGui`s (`REF-184` style):**
  - Place clean black-stroked `BillboardGui` labels directly above **Base Plot Pedestals** (`Pet Name` + `+125/s` green income), **Wing Shop**, **Training Shrine**, **Daily Chest**, and **Egg/Biome Gates** (`MaxDistance <= 65` studs) so players read prices, timers, and passive yields directly in the world just like *Steal an Egg* / *Throw Food* without opening menus.
- **Mid-Flight Cleanup (`Dynamic HUD`):**
  - During active flight (`ActiveState == "Flying"`), fade out side menu buttons and shop clutter (`<= 12%` screen area occupied), keeping only the compact top-center **Section Arrival Pill** (`BREEZE VALLEY -> RAINBOW`), right-edge slim **Altitude Progress Bar** (`REF-177` style), bottom-center **Overdrive Charge Bar** (`REF-176`), and bottom-left Wing Power / Stardust numbers.

### 4.4 Responsive & Technical Enforcement
- **Layout:** `Scale` sizes/positions + `AnchorPoint (0.5, 0.5)` + `UIAspectRatioConstraint` + `UIListLayout`/`UIGridLayout`; `MinTextSize >= 12` (`UITextSizeConstraint`); touch targets `>= 44–48 px` with `>= 8 px` gaps; respect `ScreenGui.ScreenInsets` so nothing collides with Roblox CoreGui TopBar (`REF-174` top-left corner cleared) or mobile thumbstick/jump zones.
- **Textures & Validation:** Upload all custom striped headers, classic-stud UI overlays, glossy buttons, and `F_UI_Icons_Thumbs` icons via **`tools/img_upload.py`** (never `upload_asset.py`). Keep clipped `CanvasGroup.Rotation = 0`. Pass `UIValidate.luau` with **`0` errors** across all 7 screen aspect ratios in `StudioDeviceSimulatorService`, and visually compare Studio screenshots (`tools/studio_window.py 9` + `screen_capture`) directly beside `F_UI_Icons_Thumbs/REF-174..185`.

---

## 5. Coordinator + 6 Specialized Non-Overlapping Subagent Briefs

### Coordinator (You — Architect, Studio Synchronizer & QA Lead)
- **Owns:** `Games/Constellation/src/shared/` & `ReplicatedStorage/Config/` contract lock (`ZonesConfig`, `WingsConfig`, `PetsConfig`, `EventsConfig`, `CorridorMath`, `LuckMath`), ALL Roblox Studio MCP write calls (`execute_luau`, `multi_edit`, `start_stop_play`, `save_place`), `tools/studio_live.py`, `tools/studio_push.py`, and milestone exit gates.
- **Wave 0 Duties:** Read `Constellation_V1_Tech_Spec.md`, `Constellation_GDD.md`, and `Roblox Dev/Library/LihFolk/ROUTER.md`; freeze shared config/math/remote contracts before launching Wave 1; verify Studio connection with `tools/studio_window.py 9`.

### Subagent 1: Server Engine, Data, Security & Economy (`Server & Math`)
- **Owns:** `Games/Constellation/src/server/Core/{ProfileManager,RemoteValidator}.luau`, `Games/Constellation/src/server/Systems/{HubServer,EventServer,PetGachaServer,MonetizationServer,SaluteServer}.luau`, and `LuckChiSquareTest.luau`.
- **Must Read:** `Games/Constellation/src/server/ProfileStore.luau`, `Roblox Dev/Library/LihFolk/Skill - Roblox DataStore Safety.md`, `Roblox Dev/Library/LihFolk/Skill - Roblox Secure Remotes.md`, `Roblox Dev/Library/LihFolk/Skill - Roblox Anti-Exploit Review.md`, `Roblox Dev/Library/LihFolk/Skill - Roblox Monetization Compliance.md`, `.claude/skills/roblox-data/SKILL.md`, `.claude/skills/roblox-monetization/SKILL.md`.
- **Key Implementation Mandates:**
  - `ProcessReceipt` returns `Enum.ProductPurchaseDecision.NotProcessedYet` on transient load/save failure; records `Receipts[purchaseId]` with `ReceiptOrder` `100`-cap **before** returning `PurchaseGranted`.
  - Fail-closed `PolicyService:GetPolicyInfoForPlayerAsync`: default `RandomItemsRestricted = true` and `PaidTradingAllowed = false` until verified; handle PolicyService failures cleanly without granting restricted random purchases.
  - Plot passive income ticks safely (`os.time()` delta capped), supports `CollectSlot` & `CollectAll`, enforces `MaxPedestals` (`2..10`).
  - Compute additive `EffectiveLuck` from Equipped Pets, Wing Tier, Active World Event, and `[G]` Salute co-op buff.

### Subagent 2: Flight, Launch Timing & Controls (`Flight & Controls`)
- **Owns:** `Games/Constellation/src/server/Systems/FlightServer.luau`, `Games/Constellation/src/client/{ClientBootstrap.client,FlightClient,CorridorVFXClient,CutsceneClient,CameraController}.luau`.
- **Must Read:** `Roblox Dev/Research/Roblox Engine/Server Authority Netcode (2026-11-21).md`, `Roblox Dev/Research/Roblox Engine/First-Person Feel, Mobile Touch and Cross-Tier Lighting (2026-11-20).md`, `Roblox Dev/Research/Game Design/Timing Minigame Juice (2026-11-16).md`, `Roblox Dev/Research/Game Design/Ride and Runner Minigame Design (2026-11-09).md`, `.claude/skills/roblox-physics/SKILL.md`, `.claude/skills/roblox-camera/SKILL.md`, `.claude/skills/roblox-input/SKILL.md`.
- **Key Implementation Mandates:**
  - `1.0s` Timing Bar (`REF-175`) on `LaunchPad` with distinct **`TOO EARLY`** / **`TOO LATE`** / **`PERFECT!`** states + sweet-spot multiplier.
  - Launch juice: **`50–70 ms` hit-stop** impact freeze + dynamic FOV curve (**`70° → 66°` squash → `80°–92°` speed surge**) + subtle roll bank on lateral steering + camera pull-back smoothing.
  - Stamina sputter cue when energy < `20%` (`REF-155`), clean `1.5s` vertical dive (`REF-156`), Ground Landing Shockwave (`REF-157`), `0.7s` First-Gate Shatter, and scaled pet reveal timing (`Common/Uncommon` quick `0.8s`, `Rare/Epic` `3s`, `Mythic/Secret` `5s/7.5s` per `Constellation_V1_Tech_Spec.md`).
  - Support PC (`WASD`/Space/Shift), Mobile (`TouchThumbstick` + big Launch/Boost touch buttons `>= 48 px`), and Gamepad. Strictly bound per-frame client CPU (`<= 2 ms` via `tools/perf_probe.luau`).

### Subagent 3: Hub Island, Plots, 6-Section Sky Corridor & Ground Biomes (`World & Architecture`)
- **Owns:** Procedural / modular Luau builders (`src/server/WorldBuilder/`) for `HubIsland`, `Plots` (`8` plots), `SkyCorridor` (`S1–S6`), `GroundBiomes` (`6` slabs at `Y = -40`), `BillboardGui` station signs, and `Lighting` presets (`Cross-Tier Lighting`).
- **References Assigned (`Constellation_215_Reference_Checklist.md`):**
  - Classic Stud Maps & Terrain (`Games/Constellation/References/A_Map_Studs/`, `REF-001..025`)
  - Hub Stations, Pedestals & Wing Props (`Games/Constellation/References/B_Hub_Wings_Props/`, `REF-026..055`)
  - Sections 1–6 Landmarks, Portals, Hoops & Floor Slabs (`Games/Constellation/References/C_Sections_1_6/`, `REF-056..103`)
- **Must Read:** `Roblox Dev/Research/Process and Tools/Roblox Build Conventions (2026-12-01).md`, `Roblox Dev/Research/Roblox Engine/Fog haze and volumetric light in Roblox.md`, `Roblox Dev/Research/Roblox Engine/Mobile performance limits.md`, `Roblox Dev/Research/3D and Art/Soft Pastel Cartoon Look (2026-11-16).md`, `.claude/skills/roblox-building/SKILL.md`, `.claude/skills/roblox-lighting/SKILL.md`.
- **Key Implementation Mandates:**
  - Classic Stud split (`Enum.Material.Plastic` + Top Stud texture) for `HubIsland`, `8` Plot bases (`44x2x44`), and `6` `GroundBiomes` slabs (`Y = -40`, `W = 160`, `Z = -90..-2627`); Smooth Low-Poly (`SmoothPlastic`, zero PBR normal/roughness maps) for Arch Gates (`< 2,500` tris), `FloatingDecor` (`< 2,500` tris, `CanCollide/CanTouch/CanQuery/CastShadow = false`), StarRings/Pickups/StormClouds (`< 500` tris).
  - Exact coordinates: `HubIsland (0,0,0)`, `SpawnLocation (0,2,+20)`, `LaunchPad (0,2,-75)`, `Shrine (-35,2,-25)`, `WingShop (+35,2,-25)`, `DailyChest (0,2,+45)`, `8` Plots (`X=±85, Z=-55,-3,+49,+101`).
  - Readable sky/atmosphere across Roblox Graphics Quality Level `1` (mobile) and Level `10` (PC).

### Subagent 4: Blender Pets, 6 Wing Tiers, Shards & Rarity VFX (`Pets, Wings & VFX`)
- **Owns:** Blender models exported to `Games/Constellation/assets/models/` (`24` Base V1 Pets `< 1,500` tris + `6` Wing Tiers `< 2,000` tris + `6` Pickups/StarRings/StormClouds `< 500` tris + ArchGates `< 2,500` tris) + `PetVisualController.luau`.
- **References Assigned (`Constellation_215_Reference_Checklist.md`):**
  - `6` Wing Tiers & Hub Prop Meshes (`Games/Constellation/References/B_Hub_Wings_Props/`, `REF-026..055`)
  - `24` Base V1 Pets (`Games/Constellation/References/D_V1_24_Pets/`, `REF-104..151`)
  - Cutscenes, Landing/Dive/Gate VFX & Egg Reveal Shockwaves (`Games/Constellation/References/E_Cutscenes_VFX/`, `REF-152..173`)
- **Must Read:** `Roblox Dev/Library/LihFolk/Skill - Roblox Asset Import.md`, `Roblox Dev/Research/3D and Art/Pet Models and Icon Craft Audit (2026-11-24).md`, `Roblox Dev/Research/3D and Art/3D Model Grading.md`, `Roblox Dev/Research/3D and Art/3D Model Workflow.md`, `Roblox Dev/Research/3D and Art/Glossy Finish Recipe.md`, `Roblox Dev/Research/3D and Art/Roblox Limits Context for Claude Design (2026-11-09).md`, `Roblox Dev/Research/VFX and Animation/Magical Roll Animation Playbook.md`, `Roblox Dev/Research/VFX and Animation/Reveal Juice - motionbykrit (2026-11-08).md`, `Roblox Dev/Research/VFX and Animation/Beam and Impact VFX Recipes.md`, `Roblox Dev/Research/VFX and Animation/Transitions and VFX Quality (2026-11-08).md`, `.claude/skills/roblox-animation-vfx/SKILL.md`.
- **Key Implementation Mandates:**
  - Always launch Blender automation with `--factory-startup`. Every mesh faces **`-Z` forward**, bottom-center pivot (`Y = 0`) for grounded props or geometric center for mid-air props, **`SmoothPlastic` (zero PBR maps)**. Use `Blender/bbox_report.py`, `Blender/inspect_glb.py`, `Blender/live_export.py`, `Blender/turntable.py`, and `tools/audit_tris.py`.
  - Grade EVERY pet & wing model against `3D Model Grading.md` using a **6-view turntable on neutral mid-slate background** (`Front`, `3/4`, `Left`, `Right`, **`Back 180°`**, `Top`) PLUS a **`160x160` black silhouette blackout check**.
  - Validate emitter particle counts, light lifetimes, and overdraw with `tools/fx_quality.py` and `tools/rbxl_emitters.py`.

### Subagent 5: UI, HUD, Egg Gacha UX & Dynamic HUD (`UI & Gacha UX`)
- **Owns:** `Games/Constellation/src/client/{HUDController,TutorialClient,DynamicHUDController}.luau` + modular **Throw Food × Steal an Egg** UI component library (`src/shared/UI/UITheme.luau` + modal builders) + generated/uploaded UI sprite/stud/stripe packs.
- **References Assigned (`Constellation_215_Reference_Checklist.md`):**
  - All UI Screens, Gauges, Cards, Shop, Index & Icons (`Games/Constellation/References/F_UI_Icons_Thumbs/`, `REF-174..197`)
- **Must Read:** **Section 4 above** + `Games/Constellation/References/F_UI_Icons_Thumbs/REF-174..185` + `Roblox Dev/Library/LihFolk/Skill - Roblox UI Builder.md`, `Roblox Dev/Research/UI/Why Ours Looks Lower Quality.md`, `Roblox Dev/Research/UI/UI Quality Bar.md`, `Roblox Dev/Research/UI/UI Design Playbook.md`, `Roblox Dev/Research/UI/Non-Distracting HUD and Feature Inspirations (2026-11-20).md`, `Roblox Dev/Research/UI/Accessibility guidelines for our game.md`, `Roblox Dev/Research/UI/Gacha Pull Beats (2026-11-03).md`, `Roblox Dev/Research/UI/HUD Collection Results Boards.md`, `Roblox Dev/Research/UI/Viral Game HUDs (2026-11-10).md`, `Roblox Dev/Research/UI/Loading and Reveal Spec.md`, `Roblox Dev/Research/Game Design/FTUE, Co-Op Chemistry and Economy Pacing (2026-11-20).md`, `.claude/skills/roblox-gui/SKILL.md`.
- **Key Implementation Mandates:**
  - Follow **Section 4** pixel-for-pixel: `FredokaOne` + solid `#000000` `UIStroke`s + charcoal rounded frames + diagonal-striped cyan/magenta/blue headers + classic stud micro-textured panel interiors + candy gradient buttons (`Lime`, `Gold`, `Sky`, `Red`, `Slate`) + borderless bottom-left currency counters (`Wing Power`, `Stardust`) + 3D `BillboardGui` station/pedestal labels.
  - **Dynamic HUD:** Auto-fade non-essential side buttons during active flight; keep persistent chrome `<= 12%` screen area; show `[G]` Salute prompt & Rested Bonus card cleanly in Hub.
  - **Mandatory Paid Random Items UI:** `DETAILS` / `VIEW ODDS` button opening `GetDropRates` live server table + visible non-expiring `PityCounter` (`X / PityMax`) + `50`-roll `RollHistory` log; disable Robux random-item buttons cleanly when `RandomItemsRestricted == true`.
  - Build cleanly on `UIMotion.luau` & `UIValidate.luau`; upload custom textures strictly via `tools/img_upload.py` (**never** `upload_asset.py`).

### Subagent 6: Audio, Analytics, Monetization Compliance & Soak QA (`Audio, Analytics & QA`)
- **Owns:** `Games/Constellation/src/server/Core/AnalyticsManager.luau`, `Games/Constellation/src/server/Tests/ServerSoakTest.luau`, `Games/Constellation/src/client/AudioController.luau`, sound asset manifest & verification reports.
- **Must Read:** `Roblox Dev/Library/LihFolk/Skill - Roblox Debugging.md`, `Roblox Dev/Library/LihFolk/Skill - Roblox Performance Audit.md`, `Roblox Dev/Library/LihFolk/Skill - Roblox Vault Research.md`, `Roblox Dev/Research/Audio/Subterranean Soundscapes and Dynamic Audio (2026-11-20).md`, `Roblox Dev/Research/Audio/Music in tower defense.md`, `.claude/skills/roblox-audio/SKILL.md`, `.claude/skills/roblox-analytics/SKILL.md`, `.claude/skills/roblox-publish-checklist/SKILL.md`.
- **Key Implementation Mandates:**
  - **Two-Element Audio Rule & Ducking:** Layer crisp transient + harmonic tail for launches, shard/pickup chimes, UI candy clicks, egg pops, and rarity reveals; apply `-6 dB` music ducking during high-rarity cutscenes/reveals; force `SoundService.AcousticSimulationEnabled = false`. Verify every audio asset duration/trim with `tools/check_sound_lengths.py` and source free sounds via `tools/free_ids.py` where needed.
  - **AnalyticsManager:** Wire `AnalyticsService:LogOnboardingFunnelStepEvent` for Progressive FTUE (`0–180s` steps: First Spawn → First Timing Launch → First Landing Pet Drop → First Pedestal Equip) plus `LogEconomyEvent` for Stardust sources/sinks and `LogCustomEvent` for `480s` / `660s` Creator Rewards engagement surges.
  - **Soak & Performance Scripts:** Write deterministic soak & stress test scripts callable via `StudioTestService:ExecuteMultiplayerTestAsync(2)` and `tools/perf_probe.luau`.

---

## 6. Wave-by-Wave Execution Sequence & Concrete Exit Gates

Execute continuously from **Wave 0 → M1 → M2 → M3 → M4** with **zero breaks or human check-ins**. Within each Wave, spawn the listed subagents **in parallel** with explicit file ownership; wait for their verified artifacts; then the **Coordinator** runs Studio sync and exit gates. Immediately upon passing each milestone's exit gate, call `save_place`, append verified numbers to `Games/Constellation/docs/OVERNIGHT_BUILD_LOG.md`, and advance straight into the next wave.

### Wave 0: Pre-Flight & Frozen Contract Spine (Coordinator Only)
1. Inspect `Games/Constellation/src/` and freeze `ReplicatedStorage/Config/` (`ZonesConfig`, `WingsConfig`, `PetsConfig`, `EventsConfig`, `ShopConfig`), `ReplicatedStorage/Shared/` (`CorridorMath`, `LuckMath`), and `ReplicatedStorage/Remotes` manifest.
2. Verify Studio MCP connectivity & focus window (`tools/studio_window.py 9`).
3. **Gate 0:** All config IDs match `Constellation_V1_Tech_Spec.md` and `Constellation_215_Reference_Checklist.md` (`24` V1 pets, `6` wings, `6` sections, `8` plots).

### Milestone 1 (`M1`): Greybox Core Flight Loop & Server Spine
- **Parallel Wave 1:** Launch **Subagent 1** (`ProfileManager`, `RemoteValidator`, `HubServer`) + **Subagent 2** (`FlightServer`, `FlightClient`, `CorridorVFXClient`, `CameraController`) + **Subagent 3** (Greybox `HubIsland` `220x4x220`, Spawn, LaunchPad, `8` Plot pads, `6` `GroundBiomes` slabs, Corridor guide hoops along `CorridorMath`).
- **Coordinator Sync:** Push Luau tree via `tools/studio_live.py` / `tools/studio_push.py`. Run automated flight + pickup claim test (`start_stop_play` / `execute_luau`) and `tools/perf_probe.luau`.
- **M1 Exit Gate:**
  - Power Slider (`REF-174`) + `1.0s` Vertical Timing Bar (`REF-175`) render **`TOO EARLY`** / **`TOO LATE`** / **`PERFECT!`** cleanly; launch triggers `50–70 ms` hit-stop + `70°→66°→80°+` FOV curve.
  - Player flies cleanly along `CorridorMath`, collects pickups, banks Stardust + lands cleanly, and persists `Stardust` in `ProfileManager` (`DataStore` write/reload verified).
  - `tools/perf_probe.luau`: Client frame CPU `<= 2.0 ms`, Server heartbeat `< 5.0 ms`.
  - `save_place` called.

### Milestone 2 (`M2`): Progression, Plots, 3D Pets, Wings, Gacha & Throw Food/Steal Egg UI
- **Parallel Wave 2:** Launch **Subagent 1** (Plot passive income, `PetGachaServer`, `MonetizationServer`, `LuckChiSquareTest.luau`) + **Subagent 3** (Full stylized `S1–S6` sky geometry, Hub buildings, Classic Stud terrain, `BillboardGui` station signs, lighting across Quality `1` & `10`) + **Subagent 4** (`24` Base V1 Pets + `6` Wing Tiers + Pickups + ArchGates in Blender → `tools/audit_tris.py` → 6-view renders + `160x160` silhouette blackout + `CutsceneClient` VFX) + **Subagent 5** (Full **Section 4** UI: `HUDController`, Wing Shop `REF-184`, Pet Index `REF-182`, Pet Bag & Card `REF-179`, Boost/Odds Modals, Dynamic HUD, `tools/img_upload.py`).
- **Coordinator Sync:** Import `.glb` meshes & uploaded UI `Image` IDs into `ReplicatedStorage/Assets` and `StarterGui`, push updated scripts, run verification gates.
- **M2 Exit Gate:**
  - **Blender Grading:** Every pet & wing tier passes `3D Model Grading.md` 6-view turntable (including **Back `180°`**) + `160x160` silhouette blackout + `tools/audit_tris.py` (`Pets < 1,500`, `Wings < 2,000`, `Gates < 2,500`, `Props < 500`).
  - **UI Validation & Visual Bar (Section 4):** `UIValidate.luau` reports **`0` errors** across all 7 screen aspect ratios via `StudioDeviceSimulatorService`; `tools/look_quality.py` confirms clean contrast; `tools/fx_quality.py` passes VFX budgets; **zero** Section 4 hard bans violated (`FredokaOne`, black `UIStroke`s, striped headers, stud interior texture, candy button gradients, borderless bottom-left currency).
  - **Gacha Math:** `LuckChiSquareTest.luau` runs `1,000,000` simulated rolls per zone/egg tier with **`chi/dof <= 2.0`** and additive `EffectiveLuck` bounds intact.
  - **Visual Reference Parity:** Coordinator runs `tools/studio_window.py 9` + `screen_capture` on Hub, `S1–S6`, Launch Timing Bar (`REF-175`), Wing Shop (`REF-184`), Pet Index (`REF-182`), Pet Bag (`REF-179`), and Reveal Cutscene, comparing side-by-side against `Games/Constellation/References/`.
  - `save_place` called.

### Milestone 3 (`M3`): FTUE, Creator Rewards Retention, Co-Op, Audio & Multi-Player Soak
- **Parallel Wave 3:** Launch **Subagent 1** (`EventServer` 3-min Reachable Surge & 15–30m Solar/Storm/Eclipse events, `SaluteServer`, `RestedSeconds` bonus) + **Subagent 2** (Polished `1.5s` dive, sputter cue, landing shockwave sync, mobile/gamepad polish) + **Subagent 5** (`TutorialClient` `0–180s` onboarding awarding `60%` Overdrive, `[G]` Salute UI, Rested return summary, Dynamic HUD flight fade) + **Subagent 6** (`AudioController` two-element SFX + `-6 dB` ducking + `AcousticSimulationEnabled = false`, `AnalyticsManager`, `ServerSoakTest.luau`).
- **Coordinator Sync:** Push full V1 feature set, run audio length check (`tools/check_sound_lengths.py`), run `StudioTestService:ExecuteMultiplayerTestAsync(2)` 2-player soak (`ServerSoakTest.luau`), inspect `get_console_output`.
- **M3 Exit Gate:**
  - `0` runtime errors/warnings in `get_console_output` across a full 2-player launch → pickup → land → plot → gacha → `[G]` salute cycle.
  - `480s` & `660s` engagement hooks + Progressive `0–180s` FTUE onboarding funnel fire cleanly in `AnalyticsManager` test trace.
  - `tools/check_sound_lengths.py` passes; `SoundService.AcousticSimulationEnabled == false` verified.
  - `tools/perf_probe.luau`: `<= 2.0 ms` client / `< 5.0 ms` server under active pets & particles.
  - `save_place` called.

### Milestone 4 (`M4`): Pre-Publish Security, Compliance & Final Sign-Off
- **Coordinator + Subagent 1 & 6 Audit:**
  1. Run `Roblox Dev/Library/LihFolk/Skill - Roblox Anti-Exploit Review.md` checklist against every RemoteEvent/RemoteFunction (`RemoteValidator` fuzz test with `NaN`, `math.huge`, oversized strings, negative currencies, cooldown spam).
  2. Run `Roblox Dev/Library/LihFolk/Skill - Roblox DataStore Safety.md` & `Roblox Dev/Library/LihFolk/Skill - Roblox Monetization Compliance.md` audit (`ProcessReceipt` retry/idempotency, `ReceiptOrder` `100` cap, `RollHistory` `50` cap, `PolicyService` fail-closed `RandomItemsRestricted` simulation).
  3. Run `tools/script_sizes.py`, final `UIValidate.luau` 7-aspect sweep, final `StudioDeviceSimulatorService` screenshot check (`tools/studio_window.py 9` + `screen_capture`), and `roblox-publish-checklist`.
  4. Execute final `save_place` and write the complete V1 Readiness & Morning Handoff Report into `Games/Constellation/docs/OVERNIGHT_BUILD_LOG.md` (and your final summary) citing measured timings, Chi-Square output, `UIValidate` counts, and screenshot verification against `REF-174..185`.

---

## 7. Overnight Autonomous Execution & Failure-Recovery Playbook

When running unattended overnight, resolve issues locally with these exact fallback playbooks instead of stopping or asking for help:

### 7.1 Autonomous Decision, Checkpoint & 3-Strike Self-Heal Rules
- **Never Ask or Pause:** Whenever an implementation detail isn't pinned down by `Constellation_GDD.md`, `Constellation_V1_Tech_Spec.md`, or **Section 4**, pick the simplest, highest-FPS Roblox simulator pattern matching *Throw Food For Animals × Steal an Egg*, record the choice in `Games/Constellation/docs/OVERNIGHT_BUILD_LOG.md`, and continue.
- **3-Strike Self-Heal Rule:** On any failing test or gate (`UIValidate`, `perf_probe`, `LuckChiSquareTest`, `audit_tris`, console errors), inspect exact failure lines/screenshots (never trust vague scores—per `Engine and Studio Gotchas`, inspect the image or exact diff), fix root cause, and re-run up to `3` attempts. If a **non-blocking cosmetic detail** (e.g., 1 minor prop mesh or secondary decorative icon) still fails after `3` attempts, install a clean fallback tagged `NEEDS_POLISH`, document it under `Morning Follow-Ups` in `OVERNIGHT_BUILD_LOG.md`, and keep building core gameplay. Never ship broken server security, DataStore corruption, or crashing HUD scripts.
- **Git Hygiene:** If creating local source checkpoints, stage `.luau` / `.md` source files by explicit path — **NEVER** run `git add -A` in repos with binary `.rbxl` / `.glb` files.

### 7.2 Roblox Studio MCP, Playtest & Screenshot Recovery
- **StudioMCP Transient Failure / Timeout:** Wait `5s` and retry up to `3` times. **NEVER** kill `StudioMCP.exe`. If `tools/studio_live.py` fails to sync cleanly, switch to `tools/studio_push.py` and verify the pushed hierarchy via `tools/rbxl_tree.py`.
- **Black, Minimized, Late, or Missing-HUD Captures:** Always run `python tools/studio_window.py 9` immediately before screenshots. Remember Studio captures land `~1s` late, Edit-mode cameras reset after `execute_luau` returns, and `AlwaysOnTop` `BillboardGui`s do not render in Studio captures. Verify animated sequences (`1.0s` Timing Bar, dive/reveal beat timing) with `tools/record_window.py` + `tools/video_sheets.py`, and read automated test pass/fail results back from Player Attributes!
- **Studio Slowdown After Many Play Sessions (~150–190):** Batch multiple test assertions into consolidated Play runs (writing step results to Player Attributes) rather than restarting `start_stop_play` for every small assertion.
- **Playtest Hang / Infinite Yield:** Always pass explicit timeouts (`WaitForChild("Name", 10)`). If Play mode stalls, stop Play mode, read `get_console_output` to locate the yielding script or tight loop, fix it, and re-run.

### 7.3 DataStore & Monetization Testing Inside Studio Play
- Studio Play starts from a fresh state and may lack live Cloud API Services access. Do **NOT** stall waiting for live cloud DataStore persistence across rejoins. Verify `ProfileManager` (`Schema = 1`, `Receipts` / `ReceiptOrder` `100`-cap, `RollHistory` `50`-cap, `ProcessReceipt` retry/idempotency, fail-closed `PolicyService` handling) using `ProfileStore`'s local mock/studio mode in Play + unit assertions, then add `"Verify live Cloud DataStore rejoin & real Robux test purchase on published test server"` to `Morning Human Checks` in `OVERNIGHT_BUILD_LOG.md`.

### 7.4 Asset Upload Quota, Moderation Delay & Audio Caps
- **UI Image Uploads (`tools/img_upload.py`, max `1024 px`):** Newly uploaded images can take minutes to render or enter Roblox moderation review. NEVER stall overnight waiting for moderation approval! Always pair uploaded `rbxassetid://` decorative strips/icons with crisp procedural Roblox fallback styling (`UIGradient`, `UIStroke`, `UICorner`, `FredokaOne`, classic stud tile), log any still-pending asset IDs in `OVERNIGHT_BUILD_LOG.md`, and advance. Never call `upload_asset.py` for UI.
- **Audio Monthly Upload Limit (`10–100`/month):** Do NOT waste upload quota on generic sound effects. Search verified free catalog audio IDs with `tools/free_ids.py`, verify durations/trims with `tools/check_sound_lengths.py`, keep `SoundService.AcousticSimulationEnabled = false`, and only queue custom SFX uploads if strictly missing.

### 7.5 Blender MCP Stalls, Geometry & `ViewportFrame` Traps
- **Blender MCP Hang:** Always pass `--factory-startup` to Blender CLI/automation scripts (`Blender/live_export.py`, `Blender/turntable.py`, `Blender/inspect_glb.py`). **NEVER** kill `blender-mcp.exe` or `mcp-for-blender.exe`. If Blender MCP stalls twice on a mesh, switch to headless Blender CLI (`blender --background --factory-startup --python ...`). If an individual decorative prop/pet still fails after `3` attempts, swap in a clean stylized low-poly procedural primitive rig (`SmoothPlastic`, `-Z` forward, `< 1,500` tris), tag it `NEEDS_MESH_POLISH` in `OVERNIGHT_BUILD_LOG.md`, and finish the wave.
- **`ViewportFrame` Lighting Trap:** `Neon` glow and `PointLight`/`SurfaceLight` do NOT illuminate models inside `ViewportFrame` cards (Wing Shop `REF-184`, Pet Bag `REF-179`). Light cards with bright `ViewportFrame.Ambient` (`Color3.fromRGB(220,220,230)`) + `LightColor` + saturated `SmoothPlastic` base colors so icons pop against dark cards.

### 7.6 Luau, Lighting & Cutscene Runtime Gotchas (`Engine and Studio Gotchas`)
- **Script Limits:** Keep every `.luau` script well below `200,000` chars and `< 200` locals per function (`tools/script_sizes.py`); split monolithic logic into clean `ModuleScript`s.
- **Multi-Return Nil Bug:** Never write `local a, b = cond and fn()` (silently drops `b`); always write `if cond then a, b = fn() end`.
- **Automated Edit Comment Bug:** Never leave trailing `--` comments on the same line as `end`, `})`, or `,`.
- **Stale Async Callbacks:** Tag every flight run and cutscene with a monotonic integer (`runToken`, `cutsceneToken`) so cancelled runs or rapid re-launches ignore stale `task.delay` / `Tween.Completed` callbacks.
- **Clone Child-Order Bug:** Never depend on `GetChildren()` or `GetDescendants()` index ordering across clones or server/client boundaries; use explicit child names or `CollectionService` tags.
- **Lighting & Spatial Traps:** Keep `PointLight`s `>= 4` studs away from surfaces (avoids white blowout), keep `Atmosphere.Density < 0.35`, pause ambient-sky updates during cutscenes so they don't clobber cutscene color grading, set `CanQuery = true` on any world `SurfaceGui` adornee expecting clicks, and pass `ScreenInsets` cleanly so CoreGui TopBar is never covered.

### 7.7 Subagent Failure Recovery & Morning Handoff Report
- **Subagent Timeout / Crash / Context Limit:** Inspect files that subagent already wrote on disk, preserve all valid modules/meshes, spawn a narrowly scoped replacement subagent for ONLY the remaining missing files, and continue.
- **Morning Handoff Report (`Games/Constellation/docs/OVERNIGHT_BUILD_LOG.md`):** On completing `M4` + final `save_place`, finalize the log with:
  1. Milestone `M1–M4` completion summary + exact observed metrics (`perf_probe.luau`, `UIValidate.luau`, `LuckChiSquareTest`, `audit_tris.py`, `check_sound_lengths.py`, `StudioTestService:ExecuteMultiplayerTestAsync(2)` console output).
  2. All autonomous decisions & trade-offs made overnight.
  3. Any `NEEDS_POLISH` / `NEEDS_MESH_POLISH` / pending image moderation IDs.
  4. Short **Morning Human Checklist** (live published-server DataStore rejoin + DevProduct test purchase, real-phone touch ergonomics check, ear-check on SFX/music ducking mix).
