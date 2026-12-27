# Constellation checkpoint, Day 18 (written 2026-12-17, evening)

For the next chat. Read this first, then `CLAUDE.md`. It says what is live, what is still being built by background
workers, and how to put sections 13-16 into the game.

## 1. What is live (Studio place saved, version 354)

- 12 sections, 96 pets, 13 rarities, nine sizes, the Roman plaza hub, manual pen, loading screen + mid-flight intro,
  the 5-11 s odds climb with a cutscene per rarity from Mythic up and per Secret pet. Gate0, compile, the Play smoke
  test and the menu sweep passed after the last change.
- Done on Day 18:
  - a Star Ring counts when the player touches its rim (`SpawnPlan.RING_EDGE = 6`, `SpawnPlan.HitRadius`, used by
    `FlightClient` and `FlightServer`);
  - the Drop Odds page is removed (screen, the tap on the Luck line, the ODDS buttons on shop items). Every shop item
    still has `Id = 0`, so nothing is on sale. Before a `RandomLuck` item gets a real Id, check Roblox's paid random
    items policy: it may want the real odds shown before the purchase;
  - `tools/studio.py` refuses to start Play when Studio is already in Play (the owner may be playtesting);
  - the private review page shows the current game: https://claude.ai/artifact/8qnRyfR3EPPUFuLzzYNnjm (slug
    `3f7fab50-fecc-4aa1-b7a9-4c9072160b9c`, version `1797552008-571f`). Its video is new (hub tour, training spot, a
    flight through twelve sections, a Mythic and a Secret reveal, menus); it has no first-minute clip.
- Git: `main`, pushed up to `c21d3e8`. Not pushed: `7c6829f` (wave 3 pets registered), `e112f3e`, `ca305ed` (ring rim),
  `379dbfc` (odds page removed), `7ce9bf8` (Play guard) and this file. Push needs the owner's OK.

## 2. Not finished

1. **Sections 13-16** (Chrono Sanctum, World Tree, Starsea Lagoon, First Light) and their 36 pets: workers are
   building them (section 3); nothing of it is in `src/` or in Studio yet, except the pets' specs, limb rows and gaits.
