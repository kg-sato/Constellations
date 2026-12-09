# Constellation: Day 4 build log (2026-12-09)

This log records what changed on Day 4, why each choice was made, and what was measured. The owner's issues are in `docs/DAY4_ISSUES.md`. Day 3 is in `docs/DAY3_BUILD_LOG.md`. Results are measured facts only.

## Baseline (before any Day 4 change)

Build: `main` at `239e6f5`. All numbers are from Studio Play on this PC.

**Gates**
- `gate0`: PASS, 0 fails.
- `compile_check`: 80 scripts, 0 errors.
- `zfight_scan`: n=0 over 3,516 faces.

**First run of a fresh profile** (`tools/ftue_time.py baseline 3`, average of 3 runs, seconds after the character spawned)

| Mark | Seconds |
|---|---|
| Launchpad scene shown | 4.87 |
| Launch (the press resolves) | 6.10 |
| Flying | 6.15 |
| Stamina 0 (stall) | 18.36 |
| Reveal starts | 18.82 |
| First pet shown | 19.83 |
| Rewards summary shown | 23.36 |
| Back in the hub | 24.63 |

How it was timed:
- A Studio Play session starts from a new save, so every run is a fresh profile.
- The new Studio-only `QATimeline` seam in `TutorialClient` stamps each milestone on the client.
- With the workspace attribute `QAFtueAuto` set, the seam walks the avatar straight from the spawn to the Launch Pad at walk speed and launches 1.2 s after the scene is up. This is a best case: a real new player also has to read the prompt and find the pad.

