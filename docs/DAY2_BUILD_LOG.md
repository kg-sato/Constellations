# Constellation: Day 2 Build Log

This log covers the overnight run on 2026-12-07 to 2026-12-08, which followed `docs/DAY2_OVERNIGHT_INSTRUCTIONS.md`.
It records only concrete changes, the results of factual checks, and capture paths. It gives no grades or scores.

## Run rules applied

- **End time.** The brief gave no end time, so the run stops at 09:00 on 2026-12-08 (America/Toronto).
- **Economy.** Wing costs, StardustPerStud, and the rarity, size and modifier odds are unchanged.
  - PetsConfig, LuckMath, WingsConfig and ServerBootstrap were not edited. ClientBootstrap got one additive change for the P9 soak stall (commit ef6b435: wait for PlayerScripts to finish copying before loading; 39 lines added, none removed, module contract unchanged).
- **Commits.** Each finished piece is committed as kg-sato. Nothing was pushed, and the game was not published. Only the owner-only review artifact was updated; it was not shared.

## Blocker: Roblox upload quota

- **What failed.** From about 17:45 to about 18:05 EST on 2026-12-07, every upload returned 429 RESOURCE_EXHAUSTED:
  - Studio `generate_mesh`;
  - Open Cloud Decal uploads;
  - Open Cloud Model uploads.
- **Recovery.** The quota came back at 18:05.
- **Parallel jobs fail.** Running `generate_mesh` jobs in parallel failed with "Unable to generate Model" and "Rate limit exceeded".
  - `tools/art/pet_meshes.py` now runs one job at a time and retries.

## P1: hub egg stands, BuyEgg and the egg hatch removed (commit 6c231c9)

**Removed**
- Hub Egg Stands (`Hub.luau buildEggStands`).
- `WorldConfig.Hub.EggStands` and `ShopConfig.Eggs`.
- The `BuyEgg` server action and its `RollEgg` path.
- `EggScreen.luau` and `HatchCutscene.luau`: deleted from the repo and from the place.
- The egg branches in:
  - `WorldBillboards`, `HUDController`, `ScreenManager`, `AudioController`, `Remotes`, `ScreenKit` and `RemoteValidator`;
  - the soak test, `fuzz_remotes`, `review_play` and `CONTRACTS`.

**Odds screen**
- It now lists only landing odds.
- It also shows the per-pet size chances, the variant chances and the sky-event modifier chance, all read from the configs.

**Checks**
- `compile_check`: 0 errors.
- `gate0`: 0 FAIL, including the new check `no shop eggs`.
- `zfight` scan: n=0.

## P3: wings (commit c5d747d)

**Templates**
- `tools/gates/build_wings.luau` rebuilds the six `ReplicatedStorage.Assets.Wings` templates.
- Each tier is an X of four parts: TopL, TopR, BottomL and BottomR.
  - The bottom wing is 60% of the top's length, turned down and out.
- T6 adds a middle pair at 45%.

**Tier extras**

| Tier | Extras |
|---|---|
| T2 | Shimmer sparkles |
| T3 | Storm-blue tint, cyan vein beams and crackle sparks |
| T4 | Slate metal plates, cyan trim beams, and shoulder thrusters that fire only in flight |
| T5 | Glass crystal wings, plus a moonstone ring spinning on its own motor |
| T6 | Purple nebula tint, gold rib beams, a middle pair and star sparkles |

**Rig**
- `HubServer.AttachWing` joins every moving part with a Motor6D, hinged at its template's Hinge attribute.
  - The T4 attach bug is fixed: the new template renders on the player.
- `WingMotion.luau` drives the poses:
  - Idle, walk, launch (two big flaps), flight (swept back) and landing brake.
  - The bottom wing lags the top by 0.14 s and the middle pair by 0.07 s.
  - ReducedMotion holds everything still.

**Check**
- `tools/wing_check.py` equips each tier through the real AttachWing in Play.
- Captures, in `qa/wings_v2/`:
  - `hub_t1.png` to `hub_t6.png` (hub back views);
  - `fly_t4.png` and `fly_t6.png` (in flight);
  - `sheet.jpg`.
- Rig counts:
  - T4: 9 parts, 4 Flap motors.
  - T6: 7 parts, 6 Flap motors.

**Not done in this pass** (done later: see "After P9: baked wing shells for all six tiers")
- New painted 1024 wing textures and baked feather shells could not be made, because uploads were blocked during the wing pass.
  - The tiers reused the spike's avatar wing meshes, with tints and effects added.

## P2: pets (commit f82439c)

**Concepts**
- `tools/art/pet_concepts.py` generated FLUX concept art locally for all 24 species: two seeds each, 48 images.
  - The style prompt follows `style_target_1-3`.
  - Files: `qa/pets_v2/concepts/`. Contact sheet: `qa/pets_v2/concepts_sheet.jpg`.

**Meshes**
- `tools/art/pet_meshes.py` sends one picked concept per species to Studio `generate_mesh`, as image plus text.
  - Budget: 1,500 triangles, or 2,000 for Legendary and above.
  - The pick list is in the script.

**Install**
- `tools/gates/pet_install.luau` (run with `tools/art/pet_install.py`) installs each result as `Assets.Pets.<Id>`:
  - a Body MeshPart with its own texture and KeepLook;
  - Root at the bottom centre;
  - scaled to the old template's largest side, so species keep their sizes.
- The old templates are kept in `ServerStorage.QA_Keep.OldPets`.

**Facing**
- `tools/pet_check.py` stages pets turned 180 degrees toward a +Z camera.
- `generate_mesh` facing varied by result: 3 of the first 18 faced +Z.
  - Each pet was turned until its face showed. The check sheet is `qa/pets_v2/check_e_sheet.jpg`.
- Alien Jelly has its Body at 22% transparency and a lime PointLight inside.
- Starlight Phoenix was regenerated from a new hovering concept (seed 21), because the first result stood on a perch.
  - Check: `qa/pets_v2/check_g.png`.

**In-game check**
- A Studio-only `TestPet` hook in `HubServer` grants and equips a pet for render checks. `IsStudio` is false on live servers.
- In Play, the equipped Giant Starlight Phoenix follows the player with its own texture: `qa/pets_v2/play_lion.png`.
- The Pets screen previews show the new meshes: `qa/pets_v2/play_pets_screen.png`.
- Console during the check: no errors.
- `compile_check`: 81 scripts, 0 errors.

## P4: cutscenes (commit 80cd770)

**Lighting**
- `CutsceneClient.darkTarget` lowers Exposure by at most 0.35 and keeps an ambient floor.
- `RevealStage.Fit` builds a 3-point light rig from the revealed pet's real box, scaled to its final size:
  - a key light on the camera side, above;
  - a coloured rim light behind;
  - an upward fill light from the dais.

**Pacing**
- Letterbox bars (`RevealUI.SetBars`) slide in, and the HUD hides for every reveal.
- The camera runs several beats:
  - a low-angle anticipation shot with a teaser line;
  - an establishing shot, then a push-in with an FOV punch;
  - a climax pull-out.
  - Shake and the FOV punch respect ReducedMotion.
- Pet framing leaves the letterbox bar clear.
- New sprite textures, uploaded as `vfx_star4`, `vfx_spark`, `vfx_streak`, `vfx_glow` and `vfx_ring`, replace the white squares.
  - The Mythic motes are now spark sprites instead of solid balls.
- Sky columns stand behind the pet, at 55% opacity.

**Sets**

| Rarity | Length | Set |
|---|---|---|
| Legendary | 3.0 s | Gold sky-cathedral arch with a star emblem, cyan crystal spires, sky rays behind and cumulus clouds |
| Mythic | 5.0 s | Rune sanctuary with eight crystal lanterns along the approach, counter-spinning rings and shockwave spheres |
| Secret | 7.5 s | Faceted glass orb in three beats: rising ticks and growing shake, then a shatter with a capped nova, then the cloud banks part and the rainbow beams rise |

- The Secret shots frame the whole orb, sized from the pet.

**Breakthroughs**
- **In flight:** on a first entry to Sections 2-6, the camera hit-stops for 0.08 s with an FOV kick and shake, the gate shatters, and a "NEW SECTION UNLOCKED: <name>" banner shows.
- **Landing milestone:** before the summary, a 2.5 s beat that cannot be skipped shows:
  - the section crest;
  - a "SECTION UNLOCKED!" ribbon;
  - reward pills;
  - a beam burst and fanfare.

**Checks**
- `tools/reveal_check.py` (Studio-only `QAReveal` seam) captures every size: `qa/reveal_v2/sheet.jpg`.
  - Legendary, Mythic and Secret were each checked at Normal, Giant and Colossal, plus the milestone.
  - The pets are lit and readable in every staged frame.
- The breakthrough banners appeared in flight for Sections 2-5: `qa/hub_v2/09_flight_1.png` to `09_flight_7.png`.
- `compile_check`: 0 errors.

## P5: hub symmetry and launch pad (commit fc88395)

**Layout**
- `WorldConfig`: the Shrine moved to (-42, 2, -28) and the Wing Shop to (42, 2, -28). The visual shift was removed.
- **Shrine.** Now a sky-temple pavilion on the Wing Shop's 26 x 13 platform:
  - four pillars and a stepped roof;
  - a glass spire with a neon core, about 25 studs tall (the arch is 26.3);
  - two gold rings counter-spinning client-side.
- **Wing Shop.** The arch turned to open toward the runway, like the shrine.
- **Mirroring.** Trees, bushes and under-island clouds are mirrored pairs across X = 0, with the same scale and colour.
- **Plaza.** A Spawn Medallion Plaza (marble rings, gold compass) and a Daily Chest medallion were added.
- **Walkways.** Stone walkways run from the runway to both stations, and along two spines to all 8 plots.
- **Vista.** In Section 1, every side decor cluster has a mirror twin, so the islands frame both sides behind Gate_1.

**Launch pad**
- Three tiers with neon trim rings, a gold medallion and neon chevrons.
- Two leaning wing pylons and three holo boost rings along the flight line.
- A spark emitter.
- `FlightClient.padGlow` tints the trims with the power slider (cyan, then gold, then magenta) and runs the sparks while the player aims.
- The LAUNCH PAD sign hides during Aiming and Timing (`WorldBillboards` AWAY).

**Checks**
- Play probe while idle: sign shown, trim cyan, sparks off.
- Play probe on the pad at 100% power: sign hidden, trim magenta (1, 0.27, 0.86), sparks on.
- Captures: `qa/hub_v2/sheet.jpg` (Edit views) and `qa/hub_v2/sheet_play.jpg` (aiming and flight).
- `zfight` scan: n=0.
- World parts: 2,218 of the 2,500 budget.
- `compile_check`: 0 errors.
- `save_place`: version 16.

## P6: clouds, hazards and event skies (commit 2441615)

**Cloud meshes** (`tools/art/models.py`, Blender 4.3.2 headless, `meta_cloud`)
- Four sculpted clouds. Each is one fused metaball surface: no sphere seams. The base is cut flat with a crisp rim. Each is decimated to under 500 tris and carries a smooth bottom-to-top vertex colour gradient:
  - `FlatCumulus`: 464 tris, asset 135368001159076.
  - `LayeredDeck`: 474 tris, asset 85733870430109.
  - `WispyRibbon`: 406 tris, asset 94210038218696.
  - `StormAnvil`: 474 tris, asset 105661852515160. A flat-topped cumulonimbus; its gradient was lightened after the first play capture read too saturated.
