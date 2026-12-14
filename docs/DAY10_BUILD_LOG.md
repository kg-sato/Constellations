# Day 10 build log (2026-12-14)

Plan: `DAY10_PLAN.md`. Steps 1 to 11 are built, committed and in the Studio place. Nothing is pushed or published.

| Request | State |
|---|---|
| Brighter menus, equal side buttons | built: light cards, a coloured header per screen, six equal side tiles |
| Stamina bar beside the player | built: upright, follows the flying character |
| Flapping wings and wing sounds | built: own beat and sound per wing tier |
| Three-axis tilt | built: springy roll, pitch and yaw |
| Pen instead of pedestals | built: the best 4 to 10 pets walk in a fenced plot; "extra pedestal" reads "extra pen space" |
| Pet limbs | built: 20 pets rebuilt with split legs, all 24 with their own gait |
| Moving characters | built: own body in flight, fall and wake-up; other players' bodies in the air |
| New cutscene | built: 3.3 s fall, black, waking up through blinking eyes among the new pets in one of six themed places, rarity and odds fading in, then the camera pulls out and the character stands |

## What went wrong on the way
- Body poses never showed on upgraded avatars, because their joints are `AnimationConstraint` and the code looked for `Motor6D`. `BodyPose` handles both now. Older flight poses show for the first time too.
- Poses have to be written in `PreSimulation`. In the render step the Animator overwrites them.

## Checks
- PASS: `ship.py` with sync, gate0, compile (94 scripts, 0 errors), menu sweep on PC and phone, smoke, HUD, reveal, flight, pets.
- PASS: `pet_gait_probe.py`, 24 of 24: planted feet stay put in walk and run. `limb_contract.py` 24 of 24. `pet_tricks_probe.py` 48 runs.
- PASS: `wake_probe.py`, 15 cases (skips, aborts, late or missing data, replaced reveals, Reduced Motion), nothing left over.
- PASS: `flight_feel.py tilt` and `calm` (Reduced Motion keeps wings and body still). `check_sound_lengths.py`: 48 sounds load.
- PASS: z-fighting scan of the world, 0 hits. It does not look inside pets or the wake-up places.
- FAIL: the plan's 0.6 ms a frame for pen pets. With all 8 pens full the pets take 1.3 ms of a 1.5 ms client frame on the Studio PC; an empty hub takes 0.2 ms.
- UNVERIFIED: a real phone, how the sounds sound, two real clients seeing the same pen, soak and leak on this build.

## Decided by Claude
- The wake-up places stand far behind the hub, one spot per plot, so two players never share one.
- Standing pets stay on the far side of the player, so nobody blocks the view.
- Props between the camera and the pets fade out during the cutscene.
- With Reduced Motion on, pen pets sit at their nests, wings and tilt stay still, and the cutscene drops shakes and overshoot.
- Phones pose 6 pen pets every frame, PCs 12. The rest take turns.
- `PetsConfig.RevealStyle = "Ground"` brings the Day 9 landing back.
