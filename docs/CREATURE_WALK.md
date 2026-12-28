# How the creatures walk, turn, stand and fly (27 December)

The owner: "Make sure they all have well made similar to our new wings, walking / movement animations." This page says what was wrong, what we learned from real animals and where it is set.

## Where it is
| File | What it does |
|---|---|
| `src/client/Pets/Bodies.luau` | All data: the gaits, one block per body plan, one line per creature (weight, tempo, pride, sneaking, spring, swagger, limp ...). |
| `src/client/Pets/PetGait.luau` | The body and the legs: the feet that are down carry the body, each footfall pushes it into a spring, a planted foot does not slide. |
| `src/client/Pets/PetBody.luau` | Everything else: neck, head, jaw, ears, tail, wings, fins, arms, tentacles, what hangs and what trails. It looks at part names and their Motion only, so a new skin with the same parts works. |
| `src/client/Pets/PetEyes.luau` | The eyes of the cube look and the lids of all: they look where the head is about to turn, blink, grow in the own move and the show, sink halfway at rest. |
| `src/client/Pets/WingFolds.luau` | How each pair of wings lies when it is closed. Written by `tools/wing_folds.py` from the models. |
| `tools/creature_bones.py` | Joints inside the meshes: elbow, wrist and fingers of a dragon's wing, two joints in every other wing, in tails, tentacles, large fins and in the body of a fish. It writes `<folder>/boned/<Id>.glb`; the installer takes that file when it is there. |
| `tools/creature_shapes.py` | **The one command after a new model or skin.** It renews the joints, the closed wings, the far twins (open and closed) and where a rider stands, and checks the walk; with `game` it also uploads, installs and syncs. |
| `tools/art/beast_far.py` | The far twin: one mesh of 2,500 triangles with bones for legs, wings and tail, so that it walks and flies, too (`swing` in PetVisualController). |
| `tools/gait_film.py` | Films a creature on this PC without Studio, with the game's own pose code. `check` looks at all of them in six seconds: does a foot slide, is a number broken, does a joint snap. |
| `tools/beasts_look.py gait <Id ...> as=<name>` | The same film in the game. |

## After a new skin
```bash
python tools/creature_shapes.py <Id ...|all> [from=assets/models/BeastsMix] game           # waits for the Studio lock by itself; what is up to date is skipped
python tools/beasts_look.py eyes <Id ...>                                                  # under the lock: the eyes from near
```
- `from=` names the folder of a look. When all creatures of a look are in the game, change `GAME` in `tools/creature_bones.py`: every tool then reads that folder.
- It does not save the place. Look at `qa/beasts/raise_1.jpg` (where a rider stands).
- These hold copies or pictures and have to be made again: the loading screen's mascot (`tools/loading_mascot.luau`, only for the Angel Capybara) and its tips (`tools/art/loading_pets.py`, then `tools/ui_upload.py load_tips`).
- Part names and hinges have to stay as they are.
- The six dragon and bat wings (NebulaDragon, StormDragon, RadarBat, HeraldRooster, ParadoxPtero, FrostMammoth) are described in `BATS` in `tools/creature_bones.py` with the points of their builders: shoulder, elbow, wrist, finger ends. A builder that moves them has to move them there, too.
- EmberWyrm keeps its wings round itself like a cloak. That is its design; its wings do not fold up.
- HerculesBeetle is drawn with its wing cases shut, so they stay.

