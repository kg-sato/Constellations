# Next chat: start here (2026-12-21)

Pushed to main: 941b488 (Wing Workshop, the storm-cloud after-fall sequence and the HUD capsule colour).

Waiting on the owner:
- Wing Workshop owner items: docs/superpowers/plans/2026-12-19-wing-workshop-closeout.md.
- Storm-cloud after-fall: watch the v6 sheets (qa/canvas/1-rescue-loop/) and play one landing. Rescue.Seconds is now 43 (it was 39).
- Pet animations: OK on the 14 storyboards (65e8f05) before any build.
- Older items: Dev Product IDs are 0, DailyScreen blues, the Shop pet overlap, and reveal pets have no outline.

Known risks to check:
- Late in long Studio sessions, after effects are switched back on, the server sees the avatar 4-12 s late. Check with real clients.
- Fixed 2026-12-21: the "PickupClaim OffPath" warning at join. The new player's intro flight starts in the air, and for about 0.35 s the server still saw the avatar at the spawn and refused its first ring; rejects now print their offsets. A tier-12 flight can still draw the warning when the avatar trails by more than 0.35 s (the risk above).

Deferred small items: the close-out file, plus .superpowers/sdd/2026-12-19-wing-workshop/progress.md (local only).