- Contact sheets are in `assets/models/renders/<Name>_sheet.png`. Ids are logged in `assets/models/manifest.json` and `uploaded.json`. All four are inserted in `ReplicatedStorage.Assets.CorridorProps`.

**Where the clouds replace balls**
- `Corridor.luau puff()` now places one mesh, about 2.2r wide and tinted by the caller's colour. It keeps the 4-ball cluster only as a fallback when the asset is missing. Cloud kinds:
  - `Cloud`: FlatCumulus, or WispyRibbon about 35% of the time.
  - `CloudBank`: one LayeredDeck.
  - `CandyCloud`, `CandyIsle` and the Gate_2 feet: FlatCumulus.
  - `StormPuff`: StormAnvil.
  - `Nebula`: a translucent violet WispyRibbon.
- `Hub.luau`: each mirrored under-island 3-ball cluster is now one FlatCumulus or LayeredDeck mesh, with mirrored yaw.

**Hazard visuals** (`Corridor.luau buildCloud`)
- SpawnPlan positions, hitbox radius and the server drain are untouched. Only the visual model changes, by zone:
  - **Z1-3:** StormAnvil, plus a branched `BoltBranch` mesh (88 tris, asset 122690865064215), Neon, under the cloud. It is tagged `StormFlash` with its own PointLight.
  - **Z4:** `PlasmaMine` (472 tris, asset 101423264701899): a steel core with 12 cyan-tipped spikes and a magenta band, a cyan light, and three ion-debris chunks. All of it spins about a tilted axis through the client `SpinBlade` system.
  - **Z5:** `CryoShard` (144 tris, asset 118229943916638): a faceted slate rock with eight ice shards. It has an amber warning halo (a `vfx_glow` BillboardGui) and a breathing amber light tagged `HazardPulse`.
  - **Z6:** `VoidRift` (434 tris, asset 104692500881343): five spiral arms funnelling into a black core. It is turned to face the incoming flyer and spins about the flight axis.
- `CorridorVFXClient.startHazards` runs at 30 Hz within 700 studs of the camera:
  - `StormFlash` bolts blink a double flicker on a 2.6-4.2 s rhythm per bolt, light included.
  - `HazardPulse` lights breathe.
  - A shattered cloud stays dark.
- Bug found and fixed in the same pass: the lights, spin tags and flash tags first went on each asset's invisible Root part. They now go on the MeshPart.
  - Edit readback: 0 Root parts spinning, 0 non-mesh flash parts, 11 bolts.

**Event skies** (`tools/event_sky.py`, `EventSky.luau`)
- **Zeus Storm.**
  - The skybox clouds are now painted puff by puff, in painter's order. Each puff is shaded as a sphere lit from above: a bright top, a violet body and a dark base. A cyan-violet rim shows where a puff faces the glows.
  - There is a hazy far layer on the horizon and a near layer above it. There are no outline bands any more.
  - The bolts are now thin (1.1 studs) and jagged: 16 short segments, forks that fork again, and a faint glow sleeve on the trunk. `prelaunch_stage.luau` stages the same bolt shape for photos.
- **Solar.**
  - A soft golden-hour ramp: pale gold haze below the horizon, warm gold at the horizon, and soft lavender-blue overhead.
  - Distant sunlit cloud banks sit along the horizon, and the sun rays are softer.
  - The grade and haze are less saturated: haze (255, 232, 196) / (250, 210, 160).
- **Eclipse.**
  - The black sun moved from dead ahead at 25 degrees to 32 degrees right and 18 degrees up. Before, it sat out of frame from the hub floor, then behind Gate_1.
  - A glowing nebula ring wraps the whole horizon.
  - Eclipse thins the haze (Atmosphere density 0.12) while it runs.
- 18 + 12 skybox faces were uploaded through Studio `upload_image`. They are logged in `assets/uploads.json`; the live ids are in `EventSky.luau`.

**Checks**
- **Play capture under each zone's ZonesConfig lighting:** `qa/clouds_v2/sheet_haz.jpg`, Z2-Z6, two angles each.
- **Play probe of the hazard tags:**
  - 6 of the 6 StormFlash bolts within range flashed within 5 s.
  - 9 HazardPulse lights are present.
  - 0 console errors.
- **Edit shots:**
  - `qa/shots/zone1-3.png` and `qa/clouds_v2/hub_underside.png`, in `qa/clouds_v2/sheet_clouds.jpg`.
  - Event photos 56-61 in `qa/prelaunch/`, including a new spawn-eye eclipse view `61_event_eclipse_spawn.png`, in `qa/clouds_v2/sheet_events.jpg` and `sheet_events3.jpg`.
- **Known gap (fixed later):** the high aerial eclipse photo (58) showed no sun, because that camera looked down and saw only the sky below 8 degrees. The camera now aims 8 degrees up; see "Review kit refresh" under the baked wing shells.
- `zfight` scan: n=0.
- World parts: 2,174 of 2,500.
- `compile_check`: 0 errors.

## P7: corridor composition (commit 82b19fe)

**Layout** (`src/server/WorldBuilder/Corridor.luau`). Each zone now has three layers:
- **Framing beats.** There is one every ~100 studs, 25 in all. Each frames the tunnel in its cross plane:
  - **Z1:** a pair of `TieredIsle` islands facing in. Each has two tiers, a waterfall cliff, a rocklet, a rope bridge and trees. A `LayeredDeck` cloud deck sits below.
  - **Z2:** a `RainbowArch` over the route (odd beats). On even beats there is one running under the route, plus a `CrystalPagoda` pair.
  - **Z3:** an inward-leaning `BasaltSpire` pair (odd beats). On even beats a `TeslaCoil` pair stands with neon orbs, and a neon bolt arcs between them. The bolt sits 50+ studs above the flight axis, outside the window.
    - The bolt is tagged `StormFlash`.
    - It carries a shared `FlashSeed`, so all its links blink together. `CorridorVFXClient` reads `FlashSeed`.
  - **Z4:** a `TrussRing` round the whole tunnel on every beat: truss rails, solar panels and beacon lights. It is open at the top and bottom. Satellites sit just ahead of it on odd beats.
  - **Z5:** broken `MoonTempleArch` pairs (odd beats). Even beats have a crater-rock ring arch: 9 `LunarAsteroid` rocks on a radius-100 semicircle, with ice at the feet.
  - **Z6:** a gold `ArmillaryRing` round the tunnel on every beat, up to 2,700. It turns via `SpinBlade` and carries 12 zodiac studs. `RuinPillar` pairs stand on odd beats and `CrystalComet`s on even beats.
- **Clusters.**
  - The side is picked at random; the fixed slot cycle is gone. Side clusters near a beat move above or below the tunnel.
  - Cluster scale varies from 0.7 to 1.35x.
  - Each cluster gets 0-2 small accent props of its zone: cloud, candy cloud, storm puff, moon rock, ice crystal or comet.
- **Landmarks.** The two landmarks per zone are now 2x size, centred 150-300 studs off the corridor line.

**Per-zone kinds**
- **Removed:**
  - `crateredRock`, the sphere-with-crater-balls rock.
  - The part-built `peaks` spires.
  - The neon `StarCluster` / `Constellation` line props.
  - The part-built rainbow bands.
  - `MiniMoon`: its neon crescents bloomed into glowing "?" marks at night.
- **Added:**
  - **Z2:** `Pagoda` and `CloudShelf`.
  - **Z3:** `Monolith`, a basalt slab with two rune strips.
  - **Z5:** `MoonArch`.
  - **Z6:** `RuinPillar` and `Comet`, plus a `RuinTemple` landmark.
- **Changed:**
  - **Z5:** `MoonRock` is now `LunarAsteroid`. `BigMoon` is a smooth pale moon with two asteroid moonlets.
  - **Z6:** `Asteroid` is a violet-tinted `LunarAsteroid`.
  - **Z5 landmark:** `CraterIsle` gained a moon-temple arch.
  - **Z5:** the ice crystals' neon shard is now a deeper cyan.

**Meshes** (`tools/art/models.py`, kind CorridorProp, uploaded, logged in `assets/uploads.json`)

| Mesh | Tris | Asset |
|---|---|---|
| TieredIsle | 346 | 131578186239326 |
| CrystalPagoda | 302 | 111841919849274 |
| BasaltSpire | 160 | 123676507828625 |
| TrussRing | 1,256 | 106514199613435 |
| LunarAsteroid | 84 | 103532303588984 |
| MoonTempleArch | 156 | 139048772860465 |
| ArmillaryRing | 960 | 89898840849004 |
| RuinPillar | 216 | 114112970150281 |
| CrystalComet | 106 | 118598941384307 |
| RainbowArch | 1,024 | 114067532249584 |
| TeslaCoil | 784 | 128707437670431 |

- `ArmillaryRing` was re-coloured pale gold, and the game draws it Neon. Before that it rendered rust-red, then red-orange, under the Z6 purple night: the vertex gold multiplied the ambient light.

**Captures under real zone lighting**
- `tools/prelaunch_shots.py zone_light(i)` stages each zone's `ZonesConfig` Lighting and Atmosphere for these shots: section (17-27), ground (28-33) and hero flight (40-45).
- New shots `62-67_frame_z1..z6` show one beat per section.
- `prelaunch_stage.luau flash` shows the client-blinked bolts lit for the photo.
- Sheets: `qa/corridor_p7/sheet_frames.jpg` and `sheet_z4_6_lit.jpg`.

**Checks**
- **Window clearance scan:** 747 visible decor parts. 0 have a centre or box corner inside the flight window, apart from the hollow ring meshes' own centres on the axis (by design: inner radius 92-96, the window corners are 74 out).
- **Play probe:**
  - Near the Z3 Tesla beat, its arc links lit in 49 of 1,162 samples over 5 s.
  - The Z6 ring turned 130 degrees in 5 s.
  - 0 console errors.
- `zfight` scan: n=0.
- `compile_check`: 0 errors.
- World parts: 2,401 of 2,500.

## P8: UI overhaul toward the REF-176 / REF-179 / REF-183 / REF-185 targets (commit daa76f4)

