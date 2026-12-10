# Day 5 build log (2026-12-10)

Owner's request for the day:

> yes, update the public page too. Next i want you to remake the UI to look better (think Tapping Simulator Reborn). The Base layout is good but there are some parts that need improvement. This includes HUD's, Screens, Animations, ETC. I also want the pets animation to swoop in, the Area the rings / borders are to be expanded (The outer background is fine just widen the playing part). The Lobby Assets need to be improved aswell. The wing Models could be a little more sharpened.

And during the work: "can you fix the issue where it makes my personal screen tab to studio whenever you use it?"

Fixed limits from Day 4 still hold: pay per run, wing costs and pet odds unchanged (gate0), Scale-only UI, the server in charge of currency, pickups, rolls and saves.

## 0. Public review page

The owner said yes, so the Day 4 site went to the public "Constellation V1 Review" page (version `1796888522-c497`, 123 files, replace mode: the stale Day 3 pictures left the page). The page was checked for personal details first (none).

## 1. UI: the toy pass

**Reference:** Tap Simulator REBORN. The owner's own shots (`References/F_UI_Icons_Thumbs/REF-176`, `REF-179`, `REF-183`, `REF-185`, `B_Hub_Wings_Props/REF-026`) plus six frames from a public guide (allthings.how, video `wwywH0lpZDk`; viewed in the browser, nothing downloaded). What that UI does and ours did not: every button is a raised key with a darker lip, text and panels sit on drop shadows, panels look like a tilted stack, and things land with a bounce.

**Decision: keep every layout, change the shared builders.** The owner said the base layout is good, and the 84 swept UI states only stay clean if positions do not move. So the pass lives in `UITheme`, `UIMotion`, `ScreenManager` and a few call sites:

