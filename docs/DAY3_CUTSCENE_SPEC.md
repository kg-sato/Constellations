# Constellation — Day 3 Cutscene Specification

Two cutscenes replace the passive pad idle wait and the ground-slab boxed reveal stages:
1. **Cutscene 1:** Automatic Launchpad Scene & Blastoff (`FlightClient.luau`, `CameraController.luau`, `WingMotion.luau`, `LaunchUI`, `Hub.luau`).
2. **Cutscene 2:** Icarus Mid-Air Freefall -> Saved by Pets (`FlightClient.luau`, `CutsceneClient.luau`, `CameraController.luau`, `PetVisualController.luau`, `PetVFX.luau`, `RevealStage.luau`, `RevealUI.luau`, `FlightServer.luau`).

All camera shakes, FOV snaps, dutch tilts, and strobe flashes MUST honor `State.Settings.ReducedMotion` (under Reduced Motion, replace with calm eased pans and soft fades).

---

## Cutscene 1 — Automatic Launchpad Scene & Blastoff

### 1. Entry Trigger & Anti-Trap Hysteresis
- **Instant entry:** Walking inside `WorldConfig.Hub.LaunchPadRadius` (`18` studs of `(0, 2, -75)`) immediately transitions `FlightClient` `phase` from `"Hub"` -> `"LaunchScene"` (sets `FlightState` to `"Aiming"` / `"LaunchScene"` — no prompt or secondary click needed).
- **Anti-trap cooldown:** Leaving via `Step Off` (`X` / `Esc` / `ButtonB` / moving out past `PAD_EXIT = 20`) restores hub controls and applies a **`1.5s` re-entry cooldown** (`reenterBlockedUntil = os.clock() + 1.5`) so the player can walk off the pad without re-entering automatically.

### 2. Avatar Glide, Pose & Wing Charge (`0.00s – 0.35s`)
- Smoothly glide `HumanoidRootPart` over `0.25s` to `(0, WorldConfig.Hub.TopY + 3, -75)` looking down `-Z` (`CFrame.lookAt(padPos, padPos - Vector3.zAxis)`). Lock horizontal walk/jump cleanly while in `LaunchScene` (via `Humanoid.WalkSpeed = 0, JumpPower = 0` or movement sink, cleanly restored on `Step Off` or post-flight).
- Set avatar motor pose into an **athletic forward-leaning launch crouch**: knees bent (`~25°`), torso pitched forward (`~18°`), arms swept slightly behind, head pitched up (`+12°`) sighting through `Gate_1`.
- Set `WingMotion` to `"charge"` mode: wings spread wide and lifted (`+15°` up, `-10°` sweep), outer tip segments flexing backward with a tight high-frequency updraft tremble (`2–3°` amplitude, scaled by power slider).

### 3. Camera Framing & Hub UI Quiet (`0.00s – 0.35s`)
- Sweep `CameraController` smoothly (`0.35s` quad ease-out) into a heroic low-angle 3/4 rear launch shot:
  - Camera offset relative to pad center: `Vector3.new(5.5, 2.2, 11.5)`
  - Look target: `padCenter + Vector3.new(0, 4.5, -18)` (frames avatar + full spread wings in the foreground, both angled wing launch pylons + glowing boost rings framing the middle, and `Gate_1` + corridor vista dead ahead).
  - Base `FOV = 64°`.
- Immediately disable/hide the `"LAUNCH PAD"` `BillboardGui` (`WorldBillboards`) and dim/slide away non-essential hub HUD chrome (`Sidebar`, currency panels fade/tuck cleanly) so the launchpad UI owns the focus.

### 4. Live Power + Timing Controls (No Forced Auto-100%)
- Immediately upon entering `LaunchScene`, display both controls simultaneously:
  - **Power Slider (`10% – 100%`):** Initializes to the player's **last chosen power** from this session (only defaults to `1.0` on first launch of a fresh session — **never lock or force 100%**).
  - **Live `1.0s` Ping-Pong Timing Bar:** Already cycling smoothly beside the slider.
  - **Clear Exit Control:** `Step Off` button (`X` / `Esc` / `ButtonB`) clearly labeled so players can back out anytime.
- **Power-Driven World Feedback (Live while adjusting `frac` from `0.10` to `1.00`):**
  - Pylon & pad neon trims lerp `Cyan (80, 235, 255)` -> `Gold (255, 205, 70)` -> `Magenta (255, 70, 220)`.
  - Holo boost rings rotate proportionally faster (`1.2 rad/s` at `10%` -> `4.5 rad/s` at `100%`).
  - Pad updraft wind/spark `ParticleEmitter` emission scales `15` -> `80` particles/s with faster rise speed.
  - Camera tightens subtly with higher power (`FOV = 66° - 6° * frac`, from `66°` down to `60°`), and `WingMotion` charge tremble scales linearly with `frac`.

