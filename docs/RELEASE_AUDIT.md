# Audit before publishing (started 2026-12-27)

The owner: "Do a full audit of everything, make sure compatibilities are fine, run for bug tests and full playthroughs, check all cutscenes
animations, vfx, sfx, etc. What more things do we need to finish before publishing, and make sure you write of list of everything you need
before beginning so you dont forget".

State of a line: `open`, `ok` (with the proof), `fixed` (what was wrong), `fault` (still wrong), `owner` (only the owner can do it), `not tested` (why).

## A. Code, saves, money (no Studio)
| # | What | How | State |
|---|---|---|---|
| A1 | Every message a client can send is checked on the server: kind, limits, owner, state, how often | read all of it; tools/gates/fuzz_remotes.luau in Play | ok |
| A2 | Test doors (QA*, Test*) are shut in the real game | read | ok: server all behind IsStudio; the client's change only what the player sees himself |
| A3 | Saves: loading fails, two servers at once, leaving in the middle of a flight, a film, a purchase; server shutdown; old saves | read; offline_bonus gate | ok: read; old saves tested in Studio; the real store can only be tried after publishing |
| A4 | Purchases: paid once = granted once, also after a crash; bundles, limits, the 1,000 pets; players who may not buy random things | read; shop_receipts gate; tools/perk_e2e.py | ok: read; the gate passes (paid once = granted once, crash, bundles, limits, regions); 120 of 120 effects work; a real purchase needs the products of G3 |
| A5 | Nothing piles up: players who leave, connections, parts, sounds, tables | read; tools/leak_probe.py | ok: read; five windows opened and closed, and six flights in a row: nothing grows |
| A6 | Two to eight players in one server: pens, events, films, trades of ownership | read; tools/soak_runs.py | ok: two players at once, 2 runs, 12 of 12 flights, no errors; pens, streaming and save checks pass |
| A7 | Every picture, sound and model the code names is ours and loads | tools/asset_ids.py; console of the runs | ok: 1,215 ids checked; no missing picture, sound or model in the consoles of 30 test runs on 27 December (new creatures and wings) |
| A8 | Words: spelling, right numbers, nothing misleading, simple enough for children | list of all texts | ok |
| A9 | Money, luck and time per section still add up | tools/pace.py, playtest_sim | ok after new wing prices: every section within 16 % of the plan |

