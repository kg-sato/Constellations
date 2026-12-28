# The MIX look: cube bodies with finely cut details

Owner, 27 December: "I like the structural look of B better but some of A's accessories / fine details just dont look the best. is there a way to basically merge the fine details with Bs cube design?" and "make sure its in our new cube like artstyle".
Pictures of the bar: `qa/beasts/mix/choice2.jpg` (six creatures, four sides), `qa/beasts/mix/details2.jpg` (close), `qa/beasts/mix/kit.jpg` (the pieces of the kit), `qa/progress/film_figures.jpg` (the characters of the films).

## One creature
    python tools/art/turn.py tools/art/beast_mix.py <Id>            # 10 to 60 s -> assets/models/BeastsMix/<Id>.glb, .json and qa/beasts/mix/<Id>.jpg (four sides)
    python tools/hybrid_check.py mix <Id>                            # parts, hinges, effect places as in the carved twin; 15,950 triangles; nothing hangs in the air
Options: `count=32` (cubes along the longest side, 28 to 36), `hair=tuft|lock`, `lean=0..3` (how much is saved; it climbs by itself until the creature fits), `noviews`.
At most three Blenders a helper; `turn.py` holds the places for all. Never install, commit or change a file in `tools/art/beasts/`.

## What the step does by itself
It runs the finished builder of `tools/art/beasts/<Id>.py` with finer tools: the body becomes calm cubes, head and jaw cubes of half the size that lie as the head does, paws half cubes only at the paw. The snout is built anew in clean steps with a bridge, a lip, broken edges and nostrils, the brow follows the upper lid, teeth are set on their gums. Hair and feathers become stepped tufts with one smooth tip. Hard pieces get lit bevels, horns and claws a cuff and a worn tip. The slits of light become real eyes with lids. The box, the parts, the hinges and the effect places of the carved twin stay.

