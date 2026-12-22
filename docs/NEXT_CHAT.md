# Next chat: start here (2026-12-22)

## IN PROGRESS since 2026-12-21 evening: every animation as a film, title letters, new popups
The owner: "remake most if not all of the animations. For now be autonomous, I'm not going to review them until they're made"
(action-movie scale, slower, moving camera, big sets, effects, sound), a moving background per pet tier, and new canvas
comments. The plan with rules, scenes, tier identities and who owns which file: docs/FILM_PLAN.md. Shared camera:
src/client/Cine/Film.luau. Helpers run on Opus 5.6 at effort max, each through `python tools/studio_lock.py <name> -- <command>`;
they sync only their own paths and don't save or commit (the coordinator does). If the work stops, `git status` and
`git diff` show what each had touched:
- pet reveal worlds of the tiers Sacred to Secret (Pets/RevealWorlds; the tiers up to Mythic are done, a tier without a world
  plays Mythic's)
- wings, merge, index and gift films on their own sets (Cine/Sets*, Cine/Scenes, Cinematics, UI/CineUI); the Workshop's upgrade
  film (Cine/WorkshopFilm, WorkshopBeat)
- Sky Tree: nodes in front, wings behind them that change every few upgrades (UI/SkyTreeScreen, SkyTreeWings, SkyTreeLayout,
  the short films in Cine/TreeFilm); its big film when a group starts or the wings change (Cine/SetsTree)
- a moving world per pet tier (UI/TierScene, TierArt, PopScene, TierMoments, Pets/TierAura, Pets/PetPenLife, UI/PetsScreen,
  UI/IndexScreen)
- done and committed: the fall film up to the pick (Pets/FallFilm, FallStage, WakeReveal, WakeSets; sheets with tools/film_sheet.py),
  the pet reveal (Pets/RevealFilm and its header; tools/reveal_film.py), launch, arrival, homecoming, opening and flight moments
  (Cine/FlightFilm, MomentsFilm, TakeoffFilm, HomecomingFilm, HorizonFilm, OpeningFilm), pet animations (Pets/PetLife, PetMenuLife),
  title letters on all text (Shared/UI/Sculpt), loading flight, boost pill and dropdown, HUD buttons, Workshop
  model, sound library (AudioConfig, AudioController), Daily and Playtime Gifts windows, sky events as films (Cine/EventFilm,
  Flight/EventArrival), the hub's sky and the skies of sections 2 to 12, wing fronts, and a painted, moving scene behind every
  window, side card, popup and notice (UI/WindowScene, UI/SceneArt, tools/art/ui_scenes.py; see one without Studio with
  tools/art/scene_preview.py), the owner's rule of 2026-12-22: "make sure no backgrounds are stale solids"
Last in line (owner, 2026-12-22, "after everything else"): remodel the 12 wings, creative and unconventional shapes instead of
accurate feathers. All twelve are drawn (canvas 6-wings v6, tools/art/wild_wings.py) but not in the game: after the films, run the
generator without VW_OUT_ROOT, then tools/voxel_wings_swap.py, and check them on PC and phone, in flight and in the wing film.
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