**Reveal beat lengths** (`tools/reveal_time.py baseline`, seconds after the reveal starts; FlightClient's 0.45 s stall comes before it)

| Case | Pet shown (catch) | Hero hold ends | With the stall |
|---|---|---|---|
| Common, Rare, Epic | 0.97 to 0.98 | 1.98 to 2.00 | 2.4 |
| Legendary | 2.77 | 4.05 | 4.5 |
| Mythic | 4.03 | 6.07 | 6.5 |
| Secret | 5.28 | 8.57 | 9.0 |
| Common + Rare + Legendary | 0.58, 1.18, 3.92 | 5.20 | 5.65 |

How it was timed: the new Studio-only `QARevealMarks` seam in `CutsceneClient` stamps each beat. The tool plays each reveal through the `QAReveal` seam and waits for the marks inside one client call, so the Studio round trip does not blur them.

## 1. First 30 seconds: a new player starts on the Launch Pad

**Problem measured:** a fresh profile spawned in the plaza, 95 studs from the pad. Even walking straight there, the Launchpad scene opened 4.87 s after the spawn and the launch came at 6.10 s.

**Changes**
- `HubServer.placeFirstRun`: a player who has never finished a flight (`TotalFlights` 0, tutorial not done) is placed on the Launch Pad, facing up the corridor, as soon as the character exists. The client then opens the Launchpad scene by its normal pad check. Returning players keep the plaza spawn, and `WorldConfig` is untouched.
- `LaunchUI.SetFirstRun`: until the first landing (`BestZone` 0 and no pet) the scene shows only LAUNCH, the timing bar, Step Off and a pulsing "TAP LAUNCH TO FLY!" line. The power card (slider, MAX, X, destination) waits for the second launch.
- `TutorialClient`: the "Walk to the Launch Pad" prompt holds back for 2 s on a profile that has never flown, so it does not flash before the placement.
- `tools/day3_ui_sweep.py pad` now sweeps both scenes: the first-launch scene to `qa/ui_sweep/pad_first` and the usual scene to `qa/ui_sweep/pad`.

**Choices and reasons**
- **The server places the player, not a second spawn point.** A second neutral SpawnLocation would be picked at random for every spawn, and `RespawnLocation` has to be set before the character loads, which the save often is not ready for. One placement right after the spawn covers both orders.
- **Only the first flight.** A returning player has a plot, pets and shops to visit, so the plaza is the right place for them. After each flight the game already returns everyone to a point 7 studs from the pad.
- **Step Off stays.** Hiding it would trap a phone player in the scene. It costs nothing to keep.
- **Power stays at 100% and the timing bar stays.** The first tap launches at full power. The timing bar is the one skill beat, and PERFECT on a first try is part of the hook.
- **Pay is untouched.** The first flight uses the same launch request, budget and roll as before.

**Measured after** (`tools/ftue_time.py after_padspawn 3`, average of 3 runs)

| Mark | Before | After |
|---|---|---|
| Launchpad scene shown | 4.87 | 0.07 |
| Launch | 6.10 | 1.29 |
| Flying | 6.15 | 1.34 |
| First pet shown | 19.83 | 15.03 |
| Back in the hub | 24.63 | 19.84 |

- 1.2 s of the 1.29 s is the autopilot's fixed wait before it presses, so the game itself now adds under 0.1 s before a new player can launch.
- 0 console errors in all 6 timed runs.

## 2. Pet reveal: a build-up, a longer hold and a hero shot of the pet

**Problem measured:** a Common, Rare or Epic pet appeared 1.0 s into the reveal and the summary replaced it 1.0 s later. The hero framing held the winged rider and the mount together, so a Normal-size pet took about a sixth of the frame height. Top tiers had more build-up but the same framing.

**New sequence** (`CutsceneClient.play`; lengths in `LADDER_*`, `HERO_HOLD`, `HERO_ORBIT`)
1. **Rarity ladder.** The fall starts neutral for every roll. A guardian star circles the falling player and climbs one rarity at a time. Each rung lights a gem in a seven-gem row, names the rarity, rings a chime that rises in pitch, drops two coloured rings for the player to fall through and recolours the speedlines. Below Secret, the next gem flickers for 0.55 s before the ladder locks, so every reveal has a "will it climb?" beat.
2. **The world answers the top rungs.** When the ladder reaches Legendary the sky goes to gold hour with gold rays. At Mythic it turns to night with lightning. At Secret it goes to a void with crystal shards and a heartbeat. A Mythic or Secret roll passes through gold first.
3. **Tier set-piece and catch.** The Day 3 set-pieces stay (gold slow-motion and pillar, rune rings, fissures and the cracking orb). The star itself dives in as the comet that becomes the pet.
4. **Hero moment.** The camera starts wide on the burst, pushes in to a close-up of the pet alone, then pulls back to the rider on the mount with the tier's orbit (180 degrees for Legendary, 360 for Mythic and Secret). The rider and mount do a small hop on the push-in. `PetVFX` keeps a backdrop up for the whole hold: sun rays that ring the pet, rising sparkles, a ring pulse every 0.9 s, a star halo from Rare, orbiting motes and streaks from Epic.

**Choices and reasons**
- **Rarity first, then the pet.** Showing how rare it is before showing what it is gives two payoffs and scales by itself: one rung for Common, seven for Secret.
- **Neutral start.** Day 3 tinted the clouds by tier from the first frame, which gave the result away before any build-up.
- **Close-up of the pet, not of the rider.** The pet is the reward. The close-up frames the mount's own box with the rider's shoes at the top edge; the rider's body and wings may leave the frame. A Normal-size pet now takes 30 to 40% of the frame height on PC.
- **Small mounts are scaled up in the reveal only.** A hero mount whose footprint is under 5 studs is scaled up to it, at most 1.5 times, so it does not look tiny under the rider. Size tiers keep their ratio, and hub and pedestal sizes are unchanged.
- **Held rays start outside the pet.** Ten held rays through one centre point piled up into a white glow that washed a Legendary lion out. They now start 2.4 to 2.8 studs out, as a corona, at lower opacity.
- **The 3-point light rig runs low.** At the Day 3 powers the long close-up washed the pets' flat colours to pale glare. Day tiers now run it at about 0.3, night tiers at 0.5.
- **The gold rays and pillar fade after the catch.** Through a 4 s hold they stood behind the pet as pale boards.
- **The real fall is slower, the shown fall is not.** A Secret build-up lasts 7 s. At 30 studs/s the player would reach the new valley floor, so the real drop is eased to fit about 70 studs while the clouds and speedlines still pass at full speed.
- **Reveal grade and night sky.** A client `ColorCorrectionEffect` named `RevealGrade` exists only during a top-tier reveal. `LightingFx.SuspendClockHold` lets the reveal's night clock win over the section skybox's held afternoon clock, which darkens the skybox to a void for Mythic and Secret.
- **Skip is unchanged.** SKIP still shows only when every pet in the landing is already in the index.
- **Reduced Motion** still switches off shake, FOV changes, orbit, the hop, the screen tint and the gem flicker.

**Server timer:** `PetsConfig.Rarities[r].RevealSeconds` follow the measured lengths (stall included): Common 4.9, Uncommon 5.4, Rare 6.2, Epic 7.1, Legendary 9.8, Mythic 12.0, Secret 13.7. Chances are untouched. `FlightServer.revealSeconds` reads them, so the auto-return still comes 5 s after the summary appears. `PetVisualController` now clears reveal pets after 50 s, up from 25.

**Measured after** (`tools/reveal_time.py after`, seconds after the reveal starts, 0 console errors)

| Case | Ladder locks | Pet shown | Hold ends | Before: pet shown / hold ends |
|---|---|---|---|---|
| Common | 1.42 | 2.13 | 4.37 | 0.97 / 1.98 |
| Uncommon | 1.85 | 2.58 | 4.92 | 0.98 / 2.00 |
| Rare | 2.33 | 3.05 | 5.68 | 0.98 / 2.00 |
| Epic | 2.82 | 3.53 | 6.57 | 0.98 / 2.00 |
| Legendary | 3.33 | 5.08 | 9.27 | 2.77 / 4.05 |
| Mythic | 3.85 | 6.45 | 11.47 | 4.03 / 6.07 |
| Secret | 3.90 | 7.08 | 13.21 | 5.28 / 8.57 |
| Common + Rare + Legendary | 4.48 | 0.57, 1.15, 6.22 | 10.40 | 0.58, 1.18, 3.92 / 5.20 |

- The hold (pet shown to summary) grew from 1.0 s to 2.2 s for Common and from 3.3 s to 6.1 s for Secret.
- First run with the new reveal (`tools/ftue_time.py after_final 3`): launch at 1.26 s, first pet shown at 16.5 s, back in the hub at 22.6 s. The baseline was 6.10, 19.83 and 24.63 s.
- Frames: `tools/reveal_clip.py` records each reveal with Studio's video capture and cuts contact sheets into `qa/day4_reveal/`.

**Found on the way**
- A fresh profile now starts in the Launchpad scene, which owns the camera. The `QAReveal` seam steps off the pad first, or the recorded clip showed the pad for the whole reveal.

## 3. Sections: six skies, valley walls and a valley floor

**Problem measured** (`tools/coverage_probe.py before`): scenery covered 34% of the flight view on PC and on a phone (22 to 45% by section). The rest was the engine's default sky. Everything under the horizon was one flat colour, because the engine draws plain haze there while an `Atmosphere` exists.

**How coverage is measured:** two captures per point, two points per section, with every gui off. The first is the scene from the flight chase camera's place (21 studs behind and 6.25 above the flight line, looking 30 studs ahead, FOV 86). The second is the same view direction from 40,000 studs higher, which shows the sky alone. Pixels that differ by more than 14 of 255 are scenery.

**Changes**
- **Six painted skyboxes** (`tools/section_sky.py`, 1,024 px faces in `assets/sky_sections/`, uploaded by `tools/section_sky_upload.py`): Breeze Valley day sky with a sun, cumulus banks and far islands; Rainbow Cloudlands pastel castles and rainbow arcs; Thunder Spire storm eye and bolts; Starlight Orbit planet limb, ringed planet and aurora; Lunar Crater giant moon over crater rims; Zodiac Nebula clouds, constellations and a galactic core. Each sky's hero sits up the flight path.
- **`Flight/EventSky` now owns the section skies too.** `SetSection(zoneId)` swaps the skybox, a colour grade and a held afternoon clock per section, behind a short bright flash at the gate (a dip on the way back to the hub). The next section's faces are preloaded on entry. A running sky event still wins and the section look returns when it ends. The place itself starts with the Breeze Valley skybox (`WorldBuilder/Lighting`), so no client shows the default sky.
- **Section walls** (`tools/art/section_walls.py`, installed by `tools/section_walls_swap.py`, placed by `Corridor.buildWalls`): one 260 x 300 stepped mesh per section (grass cliff with waterfalls, pastel cloud bank with rainbow ledges, storm front with basalt spires and lightning veins, station hull with solar wings, crater rim with ice crystals, nebula crag with constellations). They line both sides about 170 studs out, upright, stepping up with the climb, 1.15 to 1.5 times size, with a gap where the section's giant landmark stands behind.
- **Valley floor** (`Corridor.buildFloor`): the same section mesh laid on its back 215 studs under the route, relief up, parallel to the climb. It replaces the sparse cloud sea, which it would have hidden.
- A Studio-only `QASection` seam in `CorridorVFXClient` puts a section's lighting and sky on without a flight, for the probe.

**Choices and reasons**
- **The flight window was not widened.** `CorridorMath` and `SpawnPlan` are untouched, so pickups, storm clouds, steering and pay per run are the same; `gate0` passes. The scenery was built outward and around the window.
- **Walls as a valley, not more props.** Small props cannot fill a frame. Two walls and a floor turn each section into a place the player flies through.
- **A floor after all.** Day 3 removed the flat ground strips. This floor is sculpted section terrain 215 studs down, far enough to keep the height, and it is needed because the engine paints everything under the horizon one flat colour.
- **Painted suns and moons.** Every custom skybox needs a daytime clock, because the engine darkens it at night (measured again here: Zodiac Nebula's sky went black at its own clock of 0.5). So each section holds an afternoon hour and its sun, moon or planet is painted into the faces.
- **A flash at the gate.** A skybox cannot crossfade. A 0.12 s bright pulse with the swap at its peak reads as breaking through into a new place and sits on the existing gate burst.
- **Part budget kept.** The world is at 2,432 of 2,500 parts. Each section's walls are one Atomic model, so they stream in together.
- **Asset ids** (Model): ValleyCliff `77370082100992`, CumulusWall `78897607514546`, StormWall `98531190330108`, OrbitHull `102256565119169`, CraterRim `96256962728594`, NebulaCrag `70428938488456`. The 36 skybox face ids are in `assets/sky_sections/uploads.json` and `assets/uploads.json`.

**Measured after** (`tools/coverage_probe.py after`, share of the frame that is scenery)

| Section | PC before | PC after | Phone before | Phone after |
|---|---|---|---|---|
| 1 Breeze Valley | 45% | 87% | 49% | 88% |
| 2 Rainbow Cloudlands | 38% | 88% | 36% | 89% |
| 3 Thunder Spire | 22% | 78% | 24% | 79% |
| 4 Starlight Orbit | 29% | 82% | 26% | 85% |
| 5 Lunar Crater | 28% | 84% | 32% | 86% |
| 6 Zodiac Nebula | 42% | 80% | 37% | 81% |
| All | 34% | 83% | 34% | 85% |

- The remaining 15 to 17% is the section's own painted sky, seen up the flight path. No default or flat sky is left in any probe frame.
- `zfight_scan`: n=0 after the rebuild.
- Full T6 flight (`tools/flight_full.py 6:200000 1:Perfect`): FinalS 4,050, section 6, 64 pickups, AutoTest `Done`, 0 errors. Client scripts averaged 0.15 ms in the hub after it and 0.22 ms two seconds into the flight (max 0.88 ms); the server's max was 0.07 ms.
- Sheets: `qa/day4_coverage/<before|after>_<device>/sheet.jpg`, sky previews in `qa/day4_sky/`, wall renders in `qa/day4_walls/`.

## 4. Pets and wings: more detail, own silhouettes, studs on every surface

**Changes**
- **All 24 pets rebuilt** (`tools/art/stud_pets.py`, `studlib.py`; sheets in `qa/pets_v4/`). Each species gained features of its own: saddles with rivets, collars and gems, claws, teeth, chest scallops, back spines, layered wing coverts, panel seams and bolts on the robots, crowns and stepped gold armour on the top rarities. Same-archetype pets were pushed apart (the five canines, the two dragons, the four birds, the rabbits, the equines, the felines).
- **Sizes:** Rare pets are now 4.2 to 4.4 studs and Epic pets 4.8 to 5.0 (they were 3.5 to 3.8 and 4.3 to 4.5). Other rarities keep their sizes. Mounts got broad backs; seven thin bodies were widened after an in-game check (the Galaxy Shark's body was 1.0 stud wide, now 2.4).
- **Storm Dragon:** belly plates are dark slate (62, 72, 92), as the blueprint asks.
- **Six wing tiers detailed** (`tools/art/voxel_wings.py`; sheets in `qa/wings_v4/`): gold quill ridges and bands (T1), facet strips and a gem socket (T2), lightning veins on every secondary and a storm core (T3), panel seams, rivets, vents and thruster fins (T4), crystal keels and rune notches (T5), star nodes and constellation lines over finer nebula panels (T6).
- **Studs on every broad surface:** one shared tile (`assets/textures/StudRelief.png`, `tools/art/stud_texture.py`) goes on every body part and wing segment through a new UV layer that centres whole studs on each block face. The stud plugs modelled as geometry were removed and their triangles spent on features.
- `PetVisualController`: a mutated pet (Golden, Rainbow, Cosmic) drops the tile from its tinted parts.

**Choices and reasons**
- **A texture for studs, geometry for features.** The style references show stud relief on every face. As geometry a stud costs 16 triangles; as a tile it costs none, so the triangle budget goes to silhouette and features.
- **`TextureID`, not `SurfaceAppearance`.** Measured in Studio on the new Sky Chick: a `SurfaceAppearance` drops the vertex colours (the pet turned white), while a `TextureID` multiplies them. A `TextureID` hides `Part.Color`, which the mutation tints use, so mutated pets drop the tile and read as the polished variant.
- **No Studio `generate_mesh` and no photographic feather cards.** Everything is built block by block in Blender scripts, flat-shaded.
- **Triangle limits kept:** pets are 780 to 1,540 triangles (cap 1,500 for Common to Legendary; Mythic and Secret 1,452 to 2,194, cap 2,200). Wing pairs are at most 2,480 (cap 2,500) and tiers 4,020 to 4,712 in total.
- **Export contract kept:** no part renamed or removed; parents, kinds and motions are the same, so the installer and the joint animation work unchanged. Five pets gained one Neon piece each.

**Asset ids** (Model, Day 4)
- Pets: AlienJelly `77084566301765`, AstroCat `125952428714221`, CloudPuppy `108071837048936`, CloudSlime `75035009489546`, CosmicLion `116098688964310`, CraterGolem `99210636153809`, GalaxyShark `87573435323552`, GoldenRobin `93250428610929`, LightningGriffin `132539258765525`, LunarWolf `102295014991321`, MechaDog `97519848076973`, MoonRabbit `125818988758955`, NebulaDragon `129631865942869`, OrbitDrone `96265470031721`, PrismFox `93563412760336`, RainbowPegasus `97552031994836`, SkyChick `126786598644977`, SkyUnicorn `88578539359413`, SparkWolf `133440811408911`, StarHamster `130152979931503`, StarlightPhoenix `74296757318064`, StormDragon `117864012821606`, ThunderOwl `79360628117093`, WindBunny `119011554735443`.
- Wings: FeatherStarter `122412341954919`, PrismFeathers `106668394031336`, ThunderWings `118361395107313`, AeroJets `106881306337093`, LunarShards `125190870386002`, GalaxyWings `132902547031528`.
- Stud tile (Image): `85038186601744`.

**Checks**
- `tools/pets_probe.py`: all 24 templates face -Z, six section lineups captured beside the avatar (`qa/day3_pets/`), a live reveal pet's rig parts moved against its Root, 0 errors.
- `tools/wings_probe.py`: every tier equips; Seg motors 8, 8, 8, 8, 8, 12; one Spin motor on T5; 0 errors (`qa/day3_wings/`).

## 5. Flight and hub effects, and taller walls

**What was already there:** flight had speed lines, wind ribbons, weather per section, gate shatters and pickup bursts from Day 3. The hub had one particle emitter, the pad sparks, and those are off until the player aims.

**Changes**
- **Wing tip trails** (`Flight/WingMotion`): while a player launches or flies, each top outer wing segment draws a ribbon trail (0.22 s long, so 13 to 55 studs at flight speeds) and sheds sparkles, in the tier's own glow colour (warm white-gold on tier 1, which has no glow parts). The instances are made on the client, on every nearby player's wings, and are off with Reduced Motion.
- **Hub ambience** (`Flight/HubAmbience`, new, started by `FlightClient`): slow star motes drift over the whole plaza and shift gold, pink and cyan over their life; the Wing Shop, the Training Shrine and the Daily Chest shed rising sparkles in their own colours; the Launch Pad stands in a ring of rising light streaks and stars. It is all particle emitters with no per-frame script, made on the client. It is off while the local player is away on a run, and Reduced Motion keeps the slow motes only.
- **Pedestal pets** (`PetVisualController`): Rare and better pets shed rising sparkles in their rarity colour, more with each rank.
- **Taller section walls** (`Corridor.stretchUp`, `WALL_TALL`): each wall is stretched upward about its centre by 1.25 to 1.45 times, so its top is higher and its foot meets the valley floor. Thunder Spire and Zodiac Nebula, which measured the least scenery, get the most.
- **Phone launch screen:** on phones the first-run hint covered the foot of the timing bar and its percent readout. The bar now lifts clear of the hint on touch screens (`LaunchUI`).
- **Reveal flash overlay:** the catch flash is larger than the screen on purpose, and the UI sweep flagged it as off screen on every shape while it sat idle. It is now hidden except while it flashes.
- **Hero close-up in dark sections** (found in the recorded full route: an Epic Galaxy Shark caught in Zodiac Nebula was a small purple shape on a purple valley):
  - `PetVFX.backGlow`: Common to Epic reveals put a soft pale glow disc behind the pet, as strong as the section is dark (none in the two bright day sections, where the earlier tuning stands).
  - `RevealStage`: the key lights on the pet run up to 1.8 times stronger in the dark sections, for the same four rarities.
  - `CutsceneClient.heroShot`: the close-up camera is 15% nearer and aims a little above the middle of the pet's box, so a flat pet no longer floats over an empty lower half.
- **Odds screen on phones:** with a luck boost the Secret's chance read "0.0647%" and ran past its row on a 20:9 phone. The phone layout now shows two significant digits under 1% ("0.065%"). The PC layout and the odds themselves are unchanged.

**Choices and reasons**
- **The player's own wings were the gap in flight.** They sit in the middle of the frame for the whole run, and a trail in the tier's colour makes a better wing look better without touching pay or speed.
- **Everything is client-side particles.** No server parts are added (the world is at 2,432 of 2,500), nothing replicates and no script runs per frame.
- **Stretch, not more walls.** The sky left in the flight view is a wedge above the wall tops. Raising the tops narrows it at no part cost. A second row of far walls would have cost about 28 parts for less gain.
- **Short ribbons.** The first trails lasted 0.5 s, and at tier 6 speed they reached past the chase camera and swept across the whole screen. They now last 0.22 s and are capped at 16 studs, which is short of the camera 21 studs back.
- **Hub sprites sized and coloured for a bright plaza.** The first pass (0.6-stud additive stars) was close to invisible on the pale floor in the recorded tour. The motes are now up to 1.3 studs, mostly opaque, in saturated gold, pink and cyan.
- **A glow behind the pet, not more light on it.** Earlier in the day a bright hub of rays in front of the pet washed a Legendary lion out, so the reveal rays were moved outward. A disc behind the pet is covered by the pet itself, so it lifts the backdrop and leaves the pet's colours alone.

**Measured after** (`tools/coverage_probe.py after`, share of the frame that is scenery)

| Section | PC | Phone 20:9 |
|---|---|---|
| 1 Breeze Valley | 89% | 91% |
| 2 Rainbow Cloudlands | 92% | 92% |
| 3 Thunder Spire | 85% | 86% |
| 4 Starlight Orbit | 87% | 89% |
| 5 Lunar Crater | 89% | 90% |
| 6 Zodiac Nebula | 83% | 85% |
| All | 87.6% | 88.8% |

- Before the stretch the totals were 83.1% and 84.7%; before Day 4 they were 34.1% and 34.0%. The goal was about 90%. Three sections reach it on a phone and one on PC; the others are 1 to 7 points under, with the section's painted sky in the gap.
- `zfight_scan`: n=0 (3,516 faces) after the rebuild; the world is still 2,432 parts.

## 6. Tools and Studio-only seams added today

- `tools/ftue_time.py`, `tools/reveal_time.py`: time the first run and the reveal beats from marks the client stamps itself.
- `tools/reveal_clip.py`: records staged reveals with Studio's video capture and cuts a contact sheet. `dev=` picks a screen shape and `zone=` puts a section's look on first.
- `tools/coverage_probe.py`: the scenery share of the flight view, per section and screen shape.
- `tools/section_sky.py`, `section_sky_upload.py`, `tools/art/section_walls.py`, `section_walls_swap.py`, `tools/art/stud_texture.py`: the sky, wall and stud tile pipelines.
- `tools/day3_ui_sweep.py`: new `ladder` step (the rarity ladder on all seven shapes) and a first-run pad step.
- `tools/prelaunch_shots.py`: the Edit-mode photos now stage each section's own skybox, clock and colour grade.
- `tools/review_play.py`: new `first30` and `mythic` beats; hub beats step off the pad first, because a fresh profile now starts on it. A bug in the first version left the client's own `AutoTest` value set after `first30`, so the server's later value never arrived as a change and the route clip showed 30 s of the pad; `first30` now clears it.
- Seams, all behind `RunService:IsStudio()`: `QATimeline` and workspace `QAFtueAuto` (TutorialClient), `QARevealMarks`, `QA_LadderHold` and the `QAReveal` value `abort` (CutsceneClient), workspace `QASection` (CorridorVFXClient).

## 7. Review kit

- **Clips** (`qa/review/clips/`, local only): `01_first30`, `02_tour`, `03_menus`, `05_route`, `06_reveals` (Common and Legendary), `07_mythic`, `08_secret`, `09_plot`, recorded from the final build with `tools/review_play.py`. The route clip was recorded with `TEST_ROLL=GalaxyShark`, so it shows the dark-pet case in the darkest section. The Day 3 clips `01_spawn.mp4` and `04_starter.mp4` were deleted as stale; the Day 3 `07_secret.mp4` and `08_plot.mp4` are still in the folder beside the new files with the same numbers.
- **Trailer:** `gameplay_1080.mp4` is 142.3 s with the game's own sound, at -19.9 LUFS integrated and a -2.1 dBFS peak (measured, not listened to). The site copy is 720p and 24.5 MB. Chapters: first 30 seconds 0:00, hub tour 0:25, menus 0:42, full route 0:55, Common 1:25, Legendary 1:32, Mythic 1:43, Secret 1:57, base plot 2:13. A frame taken one second after each chapter start lands on its beat. A first cut had captions; they sat on the launch button and the rarity ladder, so the final cut has none.
- **Stills:** 20 frames cut from the clips into `qa/day4_stills/` (first run, the six sections in flight, the ladder, the hero shots).
- **Edit-mode photos:** all 67 in `qa/prelaunch/` re-shot with the new world, pets and wings.
- **Site** (`tools/review_site.py`, `qa/review/site/`, local only): 121 images, 17.7 MB (123 files and 40.2 MiB with the page and the video). Three Day 3 launch pad pictures that still showed the old wings were dropped. The page has a new "first 30 seconds" gallery, before and after coverage frames, the six sky previews, the new reveal stills and updated questions. Checked in the app's browser from a local server: all 119 pictures load, none broken, the video is 142.3 s and ready to play, 9 chapter buttons, no sideways scroll at 800 px or at 375 px.

- **Artifact:** the brief asked to republish the private "Constellation V1 Review" artifact. That artifact (version `1796822901-63bd`) now reads as public, so it was left untouched and the owner is asked before anything is published to it. The Day 4 site is published as a new private artifact instead: "Constellation V1 Review, Day 4 (private copy)", version `1796855799-3a44`, 123 files, read: owner.

## 8. Final verification (after the last code change)

| Check | Result |
|---|---|
| `gate0` (pay per run, costs, odds, contracts) | PASS, 0 fails |
| `compile_check` | 81 scripts, 0 errors |
| `zfight_scan` | n=0 over 3,516 faces |
| World parts | 2,432 of 2,500 |
| `soak_runs.py 3` (two players, 8 flights a run) | 3 of 3 pass, 24 of 24 flights, 0 errors, 0 warnings |
| Server scripts in the soak | avg 0.001 to 0.002 ms, max 0.10 to 0.19 ms |
| Full tier 6 flight, twice (`flight_full.py`) | Done, 4,050 studs, section 6, 62 and 67 pickups, 0 errors |
| Client scripts, hub | avg 0.14 ms, p95 0.29 to 0.34 ms, max 0.44 to 0.68 ms |
| Client scripts, 2 s into the flight | avg 0.30 and 0.32 ms, p95 0.55 and 0.56 ms, max 0.79 and 1.13 ms |
| UI sweep, 7 screen shapes (`day3_ui_sweep.py`) | 84 states (hub, first-run pad, pad, rarity ladder, summary, 7 menus): 0 overlaps, small targets, small text, clipped text or off-screen items; 0 console errors |
| Section card on PC and phone (`day3_ui_sweep.py milestone`) | 0 issues |
| Review recordings (`review_play.py`, every session) | console clean apart from the expected Studio DataStore notice |

- **Client script cost against Day 3:** the hub reads 0.14 ms (Day 3: 0.12 to 0.13 ms) and the flight 0.30 to 0.32 ms (Day 3: 0.27 to 0.35 ms). `WingMotion` is 0.033 to 0.037 ms in both, the same as Day 3, so the trails add no script time. The new effects are particles and trails, which the engine draws; their render cost was not measured.
- **First run, final build** (`ftue_time.py after_final2 3`, average of 3 runs, seconds after spawn): Launchpad scene 0.06, launch 1.28, flying 1.33, stall 13.60, reveal starts 14.07, first pet shown 16.67, summary 21.58, back in the hub 22.85. Before Day 4: 4.87, 6.10, 6.15, 18.36, 18.82, 19.83, 23.36, 24.63. The first pet arrives 3.2 s sooner, even though it now appears 1.2 to 2.1 s later inside the longer reveal.
- **Reveal beats, final build** (marks from the recordings): Rare 2.32 / 3.04 / 4.67 / 5.67 s for lock, catch, pull-back and hold end; Epic 2.80 / 3.52 / 5.40 / 6.55; Legendary 3.32 / 5.07 / 7.35 / 9.27. These match `qa/reveal_time/after.json`, so the later framing and lighting changes did not move the timing.
- **Phones:** the reveal was recorded on the 20:9 phone shape (`qa/day4_reveal/ph_phone_20x9_*.jpg`); the ladder, the name card and the hero shot all sit inside the frame. Scenery coverage on that shape is 88.8%.
- **Device simulator:** set to `hd_1080` and read back as 1920 x 1080 in Edit mode before the save.
- **Place saved** from Edit mode with `tools/studio_live.py save_place`: "Saved to Roblox", version 176. The staging folder and tint of the photo tool were checked gone first. After the last commit every script was synced from the repository once more (81 scripts compile, 0 errors) and the place was saved again as version 177, so the place and the repository hold the same code.
- **Phone odds row:** `screens_mid.py phone_20x9` re-run after the fix: every Odds state reads 0 clipped (two read 1 before).

## 9. Not done, and known weak spots

- **Scenery is 87.6% on PC and 88.8% on a phone, not 90%.** Thunder Spire (85 to 86%) and Zodiac Nebula (83 to 85%) are lowest.
- **No new sounds.** The ladder, the longer holds, the trails and the hub effects reuse existing sounds. Nobody listened to the mix; only loudness was measured.
- **Render cost of the new scenery and particles was not measured** (triangles, draw calls, frame time on a real phone). Script time was. The walls and floors are two Atomic models per section.
- **Pet weak spots left as they are:** the Galaxy Shark is flat and reads small in the hero shot even after the glow; the Lightning Griffin's torso is 1.7 studs tall; the Moon Rabbit's seat is a narrow ledge; the halos on the Nebula Dragon and Starlight Phoenix are thin.
- **Staged reveals in the review clips play near the hub**, so they show the hub scenery behind the pet. Only the first-run clip and the route clip show a reveal inside a section valley.
- **The reveal was timed and recorded in Studio only.** Nothing was tested on a real phone or with real network delay.
- **The first-run numbers are a best case:** the test presses LAUNCH 1.2 s after the scene is up.
- **Not pushed, not published.** All commits are local on `main`.
