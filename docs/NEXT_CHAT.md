# Next chat: start here (2026-12-21)

## PAUSED 2026-12-21 for a Claude update: resume this first
The owner said "build all of the things on canvas. I'll review what you built and modify off that", then paused the work
for an app update. Helpers run on Opus 5.6 at effort max from now on (memory feedback-threads-use-opus).
Every Studio, upload or Play command goes through `python tools/studio_lock.py <name> -- <command>`. Several helpers share
one Studio that way. Sync only the helper's own paths, don't save, don't commit (the coordinator does).
Done and committed: the loading screen (e5d84eb, eae2067 black-figure fix, 2a8aa6d smoother flight).
Three builds were stopped half-way, their edits uncommitted in the working tree (check `git status` and `git diff` first):
1. Fall scene with the storm monster + pet reveal suspense (boards qa/canvas/10-motion-storyboards/v4-01-fall-storm-monster,
   v4-02-reveal-common, v4-03-reveal-legendary; villain qa/canvas/1-rescue-loop/v7-villain-storm-monster). Touched:
   src/client/Pets/CutsceneArt.luau, src/client/UI/RescueUI.luau, tools/cutscene_swap.py (it was on the RescueUI captions).
2. Pet animations + eyelid blink (the 14 boards in qa/canvas/15-pet-animations). Touched: src/client/PetVisualController.luau,
   src/client/UI/PetsScreen.luau, src/client/UI/IndexScreen.luau (it was about to sync and record clips).
3. Simple Workshop model (qa/canvas/9-training/v4-workshop-simple). Touched: tools/art/hub_workshop.py,
   assets/models/HubProps/Workshop.glb + hub_workshop.json, assets/uploads.json, src/client/Cine/WorkshopBeat.luau,
   src/client/TrainingClient.luau, src/client/UI/WorkshopScreen.luau, src/client/UI/OfferCard.luau,
   src/server/Systems/HubServer.luau, src/server/WorldBuilder/Plots.luau, src/shared/Config/WorldConfig.luau, qa/offer/*.
Then, in this order (owner): the owner's new canvas comments on every part of the game (Needs edit lines in each
qa/canvas/<n>-<feature>/STATUS.md, and tools/canvas-studio/data/REVIEW_BATCH.md if there is one). First of all the font:
"I really wanted the glow / special effects we have in the title to be everywhere in our game" (the sculpted v6 logo
lettering: tools/art/logo_v6.py, assets/ui/load_text.png).

Pushed to main: a28650d. Later commits are local; ask before pushing.

The owner's 13 fixes: docs/superpowers/plans/2026-12-21-owner-fixes.md. Rows 1 to 8 and 13 are in the game. Rows 9 to 12 wait
for the owner's OK on these boards, and nothing of them is built yet:
- Fall scene and villain: qa/canvas/10-motion-storyboards/v4-01-fall-storm-monster, qa/canvas/1-rescue-loop/v7-villain-storm-monster.
- Pet reveal: v4-02-reveal-common and v4-03-reveal-legendary in 10-motion-storyboards.
- Loading screen: BUILT in the game on 2026-12-21 (owner: "build all of the things on canvas"), commit e5d84eb: src/first/LoadingScreen.client.luau plays board v7 (qa/canvas/8-loading-screen/v7-3d-flight) with each player's own avatar and wings posed by hand in a ViewportFrame; pictures from tools/loading_art.py; captures with tools/loading_shot.py (QALoadingAt / QALoadingRush seams). The owner liked v6's sculpted lettering; v4-key-art and v5-sky-loop were refused.
- Workshop model: qa/canvas/9-training/v4-workshop-simple.

Owner rules from that day: no feature, sign, circle or line of text that was not asked for; copy the references; test input
with real clicks (tools/pick_probe.py), not script seams.

Waiting on the owner:
- Wing Workshop owner items: docs/superpowers/plans/2026-12-19-wing-workshop-closeout.md.
- Pet animations: OK on the 14 storyboards (65e8f05) before any build.
- Older items: Dev Product IDs are 0, DailyScreen blues, the Shop pet overlap, and reveal pets have no outline.

Known risks to check:
- Late in long Studio sessions, after effects are switched back on, the server sees the avatar 4-12 s late. Check with real clients.
  The first 1.5 s of a launch are covered since 2026-12-21 (FlightServer TAKEOFF_LAG); a lag that long later in a flight still refuses rings.
- tools/offer_probe.py is stale: it still looks for the fence sign and the training ring of Day 15. Update it with the new Workshop.
