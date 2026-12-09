# Constellation: Day 4 build log (2026-12-09)

This log records what changed on Day 4, why each choice was made, and what was measured. The owner's issues are in `docs/DAY4_ISSUES.md`. Day 3 is in `docs/DAY3_BUILD_LOG.md`. Results are measured facts only.

## Baseline (before any Day 4 change)

Build: `main` at `239e6f5`. All numbers are from Studio Play on this PC.

**Gates**
- `gate0`: PASS, 0 fails.
- `compile_check`: 80 scripts, 0 errors.
- `zfight_scan`: n=0 over 3,516 faces.

**First run of a fresh profile** (`tools/ftue_time.py baseline 3`, average of 3 runs, seconds after the character spawned)

| Mark | Seconds |
|---|---|
| Launchpad scene shown | 4.87 |
| Launch (the press resolves) | 6.10 |
| Flying | 6.15 |
| Stamina 0 (stall) | 18.36 |
| Reveal starts | 18.82 |
| First pet shown | 19.83 |
| Rewards summary shown | 23.36 |
| Back in the hub | 24.63 |

How it was timed:
- A Studio Play session starts from a new save, so every run is a fresh profile.
- The new Studio-only `QATimeline` seam in `TutorialClient` stamps each milestone on the client.
- With the workspace attribute `QAFtueAuto` set, the seam walks the avatar straight from the spawn to the Launch Pad at walk speed and launches 1.2 s after the scene is up. This is a best case: a real new player also has to read the prompt and find the pad.

**Reveal beat lengths** (`tools/reveal_time.py baseline`, seconds after the reveal starts; FlightClient's 0.45 s stall comes before it)

| Case | Pet shown (catch) | Hero hold ends | With the stall |
|---|---|---|---|
| Common, Rare, Epic | 0.97 to 0.98 | 1.98 to 2.00 | 2.4 |
| Legendary | 2.77 | 4.05 | 4.5 |
| Mythic | 4.03 | 6.07 | 6.5 |
| Secret | 5.28 | 8.57 | 9.0 |
| Common + Rare + Legendary | 0.58, 1.18, 3.92 | 5.20 | 5.65 |

How it was timed: the new Studio-only `QARevealMarks` seam in `CutsceneClient` stamps each beat. The tool plays each reveal through the `QAReveal` seam and waits for the marks inside one client call, so the Studio round trip does not blur them.

## 1. First 30 seconds: a new player starts on the Launch Pad

**Problem measured:** a fresh profile spawned in the plaza, 95 studs from the pad. Even walking straight there, the Launchpad scene opened 4.87 s after the spawn and the launch came at 6.10 s.

**Changes**
- `HubServer.placeFirstRun`: a player who has never finished a flight (`TotalFlights` 0, tutorial not done) is placed on the Launch Pad, facing up the corridor, as soon as the character exists. The client then opens the Launchpad scene by its normal pad check. Returning players keep the plaza spawn, and `WorldConfig` is untouched.
- `LaunchUI.SetFirstRun`: until the first landing (`BestZone` 0 and no pet) the scene shows only LAUNCH, the timing bar, Step Off and a pulsing "TAP LAUNCH TO FLY!" line. The power card (slider, MAX, X, destination) waits for the second launch.
- `TutorialClient`: the "Walk to the Launch Pad" prompt holds back for 2 s on a profile that has never flown, so it does not flash before the placement.
- `tools/day3_ui_sweep.py pad` now sweeps both scenes: the first-launch scene to `qa/ui_sweep/pad_first` and the usual scene to `qa/ui_sweep/pad`.

**Choices and reasons**
- **The server places the player, not a second spawn point.** A second neutral SpawnLocation would be picked at random for every spawn, and `RespawnLocation` has to be set before the character loads, which the save often is not ready for. One placement right after the spawn covers both orders.
- **Only the first flight.** A returning player has a plot, pets and shops to visit, so the plaza is the right place for them. After each flight the game already returns everyone to a point 7 studs from the pad.
- **Step Off stays.** Hiding it would trap a phone player in the scene. It costs nothing to keep.
- **Power stays at 100% and the timing bar stays.** The first tap launches at full power. The timing bar is the one skill beat, and PERFECT on a first try is part of the hook.
- **Pay is untouched.** The first flight uses the same launch request, budget and roll as before.

**Measured after** (`tools/ftue_time.py after_padspawn 3`, average of 3 runs)

| Mark | Before | After |
|---|---|---|
| Launchpad scene shown | 4.87 | 0.07 |
| Launch | 6.10 | 1.29 |
| Flying | 6.15 | 1.34 |
| First pet shown | 19.83 | 15.03 |
| Back in the hub | 24.63 | 19.84 |

- 1.2 s of the 1.29 s is the autopilot's fixed wait before it presses, so the game itself now adds under 0.1 s before a new player can launch.
- 0 console errors in all 6 timed runs.
