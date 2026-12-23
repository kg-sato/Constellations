# Next chat: start here (2026-12-23, morning)

## State
The owner's big list of 2026-12-22 (evening) and the notes that followed in the night are built, committed on this PC and in the saved
place. Nothing after `a3c3f4e` is pushed: ask first, code only, no clips. Cards on the canvas (`qa/canvas/*/STATUS.md`, lines with
status review):

| The owner's words | What it is now | Look at |
|---|---|---|
| "a better training system to be more fun and incorporate the updates in there" (chose the Wind Tunnel out of three playable sketches) | the training spot is the door to a wind tunnel: he flies it, feathers pay, gusts multiply, and the three wing upgrades are gates he flies through | 9-training v9 |
| "the wings ... its too literal", "remake 8 9 10 11 wings", "the far left design for Lunar crystal ... make that", "Thunderbolt needs less effects" | ten pairs are new: real wings, the theme only as a motif. 8, 9 and 10 have new themes and names (Frost Phoenix, Cyber Mecha, Void Raven); Lunar is REF-046; Magma and Astral stayed | 6-wings v9 |
| "the new tap to launch bar looks low quality again ... the UI doesnt really match" | one clean glossy tube with a pill for a marker, made like the Launch button under it | 25-launch-and-flight v5 |
| "the button / QTE of the presents UI ... looks a little clunky" | one round lime button with one smooth ring; the same button everywhere a quick press is asked (gift, merge, storm fight, the tricks in the flight films) | 11-rewards |
| "a QTE ... when your pulling the box", "add QTEs somewhere else" | the gift's ribbon is pulled with fast clicks; the merge and the storm fight have one timing ring; who does nothing gets the same | 17-hub-films v3 |
| "the fight / cloud cutscene", "variation ... as the player progresses", "asteroids / explosions" | a new fall film with three fights, five kinds of light, blasts of blocks; the reveal has five ways out of the cloud and eight endings | 1-rescue-loop v10, 16-pet-reveal v4 |
| "a visual queue of the pet going into your bag" | after a round the new pet flies into the Pets button | 3-pets-screen v7 |
| "The cloud cover isnt animated enough", "arriving in each section a little shorter", "an option to speed the next ones up", "use the salute less" | UI/CloudCover (blocks rush in, light, a pet's shadow, torn open), shorter arrivals, Cine/FilmSpeed (a round button in the lower bar, twice as fast, saved), new gestures | 18-flight-films v3 |
| "make buying in the skill tree much easier", icons, the wide cash pill | double click or tap buys; shapes, colours and pictures per branch | 13-upgrade-hut v9 |
| "still playable for the average child" at high speed | help that grows with the speed (Flight/BodyPose and the corridor code; CONTRACTS.md) | 25-launch-and-flight v3 |
| "The text / HUD ... looks a little cheaper", "its the background of the Icons" | solid squares in the Shop cards' colours, one edge colour, names inside, letters lit | 20-title-letters v3, 7-modifier-pill v6 |
| "keep it more simple and traditional for the animated backgrounds" | windows, gifts and offers have soft slow beams or one faint small sign; the ring behind the wings is gone | 22-backgrounds v4 |
| "the artstyle for everything is the same, the blocky cartoon one" | skies, loading clouds, smoke, dust, flames, clouds in flight, section cards, pet card clouds are blocks | 2-hub |
| "cuts / bugs in the music and vfx layering" | 282 faults in one 12-minute session, now 3 | 24-music v2 |
| "I just got 2x training ... it didnt show up on the dynamic island" | all four saved boosts sit on the island, in the hub and in the tunnel | 7-modifier-pill v5 |

Rules, scenes, lengths, tier identities and budgets of the films: docs/FILM_PLAN.md.

## Where each part is
- films in the real world with the player's own avatar: Cine/FlightFilm (runner), TakeoffFilm, HorizonFilm, MomentsFilm,
  HomecomingFilm, OpeningFilm, EventFilm; CloudWall is the wall of cloud three of them fly through. Test with tools/flight_clip.py and
  tools/first_run_shots.py
- films on sets far from the map: Cine/Sets (runner, slots, the hero's double), SetsForge (new wings), SetsFusion (merge), SetsHall
  (index), SetsGift (gift), SetsTree (Sky Tree), Cinematics (who may play when), UI/CineUI; test with tools/cine_clip.py
  (`real_*` cases press the real button); models with tools/art/film_sets.py, film_sets_tree.py and tools/film_sets_swap.py
- Workshop film: Cine/WorkshopFilm, WorkshopBeat; tools/workshop_film.py. The Sky Tree's small film: Cine/TreeFilm; tools/tree_film.py
- the fall and the pick: Pets/FallFilm, FallStage, Meteors (everything that burns), BlockFx (its bursts), FallFights (the three fights), FallLooks (colours per section), FallPoses, WakeReveal, WakeSets, CutsceneArt (hands out the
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
  how a film or a track is heard (`cuts` finds sounds that would be cut), tools/audio_check.py checks it in Play, tools/sound_trace.py records a session and lists every late, cut, doubled or drowned sound
- wings: tools/art/motif_wings.py (tiers 1 to 3), motif_wings_b.py (4, 6), motif_lunar.py (5) and motif_wings_c.py (8 to 11) draw them on the tools
  of wild_wings.py, which holds Magma, Astral and the checks, tools/voxel_wings_swap.py puts them in the place,
  Flight/WingMotion moves them, tools/wing_shots.py films any tier in the hub, in flight and at the shop.
  When a wing changes: the films' double keeps both sides apart with the REACH table in Pets/RevealDouble (tools/wing_reach.py prints it), and
  DynamicHUDController's SPAN holds each width, so that the stamina bar stands just past the tip
- skies: tools/section_sky.py (sections, events, films), section_sky_upload.py, reveal_worlds_art.py (the rare tiers' own), event_sky.py
  (Mythic's); tools/art/sky_clouds.py photographs the block clouds all round for the skies that show them
- training: Flight/WindTunnel (the flight and its look), TunnelRules (numbers), UI/TunnelUI, TrainingClient; models tools/art/wind_tunnel.py; tools/tunnel_shots.py
- quick presses: UI/QteUI; the launch bar: UI/LaunchUI; clouds between two places: UI/CloudCover; the films' speed: Cine/FilmSpeed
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
Small questions of this round (2026-12-23), each with what was chosen for now:
- The words "Click anywhere to skip" now hide while a quick-press button shows: they crossed its ring, and a click does not skip then.
- The soft rays behind the Speed, Flight Time and Power pictures in the new-wings film, and the plate under the Auto Launch pass's wings
  (they stay).
- Golden rings refill the dash, so a player who catches every ring flies tier 4 wings to the last section (as designed on Day 21).
- The opening film's arms-wide end and the raised arm of the Index statue went with the salutes; back if missed.
- After a gate in the tunnel the old notice "Wing Size level 4!" repeats what the big number just said (it stays).
- The wings painted behind the Sky Tree could be quieter: `qa/tree/question_quiet.jpg` (left now, right quieter).
- Shop prices in the sculpted letters too? `qa/canvas/20-title-letters/v2-question-shop-prices.jpg` (not done).
- Names of wings 8, 9 and 10 are new: Frost Phoenix, Cyber Mecha, Void Raven.
- What the wings shed was calmed with them: Lunar half as many slivers, Raven violet splinters and Mecha small green blocks instead of
  stars, Frost Phoenix and Raven feathers in the wind tunnel; the lights on 5, 6, 8, 9 and 10 are darker. Back if missed.
- By ear: the breath before a hit, and the music about 2 dB louder. Listen first to the gift film, the thunder of the third new section,
  the wing forge.

Older:
- The fall film (38 s) cannot be skipped in a new player's first three landings (their own rule from before it got longer).
- The canvas review; the eight sounds to listen to first: PetYelp, PetJoy, SpiritCall, CrowdPets, MonsterGrowl, CueForge, CueGift, CueHome.
- Overdrive rewards (playtime gifts, island chests, tutorial, sections 2, 7, 10) give something that no longer exists.
- Sky Tree: gating between branches, its name, its place in the hub; whether every buy should get its big film.
- The films make a run longer, so money comes in slower per minute; prices are frozen until the balance pass.
- The OpenRouter image key is at the owner's spending limit; Figma AI credits ran out until 2026-12-23.
- Wing Workshop owner items: docs/superpowers/plans/2026-12-19-wing-workshop-closeout.md.
- Older items: Dev Product IDs are 0, the Shop pet overlap.

## Not checked
- Wings: the strokes of tiers 1 to 6 and 8 to 11 stop before left and right meet (measured offline); Magma Core's inner skin still meets
  the arms in the flare and the hop. Other avatar shapes, Reduced Motion and other players in the wind tunnel were not filmed with them.
- A finger on the dash button while it is still charging (a hint should show), and a gamepad anywhere.
- The films' speed button does not shorten the greeting (3 s) and the way home (1.6 s) after a reveal; both can be skipped with a click.
  A take-off gets faster only until he leaves the ground and an arrival only until its last second: he flies no faster than his wings.
- A real phone (all phone checks ran in Studio's emulator), sound by ear, two players in the same film moment.
- On a phone the coins and stars behind the Index rewards are too small to make out (tiles about 20 px high).
- Eternal, Cosmic and Supreme have no pet yet: their films and tier effects were only seen on stand-ins.
- The fall film draws up to 149k triangles, the reveals up to 145k and the hub films up to 72k (85k with several gift pets), above their own
  budget of 60k; 60 fps here.
- The owner's fans: over the whole playtest of 2026-12-22 the game used 28 to 38 % of the graphics card and 2 to 4 % of the processor
  at 56 to 64 fps; the steady load was the canvas server (fixed the same day). A weak PC was not measured.
- Late in long Studio sessions the server sees the avatar 4-12 s late after effects are switched back on. The first 1.5 s of a launch are
  covered (FlightServer TAKEOFF_LAG); a lag that long later in a flight still refuses rings. Check with real clients.
