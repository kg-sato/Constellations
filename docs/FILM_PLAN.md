# Film plan (2026-12-21): every cutscene remade at action-movie scale

Owner: "remake most if not all of the animations. For now be autonoumous aka im not going to review them until their made. I want higher level effort cutscenes, our current ones are paced way too fast and arent cinematic enough and there are barely any good visual effects or sound effects. we also need more camera movement and larger areas to do the cutscenes in, the current ones are just not up to standerd. Think a whole action movie scene setup, not a short film. I also really wanted animated backgrounds for especially higher level pets aswell as bonus vfx in places other games normally dont have, I really want higher level pets to stand out each in their own tier and be unique".

This replaces the timings and the scale of every older storyboard. Stories, characters and approved designs stay. Theme: wings, flying, mythology. Audience: kids; menacing is fine, gore is not. The player's own avatar is the hero of every film.

## 1. How every film is shot

1. **Structure.** Establishing shot, approach, action, a held breath (0.6 to 1.0 s of near silence and stillness), payoff, hero shot, settle. Never open on the payoff.
2. **Shot length.** 1.2 to 3.6 s each. An action insert may be 0.5 to 0.8 s, never two in a row. If a beat cannot be read in its time, it gets more time or it goes. Owner, 2026-12-22, having watched them all: "slow down some of the cutscenes, they go by a bit fast". `Film.new{ Pace, Least }` does that without touching a key: `Pace` stretches the whole film (1.2 = a fifth longer), `Least` is the shortest a shot may be in real seconds. A whole film keeps `Least` at 1.2 or more.
3. **Every shot moves**, with one named move: crane, dolly, truck, arc, push, whip, follow, point of view, hand-held. The move is already under way at the cut. Something passes close to the lens (under 12 studs) at least once a film, so the speed and the depth can be felt.
4. **Scale.** The set is at least 600 studs across with three depths: near the lens, the action, the horizon (landmarks 1,000+ studs away). At least one shot has the avatar under 8 % of the frame height, and at least one is a close-up of the avatar's face or hands. Heroic things are huge: statues 150+ studs, monsters 250+, gates 300+.
5. **Lenses.** 20 to 28 mm for scale, 35 for action, 65 to 85 for faces and hands. A push or a zoom on the payoff.
6. **Time.** One slow-motion beat at the peak (speed 0.15 to 0.3 for 1 to 2 s), then a hard snap back to full speed on the hit.
7. **Light.** Each act has its own light and colour, and the change happens on a beat (a flash, a slam, a cloud passing), never as a slow fade nobody notices.
8. **Effects.** A big beat has four parts: anticipation (things lift, light gathers), core (flash, shape, shock ring), debris (real chunks, feathers, sparks with weight), aftermath (smoke, embers, drifting feathers for 1.5 s or more). No plain sphere, no plain ring on its own.
9. **Acting.** The avatar looks, reacts, braces, reaches, celebrates. Pets react too. Nobody stands still facing the camera. The avatar's face is painted and cannot move, so the whole body tells the feeling: a start, hands on the head, both fists, a jump. In a close-up of his face only gestures that leave it free: a sleeve is as big as a head, so hands at the cheeks, a peek through the fingers and a shielding arm belong in wide shots. No hand at the brow, and no single arm straight up beside the head while he faces the lens: both read as a salute (owner, 2026-12-22: "Use the salute animation less, have more human expression / visuals").
10. **Sound.** A bed under the whole film, a riser into each payoff, every hit made of a low part and a bright part, a whoosh for every fast camera move, small real sounds for bodies (wings, feet, cloth, rubble), and one moment where everything goes silent. A music cue that starts, builds and lands on the payoff.
11. **Text.** Nothing that explains what is on screen. Only names, odds, sizes and numbers the player just won, one at a time, each on its own beat, beside the thing it describes.
12. **Repeats.** The first time of its kind plays whole. A repeat plays a short cut of about 40 % of the length: establishing shot, payoff, hero shot. What comes back every few minutes has several short versions that take turns, never the same twice running (`docs/FILM_VARIETY.md` section 10). Owner, 2026-12-23: "Make sure that if there are alot of cutscenes, they are all unique, non repetitive so that its never boring". Before building a film read `docs/FILM_LEDGER.md`: no first picture, lens move, act of his or last picture may be somebody else's; afterwards `python -P tools/film_alike.py` compares the pictures of all clips. A tap skips after 1 s to the settled end state; a skip never hides what the player got.
13. **Reduced Motion** keeps the story with still shots (`Calm`).
14. **Cost.** A set is built once and reused; under 60 k triangles and about 60 draw objects in view; under 500 live particles on a phone; no allocations per frame in loops. Sets stand far from the map (use the slot list below) and are removed when the film ends.

## 2. The shared tools

