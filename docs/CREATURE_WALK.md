# How the creatures walk, turn, stand and fly (27 December)

The owner: "Make sure they all have well made similar to our new wings, walking / movement animations." This page says what was wrong, what we learned from real animals and where it is set.

## Where it is
| File | What it does |
|---|---|
| `src/client/Pets/Bodies.luau` | All data: the gaits, one block per body plan, one line per creature (weight, tempo, pride, sneaking, spring, swagger, limp ...). |
| `src/client/Pets/PetGait.luau` | The body and the legs: the feet that are down carry the body, each footfall pushes it into a spring, a planted foot does not slide. |
| `src/client/Pets/PetBody.luau` | Everything else: neck, head, jaw, ears, tail, wings, fins, arms, tentacles, what hangs and what trails. It looks at part names and their Motion only, so a new skin with the same parts works. |
| `src/client/Pets/WingFolds.luau` | How each pair of wings lies when it is closed. Written by `python tools/wing_folds.py` from the models; run that again after a new skin. |
| `tools/gait_film.py` | Films a creature on this PC without Studio, with the game's own pose code. `check` looks at all of them in six seconds: does a foot slide, is a number broken. |
| `tools/beasts_look.py gait <Id ...> as=<name>` | The same film in the game. |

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