### After a whole new look: what to look at
Read off the code and the files on 28 December with 116 creatures of the FORM look; none of it has been seen in the game with them.
| Where | What happens there | Look at |
|---|---|---|
| Rare colours | The grey twin of every part is tinted; faces and glows keep their colours. | Do forms still show? The new greys are 11 of 100 lighter than the carved ones and have a third less contrast. Do eyes and teeth stay clear? Golden (Foil), Diamond (Glass), Blizzard (Ice) and the far twins in the same colours. |
| Sizes up to Colossal (7 times) | Boxes and footprints are the same as before, so pens, cameras and signs do not change. The slide of the eyes grows with the model. | A Colossal from near: seams, flat large planes, the lid on its frame. The far twin of a Colossal stands in only from 150 studs on a PC (114 on a phone and in Performance Mode). |
| Performance Mode | Far twins from 38 studs (others' pens 28), others' pets still walk but do not blink or look round, half as many with the full life layer, 8 outlines for rare colours. | The far twin at 28 studs beside a near one: no jump in colour, eyes not brighter than before. |
| Reduced Motion | A follower stands in its built pose, eyes in the middle, lids open. In the pen: breath and blinks only, nobody walks but the coming home; far twins do not swing. | Wings of the follower (spread, as built), lids that stay half shut when the setting is switched on. |
| Hall (`film_lab.py <worker> index index6`) | A sleeping statue: its lids are shut to 78 %, faces and eyes are dark, no eye shines. | A dark line under each lid, no bright disc; the close shot aims between LidL and LidR. |
| Day 7 (`tools/daily_shots.py`) | The window builds the creature from the installed model and fits it by its box: turning on a PC, a still on a phone. | Its place in the card, wings inside the frame. |
| Merge film | `tools/art/raise_seats.py` finds the seats by itself. | qa/beasts/raise_1.jpg to _4.jpg: HollyCardinal, CoralFlamingo, ParadoxPtero, StarclawCrab, AuroraWyrm. |
| Last picture of a reveal | He sits on the head at a place chosen by eye (`SEAT` in RevealWorlds/LastPictures.luau). | More than .35 studs higher or lower now: PiscesTwins, StarclawCrab, MeteorManta, WindBunny, DialTriceratops, EpochMammoth, SnowOwlKnight, HerculesBeetle, AuroraWyrm, CosmicLion, SapdropGecko, ScorpioScorpion. |

## What the films of before showed (qa/beasts/game/gait_before_1.jpg to _4.jpg)
| Plan | Stiff, cheap or wrong |
|---|---|
| All | Legs moved under a body that stood still. The head nodded to its own clock and not to the steps. Tails swung with one sine. Nothing answered to a start, a stop or a turn: the whole creature turned like a toy on a plate. |
| cat, dog, drake | A paw is one piece with its shin, so it stood on its heel in front and on its toes behind. No shoulder moved. |
| heavy, shell, saur | No weight: the body kept its height at every step, the mountain on the tortoise did not even shake. |
| hoof | Good legs, but head and neck did not help; the banner hung as if nailed on. |
| raptor, bird | Wings held out wide while walking, with a flutter every four seconds. The head went along with the body; a bird's head does the opposite. |
| drake, wyvern | Open wings on the ground, the same flutter in the air as on foot, no wind-up before the take-off, front legs stretched out like a swimmer's. |
| serpent, fish | Body and tail swung to one clock, so no wave ran from head to tail. |
| whale | Swam with the tail to the side; a whale beats it up and down. |
| kraken, insect, spider, crab | All legs or arms in step; nothing swung after. |
| brute | One arm frozen high in the air for the whole walk, the other dead. The legs were too stiff to believe. |

## What we took from real animals
- A big cat walks hind, fore, hind, fore. Its shoulder blades rise and sink over the planted leg, its head stays level.
- A bear or an elephant rocks from side to side: the weight goes over the planted leg, and the step shakes through it.
- A horse nods with its forelegs and lifts its knees.
- A bird holds its head still in the air while the body walks on, then darts it ahead. It looks about in jerks.
- A crocodile and a lizard bend the whole body from side to side; the tail runs the wave on.
- A snake and a shark send a wave from head to tail that grows on its way. A whale does it up and down.
- A wing beats fast down and slowly up. A big flyer glides now and then.
- Every turn begins with the head: then neck, chest, hips, and the tail last.

## Cost
Measured from the gate with 70 pets, old and new code in turns on a busy PC (`tools/pets_perf.py 80`, the mean of the quietest second): new 1.64, 1.67, 1.83 ms, old 1.57, 1.53, 1.59 ms, 60 pictures a second for the new code. To keep it there, six pets instead of eight have the full life layer (three instead of four on phones), the pets beyond the second nearest move head, tail and wings in every other picture, and from 45 studs on the small parts and the joints inside tails and fins rest.

The cube look (tried on three creatures on 28 December, not in the game yet) has up to 15,900 triangles a creature instead of about 12,000. For that its far twins walk and come nearer: one with bones stands in from 50 studs instead of 70, from 38 instead of 45 on a phone and in Performance Mode, in the pens of others at three quarters of that. The carved ones in the game have none yet and keep the old distances. Measured with 70 pets of three heavy kinds (Nebula Dragon, Lunar Wolf, Marble Cerberus) from the gate, carved look and old distance against cube look and new distance: 384,709 and 378,455 triangles, 273 and 189 draw calls, 1.78 and 1.19 ms of script; from above all pens 746,431 and 816,529 triangles, 60 pictures a second in all of them.
