# Next chat: start here (2026-12-21)

## IN PROGRESS since 2026-12-21 evening: every animation as a film, title letters, new popups
The owner: "remake most if not all of the animations. For now be autonomous, I'm not going to review them until they're made"
(action-movie scale, slower, moving camera, big sets, effects, sound), a moving background per pet tier, and new canvas
comments. The plan with rules, scenes, tier identities and who owns which file: docs/FILM_PLAN.md. Shared camera:
src/client/Cine/Film.luau. Helpers run on Opus 5.6 at effort max, each through `python tools/studio_lock.py <name> -- <command>`;
they sync only their own paths and don't save or commit (the coordinator does). If the work stops, `git status` and
`git diff` show what each had touched:
- fall scene (Pets/WakeReveal, WakeSets, StormClouds, CutsceneArt, UI/RescueUI, CutsceneClient); pet reveal (Pets/RevealFilm,
  RevealWorlds, RevealStage, UI/RevealUI); wings, merge, index and gift films (Cine/Scenes, Cinematics, UI/CineUI); launch,
  arrival, homecoming and opening (FlightClient, UI/LaunchUI, Tutorial/*); sound (AudioConfig, AudioController)
- pet animations (Pets/PetLife, PetMenuLife, PetPenLife, UI/PetsScreen, UI/IndexScreen); tier worlds (UI/TierScene, TierArt)
- Workshop model: done, commit 666ba0c; its helper now makes the upgrade film (Cine/WorkshopBeat)
- Sky Tree as a pair of wings (UI/SkyTreeScreen); Daily and gifts windows (UI/DailyScreen, PlaytimeScreen)
- the coordinator: done and committed: title letters on all text (Shared/UI/Sculpt, SculptFont, tools/art/title_font.py), loading
  flight, boost pill, hover card and HUD buttons. Built and checked, commit with the tiers helper's TierScene and TierArt: section
  popup and pet card (UI/SectionCard, UI/PetCard, UI/RevealUI, tools/art/zone_art.py)
The skip sign stays "Tap anywhere to skip" (owner, Day 16: no skip button, a sign like Steal an Egg's); it sits in the black bar.
The game place holds all of this but is not saved yet: finish the half-made parts, run ship.py with the smoke test, then --save.
The OpenRouter image key is at the owner's spending limit; use Blender or painted art.

Pushed to main: a28650d. Later commits are local; ask before pushing.

The owner's 13 fixes: docs/superpowers/plans/2026-12-21-owner-fixes.md. Rows 1 to 8 and 13 are in the game. The owner then said
"build all of the things on canvas", so rows 9 to 12 are being built from these boards: fall scene and villain
(10-motion-storyboards/v4-01, 1-rescue-loop/v7), pet reveal (v4-02, v4-03), loading screen (done: src/first/LoadingScreen.client.luau
plays 8-loading-screen/v7-3d-flight with the player's own avatar; captures with tools/loading_shot.py) and the Workshop (done).

Owner rules from that day: no feature, sign, circle or line of text that was not asked for; copy the references; test input
with real clicks (tools/pick_probe.py), not script seams.

Waiting on the owner:
- Wing Workshop owner items: docs/superpowers/plans/2026-12-19-wing-workshop-closeout.md.
- Older items: Dev Product IDs are 0, DailyScreen blues, the Shop pet overlap, and reveal pets have no outline.

Known risks to check:
- Late in long Studio sessions, after effects are switched back on, the server sees the avatar 4-12 s late. Check with real clients.
  The first 1.5 s of a launch are covered since 2026-12-21 (FlightServer TAKEOFF_LAG); a lag that long later in a flight still refuses rings.