- **Camera, lens, clock, cues:** `src/client/Cine/Film.luau` (read its header). Every film is a `Film.new{...}`; bodies, sets and effects are driven from `film.T`, so slow motion slows all of it. Test: `tools/gates/film_test.luau`.
- **Bodies:** `Flight/BodyPose.luau` (poses, `Mix`, `Apply` in PreSimulation), `Flight/WingMotion.luau` (wings). Its reactions are whole pieces of acting with a start, a hold and an end: name one in a set film's `Track` (Cine/Sets), in `D.Act` of a double, or play it with `BodyPose.React`.
- **Change of place:** `UI/CloudCover.luau`, a wall of block clouds that rushes in, lives while it is shut and is torn open. Every cut to another place goes through it, in the light of the place it opens onto (`Look`): `Close` and `Open`, or `Set(cover)` from the film's own clock. Never a plain colour, never a fade.
- **Faster films:** `Cine/FilmSpeed.luau`, the round button in the lower bar and the setting Fast Cutscenes. `Cine/Film` runs at its rate by itself; a film with a clock of its own multiplies its dt by `FilmSpeed.Rate()` and calls `FilmSpeed.Show(true)` while it runs. The button comes and goes with the bar; where a film gives the controls back before its end (FlightFilm's `Free`), it goes then, so that it is never under a thumb on a phone. Bodies and effects that are stepped by dt take `dt * film.Speed * film.Rate`; a timer in real seconds that belongs to the picture is divided by `film.Rate`. A film that flies the player (`Pace`) never flies him faster than his wings, or the server refuses the rings he takes: FlightFilm sets `film.Top`. Whoever holds the player still takes his speed from `FlightFilm.Stride`, never from the Humanoid, where another scene's hold is a 0.
- **Effects:** `Flight/FXKit.luau` (layered bursts, budgets), `Pets/RevealStage.luau` (sky-scale effects), `UI/Impact.luau` (speed lines, hit frames), `Flight/LightingFx.luau` (sky and light, `Capture` / `Restore`).
- **Sound:** `State.PlaySfx(key, opts)`. Keys in section 4; the sound helper alone edits `src/shared/AudioConfig.luau`. A key that is not there yet is silent.
- **Models:** sculpt in Blender (headless `C:/Users/kgsat/Documents/Scheduler/build/tools/blender-4.3.2-windows-x64/blender.exe`, see `tools/art/*.py`) in the game's chunky voxel look, upload with `tools/oc_upload.py`, log every ID in `assets/uploads.json`. Reuse the props in `ReplicatedStorage.Assets` first.
- **Set slots** (world position of the set's centre, far from the 4,050-stud corridor): Storm Front (-9000, 3000, 0); reveal worlds (-9000, 3000, 6000); Sky Forge (9000, 3000, 0); Hall of Wings (9000, 3000, 6000); Fusion sky (9000, 3000, -6000); Gift sky (-9000, 3000, -6000).

## 3. The films

Lengths as measured in Play on 2026-12-22, after the owner's "slow down some of the cutscenes". Film 1 is shorter since 2026-12-24 ("Make the falling cutscene / battle
shorter"); its lengths are the ones the code adds up.

| # | Film | Whole / short | Set | What nobody forgets |
|---|---|---|---|---|
| 1 | Stolen: the fall, up to the pick | 18 s / 8 s | the section's evening, its storm, its crash plain (colours: Pets/FallLooks) | a shape as big as the sky opens its eyes behind him; one of three fights (Pets/FallFights) with one ring to press; three openings and three landings take turns |
| 2 | Break the storm: the pet reveal | seconds in the tier table below; short (about 45 %) from the second pet of a species | the crash plain, and from Epic a world of its own | each of the 13 tiers changes the whole sky in its own way, and he acts differently in every world; four ways up to the cloud, four hushes, eight endings and six last pictures are drawn separately; two pets or more end in a row before his rubbed eyes (`Pets/AllOfThem`, 4 s and 0.8 a pet) |
| 3 | New wings: a film of its own for every pair | 20.6 to 21.5 s (every tier is new once) / about 7.7 s | a set and a story of its own for each (`docs/SET_FILMS.md`); the Sky Forge is Magma Core's alone | he looks at himself and round his new wings in every one, the three numbers come one by one, and no two are told alike |
| 4 | Fusion: a merge | 14.6 s / 7.3 s | Fusion sky | three comets of the same pet spiral into one; three short versions |
| 5 | Complete: an index page | 17 s | Hall of Wings | the camera racing down a hall of giant pet statues that light up one after another; three versions, by the number of finished pages |
| 6 | Special delivery: a gift pet | 19.7 s, 20.4 s with three pets / 11.0 s; a gift without a pet is no film but the box that pops up over the window (UI/CineUI.Pop, UI/PopWays), its first reward there 1.2 to 1.3 s after the click | Gift sky | a gift the size of a house falls like a meteor through the holes of three rings of cloud; three short versions, and four ways a small one opens; the reveal of its pets (row 2) follows |
| 7 | The Workshop: all three upgrades have their next level, or it comes to its next look | 5.7 to 5.9 s / 6.7 to 6.9 s, in the middle of a training visit | the hub's Workshop | his wings grow, he is fast, he glides, in three quick beats; three versions, and two for the look, where the gate itself wakes under him |
| 8 | Take-off: the launch | 8.1 s (Perfect) / 3.6 s | the real launch pad | the sky opening in a ring as the player breaks through; four short versions |
| 9 | New section: flown into for the first time | 2.6 s, 3 at the most (6 s until 2026-12-26, the owner: "3 sec max, remake it ... just indicate a new zone was reached"); once in a save, ever | the flight itself, no set | the section's name slams in before him while he flies on at full speed |
| 10 | Homecoming: the flight home | 2 s, the end of the 3 s from the reveal to the stick | the real hub from the air | the new pets come down behind him and trot to the pen; four versions (the fourth needs a new pet) |
| 11 | Opening: the first join | 20.7 s | the real map | the whole corridor, sky to space, in one long shot |
| 12 | A sky event arrives (Solar Flare, Zeus Storm, Eclipse) | about 9 s in the hub, the hit after 4.15 to 4.35 s; elsewhere the sky alone, 11 s, no film camera | the real hub from 126 studs up, over the temple gate, and a painted sky per event (`assets/sky_events`) | Solar Flare: a far lens finds him small under the sun in the valley between the sections, the wall of light throws him over and he dives home through it. Zeus Storm: hold on! Eclipse: the shadow. Three films with nothing in common |
| 13 | The tree wakes: walking up to the Sky Tree (its only film: a bought level is answered in the window) | 5 s / 1.9 s, three short versions (Cine/TreeFilm, TreeWays) | the real hub round the tree | the wings unfold out of it over the whole hub at night |
| 14 | Frostfall opens: what the event brings (`Cine/FrostIntro`) | 8.0 s, once a season | the real hub, the sleigh at its own place, the lawn turns white | everything is shown by something that happens: the sleigh brakes, the sheet comes off in three tugs, the mammoth sneezes; the end is the name and the days left |

### The 13 tiers, each one a world of its own

One identity per tier, used everywhere that tier shows: the reveal film's world, the moving background of its cards and stat card, its effects in the pen and in flight, its name tag. A player must be able to tell the tier from the movement alone, with the colours taken away. The seconds in the table are the world's scene seconds; it plays 15 % slower up to Legendary and 6 % slower above (Pace in Pets/RevealFilm), and the knocks before it come on top: a whole reveal takes PetsConfig `RevealSeconds`, 20.7 s for Common to 46.9 s for Secret.

| Tier | Identity | Reveal world (seconds) | Moving card background | In the world |
|---|---|---|---|---|
| Common | Breeze | the storm cloud blows open, blue sky (9) | soft clouds drifting, one feather | a dust puff on a hop |
| Uncommon | Leaf wind | a spiral of leaves lifts the cloud off (10.7) | leaves blowing across, grass swaying | leaves lift where it lands |
| Rare | Sky-water | the rain stops in the air and falls upward into a water wall that opens (12.4) | rolling waves, ripples, slanting rain | its steps splash |
| Epic | Cyclone | the cloud grows into a violet cyclone 300 studs tall with the pet riding round inside, torn open from within (14.7) | a turning funnel, lightning flicker | small bolts jump between its feet and ears |
| Legendary | Olympus gold | the clouds part to the horizon, a gold stair and columns rise out of the cloud sea one by one, the pet comes down the light (18.5) | slow turning rays, columns passing at two depths, gold dust rising | a shaft of sun follows it, gold footprints fade behind it |
| Mythic | Eclipse fire | day goes black-red in one second, a corona burns behind the pet, two wings of fire 200 studs wide unfold (20.2) | an eclipse with licking flames, embers | wings of flame flicker up when it rests, an ember trail |
| Sacred | Bells and white wings | two white wings as wide as the plain close round the scene, dark, three bell tolls, they open in light (18.5) | a stained-glass halo turning, white feathers falling slowly | a halo over its head, feathers drift off it, a soft bell |
| Divine | The sun's chariot | the sun itself comes down behind the plain, its wheels of fire roll past the lens on both sides (19.5) | spoked fire wheels turning, flares arching | a small sun circles it, the air shimmers |
| Celestial | Moon and aurora | day becomes night as the stars wheel into circles, a moon fills half the sky, aurora ribbons carry the pet down (21.8) | a big moon rising, aurora curtains, shooting stars | tiny moons orbit it, a circle of night on the ground around it |
| Eternal | Time | everything runs backwards: rubble flies up, the crater heals, the storm un-breaks; clockwork rings as tall as mountains turn, then time slams forward (22.9) | giant clock rings and hands, sand running upward | after-images trail it, clock-hand shadows sweep the ground |
| Cosmic | Gravity and galaxies | gravity lets go: rocks, water and the player float up, the ground drops away, a galaxy turns underfoot (23.7) | a spiral galaxy, planets passing close | pebbles float round it, it wears a planet's ring |
| Supreme | Prism | the light splits: the world folds into mirrored facets, each its own colour, then snaps back into one white beam (25.8) | crystal facets folding, rainbow beams sweeping | prism shards orbit it, rainbow light plays on the ground |
| Secret | Behind the world | everything stops, rain hanging in the air, no sound; the camera walks through the frozen scene; the sky cracks like glass and falls in shards to the stars behind; a spirit of the pet 400 studs tall bows and pours itself into the small one (27.9) | a cracked pane, something teal moving behind it, an eye that opens now and then | the ground is cracked glass under it, colour drains around it, it flickers out for an instant |

Since 2026-12-23 no two reveals in a row are the same: `Pets/RevealWays.luau` picks the way up to the cloud and the hush before it opens, `RevealWorlds/Takes.luau` the way out of it (`Exits.luau`), one of eight endings, one of six last pictures (`LastPictures.luau`), the camera and the sky of the section just flown. The "1 in N" counts up in whole numbers (`UI/OddsCount.luau`, `LuckMath.CountSteps`).

A reveal world is one module, `src/client/Pets/RevealWorlds/<Rarity>.luau`, returning
`{ Length, Short, Prepare(env), Film(env, short) -> Film.new options, Step(env, film, dt), Clean(env) }` with
`env = { Space = CFrame of the set (camera side +Z), Folder, Pet = Model, PetSize, Rarity, SpeciesId, Color, Avatar = { Rig, Root }, Cloud = the storm cloud, Calm, Short, Sfx(key, opts), Shake(m, d), Card(beat) }`.
`src/client/Pets/RevealFilm.luau` holds the shared part (the knocks that climb by rarity, the hush, the choice of world, the name / odds / size beats, the way back) and plays the world.

Repeat rule for the core loop: films 1, 2 and 10 play every run, so their short cuts matter as much as the whole ones.

## 4. Sound keys

Beds (loops): BedStorm, BedSky, BedForge, BedTemple, BedVoid, RainLoop, EmbersLoop. Risers: RiserShort 1.5 s, RiserLong 4 s, RiserReverse. Hits: HitSub, HitBoom, HitBraam, HitMetal (a colossal anvil), HitGlass (the sky cracking), HitThunder1, HitThunder2, HitCrater, HitMagic. Air: WhooshFast, WhooshBig, WhooshLow, WhooshBy, WhipPan. Creatures: MonsterGrowl, MonsterRoar, MonsterBreath, PetYelp, PetJoy, SpiritCall. Bodies and things: FeatherFlutter, WingUnfurl, WingSlam, ClothRush, RockDebris, ChainRattle, MoltenPour, StoneRise, RibbonUnwrap, GiftFall, CrowdPets. Magic: SparkleRise, ChoirHit, ChoirSwell, HarpGliss, BellToll, CrystalRing, TimeStop, TimeResume, TornadoLoop, FireWings. Music cues: CueCalm, CueDread, CueChase, CueAftermath, CueForge, CueHero, CueWonder, CueEpic, CueLegendary, CueMythic, CueSecret, CueFusion, CueGift, CueHome. Small and funny (2026-12-23): HueSplat, HairFizz, MoonBoing, TeethChatter, StoneSkip, DizzyStars, SmallCough, StarWhistle, CeremonyDrum, IceSkate, FingerFlick, WoodCreak, LeafGiggle, GiantSneeze, TeethClack, HeelSkid, MetalNod, CloudTrot, WetDogShake, SlideWhistleDown, SwellRush, GlassTap, PillowPat, FeatherPat, LeafPat, BreathPuff, Pfff, SighOut; bed MeadowBed. `python -P tools/film_mix.py cuts` finds a sound that a film cuts off.

## 5. Checks before a film counts as made

- It plays from its real trigger in Play (a real landing, a real purchase), whole and short, PC 16:9 and phone 20:9, with 0 script errors.
- A contact sheet with every shot at its first, middle and last tenth. Each frame is looked at for: the hero out of frame, something in front of the lens, an empty background, the edge of the set showing, clipping bodies, unreadable action.
- Shot lengths and total length printed from the running film match the list.
- Skip and Reduced Motion both end in the right state; light, camera, HUD and music come back.
- Frame time during the film on the PC and the live particle count are printed.