### 5. Blastoff Sequence (`0.00s – 0.50s` after Launch Confirm)
- Player taps `LAUNCH` or presses `Space` / `ButtonA` -> sends `LaunchRequest(power, signedTimingOffset, bandName)`. On confirm:
  - **`0.00s – 0.08s` (Compress & Lock):** `60–80 ms` kinetic hit-stop crouch compression; Timing result badge pops (`PERFECT!` / `GOOD!` / `MISS!` + signed `TOO EARLY` / `TOO LATE` cue below top pill); pylon neon trims flash bright white-gold; charge-up snap SFX fires.
  - **`0.08s – 0.25s` (Explosion & Wing Downstroke):**
    - `WingMotion` fires `"launch"` **massive power downstroke**: `Inner` wing joints slam down/back (`+45°`), `Outer` wing joints whip violently with spring lag (`0.06s`), T4 thrusters ignite full flame.
    - Spawn an expanding **neon sonic shockwave ring** horizontally across the pad (`radius 6 -> 36 studs` over `0.28s`, fading `0.2 -> 1.0` transparency) + dense upward updraft burst.
    - Camera FOV punches `currentFov -> currentFov - 6°` (`64° -> 58°`, `40 ms`) then snaps wide to `82°` as acceleration kicks in (`ReducedMotion` omits FOV snap/shake).
  - **`0.25s – 0.50s` (Corridor Entry):** Character rockets along the `20°` corridor climb passing directly through the glowing holo boost rings as `CameraController` blends smoothly into flight chase view.

### 6. QA Seams Preserved
- Keep `AutoTest` (`Power` + `Timing`) working cleanly inside the auto-entered `LaunchScene` (AutoTest still respects `AutoTest` power rather than forcing 100%).
- Keep `QATimingHold` pausing the ping-pong marker for deterministic screenshot capture (`ui_probe == 0` on all 7 device shapes).

---

## Cutscene 2 — Icarus Mid-Air Freefall -> Saved by Pets

### Core Staging Principle (No Ground Slabs, No Boxed Offscreen Rooms)
- Never raycast to `workspace.GroundBiomes` and never teleport the player into distant closed boxes.
- Play the **entire sequence dynamically in open sky** anchored at `stallPos = CorridorMath.worldPos(finalS, ox, oy)` where stamina hit `0`.
- Spawn a lightweight client-local **Aerial Fall FX Rig** (`AmbientPool` of sculpted passing cloud chunks, vertical speedlines, lightning streaks, or crystal shards recycled above/past the falling player so high-speed downward plummeting reads dramatically at every altitude).

### Beat 0 — The Icarus Stall (`0.00s – 0.45s`)
- When stamina reaches `0.0`:
  - Forward corridor velocity drops rapidly; T4 thrusters sputter out; a burst of exhaustion sparks pops off the shoulders.
  - `WingMotion` enters `"stall_flare"` (wide open `+22°` gasp) for `0.20s`, then switches to `"freefall"` (inner wings fold/tuck back unevenly while outer tips flutter wildly in wind buffet).
  - Character pitches backward (`+35°`) for a `0.25s` weightless apex hang, then tips over head/back-first into freefall.
  - `RevealUI.SetBars(true)` slides in smooth top/bottom letterbox bars; flight HUD gauges fade out cleanly.

### Rarity-Scaled Freefall -> Suspense -> Mid-Air Rescue Choreography
Sort rolled pets by rarity tier ascending (**rarest pet last**). For 2–4 rolled pets, see *Multi-Pet Runs* below; the rarest pet drives the full climax choreography.

#### Tier A — Common / Uncommon / Rare / Epic (`~2.4s` total fall & catch)
1. **`0.45s – 1.25s` (Brisk Plunge):**
   - Player plummets at virtual fall speed (`-85 s/s` along `-Y`) past rushing sculpted clouds and crisp white vertical speedlines (`ParticleEmitter` + stretched streak beams).
   - Camera sits below and slightly ahead looking up at the tumbling avatar (`FOV = 74°`, subtle `4°` dutch tilt).
2. **`1.25s – 1.65s` (Swoop & Catch):**
   - A glowing rarity-colored comet streak rockets upward from the cloud layer below, loops sharply beneath the avatar, and the **rolled pet (`Normal` / `Giant` / `Colossal`)** flares out directly under/beside the player to break the fall!
   - A crisp white-tinted radial cloud shockwave ring expands outward on impact; camera recoils (`FOV 74° -> 62°`, brief gentle impulse); celebratory chime SFX plays.
