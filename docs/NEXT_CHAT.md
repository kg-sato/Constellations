# Next chat: start here (2026-12-25)

## State
The owner's lists of 2026-12-23 and 2026-12-24 are built, committed on this PC and in the saved place, on top of the big list of 2026-12-22. Pushed up
to `139462e` on 2026-12-24; since then every finished commit is pushed at once with tools/push.py. Cards on the canvas (`qa/canvas/*/STATUS.md`, lines with status review):

| The owner's words | What it is now | Look at |
|---|---|---|
| "Why is the cloud cutscene ... so much higher quality ... compared to the introduction one" | the good ones are pictures of block clouds rendered with real light (UI/CloudCover); the opening flew through plain 3D blocks in flat light. It changes places behind the same clouds now, also on a skip | 18-flight-films v4 |
| "I really liked that look of the clouds, for other parts ... even if its not clouds" | the same soft light (shade with violet seams) is painted into the hub, the twelve sections, the gates and the film sets | 2-hub v7 |
| "rework the loading screen and add some tips" | he flies through the block clouds, a glossy bar with the percent, true tips that slide by, and the clouds tear open at the end | 8-loading-screen v10 to v13 |
| "the way the wings move with the character when walking around in the hub" | the wings follow a calm copy of the body, trail after a turn and blend between poses | 6-wings v10 |
| "Make forge / wing upgrade scene a little shorter" | 26.5 s is 21.2 s, the later ones 9.7 s are 7.7 s | 17-hub-films v4 |
| "The gifts should open a little faster for the small ones" | the reward is there 1.4 s after the click (was 2.1), without the four stops | 17-hub-films v4 |
| "I still dont like the wing icon and golden outlines for the skill tree icons" | a real wing instead of the arm, everywhere; a level that can be bought has an edge in its own colour and rises and falls | 13-upgrade-hut v10 |
| "hard to see the cash you have on the UI itself" | money is the first row; the Wings window shows it too. Its plate and its bigger row went the same evening ("Remove the backghround for the cash and make sure everything in that corner is the same size"): money, luck and wing power stand alike, no backgrounds | 7-modifier-pill v7 |
| training: "hard to see where the coins are", "new model", "Remake that whole thing", "doesnt take up enough space", "easier to afk" | a calm cloud valley that fills the screen, big gold coins, three new gates and a wind gate to start in; it flies itself and takes the cheapest open upgrade, any touch takes over; Roblox's player list is hidden meanwhile | 9-training v10, v11 |
| "The models for the training still arent the best, try and rework them" (evening) | every model of the training is new: a stone ring with wings and a whirl of wind to start in (three looks), a deep valley of soft clouds with floating islands (temples, blossom trees, waterfalls), hoops with golden wings, coins with a wing on them, gates carrying golden wings, a winged shoe and a winged stopwatch, a storm cloud with a face, winged padlocks; the four pictures on the screen are photographs of the same models. How it plays is unchanged | 9-training v12 |
| "Make it weaker" (the Wing Aura, evening) | from 18 upgrades its glow lay like a pale veil over the whole hub while the player stood; it is about 60% weaker there (Flight/WorkshopFx, WsAuraWide), in flight as before | 9-training v12 |
| "outline of color for the moving part that goes beyond the pill border" | the marker and its light stay inside the tube | 25-launch-and-flight v6 |
| "the launch power thing ... display the animated background of each selected section" | the section's own scene moves behind the slider and never starts over | 25-launch-and-flight v6, 22-backgrounds |
| "The background / setting model for the pet reveal section needs some work" | a ruined garden in the sky: round stone floor, columns, a winged arch, isles; one per tier | 16-pet-reveal v5 |
| "Move the You found really rare pet popup to the top", "name ... Higher", "pet size ... 5x - 7x", "increase odds for other mutations" | the notice sits in the top row and takes turns with the offer cards; a sign glides above the tallest pet of its pen; sizes 1x to 7x (a pen draws what it has room for, beside its player, following and in the crater after a rescue, it is at most 3.75x: `PetsConfig.BesideScale`); just under half of all pets get a mutation | 15-pet-animations v5, 2-hub v8 |
| "Upgrade / add more gamepasses, purchases, or bundles", "a exclusive bundle on release that only has a limited amount of a certain pet" | eight new, four better; the Release Bundle has 1,000 numbered Angel Capybaras. The owner picks: docs/SHOP_CHOICES.md; every new Id is 0 until then | 4-shop v5, 15-pet-animations v4 |
| "a afk / offline bonus ... should also slightly upgrade the tree aswell as training" | "Welcome Back!": money, wing power and a level or a filled bar on the Sky Tree for the time away | 11-rewards v8 |
| "Some of our animations / cutscenes are repetitive ... The forge cutscenes are basically all the same" and "Make sure that ... they are all unique, non repetitive so that its never boring" (2026-12-23, evening) | ten new wing films, each with a place and a story of its own (the forge is Magma Core's alone); every section greets him in its own way; Zeus Storm and Eclipse are new; whatever comes often has versions that take turns: falls, reveals, take-off, coming home, known sections, Workshop, Sky Tree, merges, gifts, Index pages, small gifts. The money's plate is gone and the corner is even | 17-hub-films v5, 18-flight-films v5, 16-pet-reveal v6, 13-upgrade-hut v11, 1-rescue-loop v11, 11-rewards v9, 23-sky-events v3 |
| "a 2 week limited event with rewards(1 ... similar to the heavenly potion in sols rng ...)", "a event that occurs every 30 min because of the LTM" (2026-12-24) | **Frostfall**: Boreas, the winged north wind, comes at every full and half hour for five minutes, every flight then pays Snowflakes, and his sleigh in the hub sells the Olympus Potion (x1,000 luck for the next rescue), the Frost Mammoth and the Snow Leopard, a frozen pet, Freeze a Pet for one of his own, a snow trail for his wings, and boosts. The two weeks start by themselves on release day, with the first player who is neither the owner nor a friend of theirs (in Studio it always runs): docs/FROSTFALL.md | 26-frostfall v1 |
| The list of 24 points of 2026-12-24 (evening): section films once, event film, Sky Tree with one film, reveals for all, aim assist, workshop inside the training, shorter fall, wing tiers to skip, pens and trainers that grow, closed half circle, Performance Mode, more in the event shop, no Overdrive | every point with its words, the decision and the files: docs/superpowers/plans/2026-12-24-owner-list.md | lines dated 2026-12-24 on the cards 1, 2, 6, 9, 11, 13, 16, 18, 21, 25, 26 |
| "Do testing much less (1 major test after like 3 major feature changes ...)" (2026-12-24) | between two big tests only the checks that need no Play: `tools/luau_blocks.py`, gate0, compile | |
| "record every single piece of progression and a timestamp ... walls players might hit" (2026-12-25) | `tools/progress_log.py`: `sim` lets many simulated players through the real rules, `live` writes down whoever plays in Studio, `full` lets a bot play the whole game on film | `qa/progress/progress.html`, clips in `qa/progress/full/` |
| "~2-3 minigames tor the first few sections each and then scale up from there but dont make it too exponential" | wing prices and flight times set together (`WingsConfig.luau`, note at the top): 1, 2, 3, 4, 2, 6, 8, 3, 8, 3, 9 flights in sections 1 to 11, section 12 after about an hour (simulator). A bot in the real game, 2026-12-25: section 12 after 81 minutes and 51 flights, section 4 took 9 flights and 11 minutes, films filled about 64 % of the time (it never skips one); cheaper fourth wings did not shorten section 4 in the simulator, so the price stayed | the same page |
| "detail of the map and quality checking of them is much higher" (2026-12-25) | seven section walls rebuilt, new land around the hub, railing, plants, column feet; `tools/map_check.py` finds flat, black or glowing views, flickering faces and hanging things | `qa/map_after/sections_1.jpg`, `sections_2.jpg`, `sheet.jpg` |
| "make our wings more animated" (2026-12-25) | every tier has its own life on the ground: a breath from shoulder to hand, small acts, answers to starting, stopping, jumping and landing, light that runs through it (`WingMotion.luau`) | `qa/progress/wings/` (one clip a pair, `tools/wing_film.py`), `tools/wing_motion_check.py` |
| "create 2-3 more rarities and increase the sections to 16", "secrets arent in every area", "Boost chances for mutations ... increase natural/base pets ... linear" (2026-12-25) | sections 13 Sandglass Tomb to 16 First Light with walls, props, skies, gates, pets, arrival and shop films; Ascended and Primordial above Secret with a reveal world each; the rarest pet of a section climbs one rung every two sections (Sacred 1-2 ... Secret 13-14, Ascended 15, Primordial 16; since the evening, before that Secrets stood in 4, 8 and 12); the shown "1 in N" table is untouched. Plan and all numbers: `docs/superpowers/plans/2026-12-25-sixteen-sections.md` | `qa/reveal_film/`, `qa/lab/` |
| "the time it takes for each section is linear until 10, then they get a boost via the new feature and then it scales linearly again" (2026-12-25) | wing prices and stamina set with `tools/pace.py`; from section 10 on they count on the pet airship's crates | `WingsConfig.luau`, note at the top |
| "Increase how animated our wings look and its quality" (2026-12-25) | seven pairs richer, all 16 with bones: every feather, pane or fin moves by itself, each pair in its own way (`tools/art/wing_bones.py`, `WingMotion.luau`) | `qa/wing_bones/` |
| the list of 2026-12-25 (evening): Secrets in order, friendlier Boreas, friend boost bottom left, no salute, upgrade cards left, placed pets, no upgrade pad, no magma look, performance mode | `docs/superpowers/plans/2026-12-25-owner-list-2.md`. Boreas is a small snow spirit; Pen Income is bought at the gold windmill on the training machine; the Pets window begins with "In Your Pen"; Top Speed is violet instead of red | `qa/boreas/`, `qa/tunnel/`, `qa/d22_pets/`, `qa/offer/`, `qa/performance_mode/` |
| "care less about being good at the minigame", "not spend 1 min getting there", "Something similar to pet trips", "Build all three" (2026-12-25, night) | **warp launch**: a flight starts just before the section he does not know yet, or 9 s before his wings' end, about 15 s in all with the takeoff; the skipped rings are paid. **Safe landing**: wings and training alone decide the distance; rings, pickups and a Perfect start add luck and money, a cloud only tumbles him, and with no hand on the stick the wings fly round the clouds. **Pet airship** from section 10: spare pets are the crew, a crate every 5 minutes, offline too (remade the next day, see below). Rules: `docs/superpowers/plans/2026-12-25-warp-safe-airship.md`; test: `tools/warp_ship_e2e.py` (`--dock` = without the flights). The pier stands in the hub's north-east corner; its ship is away while a crew sails (`Flight/AirshipDock.luau`), the models come from `tools/art/airship.py`. The world has 7,439 of its 7,500 parts | `qa/warp_ship/` |
| "Rework the airship to boost the minigame and how it makes money instead of making a seperate money source" (2026-12-28) | **a crate is a boost for one flight** (`AirshipConfig.Boost`, `data.Airship.Boosts`, `AirshipServer.TakeBoost`, used by `FlightServer` at a landing that counts): its pay times 9 and more, some with luck for its rescue; what waits stands in the pill. No money in crates any more; `tools/pace.py` gives the same time to the last wings |
| "Remake the ship to have a better UI and features. and retest for bugs aswell as difficulty scaling" (2026-12-26) | **the ship remade**: seven trips, a new one with every section from 10 on (money, 2x Luck, Wing Power, a pet, treasures, golden crates, rainbow crates); golden crates pay double, rainbow ones five times; 14 treasures to collect, each +3 % crate money; three upgrades (Faster Trips, Bigger Crates, More Crew) in place of the one ship level; pets of the trip's own section carry more; OPEN ALL. The window: the living ship with its crew over the trip's sky, tabs for trips, crew, upgrades and treasures; the crew also stands on the ship in the hub. Numbers: `AirshipConfig`; a save of the first ship is taken over (`AirshipServer.Settle`). Wing prices and stamina were fitted again | `qa/warp_ship/` |
| "The top bottom and top feather thing for a sacred doesnt look the best, make sure that if anything covers the screen, its animatred and high quality", "The icon for the unlocked woods section is also off centered", "make the pill place above the popup instead of below" (2026-12-26) | the nine rare reveals grow a living edge out of the black bars: rendered pieces that each move on their own (Pets/RevealWorlds/RareEdges, its table ROWS has a row per layer; pictures tools/art/edge_pieces.py; see a layout without Studio: tools/edge_preview.py); a storm hit in flight rolls block clouds in from all sides (Cine/MomentsFilm); the World Tree stands in the middle of its icon; "the pill" is the boost pill: it stays at the top and offer cards and rare-pet banners come in under it (HUDController.layoutEvents) | `qa/reveal_edges/`, `qa/pill/` |
| The list of 2026-12-26 (night): "make section 8 a little longer", "make the rarities higher in the reveal but not gameplay", "shouldnt be longer than 3 seconds to get back", "the tree itself needs some work", "a sign on the pen like normal", "the teleporter ... isnt creative enough", "slowly ... autonomous", "present reveal shouldnt haew a seperate rarity reveal", "rewrads ... instead of money", "a diagonal icon shifting in the background", "First area should only have up to mythic ... similar to a ladder", "check through all audio" | **rarities climb a ladder**, section 1 ends at Mythic, 16 at Primordial; the shown 1 in N is 100K for Sacred and x10 a rung, the true chances are `Chance`. Wing prices come from a fit that needs no Studio (`tools/pace.py`, `tools/pace_fit.py`, `tools/econ_local.py`). Way home 3 s; black bars 6 %; a carved Sky Tree as wide as its window; Pen Income at a sign on the pen; the training gate is a dragon round a whirl of wind; the better the wings, the more they fly by themselves; presents show their pet in their own film; chests and days give pets and boosts; boost cards with their own icon drifting; a loading screen with a tip card; every sound measured (assets/audio/LEVELS.md), festive music while Boreas is there. Every pass, product and skill is tested by `tools/perk_e2e.py` | qa/t1226, qa/lab/joba_*, qa/loading_1226 |
| "Sure, then improve some models background assets, map look, vfx, background music and more", "make the portals look cooler" (2026-12-26, late) | **portals**: each of the gate's five looks has a sky of its own (`tools/art/portal_pictures.py`), with turning arms of light, flying blocks and a rim that wakes up as the player comes near (`Flight/PortalFront.luau`). **Landings by luck** (`PetsConfig.GetsWholeFilm`): an owned pet about 12 s, an ordinary new one about 17 to 25 s, the whole film only for the first landing in a section and really rare pets. **Scenery**: five new section walls, new frames in sections 7, 8 and 9, new light in ten sections, plants and floor in the pens. **Effects**: air of its own in sections 4 to 12, new gate crossing and ring pick-up. **Music**: ten new tracks, it changes as the player gets further (`AudioConfig.Chapters`) | `qa/look1227/portals2.jpg`, `cov_after1.jpg`, `cov_after2.jpg` |
| "cant see the next section unless its throufh the portal", "3 sec max, remake it", "the dragon dosnt fit ... remake the whole thing" (2026-12-26, late) | **gate walls**: every section ends in a wall of its own blocks with the next gate in its middle (`tools/art/gate_walls.py`; `tools/gate_wall_check.py` says how much of the next section shows beside a gate, 1.5 minutes, no Play). **New zone**: one moment of 2.5 s for all sections (`Cine/HorizonFilm`), he never stops flying. **Training gate**: two feathered wings whose arms are the ring round the whirl, no dragon; the wings beat for the owner who comes near and the ring's cloud blocks turn | `qa/gates1227/sheet_game.jpg`, `qa/zone1227/r1.jpg` to `r4.jpg`, `qa/portal1227/new_portals.jpg` |
| "the new loading screen doesnt look at good. remove the capybara and maybe make a festive themed version" (2026-12-31; it replaces the capybara of 2026-12-27) | while Frostfall runs a winter night: `tools/art/loading_winter.py` (sky, northern lights, snow, pines, presents), `tools/art/logo_v6.py winter` (the name with snow and a red hat); afterwards the sunny sky, which `FrostServer` switches on with the attribute `SeasonOver` of the script. No mascot in either. `tools/loading_preview.py <folder> [phone] [plain]` shows both without Studio | 8-loading-screen |
| "Do a full audit of everything" (2026-12-27) | the list, the state of every line, what was found and what the owner must do before publishing: `docs/RELEASE_AUDIT.md` | `qa/audit1227/` |

Rules, scenes, lengths, tier identities and budgets of the films: docs/FILM_PLAN.md. Which film has which versions: docs/FILM_VARIETY.md section 10.
What every film looks like in one line each: docs/FILM_LEDGER.md, to read before a new one is built. The wing films: docs/SET_FILMS.md.

## Where each part is
- films in the real world with the player's own avatar: Cine/FlightFilm (runner), TakeoffFilm, HorizonFilm, MomentsFilm,
  HomecomingFilm, OpeningFilm, EventFilm; CloudWall is the wall of 3D cloud the take-off flies through
  (the opening changes places behind UI/CloudCover). Test with tools/flight_clip.py and
  tools/first_run_shots.py
- test any film without starting Play for each: tools/film_lab.py (its header is the manual); tools/film_alike.py finds two that look alike,
  `--moves` a body move used too often; a test picks a version with the player attribute QAFilmWay
- versions that take turns: Cine/TakeoffWays, HomeWays, FusionWays, GiftWays, EventWays,
  MomentsFilm (TUMBLES); Pets/FallOpenings, FallEndings, FallEndingsStar, RevealWays (and RevealWay*), RevealWorlds/Takes,
  LastPictures, GreetWays (how they leave the reveal's picture; the whole way home, 3 s at most: header of Pets/WakeReveal); Flight/TunnelBeats (the ways into the training and out of it); UI/PopWays, CloudCover (clouds between two places),
  PetToBag (a new pet into the Pets button).
  A section seen the first time: Cine/HorizonFilm, 2.6 s for every section, a row each in its table LANDS (its title: UI/CineUI.ZoneTitle); events: Cine/EventStorm, EventEclipse, EventFrost; what Frostfall is, once a season: Cine/FrostIntro
- Frostfall, all of it (server, giant, sleigh, potion, mammoth, window, checks): docs/FROSTFALL.md, "Where each part is"
- films on sets far from the map: Cine/Sets (runner, slots, the hero's double), one module and one pack of models per pair of wings
  (SetsRainbow, SetsThunder, SetsJets, SetsMoon, SetsStars, SetsForge, SetsPhoenix, SetsArcade, SetsRavens, SetsOlympus, SetsGlass, SetsTomb, SetsGrove, SetsLagoon, SetsDawn; tools/art/wing_sets_*.py), SetsFusion (merge), SetsHall
  (index), SetsGift (gift), SetsCallBack (CALL THEM BACK!), SetsBundle (the pet of a bundle), Cinematics (who may play when), UI/CineUI; test with tools/cine_clip.py
  (`real_*` cases press the real button); models with tools/art/film_sets.py, hub_sets.py (shrine, golden hall, the gift's ribbon) and tools/film_sets_swap.py
- what a join opens, one after the other: HUDController.Start; the present of a new day first (`today`, State.DailyDue holds all else back), then the welcome and the offers
- the training's only film: Cine/ReachFilm, 3.5 s, the section a new level reaches, in that section (2027-01-01; film_lab.py reach2 to reach16; TrainingClient asks for it). The Sky Tree's only film, walking up to it: Cine/TreeFilm; tools/tree_film.py
- the fall and the pick: Pets/FallFilm, FallStage, Meteors (everything that burns), BlockFx (its bursts), FallOpenings (two ways into the fire), FallEndings (three landings), FallLooks (colours per section), FallPoses, WakeReveal, WakeSets, PickStage (the pick), CutsceneArt (hands out the
  models); tools/film_lab.py (open<n>, end<n>, fall_s). 13 s whole, 3 s every day; a click skips it from a player's second landing on, the first plays whole. The pet reveal: Pets/RevealFilm (its header is the manual) and one world per tier in
  Pets/RevealWorlds; tools/reveal_film.py. Since 2026-12-31 the fall, the pick and the reveals are one look: dark, one strong light behind (Pets/FallAir; its head is the manual), and from Legendary up
  the pet is a giant seen from the ground (RevealWorlds/LookUp, its head is the manual; a new or rebuilt pet: `film_lab.py <name> giants_<Id>`, and if its eyes are hidden when it bends down, a number in FACE_AT).
  Two or more pets: after the first one's film he rubs his eyes, and all of them stand in a row, each with its
  card (Pets/AllOfThem, UI/PetCard.Small; cases `:row-3`, `:only`)
- a pet in a present (playtime gift, chest, days 2 to 6) is shown inside the gift film by its own card and nothing follows (2026-12-26: `who` in Cine/SetsGift; a repeat within 25 s: its card
  alone, Scenes `Unbox.Brief`); what gifts, chests and days hold: `Gifts` in EventsConfig, opened by HubServer `openGifts`
- a pet that comes without a landing (day 7, Frostfall's shop, bundles, a call-back) gets the same reveal in the hub: scenes
  with `Reveals` in Cinematics and Cine/Scenes; tools/cine_clip.py giftpet giftpets daily7 eventpet bundle backpets. The way home after a landing, with its
  seconds: tools/film_lab.py greet (_all, _back, _k ...)
- soft light on the world's models (the look of the cloud pictures): tools/art/relight.py paints soft shade with violet seams into a model's
  colours, tools/world_light.py `bake <files>` uploads it and `put` swaps the meshes in the place (assets/models/light.json). A model that is
  rebuilt comes back flat: bake it again. Not lit on purpose: glowing parts, pets, wings (they got smudges)
- clouds, villain, rocks, fire: tools/art/blockkit.py (blocks fused into one closed skin), film_clouds.py, storm_blocks.py,
  film_props.py, reveal_clouds.py, ui_block_clouds.py (cloud pictures for the UI and the Zeus Storm); into the place with tools/cutscene_swap.py and tools/reveal_worlds_install.py
- a moving world and marks of its own per pet tier (no rings on the lawn, in no trick): UI/TierScene, TierArt, PopScene, TierMoments,
  Pets/TierAura, PetPenLife; tools/tier_shots.py
- moving scenes behind every window, card, popup and notice (the twelve sections and the Pets, Index, Gifts and Wings windows and the upgrade cards are
  rendered blocks since 2026-12-23: tools/art/zone_scenes.py; the launch card shows them too: tools/launch_card_shots.py): UI/WindowScene, UI/SceneArt, UI/Figures, tools/art/ui_scenes.py,
  figure_bits.py; see one without Studio with tools/art/scene_preview.py and figure_preview.py
- title letters: Shared/UI/Sculpt
- sound: Shared/AudioConfig (every key, the playlists), AudioController, assets/audio/PICKS.md, LEVELS.md (how loud every key is: `film_mix.py levels`); tools/film_mix.py works out offline
  how a film or a track is heard (`cuts` finds sounds that would be cut), tools/audio_check.py checks it in Play, tools/sound_trace.py records a session and lists every late, cut, doubled or drowned sound
- wings: tools/art/motif_wings.py (tiers 1 to 3), motif_wings_b.py (4, 6), motif_lunar.py (5) motif_wings_c.py (8 to 11), motif_wings_d.py (13, 15) and motif_wings_e.py (14, 16) draw them on the tools
  of wild_wings.py, which holds Magma, Astral and the checks, tools/art/wing_bones.py gives them their bones (assets/models/VoxelWings/boned; run it again after a wing changes), tools/voxel_wings_swap.py puts them in the place,
  Flight/WingMotion moves them, tools/wing_shots.py films any tier in the hub (`walk`), in flight and at the shop.
  When a wing changes: the films' double keeps both sides apart with the REACH table in Pets/RevealDouble (tools/wing_reach.py prints it), and
  DynamicHUDController's SPAN holds each width, so that the stamina bar stands just past the tip
- skies: tools/section_sky.py (sections, events, films), section_sky_upload.py, reveal_worlds_art.py (the rare tiers' own), event_sky.py
  (Mythic's); tools/art/sky_clouds.py photographs the block clouds all round for the skies that show them
- training: Flight/WindTunnel (the flight and its look), TunnelRules (numbers, the hands on it, aim assist; `python tools/luau_gate.py tunnel_test` checks them, no Studio needed), UI/TunnelUI (the road to the next section at the foot since
  2026-12-31; its bar fills and the server gives the level by itself since 2027-01-01, nothing is bought there; what each part says is in its head), TrainingClient; tools/tunnel_shots.py. There is no Workshop window (owner, 2026-12-24): the switches of the wing effects
  are in the Settings under Wing Effects; tools/workshop_e2e.py checks the levels, the switches and what others see. Its models are
  round, soft-edged and carry their light in one picture each (2026-12-23): tools/art/softkit.py (the tools), wind_set.py (the valley, the
  coin, and with `icons` the pictures for the screen), hub_portal.py (the start gate, two great wings that close round a whirl of wind, in five looks, whole and in pieces for the way in (Flight/PenGate),
  what flies into the whirl, and the pen's sign; since 2026-12-26); into the place with tools/soft_swap.py, the pens with tools/build_world.py Plots. The pictures they were built after:
  References/M_Training_Models (on this PC only)
- pens (2026-12-24): the fence's looks, the gardens between the pens and the wall behind them are tools/art/hub_pens.py (`check` = its tests, `hub` = the whole ring in one picture); which look comes at which
  Pen Income level is WorldConfig.PenLooks (plot attribute PenLevel, written by HubServer), Flight/PenStations shows it with a burst of blocks; the
  sign beside a pen's way in sells Pen Income (`WorldConfig.PenSign`; UI/PenBoard writes on it and buys, by its prompt or by a click on the board; PenStations throws the coins). Places and gaps: docs/HUB_SPATIAL_BLUEPRINT.md 4e, 4g.
  Into the place with tools/soft_swap.py, then tools/build_world.py Hub and Plots
- loading screen: src/first/LoadingScreen.client.luau (tips = TIPS at its top), pictures tools/art/loading_scene.py, its pets and the tips' pictures tools/art/loading_pets.py;
  see it without Studio with tools/loading_preview.py, and the Shop, offer and boost cards with tools/shop_preview.py
- Sky Tree (made clearer on 2026-12-31, qa/detail/ideas/TREE_REPORT.md: one big next level with the only price, later ones pale, the card with "Then"; words, pictures and numbers of an upgrade: Kit.Upgrade in UI/ScreenKit): UI/SkyTreeScreen; where levels and boughs lie: UI/SkyTreeLayout. The tree behind the levels has two shapes, for a wide window and a high one, carved along the
  layout's curves (tools/art/tree_wood.py writes UI/SkyTreeArt and the pictures tree_trunk, tree_leaves, tree_wide_*, tree_tall_*; run it after a change of a curve); tools/tree_preview.py paints the
  window without Studio; the levels: tree_nodes.py, their icons: tree_icons.py. The player attribute QASkyTreeTest = 0 to 49
  opens the window with that many levels, nothing is bought (tools/sky_tree_shots.py). The money pill SkyTreeScreen.MoneyPill sits in the Wings window too
- time away: server Systems/OfflineServer (its header is the manual), EventsConfig.Rested (all numbers), UI/OfflineScreen; tools/gates/offline_bonus.luau, tools/offline_shots.py
- passes, products, bundles, the limited pet: ShopConfig, MonetizationServer (limited stock), docs/SHOP_CHOICES.md, tools/gates/shop_receipts.luau; the pet AngelCapybara is in PetsConfig.Exclusives, never rolled
- the three boards in the hub, all-time (2027-01-02): Shared/BoardRules (rules), Systems/LeaderboardServer (its head is the manual), UI/LeaderBoards (the writing), Hub.luau buildLeaderboard, tools/art/hub_board.py (the frame), tools/gates/leaderboard.luau; why it stands there: docs/HUB_SPATIAL_BLUEPRINT.md 4h
- pet sizes: PetsConfig.Sizes (1x to 7x); a pen draws what it has room for (PetsConfig.PenScales)
- quick presses: UI/QteUI; the launch bar: UI/LaunchUI; clouds between two places: UI/CloudCover; the films' speed: Cine/FilmSpeed
- Aim Assist (a setting, on by default): in flight Flight/FlightAim bends the stick before FlightClient flies with it (its header is the manual;
  after a change of its numbers, of the wings' speeds or of SpawnPlan run `python tools/luau_gate.py flight_aim`, no Studio needed: it prints
  how all 16 pairs fly), in the training TunnelRules and WindTunnel do it
- wings nobody steers hold a calm line (FlightAim.Fly) round the storm clouds and, from the sixth pair on, drift up to 14 studs aside for near rings
  (FlightAim.Auto): about 30 of 100 rings with the first five pairs, 50 with the last, since 2027-01-01 always 15 or more under a child's thumb, for the
  rings are the run's luck; the Auto-Launch pass, AutoTest and the films fly with its pilot
- Performance Mode (the setting LowEffects): client/PerformanceMode, its header is the manual; it turns down FXKit (SetLow), LightingFx (Shadows) and UITheme (setLow);
  tools/performance_mode.py measures it and plays the slow phone it comes on by itself for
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
- A new picture needs a minute or two at Roblox. Studio remembers a part that asked for it earlier as failed and shows it black until it
  is restarted, and the same file uploaded again gets the same id: tools/soft_swap.py waits, change a pixel for a new id (2026-12-23).
- Studio's run-code tool ends a call by putting CameraType back to what it was when the call began. A test call that spans a change of
  the camera leaves it stuck: set it again in a task.delay (tools/workshop_e2e.py, home).
- Pushed to main on 2026-12-22: code and game assets only. Clips, pictures and boards under qa/ stay on this PC (.gitignore; the repo
  is public). The local history from before, with the clips in it, is kept at refs/backup/main-with-clips-2026-12-22.

- Every Play that a test starts sets Frostfall's clock a quarter of an hour from both visits (tools/studio.py `call`), so that Boreas does
  not walk into the middle of it; the owner's own Play has the real clock, where he comes at every full and half hour.

## Waiting on the owner
From 2026-12-24:
- One wrong tap in the Frostfall window spends Snowflakes: there is no "are you sure?" (nothing like it was asked for). Only Freeze a Pet asks which pet first.
- The folder `C:\out_v1` (17 pictures, 412 KB) was made there by mistake and can be deleted by hand.

From the list of 2026-12-23, each with what was chosen for now:
- Which passes and bundles to make: docs/SHOP_CHOICES.md. Nothing is for sale until its Id is in ShopConfig. Whatever holds luck needs the page
  with the chances back first (Roblox rule); it was taken out on Day 18.
- The Release Bundle's pet is an Angel Capybara, 1,000 in the whole game, 499 Robux. It earns by its owner's best section and can't be deleted.
  Two people who pay for the last one at the same moment both get theirs, so a No. 1,001 can happen.
- Time away: a quarter of the pen's money (as before), 0.35 % of the training (a day = about 5 minutes), up to two levels of the Sky Tree, for at most 24 hours; standing still in the lobby for five
  minutes counts too.
- Training flies itself after a moment without steering, for about half of what steering pays, and takes the cheapest open upgrade by itself.
- Sizes 1, 1.35, 1.75, 2.25, 2.9, 3.6, 4.5, 5.6, 7; just under half of all pets get a mutation (was one in three).
- Standing still, the wings rest a little further back, so that the hands stay out of them.

Small questions of the round before (2026-12-22), each with what was chosen for now:
- The words "Click anywhere to skip" now hide while a quick-press button shows: they crossed its ring, and a click does not skip then.
- The soft rays behind the Speed, Flight Time and Power pictures in the new-wings film, and the plate under the Auto Launch pass's wings
  (they stay).
- The opening film's arms-wide end and the raised arm of the Index statue went with the salutes; back if missed.
- Shop prices in the sculpted letters too? `qa/canvas/20-title-letters/v2-question-shop-prices.jpg` (not done).
- Names of wings 8, 9 and 10 are new: Frost Phoenix, Cyber Mecha, Void Raven.
- What the wings shed was calmed with them: Lunar half as many slivers, Raven violet splinters and Mecha small green blocks instead of
  stars, Frost Phoenix and Raven feathers in the wind tunnel; the lights on 5, 6, 8, 9 and 10 are darker. Back if missed.
- By ear: the breath before a hit, and the music about 2 dB louder. Listen first to the gift film, the thunder of the third new section,
  the wing forge.

Older:
- The canvas review; the eight sounds to listen to first: PetYelp, PetJoy, SpiritCall, CrowdPets, CueForge, CueGift, CueHome.
- Sky Tree: gating between branches, its name, its place in the hub.
- The films make a run longer, so money comes in slower per minute; prices are frozen until the balance pass.
- The OpenRouter image key is at the owner's spending limit; Figma AI credits ran out until 2026-12-23.
- Wing Workshop owner items: docs/superpowers/plans/2026-12-19-wing-workshop-closeout.md.
- Older items: Dev Product IDs are 0, the Shop pet overlap.

## Not checked
- The list of 2026-12-25 (evening): a real friend in the server and an invite that is really sent; the new sounds by ear; Performance Mode on a real phone (it saves less than before, and lit obstacles look brighter in it because the engine lights without shadows); Reduced Motion in Boreas' new film.
- The whole playthrough of 2026-12-25 was one bot on a PC, without sound, a phone or a second player; Roblox's Team Create server shut down after 2:13 h, so only the last wings ($16.5T) were not bought, and its diary was read back from the film (`progress_log.py` writes it down while it runs now).
- The frame rate of the new walls and hills on a real phone.
- Frostfall on live servers: the first and the last minute of the two weeks, several servers at once, two players who see each other's golden
  glow; its scenes under Reduced Motion; on a real phone; by ear.
- Real purchases, the count of 1,000 across servers and a real leave-and-come-back cannot be tried in Studio; the gates shop_receipts and
  offline_bonus stand in for them. Buy each thing once yourself after its Id is in.
- Auto-Launch and the chat tags (VIP since 2026-12-25, the best section since 2027-01-02: client/ChatTag) work (docs/CONTRACTS.md); not tried with a real second player or a real friend.
- The loading screen's first half second was filmed on PC only; with a slow line the percent waits for its letters, the tip starts in the plain font.
- In a run his arms still touch wings 7, 9, 11 and 12.
- Wings: the strokes of tiers 1 to 6 and 8 to 11 stop before left and right meet (measured offline); Magma Core's inner skin still meets
  the arms in the flare and the hop. Other avatar shapes, Reduced Motion and other players in the wind tunnel were not filmed with them.
- A gamepad anywhere.
- Faster films make a take-off faster only until he leaves the ground, and the moment at a new section hardly: he flies no faster than his wings.
- A real phone (all phone checks ran in Studio's emulator), sound by ear, two players in the same film moment.
- On a phone the coins and stars behind the Index rewards are too small to make out (tiles about 20 px high).
- Eternal, Cosmic and Supreme have no pet yet: their films and tier effects were only seen on stand-ins.
- With the soft light the fall film draws up to 222k triangles, a flight 185k on average and up to 440k, a section up to 453k; 60 fps here.
- The owner's fans: over the whole playtest of 2026-12-22 the game used 28 to 38 % of the graphics card and 2 to 4 % of the processor
  at 56 to 64 fps; the steady load was the canvas server (fixed the same day). A weak PC was not measured.
- Late in long Studio sessions the server sees the avatar 4-12 s late after effects are switched back on. The first 1.5 s of a launch are
  covered (FlightServer TAKEOFF_LAG); a lag that long later in a flight still refuses rings. Check with real clients.
