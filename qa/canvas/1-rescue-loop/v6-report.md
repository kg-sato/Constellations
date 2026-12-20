# v6 report: the storm-cloud after-fall sequence (2026-12-20)

Status: built, checked in Studio on PC 16:9 and phone 20:9, committed locally (not pushed). The owner still has to
watch the v6 sheets and play a landing; sound and feel are not verified by a person.

## What was built

The after-fall sequence now follows the owner-approved v3 storyboards (`qa/canvas/10-motion-storyboards/v3-01` to
`v3-11`, beat sheet `v3-index.md`). The jars are gone. The story in order:

1. **Flying (v3-01).** The stamina runs out, the wings sputter and give one weak beat (FlightClient's stall now plays
   StaminaSputter and a weak WingFlap, no storm yet). Three wild sky pets (one per rescue slot) swoop in beside the
   player, who waves. Thunder; everyone looks back. Caption "Wild sky pets!".
2. **The storm steals the pets (v3-02).** Aeolus rises out of his slab-purple storm, breathes in, the three pets are
   dragged toward him and swallowed by three little storm clouds (each crackles once in its pet's real rarity colour).
   The player chases them. Caption "The storm stole 3 pets!".
3. **Knocked down (v3-03).** Aeolus puffs and blows; the player tumbles, the clouds fall alongside, the grab at the top
   cloud misses and it zaps. Caption "The wind knocks you down!".
4. **The clouds land (v3-04).** Crash into the pile; the three clouds thud down one by one round the player, who sits
   up dazed and listens. Caption "The storm clouds fell too!".
5. **The clue (v3-05).** The player kneels by the clouds; each flares its real rarity colour (honest: faint at rest,
   full under the hover), the top one hovers. Caption "Lightning colour shows how rare!".
6. **The pick (v3-06).** Up on their feet; caption "Save one before the wind takes them!" (or "Save two ..." /
   "All 3 are yours! Free one first!"). Tap picks, a double tap clears at once; the fuse is the clouds straining in the
   coming wind. The other clouds drift back and out of the player's line.
7. **The clear (v3-07a/b/c).** The player walks to the cloud and swipes it away (wind-up, swipe, follow-through, feet
   planted), one swipe per hit; caption "Swipe the storm away!". Common pops on the first swipe, Epic needs two and a
   held push, Legendary fakes out once during the reveal only (the cloud swells and climbs, the player shields and
   steps back, it settles, one more swipe) and always ends on its true rarity. Name, rarity, odds and size follow.
8. **The wind takes the rest (v3-08).** The freed pet steps to the player's right, both other clouds lift away in
   frame on the left; caption "The wind takes the other 2!"; CALL THEM BACK! (R$19, never on the tutorial landing)
   sits beside the clouds and docks to the CALL BACK pill for the server's window; a call-back pops them and the pets
   fly to the player.
9. **Greeting (v3-09).** The hug, "You saved a pet!", money, distance, NEW BEST.
10. **Tailwind home (v3-10).** Crouch, launch, the wind wipe (whole at 1.1 s, home at 1.6 s), the hub.
11. **Repeat landings (v3-11).** From the fourth landing on, everything except the pick can be skipped; the whisk and
    its SAVE ALL / CALL BACK offer always play; captions always show.

The weak frames named in `v3-report.md` were reworked: the tumble is a wider shot with the player whole, the grab is
filmed from 22 studs so the body no longer fills the frame, the swipe poses lower the hips (RootDrop) so both feet
stay planted where v5's jar grip floated, the whisk camera is above the flowers, and the greeting keeps the tallest
pet's head at least 10 % of the frame below the top edge.

## Assets

| Asset | ID | Notes |
| --- | --- | --- |
| StormCloud (model) | 111206932829329 | tools/art/storm_cloud.py, installed in ReplicatedStorage.Assets.Cutscene.StormCloud (16 parts, 3.6 x 2.3 x 2.2) |
| Aeolus (model, recoloured) | 134485026807146 | tools/art/aeolus.py, installed in ReplicatedStorage.Assets.Cutscene.Aeolus (22 parts, 56.1 x 39.5 x 25.8) |
| CloudCrackle (sound) | 96749487900186 | tools/sfx_synth.py; AudioConfig.CloudCrackle, pitched 1.0 / 1.2 / 1.4 by tier |

All three are logged in `assets/uploads.json` (commit 977b37e). The old WindJar asset was left alone, as asked.

## Checks

### Gates

- `python tools/ship.py` (sync, tables, gate0, compile, Play smoke) after every change: first with all 12 scripts,
  then after each WakeReveal and StormClouds edit. Every run: sync ok, tables ok, gate0 PASS (0 failed rows; the
  rescue rows read "30 s after the 12.8 s scene" and "the cloud's honest lightning"), compile 118 scripts with 0
  errors, smoke ok (44 s).
- `python tools/luau_blocks.py`: 0 problems after every edit.

### Beat timings against the boards

`tools/save_shots.py beats` filmed one Play session per device. The storm beats come from the new save's real
tutorial flight (FlightClient's own stall), the rest from the full, fake-out, timeout, repeat and Reduced Motion runs.

| Device | Beats measured | Outside 0.05 s | Worst | File |
| --- | --- | --- | --- | --- |
| PC 16:9 (1914 x 752) | 152 | 0 | 0.04 s (timeout run) | `qa/save_beats/v6-beat-timing-pc_16x9.json` |
| Phone 20:9 (685 x 338) | 152 | 0 | 0.04 s (timeout run) | `qa/save_beats/v6-beat-timing-phone_20x9.json` |

Per run (worst, PC / phone): first 19 beats 0.01 / 0.03 s, full 43 beats 0.02 / 0.02 s, fake 36 beats 0.02 / 0.02 s,
timeout 28 beats 0.04 / 0.04 s, repeat 7 beats 0.02 / 0.02 s, calm 19 beats 0.02 / 0.03 s.

### UI

- UIValidate on RescueUI: 0 problems at the pick, the facts, CALL THEM BACK, the greeting, the Legendary fake-out and
  the Reduced Motion facts and greeting, on both devices.
- `tools/gates/ui_probe.luau` (inside save_shots): RescueUI the only rescue gui, 0 hits at every probe point, both
  devices.
- One caption holder on screen at the pick on every probed landing (5 landings over the path probes).

### Play paths (real flights, the server's own offers and results)

The results below are the server's PetDropReveal Result messages, read by a client hook, and for the last two rows
also the server's own `PetGachaServer.Resolved` signal (a Script added to ServerScriptService for that Play session
only). PetCount is the player's pet count before and after.

| Path | Run | Result | PetCount | Source |
| --- | --- | --- | --- | --- |
| Tutorial landing (the new save's intro flight), double tap on cloud 1 | paths-4 | Pick:1 (client and server agree); no CALL THEM BACK | 0 -> 1 | `v6-rescue-paths-4.json` |
| Full landing (Epic) with CALL THEM BACK bought in the whisk | save_shots full | call-back plays, both pets back, "after the catch: revealPets=3 hiddenPets=0 hiddenBody=0" | n/a | `save_beats_run_*.log` |
| Common, Epic, Legendary fake-out | save_shots full / fake | sheets 07a, 07b, 07c; the fake-out ends on its true Legendary | n/a | sheets |
| Timeout (no pick) | save_shots timeout; paths-2 L1 | the top cloud clears by itself ("no pick sent, cleared: true"); server Timeout:1 | 0 -> 1 | log, `v6-rescue-paths-2.json` |
| Repeat landing | save_shots repeat | skips to the pick; the whisk and its offer still play; captions show ("repeat ok") | n/a | log |
| Save All bought during the pick | paths-2 L2 | SaveAll:3; the scene plays the catch | 1 -> 4 | `v6-rescue-paths-2.json` |
| Pick, then CALL THEM BACK bought within 20 s | paths-1 L2 | Pick:1 then CallBack:2 | 1 -> 4 | `v6-rescue-paths.json` |
| Save All 3 bought after the 20 s window | paths-1 L3/L4 | no call-back; banked, the next landing saves all three (Pick:3) | 5 -> 8 on the next landing | `v6-rescue-paths.json` |
| Respawn during the pick | paths-2 L3 | Skip:1; the scene is torn down (no clouds, no set, no tint, camera Custom, no caption), state Hub | 4 -> 5 | `v6-rescue-paths-2.json` |
| Leave (kick) during the pick | paths-3 L2 | server Resolved "Leave:1" before the profile's release (Studio output: QA_RESOLVED Leave:1, then QA_RELEASING) | saved into the released profile | `v6-rescue-paths-3.json` |
| Reduced Motion | save_shots calm | facts and greeting OK, UIValidate 0 | n/a | log |

Notes on the path runs: the probes are scratch scripts (`rescue_paths.py`, `rescue_paths3.py`, not committed). In the
first three runs the tutorial's tap came after the 30 s fuse, because each MCP round trip took about 5 s while the
scene rendered, so those runs show the server's Timeout:1 instead; run 4 sent the tap first and got Pick:1. In run 1
the AutoTest flight picked by itself 2.5 s into the pick, which is why its rows read Pick:1 before the purchases.

### Errors

- Client: none in the final PC and phone capture sessions and in path runs 1 to 3 (run 4 did not read the log).
- Server: only `DataStoreService: StudioAccessToApisNotAllowed` (expected in Studio) and, during AutoTest flights,
  `[RemoteValidator] ... PickupClaim rejected: OffPath (ShadowScore 1)`, a flight pickup check outside the rescue
  code.

### Z-fighting

At the tutorial pick, with the crash set and its three storm clouds in place: `ZFIGHT n=0` (168 Block faces checked
within 70 studs of the set; 142 mesh parts not face-checked; clouds present).

## The sheets against the boards (one look, concrete defects)

Sheets: `v6-01` to `v6-11` in this folder, PC and `-phone_20x9`.

- 04 sit-up: the nearest clouds sit on the bottom edge of the frame and are cut off for about 0.7 s (the board has
  them whole round the player). The listen shot after it is fine.
- 07c Legendary: the gold pillar and rays fill most of the frame for a quarter to half a second at the pop, so the
  pet's arrival is hidden until they fade.
- 08 whisk: the freed pet's step to the player's right starts with a small hop; a tall flyer (the Golden Robin) has
  its head at the top edge for about 0.3 s. Both departing clouds now stay in frame (in the first v6 run one hung
  behind the player and the robin stood in front of the player; fixed).
- 01 / 02: the wild pets and Aeolus read clearly; the looms shot keeps the player's wings across the bottom third of
  the frame.
- 07b / 07c swipes: the near wing covers the left fifth of the frame during the wind-ups (both devices).
- 07c facts (phone 20:9): the rarity chip reads "LEGENDA"; LEGENDARY does not fit the chip at that size. The v5 phone
  sheet shows the same cut, so it predates v6 (RescueUI.Fact's Tier pill, aspect 4.4); UIValidate does not catch it.
- Once, on the PC tutorial capture, two caption ribbons with the pick text were on screen together for a moment
  (save_shots read both); it did not happen in the phone capture or in any of the path runs (one holder each time).
  Cause not found.

## Flags for the owner

- **`PetsConfig.Rescue.Seconds` is now 43 (was 39).** The server's fuse has to outlast the 12.8 s scene plus the 30 s
  pick; the v5 jar scene was 8.7 s. gate0's rescue row now checks `Seconds >= 42.8`.
- `tools/save_shots.py` now places each clip by all of the scene's hard cuts at once (it scores every offset by how
  many marks land on a cut within 0.08 s). The old pair of anchor marks matched the wrong cuts and put the sheets
  1.7 s (storm) and 3.1 s (after the pick) late.
- The storm clouds' folder in the workspace is named `RescueStormClouds`, because the flight corridor already has a
  `SkyCorridor.StormClouds` folder.

## Files changed

New:
- `src/client/Pets/StormClouds.luau`: the three storm clouds (WindJars' pick logic kept: Awake, hover, tap, double
  tap within 0.38 s, ForceHover, Pressure, SetPicked, Hop) plus Air, Form, Bounce, Settle, Show (the honest rarity
  crackle: faint at rest, full under the hover), Strain, Lift, Dent, Pop, Spout, Swipes and the swipe input.

Deleted: `src/client/Pets/WindJars.luau`, `src/client/Pets/RescueCages.luau` (and their ModuleScripts in Studio's
StarterPlayerScripts.Pets; nothing else names them).

Changed:
- `src/client/Pets/WakeReveal.luau`: rebuilt on the v3 beat sheet: the new first phase with the wild pets, the
  storm (looms, suck, swallow, chase), puff, blow, fall and the grab, the crash with the clouds landing, the clue, the
  pick, the swipe clear with its Common / Epic / Legendary fake-out plans, the whisk-away, the greeting and the
  tailwind; one caption per beat on every landing; the skip rules (after the first 3 landings everything but the pick
  skips; the whisk and its offer always play; a tap during the clear only skips after the pop). The jar poses, jar
  camera and jar sounds are gone.
- `src/client/PetVisualController.luau`: SetRevealAir (a walking reveal pet up in the air) and RemoveRevealPet (one
  reveal pet gone before the rest, used when the storm swallows a wild pet).
- `src/client/Pets/CutsceneArt.luau`: the StormCloud loader and stand-in; the WindJar loader removed; Aeolus' colours.
- `src/client/Pets/WakeSets.luau`: the crash site's three cloud spots, the pick camera.
- `src/client/UI/RescueUI.luau`: Caption (the slab-purple ribbon, top centre); the PICK ONE JAR title and the
  UNCORK button removed.
- `src/client/Flight/BodyPose.luau`: sputter, shield, reachOut, swipe wind-up / swipe / follow-through, the fake-out
  step back and the other v3 poses; the jar poses removed.
- `src/client/FlightClient.luau` (my hunk only): the stall plays StaminaSputter and a weak WingFlap; the storm comes
  with the thunder inside the scene.
- `src/client/CutsceneClient.luau` (my hunk only): the QARescueTap comment ("swipe" and "skip").
- `src/shared/AudioConfig.luau`: CloudCrackle added; JarRattle, CorkPop and CorkSqueak removed.
- `src/shared/Config/PetsConfig.luau`: Rescue.Seconds 39 -> 43; comments.
- `src/server/Systems/PetGachaServer.luau`: comments only (storm cloud, lightning and glow, black shape). MaskOffer,
  the slot tiers, ChooseRescue, the fallback and the Landings count are unchanged.
- `tools/gates/gate0.luau` (my rows only): the rescue row reads "30 s after the 12.8 s scene" and RC.Seconds >= 42.8;
  "the cloud's honest lightning".
- `docs/CONTRACTS.md`: the Rescue constants, the Tier note, the module list (Pets/StormClouds) and the rescue client
  paragraph rewritten for clouds, swipes, captions and the QA taps.
- `tools/save_shots.py`: v6 (clouds, the v3 beat plans, the v6 sheet names, the swipe tap); the clips are placed by
  every hard cut of the scene at once.

Captures: the `v6-*` sheets and their canvas cards in this folder (PC and phone), `qa/save_beats/v6-beat-timing-*.json`,
`qa/save_beats/v6-rescue-paths*.json`, this report and the STATUS line.

## Commits (local, not pushed)

- 977b37e: art (StormCloud, the recoloured Aeolus, CloudCrackle, the upload log).
- b637f44: code (the scene, StormClouds, the removals, the config, gate0, CONTRACTS, save_shots).
- The commit that adds this report: the v6 sheets and cards, the beat timings, the path results and the STATUS line.

The Studio place was saved after the last sync: `python tools/ship.py <the 12 scripts> --no-smoke --save` (sync,
tables, gate0, compile all ok; TeamCreate version 520).
