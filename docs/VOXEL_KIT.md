# Building a creature in the voxel look (28 December 2026)

What the look is and all measured numbers: `docs/VOXEL_LOOK.md`. This page says how to build. Example to copy: `tools/art/beasts_voxel/CosmicLion.py` (about 100 lines, of which 40 are its crown and cloth).
Pictures of what the kit gives: `qa/beasts/voxel/kit_heads.jpg` (all kinds of heads), `kit_bodies.jpg` (paw, cloven hoof, pillar, talon).

## Files
| File | What it does |
|---|---|
| `tools/art/beasts_voxel/_kit.py` | `Animal`: trunk, neck, legs, feet, heads by kind, ears, leaves, feathers, cuffs, stars |
| `_voxel.py` | below it: `Block` (boxes cut into cells), `leaf`, `tube`, `drop`, `ball`, `sheet`, `eye`, the mottled picture |
| `_finish.py` | writes `assets/models/BeastsVoxel/<Id>.glb` and `.json`: directions, colours, picture places, grey twins, box and hinges of the carved twin |
| `_step.py` | the automatic step from version B; gear, horns, hair and places come from it (its own notes stand at its top) |
| `places.json` | hinges, boxes and effect places of all creatures in the builders' units (made by `_places.py`) |
| `_studio.py`, `_check.py` | pictures from the shipped file; the project's check |

## Order of work
1. Look at the reference animal of the same kind in `qa/refs_voxel/large/`, at our creature's picture in `qa/beasts/form/B_<Id>.jpg` and at its text in `docs/CREATURES.md`.
2. `a = Animal("<Id>", tones)`. Tones by name: `coat`, `pale` (belly, lips), `under` (the coat near the ground), `sock` (feet), `ear`, and if needed `root` (skin under a mane), `hoof`, `skin` (a bird's legs), `plate` (a machine).
3. Trunk: `a.trunk(rows, ribs, hips, ridge, belly)`. Rows are (y, half width, lowest, highest) from the chest to the rump, 6 to 9 of them. Chest highest, waist 3 to 5 steps lower at its underside.
4. Legs: copy `LEGS` from the version B file, then `a.legs(LEGS, "paw" | "hoof" | "cloven" | "pillar", w=thickness, size=foot)`. Birds: `a.talons(...)`. Tall necks: `a.neck(...)`.
5. Head: `h = a.head("<kind>", place, k=size, gape=...)`. Kinds: cat, dog, fox, bear, horse, deer, ox, rodent, pig, ape, dragon, lizard, snake. The place is the `P` of the version B file; k is 1.0 for a head as large as the
   lion's (1.8 units wide). Below 8 degrees of gape the mouth is shut. Any measure of `KIND` can be given for one creature: `a.head("cat", P, long=1.2, brow=3)`. Birds: `a.bird(...)`. Machines and insects: `a.mask(...)`. Then `a.ear(...)`.
6. Look at it now, before anything else is made: `a.save(whole=False)` writes what is there to `qa/beasts/voxel/tmp/`; the finished model stays as it is.
7. What is smooth: `a.rounds(...)` for manes, ruffs and coats of leaves, `a.tuft(...)` for tails, `a.feather(...)` for blades with a painted rim, field and heart; things from `_step.py`.
8. `a.save()`. It stops with a clear message if a part has no surface or the box is more than 8 percent away from the carved twin; smaller differences it takes up itself in the outer thirds.
9. Check and look, always at the shipped file:
```
python tools/art/beasts_voxel/<Id>.py
python tools/art/beasts_voxel/_check.py <Id>
python tools/art/turn.py tools/art/beasts_voxel/_studio.py assets/models/BeastsVoxel/<Id>.glb <picture.jpg> 42,8,7.6 90,5,8.2 0,4,4.8,0,-2.4,2.6
```
Also with `lid=.6`, `lid=1`, `twin`, and `pose=<file.json>` (the POSE of the version B file). A picture path must be absolute. The build takes about a second and needs no Blender, unless things come from `_step.py`.

## Sizes
All steps follow from `a.step` = the way from nose to rump divided by 41.
| Where | Step |
|---|---|
| trunk | 1 |
| neck, upper leg | .94, .88 |
| lower leg | .79 (slim shanks .71 to .50) |
| foot, toes | .62, .50 |
| head, ears | .54, .46 |
| eye | 14 pixels wide, drawn |

## What makes it good
- Few boxes, each turned in its own direction. A calm face needs no detail; do not add steps to fill it.
- Relief is a flat plate one step thick with round corners (`Block.plate`), at most two on top of each other: thigh, shoulder, forearm. Ellipsoids (`Block.egg`) crumble at their edges; use them only for ribs and hips.
- Limbs begin well inside of their neighbour (`before`), so no joint opens when they turn.
- Paint what lies under a mane in the mane's dark tone (`root`), or light splinters show between the leaves.
- Leaves: the front rounds are narrower and lighter, each round covers the roots of the one behind it. Tips lift off the body; where they would run into the shoulder they pass outside (`over`).
- White animals are a light grey of about 220, only lips and belly are nearly white; else the steps vanish in the light.

## Budget: 15,950 triangles with lids
The lion has 14,254: mane 4,156, four legs with feet and cuffs 3,768, head with teeth, ears and eyes 3,730, trunk and cloth 1,726, tail 874. Save first on what nobody sees: the back rounds of a mane, the inner side of a cloth, small teeth.
Faces that lie inside of another box of the same part are left out by themselves.

## Limits
- Snakes' bodies, fish, slimes and shells have no function here; `_step.py` does them.
- `head` puts one head on the parts Head and Jaw; for more heads give `part`, `jaw` and `tags`. That has not been tried yet.
- Seen in Blender only; what the trial in the game teaches belongs here.

## The automatic step (28 December, evening of the lion)
All pets but the ones with a file of their own here (CosmicLion, LunarWolf) come from `_step.py`, which reads the drawings of version B (`tools/art/beasts_form/B`).
- `python tools/art/beasts_voxel/_all.py [build] [check] [sheets] workers=8 [Id ...]`: all in about four minutes, no usage. Models lie in `assets/models/BeastsVoxel` (not in git, 450 MB with joints and far models: this command makes them again).
- Heads: layers four cells long, then no ledge and no slit narrower than three cells, no patch under 24 cells (`grids`). The plates of brow and cheek have one even face (`emboss(flat_=True)`). A dark line runs along the lip (`lined`).
- Eyes come forward until no more than a seventh of them is covered (`buried`). Heads that are drawn apart and then set into the animal take their eyes and their smooth pieces with them (`carried`, `lean`).
- Beaks, dishes of owls, long horns, tails, tentacles stay smooth (`SMOOTH`, `kind`).
- `unflicker` moves faces of two parts out of one plane.
- What one animal needs otherwise stands in `OWN` (bowls, tidy, slab, lean).
- Limits: 30,000 triangles an animal, under 20,000 a part.
- Film characters: `tools/art/film_layers.py` cuts the figures of `film_smooth_*.py` the same way; `film_figures.py` calls it by itself.
- Into the game: `python tools/creature_shapes.py <Id ...|all> game` (joints, folded wings, far models, seats, walk check, upload, install).