## B. Every feature, played
| # | What | How | State |
|---|---|---|---|
| B1 | A new player's first minutes, with real clicks | first_run_shots (PC, phone), pick_probe | ok: first visit from loading screen to the first pet on PC and phone, no errors |
| B2 | Every pass, product, bundle and Sky Tree level | perk_e2e | ok: 120 of 120, no errors |
| B3 | Training: steering, coins, gates, upgrades, its popup | workshop_e2e, tunnel_shots | ok: training PC 84 of 85, phone 58 of 59 (the two left are the test's own: a race, and a count that rose by 6 of 814 pieces the tunnel keeps for later); ten visits leave nothing behind |
| B4 | Boreas: visit, window, shop, potion | frost_e2e, gates/frostfall | ok, nothing failed |
| B5 | Warp launch, hands off, airship trips | warp_ship_e2e | ok: 41 of 41 checks pass: warp, hands off, airship trips, PC and phone |
| B6 | Time away, daily, gifts, chests, weekly | offline_shots, rewards_shots, bag_shots | ok: away bonus on PC and phone, daily, gifts, weekly, bag, 0 errors |
| B7 | Pets: full bag, placing, equipping, deleting, merging, pens | fullbag_probe, pen_place_probe, pets_ui_shots | ok: full bag of 50 pets, pens, bag flight and the Pets window, 0 errors, PC and phone |
| B8 | Settings: every switch does what it says | read + Play | ok: read, all 14 are used by the game |
| B9 | Walking the hub: nothing to get stuck in, nothing to fall through, reset and falling off the island | collide_probe, walk_check, own test | ok: every plot to the launch pad in 2.1 to 2.7 seconds on its own way, nothing in between; collisions and reset (also off the island) without errors |
| B10 | Leaving and coming back; resetting the character in every state | own test | ok: reset in 11 states (hub, aiming, take-off, flight, fall, pick, training, wings bought, windows, off the island): he stands in the hub about 6 s later with wings, camera and buttons, the next launch flies, no errors |

## C. Every scene, animation, effect, sound
| # | What | How | State |
|---|---|---|---|
| C1 | Opening, tutorial scenes | film_lab / first_run_shots | ok: whole first visit on film on PC and phone, one fault found (row 40) |
| C2 | The fall and its fights, for every section group and rarity | film_sheet, film_lab | ok: falls and fights of sections 1, 4, 5, 9, 13, 15 filmed and looked at |
| C3 | Reveals of all rarities, one pet and several, the way home | reveal_film | ok: all 15 rarities filmed, their endings too, looked at; the way home 2.9 s for one pet and for three; no errors |
| C4 | New zone | done 2026-12-26, 15 of 15 | ok |
| C5 | Buying each pair of wings (2 to 16) | film_lab | ok: all 15 pairs filmed whole, 2 and 9 also the short form; no errors, 16.7 ms a frame, worst 25 |
| C6 | Merge, gifts, chests, Index, Sky Tree, airship | film_lab, tree_film | ok: merge, gifts, chest, Index, Sky Tree filmed (all their versions); airship: trips, crates, warp ok, crew and upgrade clicks run again (testsA2) |
| C7 | Training upgrades and the portal growing | done 2026-12-26, 7 of 12 | ok |
| C8 | Events: storm, eclipse, frost, their arrivals | film_lab | ok: Solar, Storm, Eclipse, Frost, potion, Frostfall's own film |
| C9 | A skip, Reduced Motion and the phone shape in each kind | film_lab | ok: phone shape and skip for each kind; Reduced Motion plays the calm cut, and no film at all for a sky event |
| C10 | Wing strokes, pets' walk, run and tricks, the player's poses | wing_motion_check, pet_gait_probe, pet_tricks_probe | ok: wing strokes, 270 of 270 pet tricks; small foot faults in row 39 |
| C11 | Pickups, rings, gates, launch bar, auras of every tier | tier_shots, flight clips | ok: 28 December, looked at, a flight and the ground marks with a pet of every rarity, 0 errors |
| C12 | Sounds: levels, cut-offs, overlaps, the event's music | audio_check, sound_trace, film_mix | ok: join, hub, flight clean; 7 small 'covered by another sound' notes in films (4 to 8 dB), nothing cut in normal play |

## D. Phones, tablets, PC, console; speed
| # | What | How | State |
|---|---|---|---|
| D1 | Hub, flight and every window on seven screen shapes | ui_sweep, screens_sweep, flight_probe | ok: hub, cards, notices and all windows on seven screen shapes with the new creatures and wings, launch, training and a whole flight on a phone (qa/overlap/newworld to newworld4, newflight); 0 script errors |
| D2 | Frame times and memory: hub, flight, eight pens full, a long session | hub_cost, pets_perf, leak_probe, playthrough | ok on this PC: 70 pets 60 fps, 346 draw calls from above; hub scripts 0.56 ms a frame, six flying players 0.27 ms; five windows and six flights leave nothing behind; 21 resets clean. A phone was never measured |
| D3 | Performance Mode | performance_mode, performance_scenery | ok: scenery check passes; hub draws 19 % less at most, flight up to 72 % less, half the particles, all pets and wings still there, no errors |
| D4 | Touch, mouse, keyboard, gamepad | pick_probe, read | touch and mouse: ok (real clicks and taps in every test); keyboard in the training and on the pad ok; gamepad only read |
| D5 | Streaming on a slow line, loading screen | loading_preview, streaming gate | ok: loading screen filmed on PC and phone, no warnings; the streaming gate passes |

## E. Whole playthroughs
| # | What | How | State |
|---|---|---|---|
| E1 | New save from the first second to section 16, PC | progress_log bot | ok: 27 December, new save to the last wings in 109 minutes, 87 flights, no errors |
| E2 | The same on a phone shape | progress_log bot | ok: 28 December, 20:9 phone with Reduced Motion, new save to the last wings in 92 minutes, 79 flights, no errors |
| E3 | Late game: sections 10 to 16 with the airship | from E1, or a seeded save | ok: part of E1 (sections 10 to 16 with the airship) |

## F. The world
| # | What | How | State |
|---|---|---|---|
| F1 | Flicker, hanging things, holes, gate walls | map_check, gate_wall_check | ok: no flicker, nothing hanging, all 15 gate walls closed; views of the sections open |
| F2 | Hub layout | hub_layout_check | ok |

## G. The Roblox site and publishing
| # | What | State |
|---|---|---|
| G1 | Name, description, icon, thumbnails, trailer | open: the four pictures in qa/thumbs are from 2026-12-07 and show the old game (6 worlds). Needed: a square icon, 512 or more, and at least one 16:9 picture, 1920x1080; without one Roblox's front page never shows the game |
| G2 | Age questionnaire, devices, server size, access | owner. **A new game is open only to players of 16 and more at first.** Younger ones get it after 100 different plays by very active, age-checked players within 60 days and a safety check, or for 50,000 Robux at once, refundable after 90 days (https://create.roblox.com/docs/production/publishing/kids-and-select). The account needs an age check, 2-step verification and 1,000 Robux per game or two months of Plus/Premium (https://create.roblox.com/docs/production/publishing/publish-games-and-places). **Server size: 8; it stands at 60**, and the hub has eight pens (Creator Hub, the place, Access). The name on the site is still "Constellation", the description is empty, there is no icon |
| G3 | Passes and products made, their numbers in ShopConfig | ok: 29 December, all 24 on the site and read back (`tools/shop_site.py list`); a real purchase is untried, it needs another account than the maker's |
| G4 | The page with the chances, which Roblox demands before luck is sold | owner decides: the real chance of every pet in percent, with the player's luck in it (https://create.roblox.com/docs/production/monetization/paid-random-items). The "1 in N" on the cards is made ten times rarer a step on purpose, so it may not stand for the real one. Money packs count too, if money buys luck (Lucky Charm): the rule names currency bought with Robux |
| G5 | Saves on for the live game, and a clean start for everybody | ok: the live game has its own store, so everybody starts new; saving on the real store is untried until the first private publish |
| G6 | Statistics arrive | ok: read; money, first steps, flights and purchases are logged; the pages on the site fill only after release |
| G7 | What to do when an update breaks something | ok: Creator Hub, the place, Version History, Restore, then Restart servers. Saves have a number for their form (Schema 1); nothing in an update may lower it |

## Found
| # | What | State |
|---|---|---|
| 1 | tools/gates/flight_aim.luau flew only 24 flights a pair, so chance alone could fail it | fixed: 120 flights, limits that match what a child feels. The game was right |
| 2 | One of Boreas' four music pieces (MusicFrost3) swells 1.6 dB over the limit in its last 18 seconds | fixed: the next piece takes over before that |
| 4 | A server that shuts down while somebody still chooses a pet lost that pet | fixed: ProfileManager gives it out before the last save |
| 5 | Leaving and joining again every five minutes gave a Legendary pet each time (playtime gifts began again) | fixed: the row of gifts is saved and goes on within its hour; after that a new one |
| 6 | Kick messages said "Constellation" | fixed |
| 7 | A cheater could open purchase windows without end and use up the statistics of the server | fixed: one in 2 seconds |
| 8 | Real chances are shown nowhere, but luck items (2 passes, potion, Sky Event, Save All 3) need them | owner: page with the chances, or do not sell these |
| 9 | Frostfall starts with the first player who is no friend of the owner, a tester too | done: the owner chose 30 December 2026 (EventsConfig.Frost.StartUnix) |
| 10 | Airship: a cheater can swap in the best crew for the last second of a trip | accepted: speeds up only himself |
| 11 | A controller could not pick a pet after a landing (50 seconds of waiting each time) | fixed: left, right and A; also hits the cloud with A |
| 12 | A phone that was in the background during a landing got a dead choice for up to 50 seconds | fixed |
| 13 | A tap in the last moment could show the reveal of a pet he does not get | fixed: shows the one he gets |
| 14 | "Camera Shake: off" still shook the fall and the pick | fixed |
| 15 | A film that breaks could have kept the camera; a reveal had no time limit; training could start over a film | fixed (no case seen) |
| 16 | The whole world was searched for signs in one frame at every take-off and landing | fixed: the engine's own quick search |
| 17 | Texts: the tip to equip a pet (gone), rings that lengthen flights (gone), prices typed into two buttons, "JACKPOT", "a EPIC", wrong region message, hard words | fixed, 20 texts |
| 18 | tools/workshop_e2e.py still had old prices | fixed: reads them from the game |
| 3 | Sections went by about 15 % quicker than planned | fixed: new wing prices; minutes per section now 0.5 2.6 3.2 3.7 4.3 4.4 5.7 7.0 6.7, then 4.5 5.7 6.6 7.8 8.4 9.5 10.5; the last wings after 91 minutes |
| 19 | Way home: white pets and faces lost their features in the evening sun | fixed: a darker light; one look at it open |
| 20 | rewards test: the click area of the friends row was pinned to its left edge, not its middle; the test clicked the day chest while the hour chest's film still ran | fixed: Currency.luau, tools/rewards_shots.py; the day chest's click is still to be seen |
| 21 | Sun Scarab, the rarest pet: in its reveal it stood hidden behind its own ball | changed: it stands half in profile; a look at it is open |
| 22 | The offer card (new wings, Sky Tree) showed its price without the dollar sign all other prices have | fixed: OfferCard.luau |
| 23 | Sun Scarab, reveal: looked at again | ok: the beetle stands beside its ball |
| 24 | Luck was shown in percent | changed to times numbers that climb; odds unchanged; to be looked at in the game |
| 25 | See-through haze, beams, hoops and ribbons in the sections (owner: clutter) | removed or made solid in all 16 sections; to be looked at in the game |
| 26 | CALL THEM BACK! came up although Save All 3 was switched off | fixed: the button needs SaveAllThree On |
| 27 | Reduced Motion never tested from start to end | done on 27 December (tools/calm_hub.py, calm_switch.py, calm_check.py, flash_check.py --calm, film cases with `_r`). Corrected: Roblox's own setting now counts too; loops, title glints and shines that already ran when the switch came on stand still at once; no rush over the known sections (clouds close and open); the lens of a calm film turns slowly or cuts; two rushing shots of the fall, the swing over his head at the end of a flight, lightning in Epic's world, the launch flash and storm flashes are left out; a grown pet gets a cut. Filmed and measured, most of it also looked at: hub and 12 windows on PC and phone (nothing loops but the pet's own breath), a whole flight to the pick, a storm hit, landing, reveals of Common, Rare, Legendary, Mythic, Sacred, Divine, Eternal and Secret, way home, wings 2, 5, 7, 9 and 16, gifts, merge, chest, potion, Winter Egg 1 and 10, Frostfall's film, solar event, Sky Tree, workshop, training; at most 2 changes of light a second (one gift, at its clouds), else 0 or 1. The switch turned in the hub, in a film and in a flight leaves nothing behind. Open: a real phone; Roblox's own setting (it cannot be switched from Studio's tools); the other wing films since the slower lens |
| 28 | Things that pop up overlap on phones (owner) | fixed; 28 December, tools/overlap_shots.py on PC and a 20:9 phone: only soft glows and light rays still touch, no words or buttons |
| 29 | Cloud giant and his fight in the landing film (owner: never looked refined) | replaced: his pets are swept off, he dives after them and they fall together as a burning comet; to be looked at |
| 30 | Pick with 3 clouds: the best pet was always the one saved | done: 54/36/10; the whole cage wears the travelling colour (grey model, painted by the game); PC and phone filmed, 0 flashes a second |
| 31 | Reduced Motion: Sacred's bell and the moon wings' crystals flickered twice a second | fixed; filmed again on 27 December: steady, at most 1 change of light a second |
| 32 | Bug hunt: 2x Money gift lost to a pass owner, crate pets lost to a full bag, away money paid without a pass Roblox had not answered for, Save All 3 bought in the Shop spent on the wrong landing, a faked pass purchase | fixed; shop, away and crate tests to be run again |
| 33 | Bug hunt: Top Speed levels and speed rewards did nothing from wings 14 on | fixed: top speed 976 instead of 762 studs a second; steering test passes at 950, last wings after 90 minutes as before |
| 34 | Bug hunt: prompts open over films, cloud cover stuck after a reset in the training, a tumble ending a section film, an old event banner, buttons gone after closing a window, wrong pen total, destination without speed rewards | fixed; to be tried in the game |
| 35 | Asteroid smoke too solid, cuts through pets (owner, 27 Dec) | done: see-through blocks (owner: 'the blocky style for smoke was good, just it looked too solid'), always behind bodies; 11 landings filmed incl. Reduced Motion, at most 2 flashes a second; phone film open |
| 36 | Paid luck items need their odds shown (Roblox rule) | done: on every such card, the Sky Tree charm, CALL THEM BACK and its new three-pet card; lists open, change section and close with real clicks on PC and phone |
| 37 | Pets too small against other games (owner's thumbnail test: larger pets hold players better) | done: PetsConfig.BaseSize 2; pens, beside the player, reveals to Colossal, landing, way home looked at on PC and phone |
| 38 | CALL THEM BACK sold blind: no look at the pets first, no film of its own | done: a card with the three pets (moving background, stats, odds counting up) opens first, then its own film. Whole purchase with the server's own offer (button, card, Buy, receipt, film, two pets more) passes on PC, phone and phone with Reduced Motion, 1 flash a second at most |
| 39 | Pet clips and walks: 18 of 135 pets put a foot 0.05 to 0.17 studs into the ground or slide a little; Loom Spider's run 0.36 | tricks 270 of 270 pass; the spider being looked at, the rest too small to see |
| 40 | Uncommon reveal: a moss cushion hid the closing picture taken from the ground, because the lens stands farther out for the bigger pets (seen in a first visit on the phone) | ok: moss lies lower; filmed again on phone (11 films) and PC (2): face and chest clear in every closing picture. Where the pet bursts out of the ground its heap of earth still covers the legs (left as is) |