3. **`1.65s – 2.40s` (Aerial Hero Hold):**
   - Player levels out hovering upright beside/slightly behind the hero pet.
   - Dynamic camera frames the full pet bounding box cleanly above `RevealUI.CardTop()` (never clipping Giant or Colossal pets). `RevealUI.ShowPet` displays Name, Rarity badge, `NEW!` badge, and Size/Variant tags.

#### Tier B — Legendary (`~4.4s` total fall & catch)
1. **`0.45s – 1.80s` (Golden Sky Plunge):**
   - Extended freefall through thickening sculpted cumulus clouds; Lighting smoothly warms toward golden dusk (`ExposureCompensation` floor `-0.15`, Ambient lifted warm-gold). Diagonal volumetric gold sunbeam planes stab down through the clouds around the player; music ducks (`State.Signals.Duck:Fire(true)`) under a rising harmonic synth swell.
2. **`1.80s – 2.55s` (Suspense Slow-Mo Beat):**
   - Freefall time-scale slows cleanly to `0.25x` (`0.75s` real time); camera pushes into a dramatic low-angle close shot beneath the tumbling player.
   - Teaser subtitle fades in neatly above the bottom letterbox bar: *"A golden radiance breaks the clouds..."*.
   - Concentric golden shockwave rings pulse upward from beneath the player.
3. **`2.55s – 3.15s` (Golden Beam Interception):**
   - Time snaps back to normal as a radiant gold/rainbow light pillar shoots upward from below (kept `>= 12` studs behind the catch spot and capped at `<= 0.45` opacity — **no white-out bloom over the pet**).
   - The **Legendary pet** spirals up through parted golden clouds on a trailing star ribbon, intercepts the plummeting player, and rockets them gently upward into a hover with a golden halo burst + fanfare SFX.
4. **`3.15s – 4.40s` (Soaring Hero Orbit):**
   - `180°` smooth camera arc around the brightly lit Legendary pet (3-point dynamic light rig active) flanking the hovering player above sunlit clouds.

#### Tier C — Mythic (`~6.4s` total fall & catch)
1. **`0.45s – 2.20s` (Moonlit Storm Plunge):**
   - Sky shifts into deep moonlit twilight (**strict floor: `ExposureCompensation >= -0.35`, `Ambient >= RGB(150, 140, 200)`** so silhouettes NEVER crush to black). Player plummets past dark sculpted storm clouds while forked cyan/magenta lightning streaks flash vertically through the depth.
2. **`2.20s – 3.90s` (Dual Near-Miss Suspense Beats):**
   - **Beat 2a (`2.20s – 2.95s`):** Time dilates to `0.22x`; first concentric glowing **magenta/cyan rune ring** expands horizontally right under the player's feet; teaser subtitle appears: *"Something ancient answers the fall..."*; sub-bass heartbeat thump (`1.2 Hz`).
   - **Beat 2b (`2.95s – 3.90s`):** Fall briefly surges faster, then snaps to `0.15x` slow-mo as the player plunges straight through a vertical stack of **3 spinning arcane rune circles** accompanied by crystalline warning chimes (`+15%` rising pitch per ring).
3. **`3.90s – 4.60s` (Arcane Shockwave Catch):**
   - Triple neon cyan/magenta/violet shockwave spheres erupt from below, freezing the plunge mid-air (`0.12s` hit-stop). The **Mythic pet** materializes inside a tornado of crisp `vfx_star4` / `vfx_spark` particles directly below the player and hoists them cleanly into a floating moonlit rune sanctuary halo (2 counter-spinning neon rune rings + glowing floating lanterns orbiting the edge).
4. **`4.60s – 6.40s` (360° Celestial Orbit):**
   - Full `360°` smooth camera orbit keeping the Mythic pet centered above `RevealUI.CardTop()` with full **3-point bounding-box light rig** (key diagonal + colored rim + soft upward fill) illuminating every facet from frame 1.

#### Tier D — Secret (`~8.8s` total fall & catch)
1. **`0.45s – 2.80s` (Void Fracture Plunge):**
   - Sky transitions into deep star-strewn cosmic void (**strict cap: `ExposureCompensation >= -0.35` + dynamic 3-point rig armed**). Giant translucent prismatic crystal shards shoot upward past the tumbling player (`Z/Y` parallax); accelerating heartbeat audio climbs from `1.0 Hz -> 3.5 Hz`.
