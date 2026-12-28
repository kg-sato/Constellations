# The FORM look, version B: animals modelled only from blocks

The owner chooses between A and B; until then nothing of this goes into the game. The whole animal is blocks: body, face, hair, feathers, wings, tail, horns, teeth, claws. Finely cut are only its things (crown, cloth, armour, cuffs, chains, gems) and the eyeballs.
The bar: `qa/beasts/form/B_AngelCapybara.jpg` (short fur, kind face), `B_LunarWolf.jpg` (long fur, open jaw), `B_GoldenRobin.jpg` (feathers, talons), `B_NebulaDragon.jpg` (skin wings, scales, long neck). Copy the one nearest to your creature.

## One creature
    python tools/art/turn.py tools/art/beasts_form/B/<Id>.py out=<your scratch folder> [grey]     # grey = only the grey one, for the first rounds
    python tools/art/beasts_form/B/_check.py <Id>                                                  # parts, hinges, size, 15,950 triangles, nothing loose, no shared planes
It takes about a minute and a half and writes `assets/models/BeastsForm/B/<Id>.glb` and `.json`, `qa/beasts/form/B_<Id>.jpg`, and into the scratch folder `<Id>_grey`, `_close` and `_test.jpg` (eyes shut, a walking pose).
Your file is only `tools/art/beasts_form/B/<Id>.py`. It imports the kit `_blocks.py` as K and holds:
- `PID, PUPIL, FIERCE, EYE` as in docs/MIX_LOOK.md; `MIDDLE` = height of the middle of the body, `RISE` = .24 (.09 for a tall creature), `SHADE` = .75, `FACE` = width of the face picture, `CLOSE` = more views, `POSE` = {part: turn}.
- `prepare(b, clay)`: empty the carved parts, set the frames of head and jaw, call `K.eye_place`. `sculpt(b, clay)`: the animal. `gear(b, clay)`: its things.
Take every place from the carved builder `tools/art/beasts/<Id>.py`: hips, knees, head place and size, jaw angle, wing and tail lines. x = its left side, -y = front, z = up. Silhouette, parts, hinges and size stay.

## Order of work
1. Masses in grey: skull, snout, trunk, thighs. 2. The middle size, still grey: this is what was missing before. 3. Look at the grey picture: the animal must be known without eyes, colour and gear.
4. Hair, feathers or scales. 5. Colour and eyes. 6. Gear. 7. The pose picture: no joint may open. Each round: look at the pictures large, write down the three worst faults, mend those.

## Block sizes (creature about 8 long)
- Mass: half sizes .4 to 1.2. Middle: half to a fifth of that, laid on and into the mass. Small: .02 to .06 thick, only in bunches.
- Broken edges come by themselves; `bev=.05` to `.10` makes a soft block for lips, cheeks, breast, rump. `bev=0` for all that is small.
- Every joint has a block that covers it. A detail never lies on a bare wall: the eye in a socket, the mouth as the gap between two lips, claws out of toes, a plate on a muscle.

## Turning blocks along the form
- `clay.add(part, middle, half sizes, (x, y, z) degrees)`: x > 0 lifts the back end, y > 0 lowers its left side, z > 0 turns the front to its left. `twin=True` adds the other side.
- For anything with a direction use `clay.bar(part, from, to, up, wide, thick, tone)`: bones, brows, lips, cheek bones, fingers. Two points are easier to get right than three angles.
- Trunk and neck: `clay.ring`, hoops of ten blocks, each a little wider or narrower than the next; `tilt` follows the line of the back. Legs: `clay.leg` and `clay.paw`, for birds `clay.talon`. Horns and thorns: `clay.horn`.
- Head, jaw and ears get a `K.Frame`, so that all in it turns and grows together.

## Face
- `K.eye_blocks`: `fall=5` is kind, `fall=-17, slant=-13` is fierce. Turn the eyes to the front, about (.68, -.73, .05), and let nothing stand higher before them. `K.spark` adds two lights.
- Snout: root, middle, tip; the bridge in steps; the nose a pad with a ledge and two dark holes. Lips are soft blocks. A cream block with straight sides looks like a tooth. A snarl = three slanting bars a side.

## Hair, feathers, scales, skin
- **Calm rule: breast, back, belly and thighs get few, broad bars. Each row lies close on the row below, and all of one row point the same way (`clay.shingle`). Lively edges belong only to crest, wing tips, ruff and tail.**
- Short fur: `clay.coat`, two or three rows, only where a form ends (cheek, nape, rump). The roots lie in the skin, or it looks like bricks.
- Long fur: `clay.strands`, rounds of locks of three bars that get narrower and lighter; four rounds and a ruff make a mane. Lay it back along the neck. Keep it short where it would hide the gear.
- Feathers: `clay.feather`, two or three steps. `K.laid` tells where the carved wing or tail has its feathers. A small row on the front of the arm hides where the long ones meet.
- Angles in `strands` and `shingle` start at the top; on hair that hangs down they start at the back.
- Skin wings: `clay.web`, overlapping planks between two fingers, dark at the hand. For creatures in BATS of `tools/creature_bones.py` keep its places for shoulder, elbow, wrist and tips.

## Colour
`K.fur(light, coat, dark, seam)` gives four tones, lighter to the back and darker to the ground; `COAT()`, `COAT(.3)`, `COAT(-.4)` are steps of it. Other things take three tones: top, side, below. No pure white on large faces.

## Budget (triangles, all with gear; at most 15,950, aim at 15,500)
| | all | trunk | head, jaw, eyes | hair or neck | a leg | a wing | tail |
|---|---|---|---|---|---|---|---|
| AngelCapybara | 15,268 | 3,300 | 3,900 | in the trunk | 900 to 1,170 | 1,660 | 80 |
| LunarWolf | 13,660 | 2,260 | 3,210 | 2,450 | 780 to 1,410 | none | 1,400 |
| GoldenRobin | 12,607 | 2,660 | 2,660 | in the trunk | 1,450 to 2,020 | 1,570 | 680 |
| NebulaDragon | 15,576 | 2,460 | 3,830 | 1,430 | 940 to 1,030 | 1,350 | 1,230 |

A small bar costs 8 to 12, a block with broken edges up to 44. Too many: first `bev=0` on what lies half hidden, then fewer rows. Not tried yet: several heads, fish, insects, creatures without legs.
