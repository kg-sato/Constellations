# Day 9 build log (2026-12-14)

Plan: `DAY9_PLAN.md`. Stopped early on the usage limit, after the sky sway of step G.

| Step | State |
|---|---|
| A walk speed, B hub re-layout, C automatic pedestals, D teleport offer, E odds on the card | built, committed |
| F ground reveal | built, committed |
| G animated skies | sway only; the cloud layer and the twinkles are not built |
| H art pass | only rank 3 (block clouds in the reveal); ranks 1, 2 and 4 to 12 are not started |

## Checks
- PASS: gate0, compile (87 scripts, 0 errors), smoke, reveal, flight, leak and soak in `ship.py`. This run was before the sky sway.
- PASS after the sky sway: compile, and `tools/ground_probe.py` for skip, abort, no pet and sky drift (7.9 degrees in 5 s), 0 script errors.
- PASS: a full tier 6 flight to 4,050 studs and its reveal, 0 errors. Clips looked at for landings in all six sections.
- FAIL: `ground_probe.py` "replaced by a newer reveal": the character ends at y -58 and falls. The Studio test seam starts the second reveal from the isle; whether a live server can ever send two reveals that close is not confirmed.
- FAIL: the plan's 0.08 s timing target. Late marks run 0.11 to 0.21 s over.
- Seen in the clips: the pale ground of sections 4 and 5 burns towards white near the pet. The isle colours were darkened after that clip and not filmed again.
- UNVERIFIED: Reduced Motion, landing on the hub lawn, the white-pixel gate, `hub_cost`, `pets_perf`, the menu sweep since step F, a real phone.

## Decided by Claude (owner asleep)
- The fall camera stays behind the player, the close-up is from the side, and the star circles the silhouette.
- Each landing takes 1.6 s longer. `PetsConfig.RevealPlunge = 0` brings the old reveal back.
