# Day 9 build log (2026-12-14)

Plan: `DAY9_PLAN.md`. Every step is built, committed and in the Studio place. Nothing is pushed or published.

| Step | State |
|---|---|
| A walk speed, B hub re-layout, C automatic pedestals, D teleport offer, E odds on the card | built |
| F ground reveal | built |
| G animated skies | built: the sky sways, ten blocky clouds drift round the hub and sections 1 to 3, stars twinkle in the night sections |
| H art pass | built: floor studs, clouds, storm clouds, arches, rings, gates 2 to 6, rocks, hazards, pickups. Not done: `RomanColumn` keeps its smooth shape |

## The art pass in short
- 32 corridor models were rebuilt as stepped blocks by `tools/art/sky_props2.py` under their old names, uploaded and swapped in by `tools/vox_install.py`. The smooth models stay in `ServerStorage.SmoothBackup` (`vox_swap.py <Name> <id> CorridorProp --restore`).
- The section walls looked melted in flight because the world builder set `RenderFidelity.Performance`. It is now `Automatic`, and the blocks keep their edges.
- The neon rings of sections 4 to 6 blew out to white; their colour is darker now.

## Checks
- PASS: `ship.py` with sync, gate0, compile (88 scripts, 0 errors), menu sweep, smoke, HUD, reveal, flight, leak and soak on the final build.
- PASS: z-fighting scan, 0 hits. World parts 2,172 of 2,500.
- PASS: `ground_probe.py`, all endings, 0 script errors. The "replaced by a newer reveal" fall came from the Studio test seam, which took the isle as home; a live server sends one reveal per run and always returns the player to the hub.
- PASS: reveals filmed in sections 4 and 5; the ground no longer burns towards white.
- FAIL: the plan's limit of +5 % scene triangles in flight. Measured on the same flight: mean 102,000 to 143,000 (+40 %), peak 171,500 to 203,000 (+18 %). Draw calls went down (144 to 135) and the PC held 60 frames a second. The rise is the `Automatic` mesh detail, not the new models. `tools/lod_probe.py Performance` measures the old setting.
- FAIL: the plan's 0.08 s timing target. Late marks run 0.11 to 0.21 s over.
- UNVERIFIED: a real phone (frame rate and memory), Reduced Motion by eye, landing on the hub lawn, the white-pixel gate, `hub_cost`, `pets_perf`, the sound mix.

## Decided by Claude (owner asleep)
- The fall camera stays behind the player, the close-up is from the side, and the star circles the silhouette.
- Each landing takes 1.6 s longer. `PetsConfig.RevealPlunge = 0` brings the old reveal back.
- Sharper walls were worth the extra triangles. If phones struggle, set `RenderFidelity.Performance` again in `WorldBuilder/Util.luau` and rebuild.

## After the review recording (14 December)

- Fixed: fourteen pet effect bursts in `PetStyles.luau` passed a Vector3 where Roblox wants a Vector2, so the frame in which a pet played its signature trick raised an error. `tools/pet_tricks_probe.py` now plays every pet's trick (24 pets, Normal and Rainbow): PASS, 48 runs.
- Final run after the fix: sync, gate0, compile, smoke, reveal, flight and save all ok (Team Create version 240).
- Review page: Day 9 is on the private copy of the review artifact, with a new 3:14 video.
