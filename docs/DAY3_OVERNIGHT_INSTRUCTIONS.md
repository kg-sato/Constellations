# Constellation — Day 3 Overnight Build Instructions

**Scope Guardrails (Read First)**
- **No numerical grades anywhere:** Do not write numeric scores or self-grades in logs or reviews. State only concrete changes, factual checks, and visual capture paths.
- **Keep per-run economy balance unchanged:** When stretching the corridor `1.5x` (`2,700` -> `4,050` studs), scale `StardustPerStud` and `WingPowerPerStud` by `1/1.5` (`2/3`) so rewards per flight stay equivalent. Do not alter wing `Cost`, `Rarity`, `Size`, or `Variant` odds.
- **Stop using Studio AI `generate_mesh` for pets and stop using Cycles photorealistic feather cards for wings.** Both clashed with the Classic Stud hub and voxel islands.
- **Keep Day 2 wins intact:** Keep the compact Tap Simulator REBORN hub HUD (`d84d765`), symmetrical `X = 0` hub layout, no Hub Egg Stands / `BuyEgg`, and the `ClientBootstrap` soak fix.
- **Read Companion Blueprints Before Starting:** Follow `docs/DAY3_PETS_BLUEPRINT.md` (with `References/D_V1_24_Pets/stud_blocky_ref_1.png`, `stud_blocky_ref_2.png`, `stud_blocky_ref_3.png`) for all 24 pets, and `docs/DAY3_CUTSCENE_SPEC.md` for both cutscenes.

---

## Priority 1 — Remove Bottom Ground Slabs Completely
*Files: `src/server/WorldBuilder/Biomes.luau`, `src/server/WorldBuilder/Build.luau`, `src/shared/CorridorMath.luau`, `src/client/FlightClient.luau`, `tools/gates/gate0.luau`, `tools/prelaunch_shots.py`.*

### Issues
- The 6 flat `GroundBiomes` strips underneath the corridor ruin the illusion of soaring through open sky and space, consume ~600+ parts out of the `2,500` world budget, and anchor landings to the ground instead of the new mid-air Icarus rescue cutscene.

### Required Changes
1. **Remove `workspace.GroundBiomes` (`Build.luau`, `Biomes.luau`):**
   - Stop building `GroundBiomes` in `Build.luau` and remove any existing `workspace.GroundBiomes` model on rebuild.
   - Update `Corridor.luau` (`placeDecor`) so lower-layer sky decor no longer needs to avoid deleted ground slabs—use the space beneath the flight tunnel freely for clouds and floating sky islands.
2. **Switch Flight Endings to Pure Mid-Air (`FlightClient.luau`, `CorridorMath.luau`):**
   - Remove the downward ground-slab raycast loop (`GROUND_RAY_TOP`, `GROUND_RAY_LEN`, `groundFound`) in `FlightClient.luau`. When stamina hits `0`, transition directly into the **Icarus Freefall -> Saved by Pets** aerial sequence (Priority 5) and compute `landingPoint` / cutscene origin cleanly in open sky along `(s, ox, oy)`.
3. **Reclaim Freed Part Budget & Update Gates (`gate0.luau`, `prelaunch_shots.py`):**
   - Update `gate0.luau` to remove `GroundBiomes` Z-slab assertions and verify the new `4,050`-stud corridor contract.
   - Re-allocate the ~600+ freed parts toward denser sky props, cloud-sea backdrop layers, and atmospheric depth (Priority 7). Remove `ground1..ground6` slab captures from the review kit or replace them with mid-air section flythrough stills.

---

## Priority 2 — Stretch Each Section & Flight Cycle by `1.5x`
*Files: `src/shared/Config/ZonesConfig.luau`, `src/shared/Config/WingsConfig.luau`, `src/shared/CorridorMath.luau`, `src/shared/SpawnPlan.luau`, `src/server/Systems/FlightServer.luau`, `tools/gates/gate0.luau`.*

### Issues
- Current `5.0s–10.0s` flights (`2,700` studs total) feel slightly cramped; each section passes too quickly before the player settles into its biome atmosphere.

### Required Changes
1. **Stretch `ZonesConfig` (`CORRIDOR_LENGTH = 4050`):**
   - Section 1 — **Breeze Valley:** `0 – 450` (`RefFlightTime = 7.5`)
   - Section 2 — **Rainbow Cloudlands:** `450 – 975` (`RefFlightTime = 9.75`, `StormClouds = 6`)
   - Section 3 — **Thunder Spire:** `975 – 1,575` (`RefFlightTime = 11.25`, `StormClouds = 10`)
   - Section 4 — **Starlight Orbit:** `1,575 – 2,325` (`RefFlightTime = 12.9`, `StormClouds = 12`)
   - Section 5 — **Lunar Crater:** `2,325 – 3,150` (`RefFlightTime = 14.25`, `StormClouds = 14`)
   - Section 6 — **Zodiac Nebula:** `3,150 – 4,050` (`RefFlightTime = 15.0`, `StormClouds = 15`)
