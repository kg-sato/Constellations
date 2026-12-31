# How the entrance of a boss is made (31 December 2026)

What each one is: docs/BOSS_REVEALS.md. Look first at `qa/detail/boss/film_AuroraWyrm.jpg` and `film_BlizzardTitan.jpg`: same seven pictures, two different films. The game plays them since 31 December (`Cine/BossFilm`, next section); the lab cases `boss_<Id>` still show one alone, in the place of SetsEgg.

## Where the game plays them (`src/client/Cine/BossFilm.luau`)
| Who | Called by | What he sees |
|---|---|---|
| Aurora Wyrm, Blizzard Titan, Frozen Hydra | Cinematics "Eggs" -> `BossFilm.Run` | SetsEgg up to the light of the egg (`w.Part` "before"), the entrance; of 3 or 10 eggs then SetsEgg's last picture (`"after"`): all of them on the mountain with their cards |
| Angel Capybara | Cinematics "Bundle" -> `BossFilm.Run` | the entrance, then SetsBundle's last picture (`"after"`): the pet beside him, what else he bought. A second bundle in one session: the old short film |
| Sun Scarab, Siren Manatee, Radiant Llama | `Pets/RevealFilm` (landing: WakeReveal; pets without a box: Cinematics "Reveal") | the knocks as ever, the entrance in place of the world's film (`BossFilm.Stage`), then the world's last picture: its true size with its beat, its card; then the row (AllOfThem) and the way home (GreetWays). Only where the whole film would play; short and quick ones stay as they were |

- **A boss has an entrance** when its way and its models (`<Id>Body`, `<Id>Sign` in `Assets.FilmSets`) are in the place: `BossFilm.Has`. Without them the film from before plays.
- **Loading:** `BossFilm.Load` when it is known who comes (the egg or bundle is granted; the server has answered the pick), never at the start (`Sets.Preload` leaves packs named Boss* out). Did its models not come within 2.5 s behind the cloud (`Must` in SetsBoss), `Sets.Run` returns "late" and the old film goes on: the egg from its burst, the bundle whole, the reveal with its world. After the film the set goes (`Once`).
- **Films in a row:** `st.within` (begins behind the shut cloud), `st.goesOn` (ends behind one), `st.part`; a film can say `From` (the second it opens at) and `Cut` (a tap ends it at once). A tap goes to the entrance's last picture, a second one ends it.
- **Words** come from the pet he got (`data.Pets[1]`): size and rare colour before its name, money with both, "1 in N" as the other reveals say it; eggs have their percent, one that is sold has `d.Chance`. A rare colour also tints its body (`PetVisualController.MutTint`).
- **The server's clocks** did not change: `WakeSeconds` (FlightServer.revealSeconds) is the longest case, and the film from before, which may still play, is longer than knocks + entrance. The client asks to go home by itself as soon as the reveal is over.
- **Tests:** `film_lab.py <you> egg1_AuroraWyrm egg3_RimeWolf-AuroraWyrm-FrozenHydra bundle2 greet_z16_SunScarab greet_z15_Huge_Golden_SirenManatee_all`, each also with `_k` (a tap); `reveal_film.py <tag> Primordial:SunScarab` for the knocks too. After a change to the packs: `python tools/studio_lock.py <you> -- python tools/film_sets_swap.py Boss<Id> --no-upload`, then save the place.

## The files of one boss (nobody else writes into them)
| File | What |
|---|---|
| `src/client/Cine/BossWays/<Id>.luau` | its film: data and its own pictures 3, 4, 5 |
| `tools/art/boss_sets/<Id>.py` | the models of its place and home, pack `SetBoss<Id>`; every name begins with the Id |
| `tools/boss_skies/<Id>.py` | `storm()` and `home()`, the two skies |

In common, change them only with care: `Cine/BossStage.luau` (the stage), `Cine/SetsBoss.luau` (finds the way), `tools/art/boss_kit.py`, `tools/art/film_sets_boss.py`, `tools/boss_sheet.py`. Clip cases `boss_<Id>` are there for all seven.

