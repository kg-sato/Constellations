# Hand-over to the new chat (28 December 2026, 10:10)

The owner moved the work here to save usage. Read this page first; read the others only when a task needs them.

## How to work now (the owner's order: save usage)
- Weekly limit: 28 % used at 10:00, nine hours after the reset (next reset 4 January 01:00). Cause: more than 40 helpers with very long conversations; 92 % of the tokens were re-reading, 8 % writing; and all 141 pets were built in three looks before he had chosen one.
- So: do the work yourself. At most ONE helper at a time, fresh, with a short brief, and only for a job that would fill this chat. Never continue a helper with a long history. Helpers run on Opus 5.6 at effort extra ("xhigh"; he said this is fine). Every helper text begins with "meow".
- One sample first, then the many. Batch calls, small pictures (at most two a step), no waiting loops, no status messages. Work in scripts that run by themselves (Blender builds cost no usage).
- He writes in English; answer him very short, in plain words. Compare with his reference at the same angle before showing anything.

## Where things are
- Repo: this folder, branch main, GitHub kg-sato/Constellations (public). Commit and push finished work by yourself: `git add <paths>`, `git -c user.name=kg-sato commit -qm "..."` (at most two plain sentences, no AI or co-author lines), `python tools/push.py`. Never `git add -A`, nothing from `qa/`.
- The Write and Edit tools may be refused here by a worktree hook; he allowed edits through the shell in this folder ("Yes, edit there").
- Studio: only through `python tools/studio_lock.py main -- python tools/studio.py ...`; save with `python tools/studio_lock.py main -- python qa/tmp/c6/coord_backup/safesave.py`. Place saved as version 1757. Nothing is published; publishing needs him.
- State and rules in detail: `docs/STATE_1227.md` (newest at the end), memory folder `C:\Users\kgsat\.claude\projects\C--Users-kgsat-Documents-Roblox\memory\` (MEMORY.md first; `feedback-constellation-cube-look-and-pet-motion.md` for the pets).

## The owner's order for this night (28 December, 10:20, he is asleep)
"do all the work dont just stop because im asleep when im awake i expect everything to he finished and for usage to be optimized"
- So decide by yourself, ask nothing, do not stop at samples: judge the lion as harshly as he does beside the reference (same angle, same size), mend it, and when it holds go on to all 141, the game, the film characters, the tests and the pages. Where a choice is his (sound pairs, money of the airship), take the recommended one, keep the old one easy to bring back, and write it into the list below.
- Still never without him: publishing the game or anything public, spending money, making passes or products, changing accounts or security settings, downloads from the web, deleting what we did not make.
- Usage: look at it with the usage tool now and then. Work in steps that run by themselves. If a step would need many helpers, do it with a script instead. Better fewer things finished and checked than many begun.
- When he wakes he wants one short message: what is finished, what is not, what he has to decide, with pictures. Keep the list `docs/NIGHT_1228.md` for it.

## Task 1, now: the look of the pets
- He chose the style of https://vt.tiktok.com/ZSt2G1av3/ ("this style looks even better"): real animals cut out of fine layers, painted skin, manes, feathers and claws smooth. Frames: `qa/refs_voxel/large/`. Rules: `docs/VOXEL_LOOK.md`. Kit: `docs/VOXEL_KIT.md`, `tools/art/beasts_voxel/`.
- On the first Cosmic Lion: "your not using enough detail / triangles. and the mane doesnt look similar at all". Now allowed: 30,000 triangles for a near model, a part under 20,000. What differs: `qa/tmp/c6/mane.jpg` (theirs above). Mane = 120 to 180 long narrow wedges with hard facets and real points, flowing back and hanging straight at the chest; head and all edges in many finer steps.
- Hand-over notes: `qa/tmp/c6/handover_lion.md` (the lion and the kit; the lion was stopped half way), `qa/tmp/c6/handover_step.md` (automatic step for all 141).
- Roblox's bright light eats the steps on pale coats: the paint must carry them (`tools/art/beasts_voxel/_game_light.py`, `qa/tmp/c6/sculpt_tech.md`).
- The Cosmic Lion is being made once more by the last helper of the old chat (since 10:15). It writes `qa/tmp/c6/lion_report.md` and `qa/progress/show/lion_v2_beside.jpg` when it is done. Until the report is there, do not touch `CosmicLion.py`, `_kit.py`, `_voxel.py`, `_finish.py`, `_studio.py`.
- Then: a second trial in the game, all 141 by the step with heads from the kit, install (`tools/creature_shapes.py`), loading screen, tips, reveal head seats, far models.
- Backup: 141 smooth block creatures, built (`tools/art/beasts_form/B`, `assets/models/BeastsForm`), not installed. In the game are still the carved ones.

## Task 2, waiting for him
- Sound: "check our game audio compared to other games. whys ours so different". Answer and ten pairs old against new: `qa/tmp/c6/handover_sound.md`, page `qa/rp/sound/index.html`. He is asleep: take the ten new ones (hub music too) into `src/shared/AudioConfig.luau` with the old ids in a comment beside them, measure with the tools named there, and tell him that he can hear both on the page.
- Airship grading page (private): https://claude.ai/artifact/USBxRVDhDBwLxfXW5Nb53U, his notes in collection `notes`; open question there: the ship brings about 80 % of the money from section 14 on. The airship has no sound when it leaves or comes home.

## After that
- Film characters in the look he chooses (smooth ones built, not installed: `tools/art/film_smooth_*.py`); film round; review pages 1 and 2 (`docs/STATE_1227.md`); Shop frame rate on PC when no Blender runs; phone playthrough with Reduced Motion; `docs/RELEASE_AUDIT.md` C11, E1 to E3; hand-over to the publishing chat `docs/PUBLISH_HANDOFF.md`; `docs/REVIEW_NOTES_3.md` (daily rewards, egg card, egg films, wings before the film: done).
- Not to commit: `assets/models/BeastsMix`, `BeastsForm`, `BeastsVoxel` and `Beasts/far` before the look is final, `docs/CANVAS_STUDIO_SETUP_PROMPT.md`, `assets/ui/old_sdf`, `assets/ui/ui_card3d_*`.