2. **Scale `StardustPerStud` and `WingPowerPerStud` by `1/1.5` (`2/3`):**
   - Preserve exact per-run payout equivalence across the `1.5x` longer distance (e.g., `0.5 -> 0.333`, `1.5 -> 1.0`, `4 -> 2.67`, `10 -> 6.67`, `25 -> 16.67`, `60 -> 40`; same `2/3` scaling on `WingPowerPerStud`). Keep wing `Cost` values untouched.
3. **Scale `WingsConfig.List` `StaminaSeconds` by `1.5x`:**
   - Leave `Speed` untouched (`60 / 100 / 140 / 180 / 220 / 250`) and multiply `StaminaSeconds` by `1.5`:
     - T1: `7.5s` (`60 * 7.5 = 450`)
     - T2: `9.75s` (`100 * 9.75 = 975`)
     - T3: `11.25s` (`140 * 11.25 = 1,575`)
     - T4: `12.9s` (`180 * 12.9 = 2,322`)
     - T5: `14.25s` (`220 * 14.25 = 3,135`)
     - T6: `15.0s` (`250 * 15.0 = 3,750`; `PERFECT` `1.15x` + rings reach `4,050`)
4. **Update `SpawnPlan.luau`, `FlightServer.luau`, and `gate0.luau`:**
   - Increase `SpawnPlan.PICKUPS_PER_ZONE` from `2` to `3` (retaining per-zone pickup pace along longer sections).
   - Update `FlightServer.luau` max run duration, speed-slack windows, and landing clamps for `15s * 1.15` + dive/rescue time, plus adjust `gate0.luau` checks (`CORRIDOR_LENGTH == 4050`, `T1 full = 450`, `T6 Perfect >= 4050`, scaled cloud count).

---

## Priority 3 — Pets: Replace Smooth AI Meshes with Detailed Roblox Stud-Blocky Creatures
*Full species-by-species blueprint: `docs/DAY3_PETS_BLUEPRINT.md`.*
*Visual targets (inspect first): `References/D_V1_24_Pets/stud_blocky_ref_1.png`, `stud_blocky_ref_2.png`, `stud_blocky_ref_3.png`.*

### Issues
- Day 2 smooth glossy AI `generate_mesh` pets (`qa/pets_v2/check_e_sheet.jpg`) look like generic plastic figurines and clash with the Classic Stud world.
- Day 1 pixel samples were tiny ~12-voxel blocks with noisy speckle dithering.

### Required Changes
1. **Retire AI `generate_mesh` for Pets:** Delete the Day 2 smooth `generate_mesh` pet models from active `ReplicatedStorage.Assets.Pets` (never use `generate_mesh` for pets).
2. **Build All 24 Pets in Blender as Larger, High-Detail Stud-Blocky Creatures:**
   - **Geometry & Craft:** Construct each pet out of crisp bevelled blocks, wedges, slopes, and plates with raised/recessed **subtle classic stud accents** on backs, saddles, armor plates, or shells (clean geometric silhouettes—never blobby AI organic sculpting and never noisy random voxel speckle).
   - **Scale & Presence:** Make base `1.0x` pets larger and richer in detail than Day 1's tiny cubes so proportions read clearly beside the player and in `ViewportFrame` cards (`Normal`, `Giant 1.75x`, `Colossal 2.5x`).
   - **Color & Faces:** Paint clean 3–4 tone color ramps with distinct light top / shaded underside separation; build **expressive inset blocky/pixel eyes** with crisp white shine highlights (never glossy bulging eyeballs).
   - **Articulated Multi-Part Rigs (`PetVisualController.luau`):** Separate `Body`, `Head`, `Wings`/`Ears`/`Arms`, and `Tail` where applicable so pets breathe, sway, flap, and emote smoothly in the hub and during aerial rescues.