## What goes into `tools/art/beasts_mix/<Id>.py` (only what this creature needs)
- `PUPIL` = "slit", "round" or "wide"; `FIERCE` 0 to 1 = how low the upper lid hangs at the nose; `EYE` = size, about 1.0 to 1.25.
- `TILT` = {"Head": degrees, "Jaw": degrees}: how far the head nods and the jaw is open. Only when the builder does not use `_head.Face`; read it off its `rot=`.
- `SIZE` = {part: its cubes against the body's}, `BARE` = heads that keep their own snout (beaks, visors, masks), `COUNT`, `LEAN`, `HAIR`, `SLIM` = {"flame": .6} for slimmer locks.
- `PAINT(part, place, way, colour)` -> the colour of one square of the cubes (`PAINT.h` = the size of a cube): stripes one cube wide (`SabreCub`), one clear colour instead of a shade that changes from step to step (`BubblePuffer`).
- `before(b)`: old gear off, before the cubes: `X.drop(b, part, lambda mid, col: ...)`. Also `X.shift` (moves loose pieces) and `X.thin`.
- `dress(b, M)`: new gear on, after the cubes. `M[part].box(z0, z1)` = the corners of the limb between two heights, `M[part].face(place, direction)` = the cube face there. A piece on a head is built in the head's own grid and put on with `X.seat(piece, M["Head"])`.
Good examples: `CloudPuppy` (cuffs, bell), `MarbleCerberus` (windows, chains, three heads), `NebulaDragon` (plates), `StarhopKangaroo` (nose, belt, head guard), `GoldenRobin` (feather breastplate, locks).

## The kit, `tools/art/beasts_mix/_fine.py` (import _fine as X; sizes for a creature about 7 high; `metal` = "gold", "silver", "iron", "bronze", "leather", "night" or three colours dark, middle, light)
- `cuff` strap round a square limb with rims, buckle, stitches, rivets; `shackle` iron ring with hinge and lock; `collar` cuff for a neck with a ring in front (`ring_place` says where).
- `jewel` cut stone in a setting with claws (gives setting and stone); `panel` window of light with a rim (gives frame and light: the light goes into a glow part).
- `chain`, `link` round links; `bell` (gives bell and clapper); `stud` rivet or button; `beam` a bar with broken edges.
- `plate` plate with rim, field, ridge, rivets; `lames` plates that overlap down a limb; `scale` one feather or scale of metal, for rows.
- `ringed_horn` a hero's horn; `horn`, `claw`, `tooth` with cuff and worn tip; `tuft` one stepped lock or feather.
- `nose` a nose with nostrils on the snout; `hole` one nostril; `eyes` is called by the step; `rings` and `ring_of` for a piece of your own; `mirror` for the other side.
Figures that are no creatures (`tools/art/film_figures.py`) are drawn from the start with the same kit: `cubes`, `put`, `eye`, `coat` (rows of feathers), `knit`, `scarf_end`.

## What to look at, in this order
1. The front picture small: does one see at once what it is, and is it as strong as the carved one? 2. The eyes: both free, looking ahead, the lid colour fits. 3. The snout: a clear lip, nothing covers an eye, no floating tooth. 4. Head: no plane larger than about three body cubes without a feature, no step under one cube. 5. Gear: sits on the cubes, neither sunk nor in the air. 6. All four sides: nothing cut through, no gap at shoulder or hip. Then two close pictures of head and gear.

## Usual faults
- Gear is only a rim: it sank into the cubes. Take its place from `face()` or `box()`, not from the old builder's numbers.
- Stairs on a head: `TILT` is wrong or missing. Ribs on a slanted piece: turn a small block of its own instead of a slanted box in the grid.
- A round head is a pile of thin slabs, or a small snout a staircase: larger cubes (`SIZE = {"Head": .7}`), one colour with `PAINT`, `BARE`, and the brow or the snout as one cut piece over the cubes (`CometTadpole`: brow, `AriesRam`: snout). A piece in front of the creature's box is pressed flat: the box of the carved twin is the limit.
- Empty eye sockets: build again, the step finds the look of every eye by itself since 28 December. If an eye looks the wrong way, set `b.pet.parts["LidL"].way = (direction out of the face, place)` in `before(b)`, the same for LidR; it goes before everything else.
- A blink scales the lid from its hinge, so the hinge is the middle of the lid's own upper edge: leave `pivot` of a lid at `None`, the step does the rest and the check measures it.
- Only `LidL`, `LidR` and the lids of further heads (`LidL2` ...) become eyes; the check fails when one of them has no `Eye` part.
- An eye is half covered: `EYE` smaller, or a crest or plate dropped in `before`.
- A thin or curved skin (neck, tail, trunk, hand, cape) comes out as crumbs: take it off in `before` and build it in `dress` from blocks along its line (`FrozenHydra`, `TeslaEel`, `BlizzardTitan`).
- A bird's wing as thin quills with sky between them: every wing is one closed surface of broad stepped feathers with the bands and tips of the carved colours. Since 28 December `tuft` does this by itself (shapes `feather` and `covert`: broad to the tip, a colour for each length). If gaps stay, `SLIM = {"feather": 1.3}` makes them wider; `SnowOwlKnight` has feathers of its own cut (`blade`). Look at it against the sky.
- A speckled patch where two parts overlap (knee, neck, tail): their faces share a plane. The step moves limbs apart by itself; for blocks of your own keep 0.02 away from the plane of the part they touch. The check names the pair and the square studs; if one is left, move the smaller part by about .012 at the end of `dress`.
- Locks look like bricks: too wide (the width of `tuft` is half the lock) or the lower row lies over the upper one.
- White goes blind in the game's light: keep the lightest large faces at about (215, 238, 255), pure white only for edges and light points.
- Too many triangles: `COUNT = 30`, fewer windows and rivets, one row of small feathers less. Light adds about 3 percent.

## Limits
15,950 triangles a creature (a mesh of Roblox: 20,000). No letters or runes, no crosses with bent arms, no zigzag bolts, no crescent with a star, no sign of a religion (`docs/CREATURE_BRIEF.md`, last section). The colours and the owner's names stay. Not covered by the check: walks, moves and effects in the game.
All of them at once, with the check and one picture for each section: `python tools/mix_all.py` (its head is the manual).
