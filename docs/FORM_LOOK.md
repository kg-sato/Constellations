# The FORM look, version B: blocky animals from few closed pieces

Owner, 28 December: "Is there a way to make it look more smooth? like there are alot of cracks / divots in especially the facial structure of the pets". So: the block look and the proportions stay, but every large form is ONE closed piece with wide cut edges. Small blocks stand only for what sticks out. Finely cut are only the things (crown, cloth, armour, cuffs, chains, gems) and the eyeballs.
The bar: `qa/beasts/form/B_LunarWolf.jpg` (fur, open jaw), `B_AngelCapybara.jpg` (kind heavy face), before and after in `smooth1_*.jpg`, the six kinds of head bare in `smooth1_heads.jpg`. Feathered wings: `B_AngelCapybara.jpg`. GoldenRobin: a whole bird. NebulaDragon: skin wings, a long neck. SpiralNautilus and VortexOctopus: a shell, soft arms (`_soft.py`).

## One creature
    python tools/art/turn.py tools/art/beasts_form/B/<Id>.py out=<your scratch folder> [grey]     # one and a half minutes; grey = only the grey one
    python tools/art/beasts_form/B/_check.py <Id>                                                  # parts, hinges, size, 15,950 triangles, nothing loose, no shared planes
It writes the model to `assets/models/BeastsForm/B/`, `qa/beasts/form/B_<Id>.jpg`, and `<Id>_grey`, `_close`, `_test.jpg` (eyes shut, a walking pose) into the scratch folder.
Your file holds `PID, PUPIL, FIERCE, EYE` (docs/MIX_LOOK.md), `MIDDLE` = height of the middle of the body, `RISE` = .24 (.09 for a tall creature), `SHADE` = .75, `FACE`, `CLOSE`, `POSE`, and
`prepare(b, clay)` (empty the carved parts, frames of head and jaw, `K.eye_place`), `sculpt(b, clay)` (the animal), `gear(b, clay)` (its things).
Take every place from the carved builder `tools/art/beasts/<Id>.py`: hips, knees, head place and size, jaw angle, wing and tail lines. x = its left side, -y = front, z = up. Silhouette, parts, hinges and size stay.

All that is older than its files at once, four at a time, with a list of faults: `python tools/art/beasts_form/B/_all.py` (`dry` = only say what would be built).
`python tools/art/beasts_form/B/_trial.py <Id>` tells what only the game shows. "flicker" = two faces of one part in one plane: move one of them by .02.

## The head: four calls
    K.skull(f, COAT, "snout")      K.cheeks(f, COAT, "snout")      K.lips(f, LIGHT, "snout", gum=GUM)      K.jaw(j, COAT, "snout")
`f`, `j` = the Frames of head and jaw with the carved size as `k`. Kinds: `snout` (wolf, fox, dragon, horse), `cat` (short muzzle), `heavy` (bear, capybara, mammoth, tortoise), `beak` (birds; lips = the upper beak, jaw = the lower), `flat` (frog, fish, snake), `mask` (insects).
- `wide=`, `high=`, `long=` stretch it (1.2 = a fifth more). For a head of its own give `rows=`, sections from back to front as in `K.HEADS`: narrow them slowly, five to seven are enough.
- `K.eye_blocks` = one closed frame with its lids. `fall=5` is kind; `fall=-17, slant=-16` is fierce, its upper lid cuts a fifth of the eye. The eyes look to the front, about (.68, -.73, .05). `K.spark` adds two lights.
- Then only what stands out: `K.brow` for a heavy brow, nose pad with two dark holes, teeth, a mark on the forehead. No bars for cheek bones, wrinkles or temples.
- Nostrils stand at least .03 in front of the nose and are not turned to the side, or half of each flickers in the game. A dark iris glows red there: take a light warm tone.
- The shut lids take the size of the window in `K.eye_blocks` by themselves.
- Ears and horns must stand IN the skull: it is narrower than a stack of blocks was.