2. **Section VFX upgrade** (owner: "higher quality vfx, and more diverse ones without increasing lag or overwhelming
   the look"): a worker is redoing the in-flight ambience of sections 1-16 (section 3).
3. **Cutscenes of their own for the 12 pets above Eternal in sections 13-16** (owner: "after eternal each pet should
   have their own unique cutscene"): a worker is writing them (section 3).
4. **Winter event every 30 minutes and the x2 training boost for ads:** plan only
   (`docs/DAY18_WINTER_EVENT_AND_AD_BOOST_PLAN.md`); its questions Q1-Q10 need the owner's answers.
5. Smaller open items: section 11 (Mount Olympus) is very bright and low in contrast; `Breakthrough = {}` for
   sections 13-16 (the owner decides the rewards); in the simulation an average player reaches section 12 in about
   20 minutes and runs out of new things at about 34; saves that were partway through the old six-step tutorial keep
   their step number; `tools/ftue_time.py` still tests the old first-minute flow (`ftue_probe.py` was removed on 2026-12-27).

## 3. Workers (started in the old chat on 2026-12-17)

ALL OF THEM HAVE FINISHED (2026-12-17, late evening). Each report is in `qa/tmp/handoff/reports/` (git-ignored), and
the private work copies are in `qa/tmp/handoff/code/`, `vfx/` and `beats/`. Nothing is running. The workers' own folder is
the old chat's scratchpad, `C:\Users\kgsat\AppData\Local\Temp\claude\s\756668846217\scratchpad\wave4\` (a reboot can
clear it, so prefer the handoff copies). Briefs: `qa/tmp/handoff/BRIEF_*.md`.

| Worker | Writes | State when this was written |
| :--- | :--- | :--- |
| Skies 13-16 | `tools/section_sky.py`, `assets/sky_sections/` | done: `reports/skies.md` |
| Gates and pickups | `tools/art/sky_props2.py`, `assets/models/Vox/corridor/` | done: `reports/gates_pickups.md` |
| Props 15-16 | `tools/art/sky_props3.py` (new), `assets/models/CorridorProps/` | done: `reports/props_15_16.md` |
| Walls | `tools/art/section_walls.py`, `assets/models/SectionWalls/` | done: `reports/walls.md` |
| Props 13-14 | `tools/art/sky_props.py`, `assets/models/CorridorProps/` | done: `reports/props_13_14.md` |
| Wings 13-16 | `tools/art/voxel_wings.py`, `assets/models/VoxelWings/` | done: `reports/wings.md` |
| Pets 13 (+ the Eternal / Cosmic / Supreme mark helpers in `tools/art/pets11/marks.py`) | `tools/art/pets11/s13.py`, snippets in `qa/tmp/handoff/wave4/` | done: `reports/pets_13_marks.md` |
| Pets 14, 15, 16 | `tools/art/pets11/s14.py` .. `s16.py`, snippets in `qa/tmp/handoff/wave4/` | done: `reports/pets_14.md`, `pets_15.md`, `pets_16.md` |
| Section code 13-16 | private copy, saved as `qa/tmp/handoff/code/work/` against `code/base/` | done: `reports/code.md` |
| Section VFX | private copy, saved as `qa/tmp/handoff/vfx/work/` against `vfx/base/`; `tools/art/vfx_textures.py --day18` | done: `reports/vfx.md`, `vfx_report_full.md` |
| Cutscenes for the 12 top pets | private copy, saved as `qa/tmp/handoff/beats/work/` against `beats/base/` (`RevealBeats.luau`) | done: `reports/cutscenes.md` |

Two chats must not integrate at the same time. The old chat has installed nothing from sections 13-16 except the
`RemoteValidator` fix; the next chat does the install in section 4.

## 4. Putting sections 13-16 into the game (in this order)

1. **Code:** 3-way merge every file that differs between `qa/tmp/handoff/code/work/` and `code/base/` into the repo
   (`RemoteValidator.luau` is already merged, commit `576717c`: it fixed flights past 10,000 studs never landing):
   `git merge-file <repo file> <base file> <work file>`, then compile each with
   `C:/Users/kgsat/Documents/Roblox/Vendor/luau/luau-compile.exe --binary <file>` and run
   `python tools/gates/section_tables.py` (wants `17 tables x 16 sections`). It also carries gate0's section checks,
   number suffixes above Qa and the 650 studs/s limits.
2. **Cutscenes:** merge `qa/tmp/handoff/beats/work/` against `beats/base/` the same way (only `RevealBeats.luau` changed).
3. **VFX:** merge `qa/tmp/handoff/vfx/work/` against `vfx/base/` (`CorridorVFXClient.luau`, `FXKit.luau`). For the ambience block of
   `CorridorVFXClient.luau` the VFX worker's version wins over the code worker's plain rows for 13-16. Then make and
   upload its textures: `python tools/art/vfx_textures.py --day18`, `python tools/vfx_upload.py` (Studio, Edit).
4. **Pets:** `python qa/tmp/handoff/install_w3.py <folder with s13..s16 snippets>` (PetsConfig rows and Footprint, a
   new `PetStylesD18.luau`, Fallback builders). Then gate0's pet checks: 132 pets; 8 a section in 1-12 and 9 in 13-16.
5. **Art into Studio** (Edit mode; every upload tool is coordinator-only and serial):
   - skies: `python tools/section_sky_upload.py`
   - walls: `python tools/section_walls_swap.py DuneCanyon TrunkWall ReefWall RadiantWall` (always give the names)
   - gates and pickups: `python tools/vox_install.py ArchGate_13 ArchGate_14 ArchGate_15 ArchGate_16 Pickup_SandOfTime Pickup_WorldSeed Pickup_StarPearl Pickup_FirstSpark`
   - wings: `python tools/voxel_wings_swap.py ChronoWings CanopyWings TideWings FirstLightWings`
   - props: `python tools/sky_props_swap.py <the 20 names>` (a fresh upload can answer 404 for a few minutes: run it
     again with `--no-upload`)
   - pets: `python -u tools/stud_pets_swap.py --sculpt <the 36 ids>` (about a minute a pet; run it in the background)
   - `python tools/studio.py sync`, then `python tools/build_world.py Corridor`. The world is at 4461 of
     `PART_BUDGET = 5000` (`Build.luau`) with 12 sections; the code worker expects 6,100 to 6,300 with 16: raise it.
6. **Checks, kept light** (the owner does the final look): `python tools/ship.py --sweep`; one flight shot per new
   section (`qa/tmp/handoff/sec1012_shots.py`, change the zones to 13-16); one reveal of an Eternal, a Cosmic and a
   Supreme pet (`qa/tmp/handoff/wake_shots.py`); `python tools/playtest_sim.py 240 8 --skill average`.
7. Commit in pieces with explicit paths, save the place, update the review page (`python tools/review_site.py`, then
   the artifact tools; the page lives in `qa/review/site/`).

## 5. How the owner wants the work done (new on Day 18)

- Worker settings (the owner is on Ultra and left the split to Claude after seeing that workers were 88 % of usage):
  Fable at max effort only for design-heavy or risky code (new systems, VFX and cutscene design, economy, save data,
  plans); Opus at extra (xhigh) effort for art, pets and mechanical code (table rows and wiring from a written spec);
  Opus at high effort for reading and research. Split a job before it passes about 80 steps or one area of the code,
  give each worker a short reading list (one example file, doc sections by number), and have it build and check in
  batches. About half of a worker's cost is re-reading its own history, so many small workers beat one long one.
- Coordinate from a fresh chat when the main one is long: a step in a 600k-token chat costs about eight times as much.
- Grade less deeply: run the gates, look at each thing once, fix clear breaks, list what was not checked. The owner
  does the final checks.
- Edit repo files with Python (`qa/tmp/handoff/edlib.py`: `R(path, old, new)` wants exactly one match, `save()`); a
  stale-worktree hook blocks the Write and Edit tools. Never use git worktrees.
- Studio calls are serial and only from the coordinator. Check that Studio is not already in Play before any tool
  that starts Play.
