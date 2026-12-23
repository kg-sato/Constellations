# Next chat: start here (2026-12-22, evening)

## State
The owner audits the game in a new chat and starts new features there. Everything asked for on 2026-12-21 and 22 is built, committed on
this PC and in the saved place. Nothing after `a3c3f4e` is pushed: ask first, code only, no clips. The last round, with cards on the
canvas (`qa/canvas/*/STATUS.md`, lines with status review):

| The owner's words (2026-12-22) | What it is now | Look at |
|---|---|---|
| the villain "looks too round and not blocky"; clouds "poor at certain angles", "filled and not overlapped" | the storm and every cloud of the films are heaps of blocks fused into one closed skin; no picture of a cloud hangs in front of them any more | 1-rescue-loop v9, 18-flight-films v2 |
| "remake the asteroid falling animation", "the quality of the cutscene backgrounds" | burning rocks chase him through the storm, one goes up in a fireball of blocks; hills, a broken arch and thunderheads behind | 1-rescue-loop v9 |
| "the clouds in the reveal / captured" | the captured cloud and the little storm in its hollow, the storm plain, Epic's cyclone, the seas and banks of the reveal worlds; every painted sky in the films (the storm, golden hour, morning, Olympus, thunder, Sacred's dawn, Celestial's night, the sky that breaks for a Secret), the three sky events, flight sections 2 and 3, section 1's crash plain and the film sets (gift, merge, index, new wings, Sky Tree) show photographs of the same blocks. Still painted with round clouds: the hub's own day sky, which is flight section 1's too; its block twin is ready (`Morning` in Pets/FallStage), side by side on the canvas card 2-hub "sky-now-or-blocks" | 16-pet-reveal v3, 23-sky-events v2 |
| "slow down some of the cutscenes" | every film is 10 to 40 % longer and no shot flashes by (`Pace`, `Least` in Cine/Film); lengths in docs/FILM_PLAN.md | the films |
| the gift: "the bottom hollow", "go through any clouds" | the box stands on a gold floor with a star, the pets jump off it; it falls through three open rings of cloud and the nearest cloud stays more than 120 studs away; its chutes tear loose at the landing | 17-hub-films v2 |
| the wings: "pieces dont look the most attached" | all twelve pairs rebuilt: no loose piece is left (there were 380) and none that touches only at a corner (140), and each pair sits on a mount of its own on the back | 6-wings |
| "the music dims", "audios are being cutoff" | nothing turns the music down any more, one track crosses into the next, every sound rings out | 24-music |
| "can we get better music?" | four new tracks of one level: light, happy strings in the hub, an orchestra in flight; three spares in assets/audio/PICKS.md | 24-music |
| section popup, daily path, tree frames, button colours | the popup lies inside its border, the path is a stream of wind, clean round frames, no dark foot on the buttons | 12, 11, 13, 14 |
| "the concept of having a fun background" | every pack, gift, pair of wings, Settings row and offer has a moving figure built of its own small things (banknotes open like a peacock's tail, coins make a sun, flames a phoenix) | 22-backgrounds v3 |

Rules, scenes, lengths, tier identities and budgets of the films: docs/FILM_PLAN.md.

## Where each part is
- films in the real world with the player's own avatar: Cine/FlightFilm (runner), TakeoffFilm, HorizonFilm, MomentsFilm,
  HomecomingFilm, OpeningFilm, EventFilm; CloudWall is the wall of cloud three of them fly through. Test with tools/flight_clip.py and
  tools/first_run_shots.py
- films on sets far from the map: Cine/Sets (runner, slots, the hero's double), SetsForge (new wings), SetsFusion (merge), SetsHall
  (index), SetsGift (gift), SetsTree (Sky Tree), Cinematics (who may play when), UI/CineUI; test with tools/cine_clip.py
  (`real_*` cases press the real button); models with tools/art/film_sets.py, film_sets_tree.py and tools/film_sets_swap.py
- Workshop film: Cine/WorkshopFilm, WorkshopBeat; tools/workshop_film.py. The Sky Tree's small film: Cine/TreeFilm; tools/tree_film.py
- the fall and the pick: Pets/FallFilm, FallStage, Meteors (everything that burns), WakeReveal, WakeSets, CutsceneArt (hands out the
  models); tools/film_sheet.py. The pet reveal: Pets/RevealFilm (its header is the manual) and one world per tier in
  Pets/RevealWorlds; tools/reveal_film.py
- clouds, villain, rocks, fire: tools/art/blockkit.py (blocks fused into one closed skin), film_clouds.py, storm_blocks.py,
  film_props.py, reveal_clouds.py, ui_block_clouds.py (cloud pictures for the UI and the Zeus Storm); into the place with tools/cutscene_swap.py and tools/reveal_worlds_install.py
- a moving world and marks of its own per pet tier (no rings on the lawn, in no trick): UI/TierScene, TierArt, PopScene, TierMoments,
  Pets/TierAura, PetPenLife; tools/tier_shots.py
- painted, moving scenes behind every window, card, popup and notice: UI/WindowScene, UI/SceneArt, UI/Figures, tools/art/ui_scenes.py,
  figure_bits.py; see one without Studio with tools/art/scene_preview.py and figure_preview.py
- title letters: Shared/UI/Sculpt
- sound: Shared/AudioConfig (every key, the playlists), AudioController, assets/audio/PICKS.md; tools/film_mix.py works out offline
  how a film or a track is heard (`cuts` finds sounds that would be cut), tools/audio_check.py checks it in Play
- wings: twelve unconventional shapes; tools/art/wild_wings.py draws them, tools/voxel_wings_swap.py puts them in the place,
  Flight/WingMotion moves them, tools/wing_shots.py films any tier in the hub, in flight and at the shop
- skies: tools/section_sky.py (sections, events, films), section_sky_upload.py, reveal_worlds_art.py (the rare tiers' own), event_sky.py
  (Mythic's); tools/art/sky_clouds.py photographs the block clouds all round for the skies that show them
- captures of windows, notices, flight: tools/text_shots.py; everything at once before a save: tools/ship.py

## Rules that came up
- UI enters by moving, never by growing (scaled text is what costs). Beam and Trail pictures run bottom to top, so use the `_long` and
  `_strip` pictures. A new sky shows a quarter second after it is set. A skip is a click anywhere, with the sign in the black bar
  (owner, Day 16), no skip button. No tutorial arrows (owner, Day 21).
- No feature, sign, circle or line of text that was not asked for; copy the references; test input with real clicks
  (tools/pick_probe.py), not script seams (owner, 2026-12-21).
- Clouds and creatures are blocks, closed on every side, nothing passes through them (owner, 2026-12-22). Mesh pieces of 2,048 studs or
  more do not import; a painted mesh under Neon comes out brighter than painted (tools/art/film_props.py `glow` corrects it).
- `Atmosphere.Haze` stays 0: any haze lays one flat colour over the sky below the horizon and hides the ground painted there (seas of
  blocks, the Earth, the moon, the grid). Distance still fades by `Density`.
- A film that gets longer needs a longer limit on the server: PetsConfig WakeSeconds and Rescue.
- UI/Figures: the clover pinwheel keeps its five arms; with four it looks like a swastika.
- Pushed to main on 2026-12-22: code and game assets only. Clips, pictures and boards under qa/ stay on this PC (.gitignore; the repo
  is public). The local history from before, with the clips in it, is kept at refs/backup/main-with-clips-2026-12-22.

## Waiting on the owner
- The fall film (38 s) cannot be skipped in a new player's first three landings (their own rule from before it got longer).
- The loading screen keeps the low-poly clouds the owner picked (REF-021); the films' clouds are blocks now.
- The canvas review; the eight sounds to listen to first: PetYelp, PetJoy, SpiritCall, CrowdPets, MonsterGrowl, CueForge, CueGift, CueHome.
- Overdrive rewards (playtime gifts, island chests, tutorial, sections 2, 7, 10) give something that no longer exists.
- Sky Tree: gating between branches, its name, its place in the hub; whether every buy should get its big film.
- The films make a run longer, so money comes in slower per minute; prices are frozen until the balance pass.
- The OpenRouter image key is at the owner's spending limit; Figma AI credits ran out until 2026-12-23.
- Wing Workshop owner items: docs/superpowers/plans/2026-12-19-wing-workshop-closeout.md.
- Older items: Dev Product IDs are 0, the Shop pet overlap.

## Not checked
- Wings: left and right still pass through each other at the bottom of the strongest beats (the fall film, the launch slam, Flap
  Training, the upgrade film); Magma Core's inner skin meets the arms in the flare and the hop. Other avatar shapes and a phone were not
  filmed.
- A real phone (all phone checks ran in Studio's emulator), sound by ear, two players in the same film moment.
- On a phone the coins and stars behind the Index rewards are too small to make out (tiles about 20 px high).
- Eternal, Cosmic and Supreme have no pet yet: their films and tier effects were only seen on stand-ins.
- The fall film draws up to 149k triangles, the reveals up to 145k and the hub films up to 72k (85k with several gift pets), above their own
  budget of 60k; 60 fps here.
- The owner's fans: over the whole playtest of 2026-12-22 the game used 28 to 38 % of the graphics card and 2 to 4 % of the processor
  at 56 to 64 fps; the steady load was the canvas server (fixed the same day). A weak PC was not measured.
- Late in long Studio sessions the server sees the avatar 4-12 s late after effects are switched back on. The first 1.5 s of a launch are
  covered (FlightServer TAKEOFF_LAG); a lag that long later in a flight still refuses rings. Check with real clients.