3. **Rarity Escalation:**
   - **Common – Rare:** Clean, charming blocky animals (`Sky Chick`, `Wind Bunny`, `Cloud Puppy`, `Golden Robin`, `Cloud Slime`, `Prism Fox`, `Sky Unicorn`, `Orbit Drone`, `Star Hamster`) with distinct hats/ears/tails/visored details.
   - **Epic:** Stronger heroic builds + glowing neon stud trim or crystal fins (`Spark Wolf`, `Mecha Dog`, `Astro Cat`, `Moon Rabbit`, `Galaxy Shark`).
   - **Legendary / Mythic / Secret:** Commanding centerpiece stud-blocky creatures (`Rainbow Pegasus`, `Cosmic Lion`, `Storm Dragon`, `Starlight Phoenix`, `Nebula Dragon`) with stepped metallic gold armor/crowns, multi-blade blocky wings, glowing eyes/cores, and floating geometric halos.
4. **Orient & Validate:** Ensure all 24 pets face forward (`-Z` `LookVector`) in both world spawns and UI cards, verify `Golden / Rainbow / Cosmic / Event` recoloring works cleanly on all parts, and capture updated front/3-4 lineup sheets.

---

## Priority 4 — Wings: High-Detail 3D Stepped-Voxel Wings + Physics-Driven Flap & Banking Animation
*Files: `tools/art/wing_tiers.py` (or new voxel wing generator), `tools/gates/build_wings.luau`, `src/server/Systems/HubServer.luau`, `src/client/Flight/WingMotion.luau`.*

### Issues
- Day 2's photorealistic Cycles-baked bird feather cards (`qa/review/p10/tiers_hub.jpg`) look uncanny on Roblox avatars and paper-thin in flight (`tiers_fly.jpg`).
- `WingMotion.luau` currently only plays a rigid linear sine wave (`4°`/`8°`) with no spring physics, no banking roll physics, and only 1 joint per wing (`Flap`) so tips stay board-stiff.

### Required Changes
1. **Rebuild All 6 Wing Tiers as Thick 3D Stepped-Voxel / Pixel-Sculpted Wings (Blender):**
   - Keep the **Top + Bottom wing pair per side** (`"X"` silhouette behind the avatar; **T6** adds a small middle pair), clearing the central flight sightline.
   - Replace flat 2D feather cards with **dimensional, thick stepped-voxel plumage** using clean bevelled voxel blocks and rich painted shading:
     - **T1 Starter Feathers:** Chunky warm-white stepped voxel feathers with bold gold tips.
     - **T2 Prism Feathers:** Layered pastel pink/lilac/sky-blue stepped crystal-feathers with glowing prismatic tip blocks + shimmer.
     - **T3 Thunderbolt Wings:** Jagged stepped storm-blue wing blades with glowing neon cyan lightning-bolt cores + crackle sparks.
     - **T4 Aero Jet Wings:** Crisp blocky white & slate stepped armor-plate wings with cyan energy seams + dual boxy thruster exhausts firing flame jets in flight.
     - **T5 Lunar Crystal Wings:** Detached floating silver-blue stepped crystal shards with glowing cyan gaps + rotating geometric voxel moonstone ring.
     - **T6 Galaxy Starlight Wings:** Heavy stepped gold rib-frame enclosing glowing violet/magenta pixel-nebula core blocks + third middle wing pair + drifting star sparkles.
   - Keep each wing assembly within triangle budgets (`<= 2,500` tris total per pair) with clean `Weld`/`Motor6D` attachment.
2. **Upgrade Rig to 2-Segment Articulated Halves + Spring-Damper Physics (`WingMotion.luau`):**
   - Split each wing wing-half into **`Inner` (shoulder root) + `Outer` (primary tip segment)** joined by `Motor6D`s (`TopInnerL/R`, `TopOuterL/R`, `BottomInnerL/R`, `BottomOuterL/R`, plus `Mid` for T6) so outer tips visibly flex, lag, and whip with airflow.
   - Replace the static sine math in `WingMotion.luau` with a **damped spring physics solver** driven by real movement state:
     - **Idle / Walk:** Soft breathing lift + subtle angular momentum sway when turning or jumping in the hub.
     - **Launchpad Charge & Blastoff:** Wide tensed spread with air-current tremble while aiming -> explosive full downstroke + outer-tip whip upon launch release.
     - **Flight (`Flying`):** Flap cadence scales dynamically with forward airspeed; steering left/right drives **asymmetric banking/roll physics** with natural rebound; climbing pitches wings into deeper thrust strokes; diving sweeps tips tight; hitting a Star Ring triggers an immediate punchy flap burst.
     - **Icarus Freefall:** Brief wide stall flare on stamina 0, then wings fold/tuck unevenly back with rapid aerodynamic wind-buffet flutter during the plunge.
     - Honor `ReducedMotion` (holds clean static pose with zero jitter).

---