## What the stage does and what a way hands over
The stage has the times (`TIMES`), sign light, sky, sun, stroke into the crown, eyes, roar, swallowing, words, sound of the frame, him, skip, Reduced Motion, clean-up. `return Stage.New({ ... })` needs:
- **Colours:** `Light`, `High` (second light), `Pale`; `White` (the picture as it swallows us) and `Dark` (the first second) in tones of its place.
- **Sign:** `Sign = { At, Fire, Tips, Sleep, Tint }`, `Dead`. A sign that moves: `Folding = true`, then `Late` stands it (`S.sign.Stand`, `.Fold`, `.Light`).
- **Sky:** `Sky`, `GreySky` (the same storm nearly without colour, seen until the stroke: eyes, sign and bands are the only strong colour; painted by itself as `<Id>Grey`), `HomeSky` (six ids each), `Suns` (hour, latitude, brightness for each picture), `Storm`, `Hall`, `Mist`, `Air`, `HomeAir`. An eye painted at the zenith: `Eyes`; a sky with a horizon: `SkyTurn(w, T, shot)`.
- **Body:** `Poses` (rise, struck, roar, gulp, home; degrees as in `_shot.py pose=`), `Breath(m)`, `Root(w, T, shot, K)` in 5 and 6, `Limbs` for hands that hold on, `Head`, `Rim` (joints), `Gape`, `Near`, `Maw` (its mouth over the lens).
- **6 and 7:** `Lens`, `Stroke = { From, To = marks }` (three: the crown's middle, then two other points), `Home = { At, Turn, Him }`.
- **Home, 31 December:** the creature fills two thirds of the picture and runs into its lower edge; the hall is only the frame. Leave `Cam` and `Look` away: the stage stands low at its foot and makes the creature as large as fits under the words (`Home.Scale` overrules it; `Limbs` gets the size as its last value). Nothing of the hall behind the words. From down there he is only seen on something 9 studs high near z 70: `Him = V(-28, 9.6, 70)` and a block under him.
- **The calm one:** `Gentle = true` (no strokes, no roar, no swallowing; warm light instead), `Quiet` = the second the storm falls silent. `Chance = "LIMITED"` for one that is sold.
- **Its own:** `Shots` (the first five), `Build(w, S, home)`, `Step` (place), `Late` (creature in 3 and 4, sets `w.lit`), `Cues`, `Him`, `Times` (own seconds; one of the stage's may move by half a second).
Models in `S.place` are seen in 1 to 3, in `S.out` in 1, 2, 3, 5, 6, with `home(name, cf)` in 7. All else you show yourself with `w.Show`.
**Puppets** take any joints: `Stage.Puppet(w, model)` reads hinges, parents and places out of the model (`b.Stand`, `b.Hang`, `b.Only`, `b.Mark`, `b.Fold`). `w.boss` is the creature. All eyes get their light by themselves (marks that begin with `Eye`).

## The air (31 December: "more / higher quality vfx, like the TikTok video")
What makes his film cinema is not the creature but what lies between it and the lens. The stage does it for every boss by itself: four banks of cloud (behind, before its foot, across it, close before the lens: `Banks` = how much of each), light shafts from the eye, streaks and blurred flakes at the lens, a stroke that calls the sign awake (3.62), one in the sky as it rises, the great one into the crown, sparks on sign and crown, drips off its limbs, foam round it, air rings and blown mist at the roar, a bloom in the throat, soft white after the cuts into 4 and 5, things that float at home, light behind the name.
A way only names: `Sign.Top`, `Sign.Tips`, `Sign.Spark` (size), `Drips` (marks), `Wind`, `Floaters = { Tex, Color, Rise }`, `Pale`, `EyeAt` (with `SkyTurn`), and if its place needs it `Banks`, `Depth`, `ShaftMuch`, `ShaftColor`, `FoamColor`.
For its own pictures 3 to 5 it calls the same pieces (heads in BossStage.luau, "the air"): `Mist`, `Shafts`, `Near`, `Strike`, `Arcs`, `Splash`, `Foam`, `Rings`, `Drips`, `Floaters`, `Caustics`, besides `Stream` and `Spray`. Sand, steps of light, bubbles and feathers are the same calls in another colour or picture. New pictures: `tools/art/vfx_boss.py` (soft, 512 or 1024), then `vfx_upload.py`, then `studio.py sync shared/UI/UIAssetIds`.

## The way to a film
1. **Skies:** write `tools/boss_skies/<Id>.py`, look: `python tools/boss_sheet.py <Id> sky`. Then `python tools/section_sky.py <Id>Storm <Id>Grey <Id>Home` (4 minutes) and `python tools/studio_lock.py <you> -- python tools/section_sky_upload.py <Id>Storm <Id>Grey <Id>Home`: prints the six ids. Uploaded again it puts the new ids into the way by itself.
2. **Models:** `python tools/art/turn.py tools/art/film_sets_boss.py <Id> views`, then `python tools/boss_sheet.py <Id> models`. `B.body(Id)` and `B.sign(Id, 60)` bring creature and sign in; `B.folding` for a sign with joints. A colour in the .py is darker than in the game: deep tones, the light comes from the film.
3. **Preview without Studio:** `python tools/film_preview.py <Id> 8` (half a minute, `qa/lab/preview_<Id>.jpg`): lenses, places, poses. No beams, halos, particles, words. Do most of the work here.
4. **Studio:** `python tools/film_lab.py <you> boss_<Id>` (also `_r`, `_k`, and `dev=phone_20x9`). It takes its own turn at Studio, uploads the pack when it changed and builds it again when creature, sign or set script are newer. Never together with an egg case.
5. **Look:** `python tools/boss_sheet.py <Id> <you> [phone_20x9]` (the owner's clip above, ours below), with seconds behind it whole pictures. `python tools/flash_check.py <clip>`: at most 2 a second.

`Splash` with a height over 60 also throws ropes that fall back; for picture 5 give it 170 to 230 studs and stand it beside the creature, not before it.

## What costs triangles (120,000 in one picture, seen from the lens, shadows and water too)
A body 23,000 to 27,000; the engine's water 500 x 480 studs about 40,000 (`Stage.Sea`; ice, sand or cloud floors instead cost 5,000 to 7,000); a chain of 38 rings 8,000. Floors: cells of 2.5 studs, not smaller. Things of another picture are out of the world, not see-through.

## Traps
- A beam that runs along the lens' own ray collapses into a bright box: end it before the sky, come from the side. Fine lines far away melt into a veil: `Stage.FAR`, dark strands between the light ones.
- Neon in light tones turns white, violet turns pink: deep colours, or `Burn = 0.6` for the whole creature. Green to violet goes through grey: use blue between them. A lamp close to the lens burns teeth and crown out: brightness under 0.6.
- The first second still carries the hub's bright sky: that is what `Dark` covers. A light behind the sign sits 60 studs back, or its picture cuts through it.
- Words need clear air: the crown under 0.3 of the height, nothing bright behind the words, on the phone too. The words fill the upper quarter.
- A hand, a head or a flank before the lens needs one clear outline: preview it at three moments, a child must say what it is.
- Slabs, blocks and rims before the body hide it in 5 and 6: leave them open toward the lens.
- Your names in `S` are yours, but only once: a second `S.wall` takes the first one away, and the wall then stands in every picture. Never `Sets.Paint` a list that `w.Show` has had.
- A Beam reads its fade only at its segments: with one segment and both ends see-through it is not there. The engine's lens is one frame late in `Late`.
- The view never gets wider than 70 degrees (about Mm 17): to get more in, go back.
- `Sets`, `Film` and `Scenes` are held by a running game: after a change there `python tools/studio.py sync` and `fresh`. Ways and stage come in hot.
- What makes films feel different is not the animal but how it moves: the wyrm flows, the titan moves in blows with a stillness after each. Decide that first.
