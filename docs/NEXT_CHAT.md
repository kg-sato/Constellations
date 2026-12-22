# Next chat: start here (2026-12-22)

## State
The owner asked on 2026-12-21: "remake most if not all of the animations. For now be autonomous, I'm not going to review them until
they're made" (action-movie scale, slower, moving camera, big sets, effects, sound), a moving background per pet tier, the title's
letters everywhere, a cleaner HUD, and on 2026-12-22 no flat backgrounds anywhere and new, unconventional wings. All of it is built,
committed and in the saved place. The owner reviews it on the canvas (`qa/canvas/*/STATUS.md`, lines with status review) and changes
follow from there. The plan with rules, scenes, tier identities and budgets: docs/FILM_PLAN.md.

Where each part is:
- films in the real world with the player's own avatar: Cine/FlightFilm (runner), TakeoffFilm, HorizonFilm, MomentsFilm,
  HomecomingFilm, OpeningFilm, EventFilm; test with tools/flight_clip.py and tools/first_run_shots.py
- films on sets far from the map: Cine/Sets (runner, slots, the hero's double), SetsForge (new wings), SetsFusion (merge), SetsHall
  (index), SetsGift (gift), SetsTree (Sky Tree), Cinematics (who may play when), UI/CineUI; test with tools/cine_clip.py
  (`real_*` cases press the real button); models with tools/art/film_sets.py, film_sets_tree.py and tools/film_sets_swap.py
- Workshop film: Cine/WorkshopFilm, WorkshopBeat; tools/workshop_film.py
- the fall and the pick: Pets/FallFilm, FallStage, WakeReveal, WakeSets; tools/film_sheet.py. The pet reveal: Pets/RevealFilm (its
  header is the manual) and one world per tier in Pets/RevealWorlds; tools/reveal_film.py
- a moving world and marks of its own per pet tier (no rings on the lawn, in no trick): UI/TierScene, TierArt, PopScene, TierMoments, Pets/TierAura, PetPenLife; tools/tier_shots.py
- painted, moving scenes behind every window, card, popup and notice: UI/WindowScene, UI/SceneArt, tools/art/ui_scenes.py; see one
  without Studio with tools/art/scene_preview.py
- title letters: Shared/UI/Sculpt. Sounds: AudioConfig, AudioController, assets/audio/PICKS.md
- wings: twelve unconventional shapes; tools/art/wild_wings.py draws them, tools/voxel_wings_swap.py puts them in the place,
  Flight/WingMotion moves them, tools/wing_shots.py films any tier in the hub, in flight and at the shop
- skies: tools/section_sky.py, section_sky_upload.py, event_sky.py
- captures of windows, notices, flight: tools/text_shots.py

Rules that came up: UI enters by moving, never by growing (scaled text is what costs). Beam and Trail pictures run bottom to top, so
use the `_long` and `_strip` pictures. A new sky shows a quarter second after it is set. A skip is a click anywhere, with the sign in the black bar
(owner, Day 16), no skip button. No tutorial arrows (owner, Day 21).

Pushed to main on 2026-12-22: code and game assets only. Clips, pictures and boards under qa/ stay on this PC (.gitignore; the repo is
public). The local history from before, with the clips in it, is kept at refs/backup/main-with-clips-2026-12-22. Ask before pushing.

Owner rules from 2026-12-21: no feature, sign, circle or line of text that was not asked for; copy the references; test input with real
clicks (tools/pick_probe.py), not script seams.

## Waiting on the owner
- The canvas review; the eight sounds to listen to first: PetYelp, PetJoy, SpiritCall, CrowdPets, MonsterGrowl, CueForge, CueGift, CueHome.
- Overdrive rewards (playtime gifts, island chests, tutorial, sections 2, 7, 10) give something that no longer exists.
- Sky Tree: gating between branches, its name, its place in the hub; whether every buy should get its big film.
- The films make a run longer, so money comes in slower per minute; prices are frozen until the balance pass.
- The OpenRouter image key is at the owner's spending limit; Figma AI credits ran out until 2026-12-23.
- Wing Workshop owner items: docs/superpowers/plans/2026-12-19-wing-workshop-closeout.md.
- Older items: Dev Product IDs are 0, the Shop pet overlap.

## Not checked
- A real phone (all phone checks ran in Studio's emulator), sound by ear, two players in the same film moment.
- Eternal, Cosmic and Supreme have no pet yet: their tier effects were only seen on stand-ins.
- Fall and reveal films draw up to 155k triangles, above their own budget of 60k; 60 fps here.
- Late in long Studio sessions the server sees the avatar 4-12 s late after effects are switched back on. The first 1.5 s of a launch are
  covered (FlightServer TAKEOFF_LAG); a lag that long later in a flight still refuses rings. Check with real clients.
