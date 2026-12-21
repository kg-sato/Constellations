# Next chat: start here (2026-12-21)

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
