# S5 Wave 3: tutorial, Sky Salute UI, rested welcome (client UI only)

Read `COMMON.md`, GDD 6A and 6C, `Roblox Dev/Research/Game Design/FTUE, Co-Op Chemistry and Economy Pacing (2026-11-20).md`, `Roblox Dev/Research/UI/Non-Distracting HUD and Feature Inspirations (2026-11-20).md` before writing.

State at start (coordinator, 2026-12-07 ~02:40): your Wave 2 screens and the fix round are synced and pass UIValidate / offscreen / small-target checks on 7 aspects; 2-player soak PASS. `src/client/TutorialClient.luau` does not exist yet (ClientBootstrap ORDER already lists it and skips missing modules). HUDController now has a Studio-only `QAOpenScreen` attribute seam near the screen registration; keep it.

Server pieces already exist; do not change server files (ask in your report if you need a change):
- `HubAction "SetFtueStep" {Step}`: monotonic, at most +1 per call, 0..50. Reaching step 5 the first time sets `TutorialDone`, raises `OverdriveCharge` to `EventsConfig.Overdrive.TutorialGrant` (60) and logs funnel `TutorialOverdrive60Awarded`. Replicated attributes `FtueStep`, `TutorialDone`.
- Funnel steps logged by the server: SpawnJoined, FirstTimingLaunch, FirstLandingPetDrop, FirstPedestalEquip, FirstUpgrade, TutorialOverdrive60Awarded, FirstOverdriveActivated, Zone2Reached.
- `HubAction "TriggerSalute" {Target?}`: no Target = answer whoever saluted you within `EventsConfig.Salute.WindowSeconds`, else the nearest player within 25 studs. Remote `PlayerSaluted(source, boosted)` -> `ClientState.Signals.Saluted(source, boosted)`; boosted=true means both got the buff; attribute `SaluteBuffEndsUnix`. AudioController already plays SaluteClink; do not play it.
- `RestedSeconds` attribute + `HubAction "ClaimRestedBonus"`; HUD already has the Rested card.
- FlightClient already gives the 90 s first-join hazard grace.

Build (your files: new `src/client/TutorialClient.luau`; edit `HUDController.luau`, `DynamicHUDController.luau`, `UI/*` as needed):
1. **TutorialClient (GDD 6A, 0-180 s):** steps 1 walk to the pad (world arrow/beam to the LaunchPad + one short top pill), 2 first launch, 3 first landing pet, 4 place it on Pedestal 1 (beam to the player's plot pedestal 1; the Pets screen "PLACE ON #1" flow counts), 5 first upgrade (light cone to the Wing Shop / an affordable upgrade; this grants the 60% Overdrive), 6 show the Overdrive button once ("Tap to activate"). Advance with `SetFtueStep` only on real events (attributes/signals), never on timers alone. Resume from `FtueStep` on rejoin; nothing shows when `TutorialDone` and step >= 6. One instruction on screen at a time, short words, no modal walls, no pulsing red. Hide secondary chrome (Index, Daily, Shop cells, Auto-Delete) until step 5, then reveal it with a small pop (HUD Discipline 6C); Wings and Pets stay visible.
2. **Sky Salute UI (GDD 6C):** `[G]` key, gamepad ButtonY and a touch button (round, >= 44 px, right side above the jump button, only in the hub and only when another player is within 25 studs). Incoming salute: a small prompt "<name> saluted you! [G] Clink" for the window seconds. Boosted: a 15 s buff chip (icon + countdown) next to the Luck pill. Respect cooldown feedback from the HubResult reason.
3. **Rested welcome:** on join when `RestedSeconds` > 0, a positively worded small card ("Welcome back! You rested 3h 20m: +X% Stardust") anchored to the Rested card, auto-hides after 6 s; never blocks the pad.
4. **Dynamic HUD flight fade:** confirm DynamicHUDController fades calm chrome in flight and in Dynamic mode (GroupTransparency 0.75, snap to 0 on currency gain or hazard); fix only if it doesn't.

Rules: Scale-only, UIValidate rules, >= 44 px touch targets, bottom corners clear, Section 4 style (FredokaOne, black UIStroke, candy buttons). PerfStats-wrap per-frame code. No Studio. Report files, checks, unverified items, contract requests.