2. **`2.80s – 5.20s` (Sky Fissure & Dramatic Time-Freeze):**
   - **`2.80s – 4.30s`:** Teaser subtitle appears: *"The constellations shatter..."*. Three accelerating tension pulses send jagged glowing cyan and prismatic **sky-fissure crack beams** spider-webbing across the void around the falling avatar; subtle camera shake intensifies (`ReducedMotion` omits shake).
   - **`4.30s – 5.20s` (Time Freeze):** Motion freezes to `0.05x` around a **faceted prismatic crystal orb/cocoon** flashing into existence around the falling player as electric-cyan crack lines race across the orb and pitch climbs to climax.
3. **`5.20s – 6.10s` (Nova Shatter Rescue):**
   - Explosive prismatic/gold nova shockwave shatters the orb/fissures completely (nova sphere opacity capped cleanly so screen never goes solid white), halting the fall dead!
   - Sculpted cumulus clouds blow outward radially while layered rainbow/gold light beams pour down from behind (`opacity <= 0.55`).
   - The **Secret pet** descends from the rift in vivid key+rim+fill lighting, sweeps cleanly beneath the player, and lifts them upright into center stage while firing the **server-wide Secret discovery banner**.
4. **`6.10s – 8.80s` (Radiant Ascension Orbit):**
   - Sweeping wide-to-hero `360°` orbit framing the Secret pet cleanly (explicitly verified for `Normal 1.0x`, `Giant 1.75x`, and `Colossal 2.5x`) and the hovering avatar inside the parted cosmic sky.

### Multi-Pet Sequencing (`2 – 4` Rolled Pets)
- Sort pets ascending (`pets[1]` lowest rarity -> `pets[n]` rarest).
- For `pets[1 .. n-1]`: Each lower-rarity pet performs a punchy **`0.55s` mid-fall intercept** (swoops alongside/beneath the falling player with a mini shockwave & `RevealUI.ShowPet` pop, slowing vertical descent slightly without stopping the plunge) before dropping into formation beside the avatar—building tension straight into `pets[n]`, which executes its full tier rescue choreography above!

### Dynamic 3-Point Light Rig (Mandatory Anti-Black / Anti-Washout Spec)
- Whenever a pet enters hero catch / orbit (`Legendary`, `Mythic`, `Secret`):
  - Compute `cf, sz = petModel:GetBoundingBox()` at its **final popped scale** (`RevealScale`, handling `1.0x`, `1.75x`, `2.5x`).
  - Place a **Key SpotLight** at `(cameraSide + up)` aimed straight at `cf.Position` (`Range = max(24, maxDim * 3.5)`, moderate Brightness scaled per tier so cream/gold armor never clips to pure white).
  - Place a **Colored Rim PointLight** behind (`-cameraSide`) at rarity tint (`Range = max(18, maxDim * 2.5)`) to carve clean silhouette separation.
  - Place a **Soft Upward Fill Light** below `cf.Position` so undersides of wings, jaws, and bellies remain clear.

### Aerial Hover Summary, First-Time Breakthroughs & Server Timer Sync
- **Aerial Hover Summary:** After `pets[n]` completes its rescue beat, hold the rescued player hovering calmly mid-air above the distant cloud sea flanked cleanly by all `1..4` caught pets in a neat crescent arc.
  - Use `CameraController` `Side` offset so the player + pets sit cleanly in the **left open space** beside the right-aligned `RevealUI` Summary Card (`RevealUI.SummaryLeft()`), zero overlap on PC or Phone 20:9.
- **First-Time Section Breakthroughs (`Sections 2 – 6`):**
  - Keep the in-flight Gate Breakthrough hit-stop + gate shatter VFX + floating `"NEW SECTION UNLOCKED: <Name>"` banner.
  - During the aerial hover (right before the Summary card), play the `2.5s` unskippable **Section Unlocked** milestone card displaying the section emblem, fanfare SFX, and unlocked reward pills (`+1 Pedestal Slot`, `+25% Overdrive`, `Auto-Delete`, `+10% Wing Speed`, `+1 Pet/Drop`, `+25% Luck + Pioneer Trail`).
- **`SKIP` Rule:** Keep `SKIP` button enabled ONLY when every rolled pet is already owned in `PetIndex` (`allKnown == true`). Skipping fast-forwards remaining beats cleanly to the Aerial Hover Summary (never skipping the first-time Section Milestone).
- **`FlightServer.luau` Timer Sync:** Match server auto-return buffer (`DIVE_WAIT + revealDuration + MILESTONE_SECONDS + SUMMARY_TAIL`) to the exact new aerial cutscene durations so a `Secret + MultiPet + Section Breakthrough` run never gets yanked back to the Hub prematurely.
