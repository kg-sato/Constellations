# Constellation — Day 2 Overnight Build Instructions

**Scope Guardrails (Read First)**
- **Focus strictly on:** Visuals, 3D models (pets, wings, clouds, launchpad, hub symmetry, corridor architecture), cutscenes, UI overhaul, and the listed bug fixes.
- **DO NOT change economy or progression numbers tonight:** Leave wing costs, `StardustPerStud`, rarity odds, size multipliers, and modifier multipliers untouched. Hold economy rebalancing for a later pass.
- **No numerical grades anywhere:** Do not assign numeric ratings or self-scores (no "7/10" or "8.5/10"). List only concrete defects observed and verify every fix with visual captures and Studio checks.
- **No Egg Stands or Egg Hatch:** `Constellation_GDD.md` has no eggs in the game loop. Pets are obtained exclusively from flight landings.

---

## Priority 1 — Remove Hub Egg Stands, `BuyEgg`, and Egg Hatch Completely
*Overturns Wave 0 Decision #7 (`OVERNIGHT_BUILD_LOG.md`).*

### Issues
- Six Egg Stands (`WorldConfig.Hub.EggStands`) clutter the hub, crowd the Wing Shop and Training Shrine, and contradict `Constellation_GDD.md`.
- The 2D Egg Hatch cutscene (`reveal_hatch_pair.jpg`) is flat overlay chrome glued over a dimmed hub and distracts from flight-landing Pet Reveals.

### Required Changes
1. **World & Config (`Hub.luau`, `WorldConfig.luau`, `ShopConfig.luau`):**
   - Remove `buildEggStands()` and all `EggStands` geometry from `HubIsland`.
   - Remove `WorldConfig.Hub.EggStands` and `ShopConfig.Eggs` (check all callers first so nothing indexes nil).
2. **Server & Remotes (`HubServer.luau`, `PetGachaServer.luau`, `ServerSoakTest.luau`):**
   - Remove the `BuyEgg` action/handler and remove egg-buying steps from `ServerSoakTest.luau` and `Gate 0` contract checks (`CONTRACTS.md` / `gate0.luau`) as needed so gates reflect the GDD cleanly.
3. **Client Cutscenes & UI (`CutsceneClient.luau`, `WorldBillboards`, `OddsScreen.luau`):**
   - Delete the Egg Hatch UI/cutscene flow and remove Egg station prompts/billboards. Cutscenes must run exclusively on flight landings (Pet Reveals) and First-Time Section Breakthroughs.
   - Remove the Egg tab from `OddsScreen.luau` and add the missing **Pet Size** (`Normal 88.0%`, `Giant 10.5%`, `Colossal 1.5%`) and **Modifier / Event** (`Golden`, `Rainbow`, `Cosmic` + `Solar 3x`, `Storm 5x`, `Eclipse 8x`) probability disclosures to the Landing Odds view.

---

## Priority 2 — Pets: Drop Voxel & Primitive Pets; Rebuild to Sculpted Stylized Fantasy Creature Standard
*Target style references: `References/D_V1_24_Pets/style_target_1.png`, `style_target_2.png`, `style_target_3.png`.*

### Issues
- **3-way style clash:** Blocky Minecraft-voxel pets (`Sky Chick`, `Cosmic Lion`, `Cloud Slime`, `Prism Fox`), smooth low-poly pets (`Cloud Puppy`, `Nebula Dragon`), and primitive sphere pets (`Alien Jelly` with zero facial features) sit side by side.
- **Weak Legendary chase identity:** `wip_pets_v3.jpg` turns `Cosmic Lion` into a flat purple cube instead of a heroic Legendary creature.
- **Missing & backwards species:** `Mecha Dog`, `Star Hamster`, and `Crater Golem` failed to render/spawn in `49_pets_zone4.jpg` and `50_pets_zone5.jpg`; `Thunder Owl`, `Moon Rabbit`, and `Galaxy Shark` face backwards in lineups/previews.

