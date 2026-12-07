# S2 Wave 3: flight feel polish (your Wave 1 files only)

Read `COMMON.md`, `docs/CONTRACTS.md` 4/5/8/11, GDD 4 and 6B, Tech Spec cutscene table (First-Time Gate Cross 0.7 s, Common-Epic 0.8 s, 1.5 s fall dive), `Roblox Dev/Research/Animation/` notes on hit-stop and camera if present, and `.claude/skills/roblox-animation-vfx/SKILL.md`, `.claude/skills/roblox-input/SKILL.md`.

You own: `src/server/Systems/FlightServer.luau`, `src/client/{FlightClient,CorridorVFXClient,CutsceneClient,CameraController}.luau`, `src/client/Flight/*`. Do not edit other files (LaunchUI is S5's: if the signed TOO EARLY / TOO LATE text or "FLAWLESS?" prompt is missing there, list it as a request).

State (coordinator, 2026-12-07 ~02:45, all on the real world with every mesh inserted): AutoTest "1:Perfect" flies, 8-10 pickups, dives onto the zone 2 slab, shockwave ring, reveal "Prism Fox", rewards card counts up, return to hub; 2-player soak PASS (8 flights, ShadowScore 0, 0 errors). Frames: `qa/flight/` (coordinator adds them) are from the MCP video capture. Your Wave 2 fixes (landing farm guard, position-tied claims, perfect-rate shadow, raycast landing, flight pose, WindLoop) are verified.

Audit your code against each item below, fix what is missing or off, and say per item: already met (cite file:line), fixed, or not possible:
1. Dive: 1.5 s head-first dive that ends exactly on the slab top (raycast), camera follows smoothly with no snap at touchdown, shockwave + LandingBoom fire on the touchdown frame (not before), pets pop above the floor target.
2. Sputter cue: StaminaLow -> sputter VFX + StaminaSputter sound start once, stop cleanly on landing/return; no stacking on repeated low events.
3. Launch juice (6B): 50-70 ms hit-stop that never freezes UI/audio, FOV 70 -> 66 (40 ms) -> SmoothDamp to 80+ by speed, 120 ms pad Highlight flash destroyed after, +6% pitch climb per consecutive Perfect (sound via `ClientState.PlaySfx(key, {Pitch=...})`). ReducedMotion disables shake/roll/FOV shifts.
4. Corridor comfort: roll <= 3 deg, zero head-bob, fog/haze draw distance > speed * 0.9 s (> 225 studs at 250 s/s) in every zone's lighting (read `src/server/WorldBuilder/Lighting.luau` and the client lighting module you own; if the fix belongs in WorldBuilder, request it).
5. First-time gate cross: 0.35x slow-mo 0.7 s barrier shatter, once per section, 1.5 s grace after.
6. Mobile and gamepad: touch steering (drag or thumbstick) and gamepad left stick steering both reach full bank; gamepad ButtonA works for the power/timing taps if the LaunchUI exposes it (S5 did gamepad power); no input works while `UIModalOpen` is true.
7. Cleanup: every connection, tween, Highlight, sound and VFX made during a flight is gone after ReturnToHub; second and third flights behave like the first (the soak flew 4 per player).

Rules: PerfStats-wrap per-frame code, no allocations per frame in hot paths, never trust the client on the server side, no Studio. Report files, per-item status, checks run, unverified items, contract requests.
