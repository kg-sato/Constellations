# Constellation: Day 3 Build Log

This log covers the overnight run on 2026-12-08 to 2026-12-09, which followed `docs/DAY3_OVERNIGHT_INSTRUCTIONS.md`, `docs/DAY3_CUTSCENE_SPEC.md` and `docs/DAY3_PETS_BLUEPRINT.md`.
It records only concrete changes, the results of factual checks, and capture paths. It gives no grades or scores.

## Run rules applied

- **End time.** The brief gave no end time, so the run stops at 09:00 on 2026-12-09 (America/Toronto), the same as Day 2.
- **Economy.** Wing `Cost`, pet rarity / size / variant odds are unchanged. The corridor is 1.5x longer, and every per-run payout is kept equal (see P2).
- **Frozen files.** The brief itself asks for changes to `ZonesConfig`, `WingsConfig`, `CorridorMath` and `SpawnPlan` (frozen Wave 0 contracts). `LuckMath` got one line: its flight cap was a literal `2700`; it now reads `ZonesConfig.CORRIDOR_LENGTH`.
- **Commits.** Each finished piece is committed as kg-sato. Nothing was pushed and the game was not published. Only the owner-only review artifact is updated; it was not shared.
- **Bans followed.** No Studio AI `generate_mesh` for pets. No Cycles photoreal feather cards for wings.

## P1: ground slabs removed

**Changes**
- `src/server/WorldBuilder/Biomes.luau` deleted (repo and `ServerStorage.WorldBuilder`). `Build.luau` no longer builds `GroundBiomes` and deletes any leftover `workspace.GroundBiomes` on every build.
- `Corridor.luau placeDecor`: decor is no longer lifted above the old slab line, so the space under the tunnel is free for clouds and sky islands.
- `CorridorMath`: `GROUND_Y`, `GROUND_WIDTH` and `groundZ` removed. `landingPoint(s, ox, oy)` now returns the stall point in open sky (the corridor point at `s`, offsets clamped into the tunnel). `ZonesConfig`: `GROUND_Y`, `GROUND_WIDTH`, `GroundZStart` and `GroundZEnd` removed.
- `FlightClient`: the downward landing ray (`GROUND_RAY_TOP`, `GROUND_RAY_LEN`, `groundFound`, retries) and the 1.5 s dive to the ground are gone. At stamina 0 the flyer stalls for 0.45 s in open sky (speed decays, a 3-stud weightless rise, pitch from the flight lean to 35 degrees back), then is held floating at the stall point while `CutsceneClient` plays. `M.SetHold(cf)` lets the cutscene move the held character. On the return to the hub `PlatformStand` is turned off again.
- `tools/prelaunch_shots.py` and `tools/shots.py`: the `ground1..6` slab stills are replaced by `sky1..6` mid-air views down past the tunnel; section midpoints and gate distances follow the new corridor.

**Checks**
- Corridor rebuild: `Corridor parts 1573, meshparts 467`; world total 2,383 of the 2,500 budget (the 1.5x longer corridor uses part of the freed budget; see P6).
- `gate0`: PASS, 0 fails, including `no GroundBiomes in workspace` and `no ground slab API`.
- `compile_check`: 80 scripts, 0 errors (one fewer: Biomes).
- Full flight, Studio `TestWing 6:200000`, AutoTest `1:Perfect` (`tools/flight_full.py`, new): AutoTest `Done`, the flight reaches Section 6 (`NEW SECTION UNLOCKED: ZODIAC NEBULA` at 16.5 s, `qa/day3_p1/t016.5s.png`), returns to the hub, 0 console errors.
- First run found a bug and it was fixed: after the hand-off the character was no longer held, fell from the sky and died (`Failed:Died`). The hold now runs through the reveal and stops once the server sets `ActiveState = Hub`.

## P2: sections and flights 1.5x longer, same pay per run

| Section | Range (studs) | RefFlightTime | Storm clouds |
|---|---|---|---|
| 1 Breeze Valley | 0 - 450 | 7.5 | 0 |
| 2 Rainbow Cloudlands | 450 - 975 | 9.75 | 6 |
| 3 Thunder Spire | 975 - 1,575 | 11.25 | 10 |
| 4 Starlight Orbit | 1,575 - 2,325 | 12.9 | 12 |
| 5 Lunar Crater | 2,325 - 3,150 | 14.25 | 14 |
| 6 Zodiac Nebula | 3,150 - 4,050 | 15.0 | 15 |

- `ZonesConfig.CORRIDOR_LENGTH = 4050`. `StardustPerStud` and `WingPowerPerStud` are each `x 2 / 3` (written as `0.5 * 2 / 3` and so on, so the old value stays readable).
- `WingsConfig.StaminaSeconds x 1.5`: 7.5, 9.75, 11.25, 12.9, 14.25, 15.0. `Speed` and `Cost` unchanged.
- `SpawnPlan.PICKUPS_PER_ZONE` 2 -> 3. **My call:** the pickup `Amount`s are also `x 2 / 3`, because three pickups at the old amount would pay 1.5x per run. Stardust pickups are floored when paid, so 3 x 16 = 48 (was 2 x 25 = 50) and 3 x 266 = 798 (was 800); Moonstone is exact (3 x 8,000). Run-luck pickups keep the same total per run.
- Star Rings keep their 55-stud spacing, so a run passes 1.5x as many rings over 1.5x the distance.
- `FlightServer`: the run watchdog (`hardMaxS / maxSpeed + 8`), the reach formula and the landing cap all scale from the run's own budget, so no constant needed changing for the longer flights. The auto-return timer is reworked with the cutscene in P5.
- `DynamicHUDController` fallback length and `RemoteValidator` comment: 2700 -> 4050.
- `gate0` now checks: corridor 4,050; each zone's end is 1.5x the Day 2 end; Stardust, Wing Power and pickup totals per run equal Day 2; RefFlightTime and storm clouds per section; stamina x 1.5 with speed kept; `T1 full = 450`; `T6 Perfect >= 4050`; 57 storm clouds; 3 pickups per zone.