**Global chrome** (`UITheme`, `ScreenManager`, `ScreenKit`)
- **Behind an open modal:**
  - A Lighting `BlurEffect` "ModalBlur" (size 10) tweens in and out. It is set instantly under Reduced Motion.
  - A new edge-to-edge ScreenGui `ScreensBackdrop` carries a navy dim (#040814 at 50 %) and a two-gradient vignette. It covers the phone safe-area margins that the old in-gui dim left bright. It is enabled only while a modal is open.
- **Panels and cards:**
  - Navy gradients (#18223F to #0E1424, 94 % opaque) with a thin #6E8CFF edge glow.
  - No stud tiles or striped header bars any more.
- **Header:**
  - The title floats on the panel's top edge: bold white FredokaOne with a white-to-ice gradient and a dark outline. On short phones it sits inside the top band.
  - The red X sits on the top-right corner, tilted 4 degrees.
  - The header band is now 0.12 of the panel height (was 0.15).
- **Buttons:** candy buttons gained a bevel shadow along the bottom and a deep-shade outline.
- **Tabs:** a dark pill track with ghost tabs and one glowing lime active pill (Shop, Pets, Index, Odds).

**Pets** (REF-179)
- **Tiles:**
  - Rarity-tinted inner gradient.
  - A diagonal corner ribbon for the variant (GOLDEN / RAINBOW / COSMIC / Solar / Storm / Eclipse), clipped at the tile edge.
  - A gold size pill (GIANT / COLOSSAL).
  - A bold multiplier at the bottom left: rarity x size x variant income, e.g. x120 for a Colossal Rainbow Rare.
  - A red NEW badge on pets that arrived since the screen was last opened in this session.
- **Inspector card:**
  - Tilted 2 degrees on desktop, with a rarity-tinted background and a rarity-coloured glow behind the 3D pet.
  - Size and variant badges float over the pet ("COLOSSAL 2.5x", "RAINBOW 4x").
  - Rarity and multiplier line, stat rows, and lime / red action buttons.
- Studio-only QA seams:
  - LocalPlayer `QAPetSelect` selects a species.
  - `ServerStorage.TestPet` now takes an optional `:<MutMod>`.

**Shop and Wings** (REF-185)
- Star-pattern overlay (`vfx_star4` tiled) on every banner instead of stripes.
- A soft round glow (`UITheme.glow`, `vfx_glow`) behind each icon and wing preview.
- Cyan VIEW ODDS pills.
- Wing cards:
  - Each tier has its own saturated banner gradient.
  - An angled gold "TIER n" badge.
  - A lime buy pill and a cyan equip pill.

**Daily** (REF-183)
- A sky-to-space banner with a star overlay holds the seven day nodes on a path.
- The path fills lime up to the streak.
- Claimed nodes are ticked.
- The next node glows lime, and a green "Claim!" speech bubble sits over it when the claim is ready.
- The day 7 node is a larger gold medallion.
- The chest cards below now use the navy cards.

**HUD** (REF-176)
- **Sidebar:** glossy rounded-square tiles on desktop as well (2 columns; touch keeps 3), in the order Wings, Pets, Index, Shop, Daily, More. Each tile has:
  - a gradient and bevel;
  - a top specular highlight band;
  - its label riding over the bottom edge;
  - the red badge.
- **Settings:** the Dynamic HUD and Auto-Skip switches moved off the sidebar into the Settings modal, which already held all four.
- **Launch power card:** glossy navy card with an edge glow.
  - The track is dark navy with a cyan fill and a top highlight.
  - The knob has a cyan glow.
  - The timing capsule has a navy-to-edge-glow rim and a white glow on the marker.
  - The knob and marker glows breathe slowly, and stay static under Reduced Motion.
  - The card now rebuilds itself when the input mode changes after mount, as the sidebar already did. Before this, under Studio phone emulation the MAX / X buttons stayed at the desktop size (35 px).

**Fixes found by the sweeps**
- **Letterbox bars:** the `RevealBars` gui is now disabled while its bars are parked off screen.
- **Odds legend:** on bodies narrower than 520 px it uses one-letter rarity names. It was clipped on phone 20:9.
- **Tab height:** tabs keep the full row height, so they are 46 px on phones. The first P8 build had 41 px tabs.
- **`ui_probe.luau` offscreen check:** it now compares each element with its own ScreenGui rect. The old check flagged full-screen edge-to-edge frames (IgnoreGuiInset guis) as 58 px above the screen.
- **Launch card on phone 20:9:** the aim probe on 7 aspects found MAX and X at 43 px on the 780 x 360 phone. The touch top row went from 0.29 to 0.305 of the card height.
- **Odds rows on phones:** on phone 16:9 and 20:9 the rarity word sat in a 43-48 px box beside the name. At the 12 px floor "UNCOMMON" and "COMMON" were drawn cut ("UNCOM", "COMMO"), with `TextFits = false`.
  - Rows now put the rarity under the name whenever the body is narrower than 600 px.
  - `ui_probe.luau` now also counts a TextScaled label as clipped when it does not fit and its drawn line is no taller than its box, i.e. a word cut sideways. The old rule missed this case.

**Checks**
- `tools/ui_sweep.py`, HUD on all 7 aspects (PC 16:9, Mac 16:10, iPad 4:3, phone 16:9, 19:9, 20:9, ultrawide 21:9): overlaps, small targets, small text, clipped, UIValidate and offscreen all 0.
- `tools/screens_sweep.py`, all 7 screens on all 7 aspects (49 screens):
  - With the tightened probe, every count was 0 except one clipped label on phone 16:9 and 19:9: the Odds pity note "Guaranteed Legendary+ in 400 rolls". It now uses the short form whenever the rows are stacked.
  - The re-sweep of phone 16:9, 19:9, 20:9 and iPad 4:3 (28 screens) is all 0.
  - Sheets: `qa/screens/<device>/sheet.png`.
- Launch card aim probe on 7 aspects: 0 on every count after the row change. Captures: `qa/ui_p8/launch_aim_<device>.png`.
- Pets grid and inspector with 10 granted pets (Normal / Giant / Colossal, Golden / Rainbow / Cosmic / Storm): `qa/ui_p8/pets_grid_*.png` and `pets_card_*.png` for PC 16:9 and phone 20:9.
- Modal backdrop readback on phone 20:9 with Pets open: `ModalBlur` size 10, `ScreensBackdrop` enabled, shade at 0.5 transparency covering 779 x 359 px from (-47, -58), i.e. the whole screen including the safe-area margins. After closing: blur 0, backdrop disabled.
- Console during the check runs: no errors.

**Note**
- In one early P8 capture the Daily day-7 node showed the letter fallback "G" instead of the Golden Robin picture. Every later sweep shows the picture (for example `qa/screens/pc_16x9/Daily.png`), so it was not reproduced.

## P9: soak fix, regression gates and the Day 2 review kit

**2-player soak**
- **Regression found first.** Every soak run failed in about 35 s with `ServerSoakTest:352: attempt to perform arithmetic (mod) on nil and number`.
  - P1's egg removal had renamed the hub-action loop variable from `i` to `_`, but the teleport after the pedestal step still reads `i`.
  - The loop is `for i, p in players` again.
- **Client readiness.** The soak used to wait a fixed 2 s after both characters spawned, then set `AutoTest` for the first flight.
  - `ClientBootstrap` (frozen) fires `HubAction("RequestSnapshot")` as its last line, after every controller has run Init and started.
  - `HubServer` now marks the player attribute `ClientReady = true` when it receives that request.
  - The soak waits up to 45 s for `ClientReady` on both players before flight 1. If a client never gets there, the report names it under `ClientNotReady` and fails at once with "client never finished loading", instead of failing three flights later with "no landing".
- **The underlying client stall.** In both old soak failures the stalled client never sent a LaunchRequest, and earlier tonight a single-player Play start sometimes never set `ClientModules` either (no HUD). That means the client bootstrap did not finish.
  - The QA Play helper now restarts Play when `ClientModules` is missing after 45 s. It writes the client's PlayerScripts, ReplicatedStorage, remotes, PlayerGui and attributes, plus the console, to `qa/client_stall.log`.
  - It did not happen again in 14 Play starts made to provoke it (8 plain, 6 straight after re-syncing every client script, half of each with phone emulation left on), nor in the 4 sweep and gate sessions since.
  - So the root cause is still not verified. The soak now fails fast and names the client instead of losing its flights.
- **Result:** 3 consecutive PASS runs (`StudioTestService:ExecuteMultiplayerTestAsync(2, "Soak")`, reports in `qa/soak/`):

| Run | Time | Flights | Errors | Warnings | ShadowScore | Server avg / max |
|---|---|---|---|---|---|---|
| 1 | 81 s | 8 of 8 Ok, Section 2 | 0 | 0 | 0 / 0 | 0.002 / 0.188 ms |
| 2 | 80 s | 8 of 8 Ok, Section 2 | 0 | 0 | 0 / 0 | 0.001 / 0.119 ms |
| 3 | 81 s | 8 of 8 Ok, Section 2 | 0 | 0 | 0 / 0 | 0.002 / 0.191 ms |

**Regression gates** (about 20:30-20:40)
- `gate0`: GATE0 PASS, 72 checks, 0 fails. These include tier 6 Perfect reaching 2,700, `no shop eggs`, all zone odds summing to 1 at luck 1 and 10, and 38 storm clouds.
- `compile_check`: 81 scripts, 0 errors.
- `zfight_scan`: n=0 over 5,226 faces.
- `ui_sweep`, HUD on 7 aspects: overlaps, small targets, small text, clipped, UIValidate and offscreen all 0 on PC 16:9, Mac 16:10, iPad 4:3, phone 16:9, 19:9, 20:9 and ultrawide 21:9.
- **Full-route flight** (Studio `TestWing = 6:200000`, AutoTest `1:Perfect` from the pad):
  - Flying at 2.1 s, landing at 16.6 s, Done at 22.8 s.
  - FinalS 2,700, Section 6, 42 pickups, BestZone 6. The character's furthest Z corresponds to path distance 2,700.
- **PerfStats** (script time, read after that flight):
  - Client: avg 0.108 ms, p95 0.27 ms, max 0.506 ms (gate 2.0 ms). Top: Windmills 0.077 ms, Hazards 0.013 ms.
  - Server: avg 0 ms, p95 0 ms, max 0.08 ms (gate < 5.0 ms).
- Console over the whole Play session: 0 errors, 0 warnings, 0 infinite-yield lines.
- Rerun at 21:21 after the reveal, toast and launch-timing fixes below were synced to Studio: `compile_check` 81 scripts, 0 errors; `gate0` PASS, 72 checks, 0 fails.

**Fixes found while capturing**
- **Milestone crest over its ribbon.** On the first-time breakthrough card the round section crest covered the start of "SECTION UNLOCKED!".
  - `RevealUI`: the crest is now 0.28 wide at y 0.19 and ends above the ribbon; the ribbon moved to y 0.44 and the zone name to y 0.565.
  - Checked in two captures: the staged Thunder Spire card (`qa/reveal_v2/Milestone_Normal_1.png`) and a real flight's Rainbow Cloudlands card (`qa/review/p9/diag_1.png`).
- **Breakthrough toast text at about 9 px.** In flight, "BREAKTHROUGH! RAINBOW CLOUDLANDS  +1 Pedestal, +25% Overdrive" was scaled down to fit one toast line.
  - `Toasts`: the toast now says only "BREAKTHROUGH! <SECTION>". The reward is listed on the milestone card and the landing summary.
- **Timing bar too quick to photograph.** `FlightClient` keeps the timing bar up for 3 s instead of 0.7 s when the Studio-only `QATimingHold` attribute is set. Live servers never read it.
- **Grey pets in the first pet lineup stills.** Three lineups (sections 2 to 4) showed some pets untextured.
  - All 24 pets have a `TextureID` in `ReplicatedStorage.Assets.Pets`; the textures had not finished loading in Edit mode.
  - Shooting the six lineups again gave all 24 textured (`qa/review/p9/pets_sheet.jpg`).
- **Rare reveals over-exposed.** The Day 2 gameplay clip showed the Legendary Normal lion lost in a white glare, the Mythic Storm Dragon drawn almost white at its climax, and the Secret Nebula Dragon washed out after the crack.
  - `RevealStage.Fit` light rig: key / rim / fill SpotLights from 9 / 8 / 4 to 5 / 5 / 2.5.
  - `PetVFX` sky column: the white core beam is gone (one coloured column, peak opacity 0.45 instead of 0.55), and it now stands `9k + 6` studs behind the pet instead of 2.5x its half-depth (about 6 studs for a Normal pet).
  - `PetVFX` rays (Secret): coloured from the hub out instead of white at the hub, peak opacity 0.55 instead of 0.75.
- **Secret camera aimed above the orb.** `CutsceneClient` scaled the pet's whole height above the stage floor by the pop factor (about 20x at pop start). A Flying pet stands 1.2 studs up, so the orb shots aimed about 25 studs above the orb and the orb sat behind the rarity card.
  - Only the box offset from the pivot is scaled now. The establishing shot looks at the orb (26 studs back for a Normal pet instead of 36), and the void set's 14 floating shards keep out of the camera's side of the set (one had filled the establishing shot).
  - Probe readback before the fix: camera 13 studs above the dragon and looking up (look vector y +0.26). After: the orb is centred in every Secret frame at Normal and Colossal size.

**Captures** (local, `qa/review/` is gitignored)
- Hub, sections, wings, pets and events: 67 Edit-mode stills, `qa/review/stills/01_hub_wide.png` to `67_frame_z6.png` (`SHOTS_OUT=qa/review/stills python tools/prelaunch_shots.py`); contact sheets `qa/review/p9/stills_a.jpg` (01-36) and `stills_b.jpg` (37-67).
  - Symmetric hub and hero launch pad: `01_hub_wide`, `04_hub_from_runway`, `06_pad_close`.
  - Real zone lighting in sections 4-6: `22_zone4_ahead` (dusk), `25_zone5_gate` (night), `27_zone6_gate` (space).
  - Clouds and hazards: `62_frame_z1` to `67_frame_z6`, storm event `56_event_storm_gate`, `57_event_storm_fly`.
  - All 6 feathered wing tiers in the hub (`34`-`39`) and in flight (`40`-`45`). Tier 4 Aero Jet Wings shows in both `37_hero_hub_t4` and `43_hero_fly_z4`.
  - All 24 pets facing the camera, four per section (`46`-`51`), plus Colossal Secret, Giant Pegasus and the Mythic row (`52`-`55`).
- Launch timing with the billboard hidden: `qa/review/p9/launch_timing_pc_16x9.png` and `launch_timing_phone_20x9.png`. Read at the same moment: timing bar visible, the LAUNCH PAD sign `Enabled = false`.
- A real flight on PC 16:9 and phone 20:9: `qa/review/p9/flight_*.png`; the first-time breakthrough card and the rewards summary after it: `diag_1.png`, `diag_2.png`.
- Legendary / Mythic / Secret reveals at Normal, Giant and Colossal size plus the milestone card: `qa/reveal_v2/<case>_<size>_<n>.png`, sheet `qa/reveal_v2/sheet.jpg`. The frames from before the reveal light fix are kept in `qa/reveal_v2/before_p9/`.
- Menus on PC 16:9 and phone 20:9: `qa/screens/pc_16x9/*.png`, `qa/screens/phone_20x9/*.png` (from the P8 sweep).
- Review recorder: `tools/review_play.py` has a new `reveals` beat that plays the Legendary Normal, Mythic Giant and Secret Colossal staged reveals through the Studio-only `QAReveal` seam. The beats were recorded to `qa/review/clips/NN_name.mp4`.

**Review site and video** (`qa/review/site/`, published to the "Constellation V1 Review" artifact, private to the owner)
- 94 images at 1600 px wide (about 14 MB), grouped as hub, sections, wings, pets, reveals, events and menus. The old egg stand, egg hatch and work-in-progress images were removed.
- `gameplay.mp4`: 129 s, 720p, 19.9 MB, with 9 chapters (first spawn, hub tour, menus, first launch, all six sections, Legendary, Mythic and Secret reveals, your base). The 1080p master (71 MB, over the 32 MiB artifact file limit) is `qa/review/clips/gameplay_1080.mp4`.
- The video was cut again after the reveal light and Secret camera fixes, so it shows the fixed reveals.
- Checked in the browser pane over a local server: every image loads, the video plays from each chapter, and the page has no egg text.
- The artifact was republished in replace mode (96 files), so the old egg and WIP images are gone from it too.

**Open items noted for review** (listed on the site's "Still in progress" panel)
- No music yet.
- On the Odds screen the size and variant chances are listed below the pet rows (`OddsScreen` builds them from `PetsConfig.Sizes` and `PetsConfig.Variants`), so they only show after scrolling the list. An earlier draft of this list said they were missing; that was wrong.

**QA-only note**
- In one `reveal_check` run the staged reveal stayed on the hub camera with no stage cut. The probable cause is the MCP call resetting `CameraType` after the QA seam set it; this is not verified. The rerun of the same cases cut to the stage every time, and the real-flight reveals in the route clip are correct.

**Save**
- `save_place` at 21:21 in Edit mode after commit bed24db: "Saved to Roblox", TeamCreate version 42. The open Studio document is the cloud place (placeId 85351115603442, `persistedToCloud`), so Ctrl+S / `save_place` writes the cloud copy; the local `Constellation.rbxl` (gitignored) is not the open document and still has its 15:09 time.

## After P9: rewards card beside the pets, and the breakthrough auto-return

**Rewards card hid the new pets**
- After a landing the new pets wait in a row in front of the player, and the centred rewards card covered them (`qa/review/site/img/land_summary.jpg` before this change).
- `RevealUI`: the summary card now sits right of centre, its right edge at 0.97 of the width (0.84 on touch, so it stays left of the jump button). On a narrow screen it shrinks (to no less than 0.78 of its size) to keep 0.38 of the width open on its left. New `RevealUI.SummaryLeft()` gives the card's left edge as a share of the camera viewport.
- `CameraController`: a cutscene shot takes an optional `Side` (studs along the camera's right); camera and look point both move, so the focus sits left of centre, and the slow orbit keeps it there.
- `CutsceneClient`: the summary shot sets `Side` so the landing spot is centred in the open space left of the card.
- Readback in real flights (card and subjects as shares of the viewport):

| Device | Card x | Player x | Pet x |
|---|---|---|---|
| PC 16:9 | 0.62-0.97 | 0.36 | 0.29 |
| Phone 20:9 | 0.43-0.84 | 0.26 | 0.16 |
| iPad 4:3 | 0.41-0.84 | 0.27 | 0.17 |

- Captures: `qa/review/p10/sum_pc_16x9_0.png`, `sum_phone_20x9_0.png`, `sum_ipad_4x3_0.png`. On the phone the card ends left of the jump button; the thumbstick overlaps the pet's feet.
- Layout probe on all 7 aspects (summary shown with the longest reward line, "+1 Pedestal, +25% Luck, Pioneer Trail", every other ScreenGui off as during a reveal, then `ui_probe`): overlaps, clipped, small text, small targets, offscreen and UIValidate all 0 on every aspect. The card never overlaps the touch jump button:

| Aspect | Card x | Card y | Jump button x / y |
|---|---|---|---|
| PC 16:9 | 0.619-0.970 | 0.287-0.767 | - |
| Mac 16:10 | 0.585-0.970 | 0.295-0.770 | - |
| iPad 4:3 | 0.414-0.840 | 0.300-0.771 | 0.856-0.958 / 0.744-0.890 |
| Phone 16:9 | 0.410-0.840 | 0.283-0.872 | 0.857-0.962 / 0.759-0.947 |
| Phone 19:9 | 0.422-0.840 | 0.272-0.873 | 0.873-0.967 / 0.776-0.950 |
| Phone 20:9 | 0.427-0.840 | 0.264-0.908 | 0.861-0.964 / 0.734-0.941 |
| Ultrawide 21:9 | 0.707-0.970 | 0.287-0.767 | - |

  Captures `qa/review/p10/sumprobe_<aspect>.png`, sheet `sumprobe_sheet.jpg`.

**Breakthrough landings returned to the hub about 1 s after the rewards card appeared**
- `FlightServer` auto-returns the player `DIVE_SECONDS + STREAM_SLACK + revealSeconds + REVEAL_TAIL` after landing. The 2.5 s first-time section card added in P4 plays before the summary but was not in that sum, so a breakthrough landing left the rewards card on screen for about 1 s.
- `FlightServer` now adds `MILESTONE_SECONDS = 2.5` when the landing has a breakthrough of section 2 or higher (the same condition `CutsceneClient` uses to show the card).
- Readback: the first breakthrough flight went from Landing at 11.2 s to Hub at 20.9 s. Before the change the same flight went from Landing at 12.7 s to Hub at 18.2 s, and the summary was seen in one probe only.

**Odds note corrected**
- The P9 open-items list said the Odds screen did not show size and variant chances. It does: they are listed below the pet rows and need a scroll. The site and this log now say that.

**Checks after these changes**
- 2-player soak after the `FlightServer` change: 18 runs, 17 PASS (each 79-82 s, 8 of 8 flights Ok, 0 errors, 0 warnings, ShadowScore 0 / 0) and 1 FAIL.
  - The FAIL (`qa/soak/run_2147_3.json`, the third of a 4-run batch) is the old stall: Player1 had `ClientReady`, stood 6 studs from the pad centre in the Hub state with a ping of 0-1 ms, and never sent a LaunchRequest in any of its 3 flights; Player2 flew all 3. The server logged 0 errors and 0 warnings. This is the client stall from the P9 notes, which the `ClientReady` wait does not cover: that client had finished loading.
  - Ruled out with evidence: the test clients are their own Studio instances and answer MCP calls during a soak. The background client renders at 15 frames/s and the front one at 60, and a client whose window was minimized mid-soak kept flying and landing, so a throttled or minimized window is not the cause.
  - Read through, no fix found: every wait on the client's load path (`ClientBootstrap` requires and Inits) is either on a static ReplicatedStorage / PlayerScripts child or has a timeout (`Remotes.Get` waits 10 s, then errors inside the bootstrap's pcall).
  - Not reproduced in the next 10 consecutive soaks (all PASS) with `tools/soak_catch.py` running beside them. That new tool reads each test client's AutoTest state every few seconds and, when a client sits on the pad with AutoTest set for 25 s, saves its pad distance, render rate, attributes and console to `qa/soak/catch_<time>.txt`, so the next occurrence leaves the client-side evidence this one did not.
- `compile_check`: 81 scripts, 0 errors. `gate0`: PASS, 0 fails.
- Studio device emulation was still on (left by the touch captures) for the first re-recording, which came out at phone size. `StudioDeviceSimulatorService:StopSimulationAsync()` in a Play client turned it off, and the clips were recorded again at 2192 x 1232.

**Review site and video**
- `04_starter.mp4` and `05_route.mp4` were recorded again and `gameplay.mp4` was cut again with the same segments (129.1 s, 720p, 19.1 MB; chapters unchanged). Both rewards summaries in it now show the pets left of the card.
- `land_summary.jpg` is the new PC capture, plus a new `land_summary_phone.jpg` (95 images). The rewards-card line is gone from the "Still in progress" list.
- Republished to the "Constellation V1 Review" artifact in patch mode (97 files).

## After P9: baked wing shells for all six tiers (P3 follow-up)

**Build**
- `tools/art/wing_tiers.py` (headless Blender 4.3.2, Cycles on the GPU) makes every tier with the spike 8 baked-shell pipeline:
  - High poly: 105 modelled feathers per wing in the tier's shape.
  - Low poly: the traced footprint as a closed two-sided shell.
  - Bakes onto the shell: one DIFFUSE pass of a neutral grey atlas under a sky light (the overlapping rows give the crevice shading) and three EMIT data passes (position along the barbs, distance from the shaft, distance across the vane, feather kind, wing-plane position, coverage).
  - numpy paints the 1024 colour map from those passes. The crevice shading is deepened with a per-tier gamma (1.35 to 1.7), shadows lean to a tier tint, and texels with no feather under the shell get alpha 0, so the tips are cut out.
- Small hooks in the spike modules: `real_common.BARB` (barb grooves off for plates), `real_common.BOLT` (zigzag cuts on flight-feather tips), `paint(..., data=True)`, and `real_m4.bake(kind, samples)` with a GPU device switch.
- Outputs: `assets/models/WingTiers/<Id>.glb`, `<Id>_tex.png`, `<Id>.json` and an Eevee preview sheet `<Id>_sheet.png`.

| Tier | Shape | Painted map | Tris per pair |
|---|---|---|---|
| T1 FeatherStarter | rounded feathers | warm white, rich gold tips on primaries and secondaries | 1,432 |
| T2 PrismFeathers | rounded feathers | pink to lilac to sky-blue along the wing, opal sheen on the shafts, rainbow tips at 60% alpha | 1,432 |
| T3 ThunderWings | zigzag bolt cuts on the flight-feather edges, pointed tips | navy to storm blue, cyan veins down every shaft, pale electric tips | 1,648 |
| T4 AeroJets | blunt armour plates, no barbs or splits | white flight plates, slate covert plates, raised ridge, panel seam, cyan edge trim | 1,480 |
| T5 LunarShards | narrow pointed shards with gaps | silver-blue crystal, facet bands, bright core, deep-blue tips, glowing edges along the gaps | 1,236 |
| T6 GalaxyWings | rounded feathers | purple / magenta / blue noise nebula with star dots, gold shaft ribs and gold vane edges | 1,432 |

The bottom pair (and the T6 middle pair) reuse the same mesh, so each pair stays under 2,000 triangles.

**Uploads** (Open Cloud Model assets, logged in `assets/uploads.json`; texture ids as Studio imported them)

| Tier | Model asset | Texture |
|---|---|---|
| FeatherStarter | 108597643740853 | 139278347157919 |
| PrismFeathers | 132301092455136 | 91971247951938 |
| ThunderWings | 115389023140092 | 123791024339418 |
| AeroJets | 125458840714063 | 129397199696692 |
| LunarShards | 100847501630557 | 79424233105940 |
| GalaxyWings | 118610651030889 | 76816908302849 |

- Superseded uploads, no longer used:
  - LunarShards 129074387101597 read washed out against the bright hub.
  - LunarShards 87451869701903 was replaced by a bake with glowing shard edges along the gaps (the P3 brief asks for "glowing gaps").
  - FeatherStarter 93213633794354 was replaced by a bake with richer gold tips (the gold starts at 64% of the barb length instead of 74%).

**Swap**
- `tools/wing_tiers_swap.py` uploads each GLB (or reuses the logged id with `--no-upload`), inserts it and stages WingL / WingR in `ServerStorage.QA_Keep.WingTiers.<Id>` against an UpperTorso at the origin. Blender `(x, y, z)` maps to torso space `(-x, z, y)`, which was measured on the spike 8 avatar.
- `tools/gates/build_wings.luau` now builds every template from those staged shells. The rig is unchanged: TopL / TopR / BottomL / BottomR, the T6 middle pair, and the Hinge / Layer / Side attributes.
- The tint, Metal (T4), Glass and 0.22 transparency (T5), and the vein / trim / rib Beams are gone, because the maps carry them now. Kept: the T2 and T5 shimmer, the T3 crackle, the T4 thrusters, the T5 moonstone ring, the T6 stars and the T6 light.

**Checks**
- `tools/wing_check.py --fly 3 6` (Play, the real `HubServer.AttachWing`). Rig per tier:

  | Tier | Parts | Visible | Flap motors | Spin motors |
  |---|---|---|---|---|
  | T1 | 5 | 4 | 4 | 0 |
  | T2 | 5 | 4 | 4 | 0 |
  | T3 | 5 | 4 | 4 | 0 |
  | T4 | 9 | 8 | 4 | 0 |
  | T5 | 6 | 5 | 4 | 1 |
  | T6 | 7 | 6 | 6 | 0 |

- Captures:
  - `qa/wings_v2/hub_t1.png` to `hub_t6.png`, `fly_t3.png`, `fly_t6.png`.
  - Sheets `qa/review/p10/tiers_back.jpg` (Blender), `tiers_hub.jpg` and `tiers_fly.jpg` (Roblox).
  - In Roblox the cut-out tips show against the sky and floor.
  - In flight the swept wings sit behind the player and leave the path ahead clear.
- `compile_check`: 81 scripts, 0 errors. `gate0`: PASS.
- `hub_t5.png` in `qa/wings_v2` shows the first T5 bake. The hero stills (`qa/review/stills/34-45`) were re-shot at 22:38 with the final T1 and T5 bakes.

**Review kit refresh**
- Re-recorded the clips that show wings: `01_spawn`, `02_tour`, `03_menus`, `04_starter` (T1) and `05_route` (T6), all with `tools/review_play.py`.
- Recut `gameplay_1080.mp4` and encoded `qa/review/site/gameplay.mp4`: 128.3 s, 19.1 MB, 720p. The route segment now starts at 0.8 s, because its first frame still shows T1 before the QA test wing swaps in.
- Photo 58 (`event_eclipse_hub`): the camera now aims 8 degrees up (target `[20, 62, -60]`). The whole black-sun disc is in frame above the hub; before, the top of the disc was cut off.
- Re-ran the site image script (95 images) and republished the review artifact as version `1796701238-6286`. Changed: `gameplay.mp4`, stills 34-45 and 58, and the 14 PC / phone menu captures.
- Observed: a wing mesh or texture that has just been inserted can render grey for the first frames. This hit `38_hero_hub_t5` twice and the old first frame of `05_route` (T6). A second shot after the asset loads is clean, so it is a loading delay, not a bad map.


## After P9: capture fixes and a launch trace for the soak stall

**Photos**
- `tools/gates/prelaunch_stage.luau` now runs `ContentProvider:PreloadAsync` on every staged MeshPart (capped at 8 s), then waits 1 s before the shot. Without it `37_hero_hub_t4` caught a blurry low-res mip with no plates visible, and `38_hero_hub_t5` came out grey twice. The first run with it shot all six hub stills with full maps. The next run still caught T4 at the blurry mip once, so every `hero_*` photo is now shot twice and the frame with more edge detail in its centre is kept (`sharpness()` in `tools/prelaunch_shots.py`). In the final run every pair matched, and all 12 wing photos show their full maps.
- `hero_hub_t*`: the camera moved back from 11 to 14 studs, because the baked shells are bigger than the old wings and were cropped at the top and sides.
- `pets_zone*`: pets stand 6.5 studs apart (was 9) and the camera is 14 studs away (was 19), so the four pets fill the row and none is cut by the frame edge (at 7.5 apart from 13 studs the end pets were cut). The old framing left half the frame as empty floor.
- `hero_fly_z*`: the camera is now a high chase view behind the flyer, so the wings' top faces and the section's corridor ahead are both in frame. The old view from straight above showed only fog under the player; a level chase view tried first showed mostly the legs.

**Recorder**
- `tools/review_play.py`: the test wing for the `starter` and `route` beats is now set 4 s before recording starts, not during it. The old route clip opened on the previous wing for 0.8 s. Checked by re-recording `05_route` (23:38): frames at 0.05 s, 0.5 s and 1.5 s all show the T6 Galaxy wings. The published video keeps its earlier cut, which already trimmed those 0.8 s.

**Review site**
- The route segment is 0.8 s shorter, so the four later video chapters were 0.8 s late. They now start at 100.5 s (Legendary), 103.1 s (Mythic), 108.2 s (Secret) and 116.3 s (your base). Frames at each start show the right beat; each reveal opens with its in-hub anticipation, then cuts to the stage at 2.4 s, 10.7 s and 21.4 s of the reveals clip.
- Rebuilt the site images (95) and republished the artifact as version `1796704622-609b` with the new chapter times, wing photos 34-45 and pet photos 46-51.

**Soak stall trace**
- `FlightServer` now counts each `LaunchRequest` it receives (`LaunchRequests` player attribute) and stores the last reject reason (`LastLaunchReject`). When a soak flight fails, `ServerSoakTest` writes both into the flight record. 0 requests means the client never asked to launch; a reason means the server refused it. The P9 notes could not tell these two cases apart.
- `compile_check`: 81 scripts, 0 errors. `gate0`: PASS, 0 fails.
- Soak batch before the trace: 6 of 6 PASS (`soak_catch.py` running beside them; it caught nothing).

**Soak stall: root cause found and fixed**
- With the trace on, the 15th run failed the old way (`qa/soak/run_2305_1.json`): Player2 stood 6 studs from the pad centre, `LaunchRequests` was 0 on all 3 flights and there was no reject reason. So the client never asked to launch.
- `soak_catch.py` caught that client in the act (`qa/soak/caught/catch_230311.txt`). Its `ClientModules` attribute was `CameraController,HUDController`: only 2 of the 9 controllers had loaded. `FlightClient`, `AudioController`, `CutsceneClient` and the rest were missing. Its console had one `[HUDController] missing UI module <name>` warning per UI module (17 of them). `ClientReady` was true, because the bootstrap still ran to its last line.
- Cause: `ClientBootstrap` started while PlayerScripts was still being filled. It looks each controller up once with `FindFirstChild` and skips any it cannot find, so the controllers and UI modules that arrived later were never loaded. This also explains the Play start at 20:07 that never set `ClientModules` (`qa/client_stall.log`). It is not soak-only: a real player on a slow join could get a client with no flight, menus or sound.
- Fix in `ClientBootstrap` (a frozen Wave 0 file; changed by its owner, the coordinator, with the module contract and load order unchanged): before loading, it waits for `game.Loaded`, then until every StarterPlayerScripts descendant has a copy at the same path under PlayerScripts. The wait is capped at 20 s; after that it loads what has arrived and warns with the missing paths. It checks paths, not counts, because PlayerScripts also holds Roblox's own scripts.
- A server-side soak check on `ClientModules` was tried and removed: the client sets that attribute, so it never reaches the server (the check failed a healthy run at once with an empty list). The server-side `LaunchRequests` count covers the same case.
- `soak_catch.py` now also records the PlayerScripts children and both descendant counts.
- Checks: `compile_check` 81 scripts, 0 errors. Play: `ClientModules` lists all 9 controllers, and StarterPlayerScripts shows 97 descendants on the client, so the path check can see the template. One AutoTest flight: `RunsCompleted` 1, `LaunchRequests` 1, no reject, and no bootstrap warning in the console.
- 2-player soak after the fix: 16 consecutive PASS (each 79-82 s, 8 of 8 flights Ok, 0 errors, 0 warnings), with `soak_catch.py` running beside the first 15; it caught nothing. Before the fix the stall came about once in 20 to 30 runs, so 16 passes fit a fix but do not prove it alone; the catch above is what shows the cause.
- `compile_check`: 81 scripts, 0 errors. `gate0`: PASS, 0 fails.

## After P9: regression after the bootstrap fix, and the Section 2 rainbow seen as a pink bar

**Regression after the `ClientBootstrap` fix** (about 23:40, one Play session)
- `ClientModules` lists all 9 controllers.
- Full-route flight (Studio `TestWing = 6:200000`, AutoTest `1:Perfect`): FinalS 2,700, Section 6, 39 pickups, BestZone 6.
- PerfStats after that flight: client avg 0.11 ms, p95 0.276 ms, max 0.435 ms (gate 2.0 ms; top Windmills 0.073 ms); server avg 0.001 ms, max 0.097 ms (gate < 5.0 ms).
- `ui_sweep`, HUD on 7 aspects: overlaps, small targets, small text, clipped, UIValidate and offscreen all 0.
- `zfight_scan`: n=0 over 5,226 faces. Console over the session: 0 errors, 0 warnings, 0 infinite-yield lines, no bootstrap warning.

**Section 2 rainbow seen as a pink bar** (found in a sweep of the 95 review photos)
- The under-route rainbow beat (the middle Section 2 beat) was turned 90 degrees to run along the route. From the chase cam it was edge-on, so players saw one pink bar below them instead of a rainbow (`flight_phone`, `flight_2`). Because of the 20 degree climb its rear foot also reached 46 studs below the ground slab top, so a pink pole stood in the middle of the Rainbow Cloudlands ground path (`29_ground2`), where players land.
- Fix in `Corridor.luau`: that arch now stands in the cross plane, like the arch over the route. Its top stays 55 studs below the flight line, its feet sit 97-128 studs to each side (outside the 160-stud ground path) and their lowest point is 31 studs above the ground top.
- Checks: a scan of every `FloatingDecor` part for boxes that reach within 14 studs of the ground top over the ground paths found only a Section 1 grass island over the left bank, which floats clear of it in `28_ground1`. Flight-view and ground-view captures before and after show the bar replaced by a face-on rainbow and an empty ground path. `compile_check` 81 scripts, 0 errors; `gate0` PASS, 0 fails; `zfight_scan` n=0.
- Reshot photos 17-19, 28-33, 40, 41, 62 and 63 (`qa/prelaunch/`) and the P9 in-play captures (launch timing and flights on PC and phone), re-recorded the `starter` and `route` clips and recut the review video with the same trims (128.3 s, so the chapter times are unchanged). Republished the review artifact as version `1796705501-75f8`.

**Plot signs** (found in the same photo sweep and in the plot clip)
- The base banner's second line (income, or "Plot N" in Edit) sat half behind the banner's gold trim. `Plots.luau` raises the sign from 3.8 to 4.3 studs, so its 3-stud height clears the trim top (2.5 above the board centre).
- With 10 pedestals per plot, the owner's "EMPTY / Place a pet here" and "LOCKED / Unlock more in the Shop" hints overlapped one another at the full sign distance (65 studs). `WorldBillboards` now shows those two hints only within 24 studs of the camera; pedestals with a pet keep the full distance.
- Pedestal signs are built switched off. `WorldBillboards` already shows them on the local player's own plot only, so in play nothing changes; Edit-mode photos no longer show "LOCKED" over every pedestal of every plot.
- Play check: own plot 10 pedestal signs, all on, all at 24 studs (fresh Studio data has no pets); 0 pedestal signs on other plots; banner offset 4.3, "YOUR BASE" with its "+0/s" line. Console clean. `compile_check` 81 scripts, 0 errors; `gate0` PASS.
- Reshot photos 14-16. Re-recorded `starter`, `route` and `plot` in one session (so the plot clip shows the pets the flights found) and recut the video with the same trims (128.3 s). Republished the review artifact as version `1796705899-ce36`.

**Hub photos reshot**
- Photos 01-11 still showed the old edge-on Section 2 rainbow as a pink pole beyond the hub, and photos 08-11 aimed at the Wing Shop and Shrine spots from before the P5 mirror ((+-35, -25) instead of (+-42, -28)), so 11 cut the shrine off at the frame edge.
- `tools/prelaunch_shots.py`: the station cameras now aim at (+-42, -28). The Wing Shop close-up looks along the diagonal it faces; the Shrine close-up looks from the runway side, where it opens.
- Reshot 01-11 and republished the review artifact as version `1796706149-aaeb`.

**Thumbnail candidates rebuilt** (`qa/thumbs/`, owner picks one; none uploaded)
- The four Day 1 candidates still showed the Day 1 wings, pets and hub (old crystal T6 wings, the old Nebula Dragon, "LOCKED" over every pedestal). First reshot the review stills with a hub background (hero wings 34-39, pet lineups 46-51, colossal and giant 52-55, events 56-61) so they show the current world without the old rainbow bar or pedestal labels.
- Rebuilt with `tools/thumb_compose.py` from those stills: "FLY TO SPACE!" on the T6 Galaxy wings (39), "6 SKY WORLDS" on the Section 2 gate (17), "ZEUS STORM!" on the storm chase shot with two bolts (57) and "COLOSSAL SECRET!" on the 2.5x Nebula Dragon beside the avatar (52). `qa/thumbs/sheet.png` shows all four.
- The reshot stills went to the review site too (photos 34-39 and 46-61); republished as version `1796706373-1dd8`.
- Text check against the configs: Zeus Storm `LuckAdd` 0.40 ("+40% LUCK FOR EVERYONE"); Secret rarity `Chance` 0.0005. The old line "1 IN 2,000" under "COLOSSAL SECRET!" read as the odds of a colossal secret, which are lower (Colossal size `Chance` 0.015 on top), so the line now reads "SECRET PETS: 1 IN 2,000".

**Soak confirmation after the bootstrap fix** (2026-12-08, 00:05-00:28)
- 15 two-player soak runs in a row with the stall catcher running: 15 PASS (79-84 s each, 8 flights per run, 0 errors, 0 warnings, 0 shadow mismatches), no catch file written. Reports `qa/soak/run_0007_1.json` to `run_0027_1.json`.

**Staged reveals: Mythic pet dark, sky columns in front of the pet** (found in the review photos)
- The Legendary, Mythic and Secret effects place their sky column "behind the pet, away from the camera". `PlayRarityVFX` ran before the camera cut to the stage, so "away from the camera" was measured from the old landing camera 3,000+ studs off and the column could stand between the stage shot and the pet: a violet bar over the Storm Dragon's face, a gold glare over the Cosmic Lion. `PetVFX.Play` and `PlayRarityVFX` now take an optional view direction, and `CutsceneClient` passes the stage's camera side (+Z). Before/after crops show the bar and the glare gone.
- The Storm Dragon still read as a dark shape for most of its beat. A timed probe (same `Lighting` values throughout: Brightness 1.38, Exposure -0.30, ClockTime 0) showed the rig's three spot lights reach the pet only 3-4 s after the camera arrives at the far stage; the Mythic beat ends about then. The staged Mythic set now uses a moonlit ambient (Ambient 150,140,200, OutdoorAmbient 180,170,230) instead of the dusk ambient, so the pet reads from the first frame; the late, fully lit frame looks the same as before.
- The Secret rig runs at 0.65 of the other tiers' brightness: the Nebula Dragon's cream armour and claws bloomed to white under the full rig.
- `tools/reveal_check.py`: Legendary frames at 0.6-1.8 s (its old 2.8 / 3.9 s frames showed the hub after the cut back) and at least 7.4 s between cases (a Legendary Colossal case that started sooner was ignored).
- Checks: `compile_check` 81 scripts, 0 errors. Recaptured Legendary, Mythic and Secret at Normal, Giant and Colossal (`qa/reveal_v2/`). Re-recorded the `reveals` clip; its letterboxed reveal windows (1.5-4.6, 9.6-14.7, 20.2-27.8 s) still sit inside the old trims, so the recut video is 128.3 s with the same chapters. Republished the review artifact as version `1796708542-8560` (video and the six reveal photos).

**Launch result over the section pill** (found in the review video at 55 s)
- At take-off the "PERFECT!" / "GOOD!" result pop (`LaunchUI`, centre 0.6, 0.1) sat on the flight section pill ("BREEZE VALLEY", `DynamicHUDController` Arrival, top centre), which pops at the same moment: 291 x 57 px overlap on PC. The result now sits at 0.27 of the height (0.2 still touched the pill by 3-11 px on phones, where the pop is drawn larger). The timing bar it used to clear is hidden once the launch resolves.
- Check (Play, `StudioDeviceSimulatorService`, pill and result text rectangles): vertical overlap 0 on all 7 screen shapes (PC 16:9, Mac 16:10, iPad 4:3, phones 16:9 / 19:9 / 20:9, ultrawide 21:9); the smallest gap is 8 px on the 20:9 phone.
- Re-recorded `starter`, `route` and `plot` in one session and recut the video with the same trims (128.3 s); the launch frame shows "PERFECT!" below the pill. Republished the review artifact as version `1796709165-fb15`.

## Settings labels one size on phones (2026-12-08)

- Change: `Sidebar.BuildSettings` measures the longest toggle label ("Reduced Motion") with `TextService:GetTextSize` and caps all four labels' `UITextSizeConstraint.MaxTextSize` at the size that fits it; refits when the label resizes and disconnects with the modal.
- Why: on phones the touch rows are taller, so TextScaled was height-free and shrank only the width-limited "Reduced Motion"; the four labels showed at three sizes.
- Check: compile_check 0 errors; Settings opened in Play on pc_16x9, phone_16x9 and phone_20x9: ui_probe overlaps 0, smallTargets 0, smallText 0, clipped 0, offscreen 0. Captures (qa/screens/*/Settings.png) show the four labels at one size on each device. Review site images pc_Settings and phone_Settings rebuilt.

## Regression pass after the night's fixes (2026-12-08, about 01:10)

- zfight_scan: 0 coplanar overlaps (5,226 faces).
- Play: all 9 client modules loaded; a tier-6 test flight reached 2,700 studs, section 6, 41 pickups, in 25.4 s.
- PerfStats: client avg 0.107 ms, p95 0.253 ms, max 0.459 ms per frame of script time; server avg 0, max 0.073 ms.
- ui_sweep (HUD) on all 7 device shapes: overlaps, small targets, small text, clipped, validate and offscreen all 0.
- screens_sweep: all 7 screens opened on all 7 device shapes (49 of 49), ui_probe counts all 0; captures and sheets in `qa/screens/`.
- Console: 0 error, warning or infinite-yield lines.

## Menus with a mid-game save (2026-12-08, about 01:30-02:00)

Every earlier screen sweep ran on a new save, so no screen had pets, badges or Index names in it. `tools/screens_mid.py` grants Tier 3 wings and 14 pets (Giant, Colossal, Golden and Rainbow among them) through the Studio-only `TestWing` / `TestPet` seams, then opens Pets, Index, Wings and Odds on each device shape into `qa/screens_mid/`.

Defects it found and the fixes:
- **Pets tiles cut "COLOSSAL" to "COLOS"** (PC and other wide layouts). The size pill was sized for "GIANT". `PetsScreen.paintTile` now widens the pill rightwards for Colossal (0.8 of the tile, same left edge). Readback: label 57 px of text in a 67 px box.
- **Index names cut on phones** ("Wind Bunny" drawn "Wind", "Cloud Puppy" "Cloud", "Golden Robin" "Golden"). The phone Index cells are about 50 px wide. `IndexScreen` already had a small-tile mode that drops names and lets the picture fill the cell, but it was never switched on; it now is on the compact (phone) layout.
- **The probe missed the cut word.** One long word breaks mid-word while its text bounds stay one line tall. `tools/gates/ui_probe.luau` now measures a single word at the label's minimum text size against its box. Tested on a throwaway label in Play: "COLOSSAL" in 42 px is flagged, "GIANT" in 42 px is not.
- **The probe counted tiles scrolled out of view as overlapping the buttons below the grid** (8 on phone Pets). Buttons are now compared by the part left after every `ClipsDescendants` ancestor.

Checks after the fixes, all with the stricter probe:
- Mid-game save: 4 screens on 7 device shapes, 28 of 28 opened, all counts 0 (`qa/screens_mid/report.json`).
- New save: 7 screens on 7 device shapes, 49 of 49, all counts 0. HUD `ui_sweep` on 7 shapes, all 0.
- PC capture with a pet selected shows the stats card (`qa/screens_mid/pc_16x9/Pets_card.png`).
- Review site: six mid-game menu photos added to "Menus on PC and phone" (101 images); republished as artifact version 1796711304-050e.

## Phone pet card with a selected pet (2026-12-08, about 02:20)

`tools/screens_mid.py` now also selects a pet (Studio-only `QAPetSelect` seam, Colossal Storm Dragon) and probes the stats card on every device shape; mouse clicks miss under device emulation, so the phone overlay card had never been probed.
- **"COLOSSAL 2.5x" lost "2.5x" on the phone card** (phone 16:9 and 19:9). The overlay badges are narrow. `PetsScreen` now writes only the size / variant word on the phone card; the Tags line beside the stars already carries the pet's total multiplier. The PC side card keeps the full text.
- **The probe counted the grid and bar buttons under the opaque phone card as overlapping the card's buttons** (8 to 10 per phone). The card is `Active` and drawn above them, so they cannot be seen or tapped. `ui_probe.luau` now drops buttons fully inside an opaque `Active` panel drawn above them (Sibling ZIndex order of the two branches). Tested on throwaway buttons in Play: two overlapping open buttons are still flagged, two overlapping buttons under an opaque cover are not.
- Check: mid-game save, 5 captures (4 screens and the selected card) on 7 device shapes, 35 of 35 with all counts 0. Review site: the phone card photo added (102 images).

## Pet card dialogs and Auto Delete in the sweep (2026-12-08, about 02:45)

`tools/screens_mid.py` now also opens Auto Delete and, per device shape, the delete confirm (Rainbow Pegasus, the longest rarity tag) and the pedestal slot picker (Sky Chick), through a new Studio-only `QAPetAction` seam in `PetsScreen` that presses a card button for the selected pet. Neither dialog acts until its own button is pressed.
- **"COMMON  x1.0" wrapped on the phone card** (beside the stars it had 0.2 of the card). The phone card now gives the rarity and multiplier one row across the left column and hides the stars; the rarity word and the card's rarity colour carry the same information. "LEGENDARY  x40.0" fits.
- **The probe counted the dialog backdrop as a button overlapping the screen's X.** `Kit.overlay`'s backdrop is a tap-outside-to-close button that bleeds 4% past the body. It is now marked `ModalBackdrop`; the probe treats it as a cover (buttons under it are hidden) and not as a tap target (the X drawn above it keeps its taps).
- Check: mid-game save, 5 screens and 3 card states on 7 device shapes, 56 of 56 with all counts 0. Captures in `qa/screens_mid/<device>/` (Pets_card, Pets_delete, Pets_slots, AutoDelete).

## Every tab, phone Odds names and the phone boost line (2026-12-08, about 03:00-03:30)

Sweeps opened each screen on its first tab only, and phone taps miss under device emulation. `UITheme.candyButton` now keeps each button's callback in `UITheme.QAActions` (Studio only, weak keys, nil on live servers) and `HUDController` presses one when the player attribute `QAPress` names its path. `tools/screens_mid.py` uses it to press every `Tab_*` button of Shop, Index, Pets and Odds on all 7 device shapes (178 probes a run). Final run after the fixes: 178 of 178 with all counts 0 (`qa/screens_mid/report.json`).
- **Phone Odds rows cut long names** ("Rainbow Pegasus" drawn "Rainbow", "Lightning Griffin" "Lightning", "Starlight Phoenix") and Section 6's "0.0647%". The stacked (phone) row now gives the name the whole top line; rarity and chance share the bottom line. PC rows are unchanged.
- **The phone event chip cut the personal boost** ("STARFALL BOOST +75% Luck  1:07"; a boost fired during the long sweep). On touch the boost line now keeps the first word of the name and of the bonus, like the surge line: "STARFALL +75%  1:23" (the luck icon says what it boosts). Checked with both lines live through Studio seams (`TestSessionSeconds` 700 fires the session boosts, a `TestReceipt` for the Server Sky Event product starts Solar Flare): phone 16:9 and 20:9 show both lines with probe counts 0, and the HUD sweep on all 7 shapes is 0 with both lines up.

## Reveal card and landing summary probed per device (2026-12-08, about 03:05)

The hatch reveal card and the landing summary had only been checked on PC. A Studio-only hold (`QA_RevealHold`) kept each on screen while `ui_probe` ran on each device shape: a Mythic Colossal Rainbow Starlight Phoenix reveal, and a three-pet landing with the Thunder Spire breakthrough.
- **"COLOSSAL 2.5x" cut to "COLOSSAL" on the phone reveal card.** Two tags got 0.3 of the card each. `RevealUI` now sizes tags as `min(0.44, 0.92 / count)`, so two tags get 0.44 each; one tag keeps 0.44.
- Check: reveal card on PC, iPad and three phone shapes, all probe counts 0 after the fix. Landing summary on PC, phone 16:9 and phone 20:9 at 1.5 to 12 s, all counts 0. The phone 16:9 capture sheet shows the last reveal, the Section Unlocked card, then the Rewards card (+Stardust, +Shards, the breakthrough, the new Index count, "Tap to continue") staying whole.

## In-flight HUD probed per device (2026-12-08, about 03:10)

Only the launch aim had been probed per device. A flight with a strong test wing (`TestWing` 3:4200, AutoTest "1:Perfect") crosses Sections 1-5, so the section banners, breakthrough banners and currency floats all show; `ui_probe` ran about every 2 s while Flying on PC, iPad, phone 16:9 and phone 20:9 (20 probes).
- **The top currency row's "+N" rose into the Roblox top bar on phone 16:9.** In flight the Dynamic HUD moves the currency cluster to the top of the safe area (Wing Power row top 8 px below it, rows 28 px), and the float started 0.15 rows above the row and rose 1.1 rows. `Currency` now limits the float's start and rise to the room above its row inside the ScreenGui; with room to spare (the hub, the Stardust row) the start and rise are unchanged, and with none it fades in place beside the number.
- Check: phone 16:9 and phone 20:9 flights rerun after the fix, 10 of 10 probes with all counts 0; PC and iPad 10 of 10 before it (no float there left the screen). A capture shows a Stardust "+25" whole beside the Wing Power row.

## Merge confirm in the sweep, phone Index rewards, merge button colour (2026-12-08, about 03:20-04:30)

`tools/screens_mid.py` now also opens the merge confirm on every device shape: three Lightning Griffins (the longest merge question, "Merge 3 Lightning Griffin into one GIANT?") are granted before Storm Dragon, because `TestPet` equips each grant in turn and an equipped pet cannot be merged.
- **The second Griffin was never granted.** Setting `TestPet` to the same value twice in a row fires no change. The sweep now blanks it in its own call before each grant (the server ignores a blank value). Before this the merge capture showed the card with "MERGE 2/3" and no dialog.
- **Phone Index: "Rewards:" ran into its value** ("Rewards:+1 Pedestal"; the two text boxes touched). The label box is now 0.04-0.32 of the row and the value 0.35-0.65, so there is a gap and "+1 Pedestal" stays on one line on phone 20:9 (a narrower value box wrapped it to two lines; seen in a capture and changed before committing).
- **The merge confirm's button was red**, the delete colour. `Kit.confirm` takes an optional button colour; the merge confirm uses purple, the colour of the card's MERGE button. Deletes keep red.
- Check: mid-game save on 7 device shapes, 185 of 185 probes with all counts 0 (`qa/screens_mid/report.json`; includes `Pets_merge` on each shape). After the colour change: merge confirm on PC and phone 20:9 with counts 0 and a purple MERGE in the capture.

## Probe tools kept (2026-12-08, about 05:00)

The reveal and flight probes used tonight are now `tools/reveal_probe.py` and `tools/flight_probe.py` (outputs in `qa/state_probes/`, not committed).
- Each Studio MCP call costs about 3.5 s here (a fresh `StudioMCP` per call, and its first studio list comes back empty for about 3 s; faster polling in `studio_live.py` was tried, gained nothing and was reverted). A probe loop therefore caught only one moment of a 12 s flight. `flight_probe.py` now flies once per probe and waits inside the client, in the probe's own call, for 0.5 / 3.5 / 6.5 / 9.5 s into the Flying state. It also waits for the test wing (tier 3) before the first launch.
- Check: phone 19:9, 4 flights, 4 probes all in flight with all counts 0; the 6.5 s capture shows both toasts ("found a LEGENDARY Cosmic Lion!", "BREAKTHROUGH! ZODIAC NEBULA") and the Wing Power "+16.5K" fading beside its row. `reveal_probe.py` on phone 20:9: 8 probes, all counts 0.
- All 7 device shapes with `flight_probe.py` (about 05:10): 28 probes, all inside the Flying state, all counts 0; console after the session: 0 errors, 0 warnings.
- On a phone the flight bar can read "OVERDRIVE READY!" with no button in flight. That is by design: Overdrive is switched on from the hub's lightning button before a launch (`HUDController`, server `ActivateOverdrive`).
- The P8 note about the Daily day-7 node once showing the letter "G": `Kit.petPicture` draws the letter only when `PetVisualController` is not loaded yet. That fits the client bootstrap race fixed after P9 (controllers that arrived late were never loaded); it has not been seen since.

## Client cost with a full server's pedestal pets (2026-12-08, about 05:15)

PerfStats had only been read with one player and an empty plot. A Play test set all 8 plots x 10 pedestals on the server to Colossal Mythic pets of 8 species (the attributes the client renders pedestal pets from); 70 pet models were built (the player's own plot resyncs to its real, empty pedestals). Read at the hub centre and beside a plot row, on this PC:
- No mutation: client script avg 0.19 ms, p95 0.36 ms; `PetVisualController` 0.10 ms. Pedestal posing is already capped at 16 pets a frame.
- All Rainbow: avg 0.35 ms, p95 0.49 ms; `PetVisualController` 0.26 ms. The Rainbow tint rewrote every part's colour of every Rainbow pet each frame, with no distance limit.
- **Fix:** `PetVisualController` now steps the Rainbow hue at 15 Hz. The hue takes 5 s per turn, so each step is about 1/75 of a turn. After it, all Rainbow: avg 0.23 ms, p95 0.47-0.49 ms; `PetVisualController` 0.14 ms. Base with no pets: avg 0.10 ms. All far inside the 2.0 ms client gate on this PC; a phone CPU is slower, which is why the larger share was worth removing.

## First-time tutorial walked per device; coach pill wraps on small phones (2026-12-08, about 05:25-05:50)

New `tools/ftue_probe.py` walks the tutorial from a new save on one device shape and probes the HUD at each coach step: walk to the pad, on the pad, first flight and pet, pet onto Pedestal 1 (Pets screen slot picker through the Studio-only seams; `QAPetSelect` now also takes "*" for the first pet), first wing upgrade, Overdrive full, Overdrive on. Every step was reached (FtueStep 0, 1, 3, 4, 5, 6) on phone 20:9, phone 16:9 and PC.
- **Phone 16:9 cut the coach pill "New wings! Go to the Wing Shop" to "...Go to the Wing".** The pill's width is capped by the gap between the touch sidebar and the luck chip. Measured on phone 16:9, the coach texts need 1.01x to 1.40x that room at the one-line size; one line scales down to fit, and 1.36x was cut at the minimum text size. `HUDController` now measures the text (`TextService`) and, past 1.2x the room, gives the pill two lines at the same size and moves the chips under it. Short texts ("Walk to the Launch Pad", "Put your pet on Pedestal 1") stay on one line.
- Check after the fix: 7 probes on each of phone 16:9, phone 20:9 and PC, all counts 0. Captures show two lines only for "New wings! Go to the Wing Shop" and "Tap ⚡ to activate Overdrive!" on phone 16:9, and one line everywhere on phone 20:9 and PC.

## Morning regression after the night's fixes (2026-12-08, 06:05-06:35)

Run after the last game change (the coach pill); every check on the current scripts in Studio.
- `compile_check`: 81 scripts, 0 errors. `gate0`: GATE0 PASS, 72 checks, 0 fails (includes tier 6 Perfect reaching 2,700 and no shop eggs). `zfight_scan`: n=0 over 5,226 faces.
- Client modules on Play start: all 9 controllers loaded.
- Full-route flight (`TestWing` 6:200000, AutoTest 1:Perfect): Done in 25.1 s, FinalS 2,700, Section 6, 43 pickups.
- PerfStats after that flight: client avg 0.095 ms, p95 0.248 ms, max 0.313 ms (gate 2.0 ms); server avg 0.001 ms, max 0.169 ms (gate < 5.0 ms).
- `ui_sweep` HUD on 7 device shapes: all counts 0. New-save menus (`qa/screens/report.json`): 49 of 49, all counts 0. Mid-game save (`qa/screens_mid/report.json`, 04:30 run): 185 of 185, all counts 0.
- State probes this night, all counts 0: reveal card and landing summary (PC, iPad, three phones), in-flight HUD (28 probes, 7 shapes), first-time tutorial (49 probes, 7 shapes, every step reached).
- 2-player soak: 3 consecutive PASS (82, 84, 87 s; 8 of 8 flights Ok each; 0 errors, 0 warnings, 0 shadow mismatches). Reports `qa/soak/run_0632_1.json`, `run_0634_2.json`, `run_0635_3.json`.
- Console over the regression Play session: 0 errors, 0 warnings, 0 infinite-yield lines.

## Review site republished (2026-12-08, about 06:40)

`qa/review/site/` rebuilt from the night's captures (105 images): new shots of the merge confirm on a phone and the tutorial's pedestal and wing-upgrade coach steps on phone 16:9; menus re-shot after the Index and merge-colour fixes. Published to the private "Constellation V1 Review" artifact as version `1796729840-135e` (still owner-only).

## Menu open/close leak check (2026-12-08, about 06:50)

New `tools/leak_probe.py` opens and closes each menu through the Studio-only `QAOpenScreen` seam (one warm-up open each, then 10 cycles per menu, 70 in all) and compares client counts before and after each menu.
- Every open was confirmed (`UIModalOpen` true): 10 of 10 for Shop, Wings, Index, Pets, Daily, Settings and Odds.
- PlayerGui descendants 1,077 before and after every menu; workspace 4,261; camera 6; Lighting children 7 (the modal blur is removed on close). Luau heap 655 KB at the start and at the end.
- The engine's Instances memory tag moved by -0.1 to +0.9 MB per menu (+0.8 MB over all 70 cycles) with no instance-count change. Two runs (8 and 10 cycles) gave the same counts. Report `qa/state_probes/leak.json`.
- Repeated flights (`python tools/leak_probe.py flights 6`, about 07:05): one warm-up flight, then 6 AutoTest flights (1:Perfect) from a new save, each back in the hub in 14-17 s with one new pet (PetCount 1 to 7). After every return: client workspace 4,591, PlayerGui 1,076, camera 6, Lighting 6; server workspace 5,303; Instances memory tag 134.4-134.6 MB. The Luau heap cycled between 665 and 1,030 KB with no upward trend. Report `qa/state_probes/leak_flights.json`.

## Remote fuzz re-run after the Day 2 server changes (2026-12-08, about 07:10)

`fuzz_remotes` had last run on Day 1 (08:37), before Day 2 changed `HubServer`, `FlightServer`, `PetGachaServer` and `RemoteValidator`. Its 25-action list matches `Remotes.HubActions` exactly (the `BuyEgg` action left with the eggs). Run in Play from a new save, after one AutoTest flight (RunsCompleted 1, PetCount 1):
- 1,808 hostile calls (26 fewer than Day 1: `BuyEgg` x 26 bad payloads), 0 client send errors.
- Before and after: Stardust 823, WingPower 55, PetCount 1, WingTier 1, PityCounter 0, RunsCompleted 1, BestZone 2. No gain on any key (Overdrive charge rises with time, as designed). Player still in game; ShadowScore 1,806 (rejects counted, as designed).
- Console: 14 lines, none an error. The only warnings are the expected Studio DataStore notice, one logged `LaunchRequest` reject and two engine notices that the 200,000-character telemetry payload was dropped as too large.

## Pets screen with a full bag; sound gate re-run (2026-12-08, about 07:00-07:30)

- `check_sound_lengths.py` re-run: 38 of 38 OK, 0 too long, 0 failed (exit 0).
- New `tools/fullbag_probe.py` fills the bag to its 50-pet cap through the Studio-only `TestPet` seam (all 24 species, Normal / Giant / Colossal, Golden / Rainbow / Cosmic), opens the Pets screen and records the client Heartbeat frame times. Opening with an empty bag: no frame over 19 ms. Opening with 50 pets: one 77-90 ms frame, then normal frames. The whole grid of 50 tiles (about 25 instances each) was built in that one frame; the pictures were already paced at 10 a frame.
- **Fix:** `PetsScreen` builds at most 8 new tiles a frame and finishes the rest on the next frames (top rows first). After it: worst frame 21.9-24.9 ms on the PC and phone 20:9 shapes; all 50 tiles and pictures drawn 0.13 s after the open. UI probe on both: all counts 0. Client script time avg 0.13 ms, max 0.63 ms.
- **The empty inspector card was the Common grey fill.** With no pet selected (every PC/tablet open until a tap), the card beside the grid was a flat light-grey box, the look P8 asked to replace. It now uses the panel navy until a pet is picked; a picked pet still sets its rarity fill.
- Menus from a new save re-run after both changes (`qa/screens/report.json`): 49 of 49 opened on all 7 device shapes, all counts 0.
- Every menu's open, with the full bag, after the fix (Heartbeat worst frame over 1.2 s, two opens each): Shop 18, Wings 18-19, Index 18, Pets 24, Daily 18-19, Settings 18, Odds 20-22 ms. Idle frames are 16.6 ms.
- Mid-game save after the Pets change (16 pets, Tier 3 wings): the five mid-game screens on all 7 device shapes, 35 of 35 opened, all counts 0 (`qa/screens_mid/report.json`). Then the Pets card, its delete / pedestal / merge dialogs and the three Pets tabs on all 7 shapes: 49 probes, all counts 0 (`qa/screens_mid/report_pets.json`). The full 185-probe mid-game run (about 100 minutes) was stopped after its first device's Shop tabs so it would not run past 09:00; the Shop, Index and Odds tabs had no code change since its 04:30 run, which was all 0.
- Review site rebuilt (106 images, new: the full-bag Pets screen on PC; the Pets and menu captures re-shot) and republished as version `1796736067-829c` (still owner-only).
- Final 2-player soak after the Pets change (about 08:25): PASS, 85 s, 8 of 8 flights Ok, 0 errors, 0 warnings, ShadowScore 0 / 0, server max 0.11 ms. Report `qa/soak/run_0822_1.json`.
- Final Edit-mode gates (about 08:27): `gate0` GATE0 PASS, 0 fails; `zfight_scan` n=0 over 5,226 faces; `compile_check` 81 scripts, 0 errors. Place saved to the TeamCreate cloud copy (version 78); the local `Constellation.rbxl` is not the open document and keeps its 2026-12-07 15:09 time.
- Final `ui_sweep` HUD on 7 device shapes (about 08:30): all counts 0; console over that Play session: no error or warning lines.
- The Odds screen rebuilds its rows every 5 s while open. Held open for 16 s (three refreshes): 961 Heartbeat frames, worst 22 ms, none over 25 ms.
- Idle in the hub for 2 minutes from a new save (about 08:35), sampled every 30 s: client workspace 4,261, PlayerGui 1,077, camera 6, Lighting 6, server workspace 5,303; no change at any sample.
- Two more 2-player soaks after it (about 08:35): both PASS (83 s and 85 s), 8 of 8 flights Ok each, 0 errors, 0 warnings, ShadowScore 0 / 0. Three consecutive PASS after the Pets change. Reports `qa/soak/run_0834_1.json`, `qa/soak/run_0835_2.json`.
- Full-bag Pets open on three more shapes (about 08:40): iPad 4:3 worst frame 26 ms, phone 16:9 25.4 ms, ultrawide 21:9 24.6 ms; 50 of 50 tiles drawn in 0.13-0.15 s; UI probe all counts 0 on each.
- Menu open/close leak check repeated under phone 16:9 emulation (about 08:45, 6 cycles per menu, every open confirmed): PlayerGui 1,090 (the touch HUD) before and after every menu, workspace 4,261, camera 6, Lighting 7, Luau heap 655 KB at start and end.

## Smaller hub HUD toward Tap Simulator REBORN (2026-12-08, after the overnight run)

The user found the hub HUD and its icons too big for the edges of the view. Tap Simulator REBORN frames (allthings.how guide stills, plus `REF-179`) show a few compact nav buttons at mid-left, plateless currency at the bottom-left, a slim translucent goal pill at the top and small chips on the right.
- **Sidebar:** desktop tiles 0.1 -> 0.066 of the screen height (110 -> 71 px at 1080p), smaller gaps and padding; touch tiles 0.075 -> 0.075 x the touch multiplier (unchanged; 0.07 measured 43 px on the 20:9 phone, under the 44 px floor).
- **Right column:** Luck pill 0.26 x 0.078 -> 0.15 x 0.046 on desktop and from a solid magenta plate to a see-through navy chip; Overdrive 0.095 -> 0.062; VIEW ODDS 0.15 x 0.05 -> 0.1 x 0.036; Rested card 0.29 x 0.092 -> 0.22 x 0.07. Touch keeps every button at or above the 44 px floor. The hidden Rested card no longer widens the column's box.
- **Currency rows** 0.062 -> 0.05 tall. **Coach pill** 0.058 -> 0.048 tall and 30 % see-through.
- Share of the screen covered by the HUD boxes (sidebar + right column + currency), mid-game save, measured in Play (`tools/hud_shots.py`, `qa/hud_before` vs `qa/hud_after`): PC 16:9 11.5 % -> 5.3 %, Mac 16:10 12.5 % -> 5.7 %, iPad 11.1 % -> 8.0 %, phone 16:9 27.7 % -> 20.3 %, phone 19.5:9 23.2 % -> 17.0 %, phone 20:9 26.2 % -> 19.2 %, ultrawide 8.6 % -> 4.0 %. Before/after sheet: `qa/hud_after/before_after.png`.
- Checks: UI probe all counts 0 on all 7 shapes for the mid-game HUD and the new-save HUD (`ui_sweep`); in-flight probe on PC 16:9 and phone 20:9 at 0.5 / 3.5 / 6.5 / 9.5 s all 0; `compile_check` 81 scripts, 0 errors; no console errors.
- **No drop-down menu added.** With 71 px tiles the six buttons cover 2 % of a 1080p screen, and Tap Simulator REBORN keeps its nav buttons in view too. A drop-down would hide the Daily and Index "!" badges behind an extra tap. On phones the tiles already sit at the 44 px touch floor, so a phone-only fold-out for Index / Daily / More is the one option left if phones still feel crowded.