## Priority 5 — Cutscenes: Automatic Launchpad Scene & Icarus Freefall -> Saved by Pets
*Full shot-by-shot timing, lighting, camera, and rigging spec: `docs/DAY3_CUTSCENE_SPEC.md`.*
*Files: `src/client/FlightClient.luau`, `src/client/CutsceneClient.luau`, `src/client/CameraController.luau`, `src/client/Pets/RevealStage.luau`, `src/client/PetVisualController.luau`, `src/client/UI/RevealUI.luau`, `src/client/UI/FallbackLaunchUI.luau`.*

### Issues
- Landing currently teleports to static boxed stages (`RevealStage.luau`) on deleted ground slabs instead of telling the Icarus story.
- Stepping onto the Launch Pad waits passively in hub view instead of cutting straight into a dramatic launchpad scene.

### Required Changes
1. **Automatic Launchpad Cutscene (Player Keeps Full Power + Timing Control):**
   - As soon as the player steps within `LaunchPad` radius, **automatically transition into the Launchpad Scene** (no extra interact click needed to open launch UI):
     - Smoothly glide the player onto the pad center facing `-Z` in a ready launch crouch; sweep camera into a dramatic low-angle diagonal framing showing both wing pylons, spinning holo boost rings, spread wings, and rising updraft wind particles; hide the `"LAUNCH PAD"` world billboard and quiet hub UI.
   - **No forced `100%` power:** Immediately show both the **Power Slider** (remembering the player's last setting, freely adjustable `10%–100%`) and the **live Timing Bar** inside the Launchpad Scene (plus a clear `Step Off / Cancel` exit button). Adjusting the Power Slider live-drives pylon neon intensity/color (`cyan -> gold -> magenta`), wing tension tremble, and wind particle speed.
   - Pressing `LAUNCH` / Space locks the timing grade -> play a **0.45s explosive blastoff beat** (brief hit-stop crouch, sonic ring burst from pad, massive wing downstroke, FOV kick `70° -> 64° -> 82°`) sweeping straight into `4,050`-stud flight.
2. **Icarus Freefall -> Saved by Pets (Replaces Ground Touchdown & Boxed Stages):**
   - Remove the abrupt teleport to offscreen ground boxes (`RevealStage` far behind hub) and play the entire rescue **live in open sky at `(s, ox, oy)`** where stamina ran out:
     - **Beat 1 — Icarus Stall & Plunge:** When stamina reaches `0`, wings flare with an exhaustion spark and tuck/trail behind; character flips into a dramatic downward freefall plunging through clouds/stars with vertical wind-tunnel streaks, letterbox bars sliding in, and downward chase camera.
     - **Beat 2 — Rarity-Scaled Suspense & Near-Misses (longer & higher stakes for rarer pets):**
       - **Common – Epic (~1.8–2.5s fall + catch):** Fast, punchy freefall -> bright streak intercepts from below -> pet swoops under/beside the player, catches & arrests the fall with a cloud shockwave ring -> bold rarity reveal card.
       - **Legendary (~4.0s suspense + catch):** Longer dramatic fall into golden sky shafts -> 1 slow-motion near-miss camera whip + rising harmonic chime + anticipation text -> golden beam pierces downward -> Legendary pet rockets in, catches the player cleanly, and circles smoothly in radiant golden glow.
       - **Mythic (~6.0s suspense + catch):** Player plunges into darkening moonlit storm clouds -> vertical arcane lightning & spinning rune halos flash past as fall speed intensifies -> 2 escalating slow-motion suspense beats (`"Something answers from the void..."`) -> glowing shockwave arrests the fall mid-air -> Mythic pet emerges inside counter-spinning rune rings, catching the player in a 360° orbit lit by full 3-point key+rim lights.
       - **Secret (~8.5s suspense + catch):** Maximum tension — sky darkens into deep cosmic void as prismatic crystal shards rush upward past the tumbling player -> ticking heartbeat audio rises in pitch -> **full time-freeze beat** as glowing cyan/prismatic fissures crack across the sky around the falling avatar -> explosive rainbow nova halts the plunge -> Secret pet descends on radiant light beams through parted clouds, catching the player + triggering the server-wide announcement banner.
     - **Multi-Pet Runs (2–4 pets):** Lower-rarity pets catch/stabilize in sequence first, building directly into the rarest pet making the final dramatic rescue.
     - **Aerial Hover Summary & First-Time Section Breakthroughs:** Hold the rescued player hovering mid-air above the clouds flanked by their new pets on the left of the right-aligned Rewards card. If a new section was unlocked (`Sections 2–6`), keep the in-flight Gate Breakthrough hit-stop/banner AND show the `SECTION UNLOCKED!` milestone beat during the aerial hover before the summary. Keep `SKIP` enabled only when all rolled pets are already in `PetIndex`, and ensure `FlightServer.luau` auto-return timers cover the longest Secret + Milestone timing cleanly.

---

## Priority 6 — Richer Matching Props, Cloud-Sea Depth & Zone Ambience
*Files: `src/server/WorldBuilder/Corridor.luau`, `src/client/Flight/CorridorVFXClient.luau`, `tools/art/models.py`.*

### Issues
- Deleting `GroundBiomes` frees `~600+` parts; with the corridor `1.5x` longer (`4,050` studs), sections need denser, style-matched stud-voxel structures and live atmospheric ambience so soaring feels epic rather than empty.
- Some Zone 3–4 corridor props (`Z4` plain balls, `Z3` simple blocks) still look under-detailed compared to newer assets.

### Required Changes
1. **Expand Matching Stud-Voxel Scenery Across `4,050` Studs (`Corridor.luau`):**
   - Spend the freed part budget on denser framing beats (~120–135 stud spacing across `4,050` studs = ~30–34 dramatic beats) and richer layered clusters matching the stepped stud-voxel aesthetic:
     - Replace remaining plain geometric spheres/blocks in **Z3** & **Z4** with detailed voxel-sculpted storm citadels/lightning monoliths and crisp voxel space-station modules/faceted ringed planets.
     - Add distant mega-scale silhouettes (`200–450` studs off-axis: huge floating sky temples, colossal rainbows, planetary rings, celestial moons, galaxy monoliths) for strong parallax during fast flight.
   - Add a **soft distant cloud-sea / starry horizon layer** far below the flight corridor (where `GroundBiomes` used to sit) using sparse oversized sculpted cloud banks / nebula shelves so looking downward during the Icarus fall feels thousands of studs up in the sky/cosmos.
2. **Per-Zone Atmospheric Ambience & Flight VFX (`CorridorVFXClient.luau`):**
   - Add subtle camera-attached / zone-pooled ambient particles & lighting accents (kept lightweight inside `<= 2.0 ms` client script budget, `ReducedMotion`-safe):
     - **Global Flight Feel:** Speed-reactive wind streaks/ribbons past the player scaling cleanly from `60` to `250+ s/s`.
     - **Z1 Breeze Valley:** Warm drifting leaf/petal motes & golden sun-dust.
     - **Z2 Rainbow Cloudlands:** Floating pastel prism sparkles & soft mist puffs.
     - **Z3 Thunder Spire:** Diagonal rain streaks & occasional distant cloud-sheet lightning glow.
     - **Z4 Starlight Orbit:** Drifting orbital stardust & subtle cyan/blue aurora ribbons.
     - **Z5 Lunar Crater:** Cold ice-crystal dust & occasional distant shooting stars.
     - **Z6 Zodiac Nebula:** Glowing violet/gold nebula motes & shimmering cosmic rays.

---

## Priority 7 — Regression Verification & Review Kit Refresh
1. **Run Full Studio Gates:**
   - `gate0`: update for `CORRIDOR_LENGTH = 4050`, no `GroundBiomes`, scaled `StaminaSeconds`, and scaled pickups/clouds -> confirm `0 FAIL`.
   - `compile_check`: `0` errors across all scripts.
   - `zfight_scan`: `0` coplanar overlaps.
   - `PerfStats`: client script avg/p95/max `<= 2.0 ms` (especially with new 2-segment wing physics, multi-part pets, and zone ambience), server `< 5.0 ms`.
   - `ui_sweep` + `screens_sweep`: `0` overlaps/clipped/small targets across all 7 aspect ratios (including the Auto Launchpad UI + aerial hover Rewards layout).
   - `ServerSoakTest`: **3 consecutive clean 2-player soak passes** under the `1.5x` flight loop.
   - **Full `0 – 4,050` stud flight test** with T6 wings confirming clean mid-air stamina-0 trigger -> Icarus Freefall -> Pet Rescue -> Aerial Hover Summary -> Hub Return with `0` console errors.
2. **Update `qa/review/site/` & Publish:**
   - Recapture stills & `gameplay.mp4` showcasing: all 24 stud-blocky pets, all 6 stepped-voxel wing tiers in hub & dynamic flapping/banking flight, automatic Launchpad scene + blastoff, Icarus Freefall -> Saved by Pets across Common/Legendary/Mythic/Secret, stretched `4,050`-stud corridor with deleted ground slabs + denser props + ambience.
   - Republish the private `Constellation V1 Review` artifact and log factual changes/checks in `docs/DAY3_BUILD_LOG.md` (with zero numerical grades). Save `Constellation` in Studio cleanly.