### Required Changes
1. **Inspect `References/D_V1_24_Pets/style_target_1.png`, `style_target_2.png`, `style_target_3.png` before modeling.** Cancel the voxel pet conversion planned in `docs/Wings_and_Pets_Plan.md`.
2. **Unify all 24 pets under one sculpted stylized fantasy-creature pipeline:**
   - Generate or model clean stylized fantasy creatures (ComfyUI FLUX concept -> Roblox Studio `generate_mesh` / Blender high-to-low baked-shell `MeshPart` with a 1024 painted color texture, <= 1,500–2,000 tris as needed while staying smooth on mobile).
   - **Strictly forbidden:** No voxel blocks, no Pet-Simulator cubes, no raw untextured primitive spheres, and no black comic/ink outlines. Form separation comes from crisp chiseled low-poly planar facets, metallic/matte surface contrast, and color-blocked markings/armor.
3. **Proportions, faces & rarity escalation:**
   - **Common–Rare:** Compact, expressive stylized animals/creatures with real sculpted silhouettes and glossy inset 3D eyes under sculpted brows/cheeks (not flat decals or protruding cubes).
   - **Epic:** Stronger heroic silhouettes + glowing neon accents (eyes, crests, runes, fins).
   - **Legendary / Mythic / Secret:** Heroic fantasy creatures in dynamic poses (roaring, prowling, coiling, flared wings) with crisp sculpted armor plates/mane tufts, metallic gold filigree/crowns/halos, glowing piercing eyes, and modeled open jaws/fangs on fierce beasts.
4. **Specific species fixes:**
   - **Rebuild `Cosmic Lion`:** Armored celestial lion with sculpted swirling gold filigree markings, spiky golden/starlight mane, glowing eyes, and heroic prowling pose (reference the white/gold tiger in `style_target_3.png`).
   - **Rebuild `Sky Chick`, `Cloud Slime`, `Prism Fox`:** Convert off the blocky voxel aesthetic into clean sculpted creatures matching the unified lineup.
   - **Rebuild `Alien Jelly`:** Replace the plain green sphere + sticks with a sculpted translucent-look cosmic jellyfish creature featuring a glowing bioluminescent bell, expressive inset eyes, and flowing sculpted tentacles.
   - **Fix missing & reversed rigs:** Ensure `Mecha Dog`, `Star Hamster`, and `Crater Golem` build, upload, insert, and appear reliably in lineup & reveal tests; orient all 24 pets so front faces `-Z` (`LookVector`) in both world spawns and UI `ViewportFrame` previews (`Thunder Owl`, `Moon Rabbit`, `Galaxy Shark` included).

---

## Priority 3 — Wings: Ship Top + Bottom Feathered Baked-Shell Formula Across Tiers 1–6
*Follow `docs/Wing_Reference_Brief.md`.*