- **Buttons are raised keys.** `UITheme.candySeq` ends a button's gradient in a hard darker band (the bottom 16%), so every candy button, tab, close X and sidebar tile has a lip. It costs nothing: the old soft bevel frame (3 instances per button) is gone. Labels sit in the middle of the face (`LABEL_Y` 0.44).
- **A press sinks.** `UIMotion.pressFx` slides the gradient down 13% on press, so the face drops into the lip, with a smaller squash (0.94 instead of 0.92).
- **Brighter faces.** Lime, Gold, Sky, Red, Purple, Orange and Pink got lighter, warmer tops. Outlines are deep navy (`Ink` #0A0F24) instead of flat black.
- **Panels have thickness.** `UITheme.panel` ends in a dark band along its bottom edge. Every modal gets a darker slab behind it, turned 1.6 degrees and dropped a little, so it reads as a tilted stack. The panel itself stays straight, because a rotated frame cannot clip its scrolling lists.
- **Titles are stickers.** The modal title is bigger (0.15 of the panel instead of 0.13), white into cyan, with a drop shadow (`UITheme.shadowText`: a dark copy behind the label that follows its text, place and fade).
- **A modal lands in beats.** The panel pops as before, the slab swings in behind it from 6 degrees, and the red X (now tilted 7 degrees) wobbles into place 0.16 s later (`UIMotion.wiggle`).
- **One highlight.** `UITheme.shine` sweeps a white highlight across the LAUNCH button every 2.2 s. It is one looping tween on a gradient offset, so no script runs per frame, and Reduced Motion turns it off. Only the button that starts a run has it, so it still means something.
- **HUD touches.** A currency icon bounces on every gain; the sidebar buttons pop back in one after another when the hub HUD returns after a run; toasts are raised pills with a lip; bar fills (`progressBar`) have a lighter band along the top so they read as glossy tubes.
- **Reveal card.** The card's rim and the pet's name take the rarity colour (the name fades from white into it and has a drop shadow), and the NEW! tag wobbles after it pops.
- **Pets screen empty states.** A big paw stands over "No pets yet" and "Tap a pet to see its stats", so an empty bag does not look unfinished.
- **A screen's contents settle.** After the panel lands, its top-level pieces (tabs, lists, cards) grow from 88% to full size one after another, 0.03 s apart. Labels are left alone, and so is any piece the screen itself re-sized while opening.
- **Settings.** Each switch sits on its own navy card, and a switch that is on has a dark green track, so on and off differ by more than the knob's place.
- **Run summary.** The two reward lines sit on their own chips, so the numbers read as rows and not as loose text on the card.

**Not changed on purpose:** HUD sizes (the owner asked for the compact HUD on 2026-12-08), the dark navy chrome (the owner's Day 2 brief asked for it and the reference uses it), and screen layouts.

## 2. Pets swoop in

**Reading of the request:** in the reveal, pets should fly in instead of appearing. Before, a comet streak flew in and the pet popped out of it in place (scale 0.05 to 1 in 0.42 s).

- **Escort pets** (every pet but the rarest) now enter flying: each starts just outside a bottom corner of the frame near the lens, swings out over its place beside the falling rider and drops into it (0.62 s, fast at first and braking), nose along the path, banked up to 40 degrees, growing from a third of its size, with a ribbon in its rarity colour. The card and the sound still come 0.3 s in, so the 0.55 s the server allows per extra pet is unchanged. The arrival ring now pops when the pet arrives and takes half the rarity colour.
- **The rarest pet** swoops in for the catch: in from far off one edge of the frame, a wide sweep past the lens (it is big on screen for a moment), then under the rider and up under the feet (0.9 s at an even pace). The fall slows to 30% while it flies, so the catch lands where the swoop ends. Before, a comet took 0.35 s; the catch is 0.55 s later now.
- **Why from the frame edges:** the first version started far away behind the rider (and the rarest pet from the guardian star's place). In the clips the pet was a dot behind a white streak, or hidden under the rider's wings until the flash. Starting at the frame edge and passing the lens keeps the pet itself in view for the whole flight.
- **Server timer:** `PetsConfig.RevealSeconds` rose by 0.4 s per rarity so the summary keeps its time after the longer catch. Odds, sizes and pay are untouched.
- Reduced Motion or a skipped reveal keep the old in-place arrival.

## 3. A wider flight window

**Reading of the request:** rings sat within 36 studs of the centre line in a 130-stud window, and the frames, side props and walls stood right at its edge, so the flight felt like a narrow lane. The far scenery (sky, giant landmarks) was fine.

- **Window:** `CorridorMath` 130 x 70 studs became 200 x 84. Every gate, framing beat, side prop and storm cloud is placed from these two numbers, so the borders moved out with it.
- **Rings and pickups** spread 1.54 times wider (rings up to 55 studs off the line instead of 36, pickups up to 47).
- **Kept as easy as before:** sideways steering is 1.33 times faster (0.6 x speed, 46 to 146 studs/s), the ring walk's steps grew the same 1.33 times, and ring and pickup hit radii grew 1.2 times (12 and 8.5 studs). So a ring is as reachable from the last one as before, and the faster sideways motion does not make it harder to hit.
- **Server:** `FlightServer.STEER_MAX` follows the new steering cap (146), so the pickup claim check allows the same lag as before.
- **Scenery:** the section walls stand 40 studs further out and are 1.2 times bigger, and the valley floor is 25 lower and 1.2 times bigger, so they fill about the same share of the view. The launch torii keeps its Day 4 width, because it stands on the 220-wide hub floor.
- **Pay per run is config, not width:** per-stud rates, pickup amounts and counts are unchanged, and gate0 checks them.

## 4. Lobby models

**Problem:** the stations and plot furniture were a few primitives (plain pillars, blank boards, cylinder posts, ball lamps, cube bushes). The world part count was 2,432 of 2,500, so more detail had to come as meshes.

Two workers built 15 stud-blocky props in headless Blender (`tools/art/hub_stations.py`, `tools/art/hub_decor.py`; sheets in `qa/hub_props/`), installed by `tools/hub_props_swap.py` into `ReplicatedStorage.Assets.Props`:

| Prop | What it is | Triangles |
|---|---|---|
| HubWingShop | arch with a winged crest, striped awning, shelves of feather bundles, three display plinths, lanterns, bunting, crates | 4,036 |
| HubShrine | four fluted pillars, tiered teal roof with a socket for the crystal spire, training dais with a rune ring, tablets, braziers, banners | 3,644 |
| HubChest | ornate chest with the lid ajar on a two-step dais, gem lock, coins | 1,760 |
| PadPylon | a feather blade on a stud foot with one glow strip (the launch pad tints it with power) | 332 |
| StarStatue | winged gold star on a stud plinth | 680 |
| HubPedestal | octagonal stud pedestal with gold bands and a gem plate (80 copies) | 174 |
| PlotFence | one U-shaped fence per plot: 13 posts with gold caps, rails and pickets in the plot colour | 1,580 |
| PlotBanner | the plot owner's sign: framed board under a stepped roof, face panel in the plot colour | 376 |
| LampPost, RimPost, Hedge, Planter, Bench, FlagPole, Crates | runway lanterns, island rim posts and lobby dressing | 146 to 322 |

- **Almost no collider parts.** The swap tool sets each main mesh's collision fidelity in Edit (precise for the stations, chest, statues and pylons; a box for small props), and the builder turns collision on. Only the plot fence gets three invisible walls, because a box round a U would close the plot.
- **Tint objects** carry no stud texture: a texture hides `MeshPart.Color`, which is how a plot's colour gets onto its fence rails and sign.
- **Real wings in the shop.** The shop's three plinths show the next three wing tiers the player can buy, as real wing models at 0.36 size. They are client-only (`Flight/HubAmbience`), so they cost no server parts, and they change when the player's wing tier changes.
- **Dressing** (mirrored pairs, clear of the walkways): planters between the runway lamps, benches beside the plaza and station walkways, pennants at the pad approach and behind the plaza, crates beside the Daily Chest, two star statues before the pad.
- Every old primitive stays in the builder as the fallback when a prop is not installed.

**Three follow-ups after the first install:**

- **One stud size.** The decor props first carried the pets' small studs (0.42 apart), less than half the size of the studs on the shop beside them. They were rebuilt with full-size studs, one stud apart (`hub_decor.py` sets the pitch; all ten pass their checks again).
- **The shop's back.** The plots behind the Wing Shop faced a blank white wall. It now carries a spread-wing emblem, corner pilasters, the base band and cornice, and two lanterns (4,900 of 5,000 triangles).
- **The chest.** A player dropped onto the chest stood on its lid, but one walking at it reached its centre: the chest's own collision mesh does not stop a walker. Two invisible blocks (the dais and the chest body) do. With the fence walls they are the only collider parts the lobby props needed.

## 5. Sharper wings

A worker changed `tools/art/voxel_wings.py` (sheets in `qa/wings_v5/`, with `before_after.jpg`). Every feather, shard, plate and rib now ends in a point or a chisel cut; outer primaries are narrower with gaps near the tips; blades are flat-coloured with lighter edges while the arms and coverts keep their studs. Part names, joints, the attach frame and the JSON contract are unchanged, so the installer and `WingMotion` did not change.

| Tier | Triangles before | after | Span before | after |
|---|---|---|---|---|
| T1 Starter Feathers | 4,284 | 3,460 | 11.6 | 12.08 |
| T2 Prism Feathers | 4,292 | 4,252 | 12.2 | 12.56 |
| T3 Thunderbolt Wings | 4,320 | 4,320 | 12.8 | 13.18 |
| T4 Aero Jet Wings | 4,020 | 3,840 | 13.4 | 13.4 |
| T5 Lunar Crystal Wings | 4,092 | 4,188 | 14.0 | 13.90 |
| T6 Galaxy Starlight Wings | 4,712 | 4,712 | 14.6 | 15.16 |

No wing pair is over the 2,500 cap (highest 2,480). The script gained checks it did not have: the triangle cap, outward normals and no vertex inside the test avatar's torso.

## 6. Tools no longer take the owner's screen

- **Measured:** starting Play, the device simulator and `screen_capture` do not take focus. The focus grab came from our own helpers: an activating `ShowWindow` and a `SetForegroundWindow` with an Alt key tap, both there because Studio renders Play at about 15 fps while another window has focus.
- **Fix:** `tools/studio_win.py`. It restores a minimized Studio without activating it and puts it behind the other windows, and `wake` sends `WM_ACTIVATE` to Studio's main window. Measured in Play with another window in front: 15.0 fps before, 59.6 fps after, foreground window unchanged (`WM_ACTIVATEAPP` and `WM_NCACTIVATE` alone did nothing). `reveal_clip.py`, `review_play.py`, `prelaunch_shots.py` and `shots.py` use it.
- **Every Play run is awake.** `tools/studio.py` sends the wake after each Play start and a rest after each stop, so probes, sweeps and recordings all run at 60 fps without touching the foreground window. Before this, timed shots drifted when Studio sat in the background at 15 fps.
- The shared `Roblox\tools\studio_window.py` outside this repository still activates the window; a hook blocks edits there from this session.

## 7. Checks on the final build

All in Studio. The sweeps, timings, coverage, script cost, the three soak runs and the full flights ran before the last lobby change (the restage with full-size studs and the shop's back wall, and the chest's two collider blocks). After that change the compile check, the world build, the z-fight scan and both lobby probes ran again, and so did gate0 and one soak on the saved build (`qa/day5_final.log`: PASS, 8 of 8 flights, 0 errors, server max 0.102 ms).

| Check | Result |
|---|---|
| gate0 (pay per run, wing costs, pet odds, pickup counts) | PASS, 0 fails |
| Compile | 81 scripts, 0 errors |
| Z-fight scan | 0 overlaps (2,928 faces) |
| World parts | 2,187 of 2,500 (2,432 on Day 4), 0 builder warnings |
| UI sweep, 7 screen shapes | 91 states (hub, first-launch scene, launch pad, rarity ladder, summary, new-section card and the 7 menus on each shape): 0 overlaps, 0 clipped text, 0 small targets, 0 small text, 0 off-screen, 0 console errors |
| Mid-game menus, PC and phone | 56 states (every tab with a collection, the stats card and its dialogs): 0 issues |
| Flight HUD, PC and phone | 8 states (0.5, 3.5, 6.5 and 9.5 s into a flight): 0 issues |
| Wing probe | every tier equips; segment joints 8, 8, 8, 8, 8, 12; one spinning ring on tier 5; 0 errors |
| Soak, 2 players | 3 of 3 runs pass, 24 of 24 flights, 0 errors, 0 warnings; server scripts average 0.001 ms, max 0.099 to 0.118 ms |
| Full tier 6 flight, three times | Done each time at 4,050 studs in section 6; 65, 65 and 62 rings and pickups (62 and 67 on Day 4); 0 errors |
| Lobby walk probe | the player stands at and walks to all three stations; the shop shows three wing models; 0 errors |
| Lobby collision probe | 10 of 10 props stop or carry a walking player (chest, pillars, planter, fence and crates keep the player out; the statue plinth, hedge, pylon foot and bench are low enough to step onto, hip height 2.67) |

**Reveal lengths** (seconds from the start of the reveal to the end of the hero moment, `qa/reveal_time/d5.json`):

| Rarity | Day 4 | Day 5 | Server allows |
|---|---|---|---|
| Common | 4.40 | 4.90 | 5.3 |
| Uncommon | not recorded | 5.43 | 5.8 |
| Rare | 5.67 | 6.20 | 6.6 |
| Epic | 6.55 | 7.07 | 7.5 |
| Legendary | 9.27 | 9.80 | 10.2 |
| Mythic | 11.47 | 12.00 | 12.4 |
| Secret | 13.21 | 13.75 | 14.1 |

A three-pet reveal ending on a Legendary runs 10.92 s; its two other pets swoop in at 0.58 and 1.17 s.

**First run on a fresh profile** (three runs, seconds after the character spawned, `qa/ftue_time/d5.json`): launch 1.28 (1.28 on Day 4), flying 1.33, stall 13.60, reveal starts 14.07, first pet shown 16.87 (16.67), summary 21.65 (21.58), back in the hub 22.92 (22.85). The third run rolled an Uncommon, whose ladder is 0.44 s longer.

**The wider window is as easy to play as the old one** (`tools/gates/ring_reach.luau`, 300 seeds, at each section's own wing speed): a ring is reachable from the ring before it in 100.0% of 18,590 pairs, before and after; a pickup is reachable from the pickup before it in 91.2% of 3,600 pairs, before and after. The mean sideways step between rings grew from 7.7 to 10.5 studs and the widest ring from 35.8 to 55.0 studs off the line.

**Scenery coverage** (`tools/coverage_probe.py`, share of the flight view that is section scenery):

| Screen | Day 4 | Day 5 | Day 5 by section 1 to 6 |
|---|---|---|---|
| PC 16:9 | 87.6% | 87.9% | 90.2, 92.0, 87.7, 88.1, 89.5, 79.8 |
| Phone 20:9 | 88.8% | 88.3% | 91.0, 92.7, 88.5, 87.1, 90.2, 80.4 |

Zodiac Nebula lost about 4 points: its rings and gate frame open wider than its walls gained. Raising the walls of sections 5 and 6 (1.35 and 1.4 to 1.4 and 1.65 times height) moved it by 0.2 points only.

**Script cost** (PerfStats, with Studio running at 60 fps): client scripts in the hub average 0.134 ms a frame (p95 0.286, max 0.431; Day 4: 0.14); 2 s into a flight 0.302 ms (Day 4: 0.30 to 0.32); server max 0.097 ms. The new UI effects are tweens and gradients, the swoop runs inside the reveal's existing per-frame step, and the wing displays are static models, so no new per-frame script was added outside the reveal.

**One thing seen once and not explained:** one still from behind the spawn showed a bright yellow-white band across the middle of the view. Four more captures from the same camera on the same build did not show it, with the hub effects on, off, the post effects off and the UI off. A sky event had started in that Play session, which is the likely cause, but it was not reproduced.

## 8. Review kit

- **Photos.** All 67 edit-mode photos were shot again on the final world (`tools/prelaunch_shots.py` into `qa/prelaunch`).
- **Clips.** Eight beats were recorded in Play with `tools/review_play.py`, with Studio awake in the background: first run, hub tour, menus, route, Common and Legendary reveals, Mythic, Secret, base plot.
- **The cut is written down.** `tools/review_cut.py` holds the 20 stills (`qa/day5_stills/`) and the video's ten segments, so the same cut can be made again. Day 4's cut points were lost.
- **Video.** 156.2 s with game sound: a 1080p master (`qa/review/clips/gameplay_1080.mp4`, not in git) and a 720p copy for the page. A fixed-quality encode of the page copy came to 45 MB and the artifact host takes files up to 32 MiB, so the copy is now a two-pass encode to a size target (28.8 MB).
- **Chapters:** The first 30 seconds 0:00, Hub tour 0:25, Menus 0:43, Sections 3 to 6 on tier 6 wings 1:06, Three pets swoop in 1:20, Common reveal 1:36, Legendary reveal 1:43, Mythic reveal 1:56, Secret reveal 2:10, Base plot 2:27.
- **The route chapter starts in section 3.** A capture is 30 s long and the recording has to end after the reveal, so it opens in Thunder Spire. It was called "Full route" on Day 4; it is now named for what it shows, and sections 1 and 2 are in the first chapter. Its ending, a three-pet reveal, is its own chapter because it shows both kinds of swoop.
- **Page.** A new first gallery, "New on Day 5", holds eight before and after pairs (Pets menu, Settings, launch pad screen, flight window, lobby from above, wing shop, shrine, plot), the two swoop frame sheets and the wings before and after. Six new feedback questions, one per request plus one on UI motion, come first. 132 pictures, 20.1 MB.
- **Checked in the browser from a local server:** all 139 pictures load, the video loads (156.3 s, 1280 x 720), three chapter buttons seek to their times, there is no sideways scroll at 375, 800 and 1,200 px, and the console shows 0 errors.
- **Published to the private page only:** "Constellation V1 Review, Day 5 (private copy)", version `1796903196-2740`, 134 files in replace mode. The public page still shows Day 4, because the owner's yes covered that one update.

## 9. Known gaps

- **Nobody has played Day 5 by hand.** The wider window was checked with the autopilot and the reachability count. How the 1.33 times faster sideways steering feels on a phone or a mouse is open.
- **No new sounds.** The swoop and the UI animations reuse existing sounds, and nobody has listened to the mix.
- **Zodiac Nebula's scenery coverage is 80%**, against 88% for the whole route and a goal of 90%.
- **Low lobby props do not block.** The hedge, the bench, the statue plinth and the pylon foot are lower than the avatar's step height, so a player walks up onto them, as with any low Roblox part. The chest, pillars, planters, fences and crates keep the player out.
- **The wing shop always shows three tiers.** A player on tier 1 sees tiers 2 to 4 and a player on tier 2 sees tiers 3 to 5; from tier 3 up it shows tiers 4 to 6, so a tier 6 player sees wings they already own.
- **The live private page was not opened.** The browser pane is not signed in to claude.ai, so the checks ran on the same files from a local server.
- **One still showed a bright band once** (section 7) and it could not be made to happen again.
- **The shared window helper outside this repository** (`studio_window.py` in the parent workspace's tools folder) still brings Studio to the front. Constellation's own tools no longer use it.
- **Nothing is pushed.** `main` is 17 commits ahead of `origin/main` with this log, and the game is not published.