## Trunk and legs
- `clay.ring`: hoops from the throat to the rump, one after the other in the order of the body; they melt into one piece. Tones run from the back round to the belly.
- On it at most three pairs of muscles (breast, hind quarters, shoulder) as `clay.tube`: thin at both ends, so that they grow out of the body.
- `clay.leg`: two closed pieces a leg with the muscle on it, `s=` how thick; then `clay.paw` or `clay.talon`. Other limbs, necks, tails, fingers: `clay.tube` along their line, never a chain of blocks.

## Hair, feathers, scales, skin
- Few, long, broad locks. All of one round grow the same way and lie over the roots of the next. Under them lies a `clay.tube` in nearly their own colour, so that no root is dark. Tones of one lock lie close together.
- Mane: four rounds of about twelve `clay.strands` with `wide` .3 or more, and a ruff laid back along the neck. Keep it short where it would hide the gear. Short fur: one row of three or four broad `clay.coat`, only where a form ends.
- **Calm rule: breast, back, belly and thighs stay smooth or get few, broad rows (`clay.shingle`). Lively edges belong only to crest, wing tips, ruff and tail.**
- Feathers: `clay.vane` = one broad feather in one closed piece. A wing = four calls of `K.plumage` with the SAME long feathers of the carved wing (`K.laid` gives them, the ones marked "feather"), see `wings` in `AngelCapybara.py`: 10 long ones with a coloured end; over them 8 of `long=.60, lift=.12` and 7 of `long=.33, lift=.23`; 8 of `long=.50, lift=.12` on the side that looks forward. The short rows have one tone each, no coloured ends (those look like scales). The arm = one `clay.tube`. Do not use the carved short feathers: their ends sink into the long row.
- Skin wings: `clay.skin` between two fingers = one closed skin with rings of colour, each finger one `clay.tube` (see `wings` in `NebulaDragon.py`); keep the joints of BATS in `tools/creature_bones.py`.
- A round of feathers (back, thighs, neck): `K.plumage(clay, part, K.around(...), n, tones, twin=False)`. Horns, thorns, claws, teeth: `clay.spike`.
- Angles in `strands` and `shingle` start at the top; on hair that hangs down they start at the back.

## Colour and light
`K.fur(light, coat, dark, seam)`; `COAT()`, `COAT(.3)`, `COAT(-.4)` are steps of it. The kit colours by PLACE: a face runs from light above to shade below, no block has a light and a dark side of its own. The last step of every build (`twin_light`) moves the whole creature to the brightness of its carved twin, so do not darken tones by hand for the game. Use one step for a whole head, a lighter one for lip and brow. Other things take three tones: top, side, below. No pure white on large faces.

## Order of work
1. Grey: skull, trunk, legs. The animal must be known without eyes, colour and gear. 2. Hair or feathers. 3. Colour, eyes, gear. 4. The pose picture: no joint may open.
**Files written before 28 December, 06:28:** hoops, locks, legs, eye frames and the four head calls no longer lie in `clay.all` but in `clay.forms` (hoops in `clay.hoops` until `clay.melt()`). Code that counts, copies, moves or deletes through `clay.all` must take `clay.forms` along: see `_birds`, `_heavy`, `_hunters`, `_scaled`, `_swimmers`.
Each round: look at the pictures large, mend the three worst faults. A crack, a sliver, a corner that sticks out of a surface: take a block away, do not add one.

## Budget (triangles with gear; at most 15,950)
LunarWolf 10,400 (head, jaw, eyes 2,300; mane 1,600; trunk 1,000; a leg 650 to 1,300; tail 1,000). AngelCapybara 12,300 (head and eyes 3,000; trunk 1,700; a wing 1,700; a leg 690 to 1,040). About a quarter less than with loose blocks: spend it on gear, or leave it.
Not tried yet: several heads on one body, fish, creatures without legs.