### Issues
- Live build still equips blocky voxel wings (`42_hero_fly_z3.jpg`, `launch_timing.jpg`) that look cluttered and mismatched.
- `T4 Aero Jets` failed to appear in `37_hero_hub_t4.jpg`.
- Prior baked-shell/feather-card spikes (#7 and #8 in `wip_wing_spikes_2.jpg`) washed out too pale under Roblox Studio lighting.

### Required Changes
1. **Execute `Wing_Reference_Brief.md` for all 6 tiers:**
   - **Silhouette:** Large top wing swept up/out + smaller bottom wing (55–65% top length) swept down/out per side, forming a crisp `"X"` silhouette behind the avatar without blocking the center flight sightline.
   - **Build & Shading:** High-detail sculpted feathers/plates/shards baked onto a low-poly shell (< 2,000 tris per pair) with a 1024 painted color map. Deepen ambient occlusion/crevice contrast between feather rows and saturate secondary tips so wings read sharply in bright sky and night space lighting (fix the washed-out exposure from spike #8).
2. **4-part articulated rig (`TopL`, `TopR`, `BottomL`, `BottomR`):**
   - Wire all 4 parts via `Motor6D` / `WingMotion.luau` with phase-lagged ripple on the bottom pair across Idle, Walk, Launch (2 strong flaps), Flight (swept-back glide + steady beat), and Landing brake (respecting `ReducedMotion`).
3. **Clear per-tier visual escalation:**
   - **T1 Starter Feathers:** Clean warm-white layered feathers with rich gold tips.
   - **T2 Prism Feathers:** Iridescent pastel gradient with translucent crystal/rainbow tips + soft shimmer particles.
   - **T3 Thunderbolt Wings:** Dark storm-blue feathers with jagged bolt-cut tips, glowing cyan feather veins, and electric crackles.
   - **T4 Aero Jet Wings:** Crisp white/slate armored mechanical feather plates with glowing cyan trim + shoulder thruster nozzles that fire flame/trail jets in flight.
   - **T5 Lunar Crystal Wings:** Floating pale silver-blue translucent crystal feathers separated by glowing gaps + an orbiting moonstone ring behind the back.
   - **T6 Galaxy Starlight Wings:** Sculpted gold rib frame enclosing a glowing cosmic/nebula core + a smaller third middle pair (6-wing seraph silhouette) + drifting star sparkles.
4. **Fix T4 attachment bug:** Verify why `T4 Aero Jets` failed to show in the hub screenshot (`37_hero_hub_t4`), fix `HubServer.AttachWing` / asset insertion, and confirm all 6 wing tiers render cleanly in both hub back-views and mid-flight shots.

---

## Priority 4 — Cutscenes: Full Overhaul of Pet Reveals + Add First-Time Section Breakthrough Cutscenes
*Files: `CutsceneClient.luau`, `RevealStage.luau`, `PetVFX.luau`, `RevealUI.luau`, `FlightClient.luau`.*
*References: `References/E_Cutscenes_VFX/REF-157.png`, `REF-159.png`, `REF-161.png`, `REF-162.png`.*

### Issues
- **Crushed-black Mythic & Secret reveals (`reveal_stages_all.jpg`, `reveal_colossal_live.jpg`):** `darkTarget()` drops `ExposureCompensation` by `-1.2` and `Brightness` by 90%, while `keyLights()` uses one weak fixed `SpotLight` — turning `Storm Dragon` and `Nebula Dragon` into solid black silhouettes.
- **Overblown Legendary light column:** White/yellow glow washes out `Rainbow Pegasus` during the wide beat.
- **Weak choreography & particles:** Static teleport + slow zoom with zero cinematic tension; particles look like flat blurry white squares (`reveal_colossal_live.jpg`).
- **Missing First-Time Section Breakthrough cutscenes:** Currently just a text line on the post-landing summary instead of dedicated accomplishment cutscenes.

### Required Changes
1. **Fix Reveal Lighting & Scale-Aware Light Rig (`CutsceneClient.luau`, `RevealStage.luau`):**
   - Cap `darkTarget()` `ExposureCompensation` drop at `-0.35` (never `-1.2`) and maintain sufficient ambient floor so materials stay legible.
   - Replace the static `keyLights()` rig with a **3-point light rig positioned dynamically from the revealed pet's real bounding box** (key light from camera `+Z` upper-diagonal illuminating the face/chest, colored rim light behind for silhouette separation, upward dais fill light). Test explicitly with `Normal`, `Giant (1.75x)`, and `Colossal (2.5x)` Mythic/Secret pets so zero pets ever render black.
2. **Add Real Cinematic Pacing & Polish:**
   - Animate clean top/bottom cinematic letterbox bars during reveals and fade non-essential HUD widgets out cleanly.
   - Add multi-beat camera movement (low-angle anticipation -> dramatic push/orbit -> climax pull-out) with subtle FOV punch and camera shake during buildup (honoring `ReducedMotion`).
   - Replace flat white square billboards (`reveal_colossal_live.jpg`) with crisp glowing star, spark, and radial streak textures.
3. **Rebuild the 3 Staged Sets (`RevealStage.luau`):**
   - **Legendary (`3.0s`, `REF-157`):** Replace simple columns + neon rod with an ornate golden sky-cathedral arch crowned with a glowing star emblem, giant translucent cyan crystal spires erupting behind, layered rainbow/gold radial sky-rays, and sculpted cumulus clouds around the dais (keep light rays behind the pet so bloom never washes out its face).
   - **Mythic (`5.0s`, `REF-159`):** Moonlit rune sanctuary with glowing crystal lanterns lining the approach, counter-spinning magenta/cyan rune rings, expanding shockwave spheres, brief atmospheric teaser line during anticipation, and a smooth 360° orbit where rim + key lights keep every scale/armor facet sharply visible.
   - **Secret (`7.5s`, `REF-161`, `REF-162`):** Delete the 16 floating neon stick cocoon. Build a faceted **cracking crystal orb/cocoon** in the void flanked by large multi-colored faceted crystal clusters. Play a 3-beat escalation: (a) pulsing orb with spreading electric-cyan crack seams + rising audio pitch + intensifying camera shake -> (b) radiant prismatic/gold shockwave shatter -> (c) parted sculpted cumulus clouds + rainbow sky beams revealing the brightly lit Secret pet + server banner.
4. **Add First-Time Section Breakthrough Cutscenes (`Sections 2–6`):**
   - **In-flight Gate Breakthrough (`FlightClient.luau`):** On first entry into Section 2–6, trigger a punchy 0.4s micro-celebration as you pierce the section arch (brief hit-stop, radial gate-shatter VFX, FOV kick, sleek animated `"NEW SECTION UNLOCKED: <Name>"` banner).
   - **Landing Milestone Cutscene (`CutsceneClient.luau`):** Before the standard landing summary (only on first-time unlock of a section), play a dedicated 2.5s accomplishment beat featuring the section crest, celebratory beam/confetti burst, fanfare SFX, and animated reward callouts (`+1 Pedestal Slot + +25% Overdrive`, `Guaranteed Rare+ + Auto-Delete`, `+10% Wing Speed`, Free `+1 Pet/Drop`, `+1 Pedestal + +25% Luck + Pioneer Trail`). Ensure players cannot miss or skip past it by accident on first unlock.

---

## Priority 5 — Main Island Symmetry & Launchpad Centerpiece
*Files: `src/server/WorldBuilder/Hub.luau`, `src/shared/Config/WorldConfig.luau`, `FlightClient.luau` / `WorldBillboards`.*

### Issues
- **Severe left/right imbalance (`01_hub_wide.jpg`, `04_hub_from_runway.jpg`):** Large `Wing Shop` arch dominates the right side while the tiny `Training Shrine` sits alone on the left.
- **Unmirrored foliage & sky (`Hub.luau:288-309`):** Trees (`-0.18, 0.66` vs `0.2, 0.68`, unequal scales), green/pink tree colors (`treeN % 3`), bushes, and under-island clouds (`{1.22, -16, 0.2}` vs `{-1.22, -20, -0.1}`) are asymmetrically placed; behind `Gate_1`, 3 giant voxel floating islands pile exclusively on the left side while the right sky is empty.
- **Empty lawn & weak centerpad:** Flat green grass surrounds a thin runway; `LaunchPad` (`06_pad_close.jpg`) is just a flat white circle with 4 orange blocks and 2 sticks.
- **UI Collision (`launch_timing.jpg`):** The `"LAUNCH PAD / Stand here to fly!"` world billboard stays visible during the timing minigame and collides directly behind the vertical timing bar.

### Required Changes
1. **Strict `X = 0` Hub Mirror Symmetry (`Hub.luau`, `WorldConfig.luau`):**
   - With `EggStands` removed, place **Training Shrine (`-X`)** and **Wing Shop (`+X`)** at exact mirrored coordinates (`(-42, 2, -28)` and `(+42, 2, -28)` or balanced equivalents) with **matching architectural scale and silhouette weight**: upgrade `Training Shrine` into an ornate sky-temple pavilion/archway with floating spinning gold rings and a central crystal spire matching the Wing Shop arch height and base footprint.
   - Mirror every tree (exact mirrored `X`, identical `Z`, identical scale, identical pink/green tree color on both left and right), every bush, lamp post, and all sculpted under-island clouds strictly across `X = 0`.
   - Build a clean central symmetrical cobblestone/marble **Spawn Medallion Plaza** around `Spawn` (`Z = +20`) and `Daily Chest` (`Z = +45`), with symmetrical stone walkways branching from the main runway out to the Training Shrine, Wing Shop, and the 4+4 Player Plots.
   - Balance the opening vista behind `Gate_1` (`Corridor.luau` / `Hub.luau`) so floating islands frame both the left and right sides symmetrically from spawn.
2. **Launchpad Centerpiece Rebuild (`Hub.luau`):**
   - Replace the flat disc + 4 orange blocks (`06_pad_close.jpg`) with a **hero launchpad platform**: multi-tiered bevelled dais with glowing neon trim rings, crisp directional floor chevrons, **two symmetrical angled wing-sculpted launch pylons** flanking the pad (framing the 20° launch trajectory without obstructing the chase camera), upward holo boost rings, subtle rising wind/star particles when occupied, and reactive power-slider glow (color/intensity climbs from 10% cyan -> gold -> 100% magenta as slider rises).
3. **Eliminate Launch Billboard Overlap:**
   - Hide the `"LAUNCH PAD"` `BillboardGui` immediately when `FlightState` enters Launch/Power/Timing mode (and restore it upon returning to `Hub` idle), so `"LAUNCH PAD"` never sits behind the timing bar (`launch_timing.jpg`).

---

## Priority 6 — Clouds & Event Skies
*Files: `src/server/WorldBuilder/Corridor.luau`, `Hub.luau`, `tools/event_sky.py`, `src/client/Flight/EventSky.luau`.*

### Issues
- **Low-quality 3D clouds:** `puff()` (`Corridor.luau:70`) and `Hub.luau:305` glue 4 primitive `Enum.PartType.Ball` spheres together, creating visible sphere seams (`19_zone2_gate.jpg`).
- **Wrong hazard theme in space:** Identical dark cartoon storm clouds with yellow lightning bolts spawn in deep-space zones (`Zones 4–6`, `22_zone4_ahead.jpg`, `25_zone5_gate.jpg`, `27_zone6_gate.jpg`).
- **Event sky regressions:** `Zeus Storm` skybox (`57_event_storm_fly.jpg`) looks like flat 2D purple sticker-circles with jagged white neon bars; `Solar` (`59_event_solar_hub.jpg`) washes the lower sky into a flat safety-orange wall; `Eclipse` (`58_event_eclipse_hub.jpg`) shows only a blank purple sky from the hub floor.

### Required Changes
1. **Replace ALL sphere-cluster clouds with sculpted low-poly cloud meshes:**
   - Author 3–4 stylized low-poly sculpted cloud `MeshPart` variants in Blender (`FlatCumulus`, `LayeredDeck`, `WispyRibbon`, `StormAnvil`) with flat/bevelled bases and smooth top-to-bottom vertex color gradients (matching the soft stylized cloud shapes in `REF-157`/`REF-162`, zero visible sphere seams). Replace every `puff()` and Hub under-cloud call with these meshes.
2. **Biome-appropriate hazard visuals (`Corridor.luau:buildCloud`):**
   - Keep `SpawnPlan.StormClouds()` coordinates, hitboxes, and server `-15%` stamina drain identical, but swap the visual model by zone:
     - **Zones 1–3:** Sculpted dark `StormAnvil` clouds with crisp volumetric lightning flashes.
     - **Zone 4 (Starlight Orbit):** Spinning glowing **Orbital Plasma Mines / Ion Debris**.
     - **Zone 5 (Lunar Crater):** Jagged **Charged Cryo-Meteorite Shards** with warning glow.
     - **Zone 6 (Zodiac Nebula):** Swirling **Void Rifts / Dark Nebula Vortexes**.
3. **Fix Event Skies (`tools/event_sky.py`, `EventSky.luau`):**
   - **Zeus Storm:** Repaint skybox clouds with layered depth shading and moody cyan-violet rim lighting (not flat outlined circles) + thinner, branched multi-segment lightning bolts.
   - **Solar:** Soften the lower horizon fog/atmosphere gradient into warm golden-sky atmosphere + distant golden clouds instead of solid neon orange below the horizon.
   - **Eclipse:** Lower/frame the dark sun corona angle or add a visible horizon nebula ring so the eclipse effect is unmistakably visible from spawn in the hub as well as mid-flight.

---

## Priority 7 — Corridor Structure Generation Variety & Depth
*Files: `src/server/WorldBuilder/Corridor.luau`, `src/server/WorldBuilder/Biomes.luau`.*

### Issues
- **Predictable ping-pong scatter:** `buildDecor()` cycles mechanically through `SLOTS = {"L","R","D","R","L","U"...}` every 24 studs, leaving Sections 3–6 looking repetitive or sparse (`21_zone3_gate.jpg`, `25_zone5_gate.jpg`, `27_zone6_gate.jpg`).
- **Weak/broken section props:** Zone 3 clones identical 3-box pillars (`peaks`); Zone 5 `crateredRock` uses pale spheres with 3 dark crater balls stuck on top that look like skull bowling balls (`25_zone5_gate.jpg`); Zone 6 consists mostly of thin glowing line segments floating in empty cyan sky.
- **Wrong lighting in Zone 4–6 captures:** Prelaunch captures for Sections 4–6 rendered in bright cyan daytime lighting instead of each section's actual space/night lighting.

### Required Changes
1. **3-Layer Procedural Composition (`Corridor.luau`):**
   - Replace uniform 1-prop-per-slot placement with a varied 3-layer layout:
     1. **Paired Corridor Framing (`L+R`):** Twin angled arches, spires, or orbital ribs flanking both sides of the tunnel simultaneously at major beats to create strong speed parallax.
     2. **Varied Multi-Prop Clusters:** Asymmetric clusters mixing foreground rocks/crystals/clouds with varied yaw, pitch, and scale (no copied identical pillar silhouettes side-by-side).
     3. **Distant Mega-Landmarks (`150–300` studs out):** Large-scale distant planetary bodies, floating mountain fortresses, and cosmic rings giving massive sense of scale.
2. **Per-Section Structural Upgrades:**
   - **Section 1 (Breeze Valley):** Multi-tiered floating grass/stone islands (small rocklets, windmill terraces, large waterfall cliffs, wooden rope sky-bridges between islands) + sculpted cloud decks below.
   - **Section 2 (Rainbow Cloudlands):** Sweeping multi-color rainbow arches crossing over/under the route, pastel sky pagodas/crystal towers, layered sculpted cloud shelves, giant faceted prisms.
   - **Section 3 (Thunder Spire):** Tilted faceted dark basalt canyon spires framing the tunnel, floating chained rune monoliths, paired Tesla coils arcing overhead bolts across the tunnel ceiling (outside hitbox).
   - **Section 4 (Starlight Orbit):** Open orbital space-station truss arches & ring segments framing the flight corridor, detailed satellites with solar wings, glowing orbital buoys, giant ringed planet landmarks in deep space.
   - **Section 5 (Lunar Crater):** **Delete `crateredRock` bowling-ball spheres immediately.** Replace with sculpted faceted lunar asteroid clusters, broken glowing moon-temple arches/pillars, hollowed crater ring arches, and towering glowing ice-crystal formations.
   - **Section 6 (Zodiac Nebula):** Giant golden armillary/astrolabe rings rotating gently around the outer tunnel, floating celestial marble-and-gold ruin pillars, sweeping translucent nebula ribbons, glowing crystal comets with tails, and bold golden zodiac gates leading to `2,700` studs.
3. **Capture Sections 4–6 under real `ZonesConfig.Lighting`:** Render all Zone 4–6 QA and review screenshots with their actual night/space `Lighting` active so deep space looks like space, not daytime cyan.

---

## Priority 8 — UI Overhaul Toward Tapping Simulator Reborn
*Files: `src/shared/UI/UITheme.luau`, `ScreenKit`, `HUDController.luau`, `DynamicHUDController.luau`, `ShopScreen`, `WingsScreen`, `PetsScreen`, `DailyScreen.luau`, `IndexScreen`, `OddsScreen.luau`, `RevealUI.luau`, `FallbackLaunchUI.luau`.*
*References: `References/F_UI_Icons_Thumbs/REF-176.png`, `REF-179.png`, `REF-183.png`, `REF-185.png`.*

### Issues
- Menus feel heavy and dated: opaque dark-grey stud-dot boxes, thick uniform black outlines, boxy diagonal-striped colored headers (`pc_Shop.jpg`, `pc_Pets.jpg`, `pc_Wings.jpg`).
- Pets screen right inspector panel (`pc_Pets.jpg`) is a dead flat-grey rounded rectangle.
- Left HUD sidebar mixes dull grey toggle switches (`Dynamic HUD`, `Auto-Skip`) with boxy rectangular buttons (`pc_Shop.jpg`).

### Required Changes
1. **Global Chrome Overhaul (`REF-185`, `REF-179`):**
   - Enable a subtle screen `BlurEffect` + dark vignette dim behind open modals (`ReducedMotion`-safe).
   - Replace boxy striped header bars + dark grey stud-dot panels with **sleek dark-navy rounded containers (`#0E1424`, 90–94% opacity)** framed by thin crisp inner glow/borders.
   - **Float the header elements cleanly above the top edge** like Tap Simulator Reborn: bold white cartoon title (`FredokaOne` + crisp outline) on the top-left, dark pill-shaped tab switcher with **glowing lime-green active pill** (`REF-185`) in the center-top, and a **chunky glossy red `X` button slightly tilted (`~3–4°`)** on the top-right.
2. **Pets Screen Overhaul (`REF-179`):**
   - Left container: dark-navy panel featuring an illuminated `Equipped` / `Pedestals` row at top + sortable rarity grid below. Each pet tile gets a vivid rarity gradient backdrop, diagonal corner ribbons for `GOLDEN` / `RAINBOW` / `COSMIC`, crisp bold bottom-left multiplier text (`x14.0`), lock/new badges, and a glowing 3D-beveled lime `Equip Best` button below alongside compact Delete/Lock/Multi-select icon buttons.
   - Right side: **Replace the flat grey box with a separate floating, slightly tilted (`~2°`) glossy Pet Inspector Card** (`REF-179`): pet name + star rarity pips, patterned rarity aura behind a crisp front-facing 3D pet ViewportFrame, size/variant badges (`GIANT 1.75x`, `COSMIC 6x`), clean stat rows (`Stardust/sec`, `Wing Power`, `Luck`), and 3D-beveled glossy green `Equip` / red `Delete` buttons.
3. **Shop & Wings Screens (`REF-185`):**
   - Style cards as full-bleed vibrant gradient promo banners (`Starter Bundle`, `Passes`, `Wing Tiers`) with subtle diagonal diamond/star overlay patterns, glowing circular icon frames with clean dropshadows, angled `BEST VALUE` / `TIER` badges, and glossy 3D-beveled green/cyan CTA pills.
4. **Daily Rewards (`REF-183`):**
   - Rebuild the 7-day grid into a **scenic horizontal milestone track**: themed sky/star banner across the background, glowing circular day nodes along a connecting path, floating green `"Claim!"` speech-bubble pointer above today's reward, bottom streak progress bar, and sleek chest cards (`1h / 6h / 24h`) integrated cleanly below.
5. **HUD & Launch UI Polish (`REF-176`):**
   - Replace the dull left sidebar rectangles + grey toggles with **vibrant, glossy square-rounded icon buttons** (`Wings`, `Pets`, `Index`, `Shop`, `Daily`) featuring bright gradients, top inner specular highlight, bold crisp labels overlapping the bottom edge, and clean red notification badges. Move `Dynamic HUD` and `Auto-Skip` toggles into `Settings` (or sleek unobtrusive mini-pills) to keep gameplay unobstructed.
   - Upgrade the bottom-left **Launch Power** slider and **Timing Bar** (`launch_power.jpg`, `launch_timing.jpg`) to glossy dark-navy chrome with crisp inner highlights and animated glow feedback.
   - Preserve `UIValidate == 0`, zero clipped text, zero overlaps, and `>= 44 px` touch targets across all 7 screen aspect ratios (PC 16:9, Mac 16:10, iPad 4:3, Phone 16:9 / 19:9 / 20:9, Ultrawide 21:9).

---

## Priority 9 — Stability & Morning Verification Package
1. **Fix intermittent 2-player soak launch stall:** Investigate why one client occasionally failed to launch during `ExecuteMultiplayerTestAsync(2, "Soak")` (logged twice in `OVERNIGHT_BUILD_LOG.md`), fix the client-readiness/input race, and verify **3 consecutive clean 2-player soak passes**.
2. **Run full Studio regression gates:** `gate0`, `compile_check` (0 errors), `zfight_scan` (0 overlaps), `ui_sweep` across all 7 aspect ratios (0 overlaps/clipped/small targets), `PerfStats` (client <= 2.0 ms, server < 5.0 ms), and a complete `0–2,700` stud full-route flight test.
3. **Rebuild the Review Kit (`qa/review/site/`) and log:**
   - Capture fresh screenshots covering: symmetric hub + hero launchpad (`01`, `04`, `06`), launch timing with billboard hidden, sculpted clouds + hazard variants, real zone lighting in Sections 4–6 (`22`, `25`, `27`), all 24 sculpted pets facing forward (`46–51`), all 6 feathered wing tiers in hub & flight (`34–45`, confirming T4 visible), overhauled Legendary/Mythic/Secret reveals (confirming zero black silhouettes) + new First-Time Section Breakthrough cutscene, and the new Tap Simulator Reborn UI across PC and Phone 20:9.
   - Save `Constellation.rbxl` cleanly, update `qa/review/site/` so opening `Constellation V1 Review` shows the Day 2 build, and summarize concrete changes + factual verification results in `docs/DAY2_BUILD_LOG.md` (with zero numerical ratings).
