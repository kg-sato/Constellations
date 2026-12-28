# The folding wings: how to make the next pair (27 December)

For helpers who build one of the fifteen other pairs. You work offline: no Studio, no install, no change to the game's code. Magma Core (tier 7) is built and installed this way; everything below was done with it or with the four rough demos unless it stands under "Open".
What each pair should be: [WING_TYPES.md](WING_TYPES.md). The owner's words: [BIG_CHANGES_1227.md](BIG_CHANGES_1227.md), second paragraph, and his example `qa/tmp/wing_example.png`: one clear outline a pair, different from all others. Feathers: spikes and thin sticks do not read as feathers ([CREATURE_BRIEF.md](CREATURE_BRIEF.md), last section); use skins, panes and broad overlapping blades.

## Read, copy, leave alone
- Read: `tools/art/fold_wings.py` (the builder; Magma Core is `magma()` in it) and `tools/art/fold_demo.py` (four other ways to fold in 80 lines).
- Copy: `fold_demo.py` to your own file `tools/art/fold_<name>.py`. Keep its first lines up to `fw.PAIRS.clear()` and its last block, and write your `@pair(...)` between them. From `magma()` copy what you need (`rock`, `hook`, `cord`, the three skins between fingers, the skin between arm and hem); `lava()` and `rock_plate()` can be used as they are.
- Leave alone: `fold_wings.py`, `wild_wings.py`, `Flight/WingRig.luau`, `Flight/WingStyles.luau`, `voxel_wings_swap.py`. If one of them cannot do what you need, tell the coordinator.

## How a pair is described
```python
@pair("SaturnWings", tier=8, style="owl", tint=(40, 60, 120), glow=(150, 236, 255))   # the Id of WingsConfig, the flight style, the shade, the colour of all light
def frost(K, W):            # K = the skeleton, W = what draws the skin; returns the back plate or None
```
**The plane.** You draw the right wing as seen from behind: u = out from the spine, v = up, d = toward the camera. The other side is mirrored by itself. The shoulder is at `(0.42, 0.12, 0.2)`; the skin of his back lies at d = -0.26, so nothing with u under 1 may go below that.

**Three angles.** Every bone gets three angles from "straight out", counter-clockwise: `(spread, drawn, tucked)`. You draw the wing half open; the drawn angle has to be about the middle of the other two, because one smooth curve runs through all three.

**Bones.**
- `A = K.wing("A", shoulder, spread=(flap, sweep, pitch), tuck=(...))`: one call for each wing of a side. Two a side work offline (`DemoPetals`, with `lag=0.09, gain=0.7` for the lower one).
- `K.bone("Arm", A, "Arm", angles, length)`, `"Fore"` (joint `"Elbow"`), `"Hand"` (joint `"Wrist"`). A pair may have none of them: `DemoFan` has blades only.
- `K.finger("F1", "Hand", [angles of each link], (lengths), order, at_=wrist, d=depth)`: order 0 = the front finger, 1 = the last. It returns the path to draw along.
- `K.web("Web1", "Hand", "F1_1", "F2_1")` = the belly of the skin between two fingers; the air pushes it out. `K.finger("Hem", A, ..., ch="Hem")` = the skin's edge at the body.
- The joint names Arm, Elbow, Wrist, Fan, Web, Hem are fixed: the driver moves by them. The bones' own names are free, but a chain has to be `<Name>_1, _2, ...` (finger() does it).

**Skin.** Before you draw, say what it hangs on: `W.stiff("Fore")` (a rock, a claw, a plate), `W.chain("F1")` (along a finger), `W.stiff("0_1")` (stays with the body), or `tie=[...]`, one `{bone: weight}` for every corner, mixed with `mix()`, at most four bones a corner. Then `W.tube`, `W.sheet`, `W.plate`, `W.gem`, `boulder`, `lathe` as in `wild_wings.py`.
- Three materials: the body (its own colours), `cls=True` = light in the pair's one glow colour, `cls="Glass"` = 30 % see-through in its own colours. A pair needs a solid body too; glass alone cannot be hung up.
- What overlaps when tucked needs its own depth: the demo's blades lie 0.13 apart in d.

**Back plate.** The function returns a `Geo` for the plate on his back (`rock_plate(shoulder)` is Magma's); it stands still and hides the shoulders' roots.

**The five ways to fold** (pictures: `qa/progress/fold/other_four_ways_rough.jpg`): umbrella = Magma; fan = `DemoFan`; petals = `DemoPetals`; elbow = `DemoElbow`; plumes that lie down = `DemoPlumes`.

## Limits
- Triangles for the whole pair: not more than the pair has today: T1 9,118, T2 16,278, T3 4,192, T4 10,756, T5 4,192, T6 8,338, T8 12,838, T9 19,956, T10 6,766, T11 16,466, T12 9,948, T13 8,256, T14 10,106, T15 9,188, T16 8,308. Magma has 7,400 (before 8,780). Fewer is better.
- Bones: Magma has 20 a side. Stay near that: only this number has been measured in the game. `DemoElbow` has 26 a side, offline only.
- Width: Magma reaches 8.1 studs to each side when spread.

## Build and look (Git Bash, in the project folder)
```bash
export VW_OUT_ROOT=qa/tmp/wings/<Id>          # your own folder: without it you overwrite the model that is in use
python tools/art/turn.py tools/art/fold_<name>.py <Id>                                    # builds; waits for a free Blender; prints triangles and bones
python tools/fold_check.py <Id> tuck                                                      # the ten best shoulder angles for tuck=(...); put the first one in, build again
python tools/fold_check.py <Id>                                                           # five shares folded, then every state played by the real driver
python tools/art/turn.py tools/art/fold_film.py <Id> $VW_OUT_ROOT/fold.jpg fold           # spread, half open, tucked, from five sides
python tools/art/turn.py tools/art/fold_film.py <Id> $VW_OUT_ROOT/whole.jpg whole         # folding in eight steps, then one beat of its own style
python tools/art/turn.py tools/art/fold_film.py <Id> $VW_OUT_ROOT/beats.jpg beats         # all seven flight styles on your pair, from the player's camera
python tools/art/turn.py tools/art/fold_film.py <Id> $VW_OUT_ROOT/play.jpg play stand@2-14 walk/back run/side jump land charge fly@0-1.4/chase
```
Every picture command ends with a line `PICTURE <path>`; if that line is missing, read the error above it. Glass is shown solid in these pictures.

**What the numbers mean** (studs; his soles are at -3.65). Tucked, standing and walking: `body`, `legs`, `head`, `middle` 0.00 and `lowest` not under -3.6 (Magma: -3.42 tucked). In flight Magma goes up to 0.3 into the body and 0.37 into the legs at the bottom of a beat; do not go deeper. `arms` counts his arms hanging down, so ignore it in flight.
**What to see.** Tucked from behind: head and arms free, the wings narrow, nothing on the ground. Spread: level from tip to tip, not a V. Half way: no torn or crossed skin. Then lay it beside Magma: `python tools/art/turn.py tools/art/fold_film.py MagmaWings qa/tmp/wings/magma.jpg fold` without `VW_OUT_ROOT`.

## Flight style
Twelve exist, as tables of poses in `Flight/WingStyles.luau`. The first seven: dragon heavy, folds on the way up; falcon few deep strokes of a narrow wing, then a glide; hummingbird small and very fast; glider long and still; moth wide and soft; owl slow, big arcs; jet locked, only the tips steer (picture: `qa/progress/fold/beats_seven_styles.jpg`). New on 27 December, looked at in Blender only: phoenix a slower owl whose long blades arrive late; thrust cocked and held, one hard stroke, then shut while he shoots on; third a glider with one strong stroke and two low swells; manta no beat, a wave runs out to the tips; seraph a moth with three wings a side, one after another.

A pair names its style and its own changes: `@pair("SaturnWings", tier=8, style="phoenix", tune=dict(Hz=0.7, Act=dict(Flick=0.3)), ...)`. Any field of a style can stand in `tune` (the list is at the top of `S.Styles`). The most useful ones:
| Field | What it does |
|---|---|
| `Hz` | beats a second |
| `Amp` | how large the beat is, 1 = as in the table |
| `Follow` | how far what hangs on the hand stays behind, 1 = as in the table; not together with `Give` |
| `Wave=[degrees, share]` | a wave from root to tip: this much at the tip, this share of a beat later there |
| `Step` | how far each step bends the wing while he walks: about 3 for paper and cloth, 1 for a dragon, 0.5 for glass |
| `Act` | how large the small acts are while he stands: a number for all, or `dict(Flick=0.3)` for one alone (Resettle, Stretch, Shake, Shrug, Flick) |
| `Poses=dict(Run=[...])` | a posture of its own in place of the shared one, twelve numbers as in `S.Poses` |
| `Glide=dict(Secs=[1, 2])` | only what is named in it changes |

| Tier | Style | tune |
|---|---|---|
| 1 Paper | moth | two or three slow beats and a long glide: Hz 0.95, Amp 0.6, Glide, stiff ribs (Give), the hummingbird's Acts; Step 3 |
| 2 Rainbow | moth | Hz 2, Amp 0.9, Step 3 |
| 3 Thunderbolt | falcon | Step 0.8 |
| 4 Aero Jet | jet | Step 0.5, a Dive of its own |
| 5 Lunar Crystal | owl | Step 0.5, a Run of its own |
| 6 Galaxy | glider | from its builder: Hz 0.58, Amp 2.7, Wave, Follow 1.6; Step 0.8 (at 3 the dark fold next to him came through the galaxy at every step; the folds also hang 4 to 8 degrees clear of it when shut) |
| 7 Magma Core | dragon | none |
| 8 Frost Phoenix | phoenix | Step 0.8 |
| 9 Cyber Mecha | thrust | Step 0.5 |
| 10 Void Raven | dragon | Hz 0.8, Follow 1.6, Step 1.5 |
| 11 Olympian | owl | Hz 0.8, Follow 0.6, Step 0.5 |
| 12 Astral Glass | moth | Hz 1.4, Follow 1.2, Step 0.5 |
| 13 Sandglass | third | Step 0.6 |
| 14 World Tree | dragon | Hz 0.75, Amp 1.1, Step 1.5, Act Flick 0.3 |
| 15 Starsea | manta | Step 2 |
| 16 First Light | seraph | Step 0.8 |

Tiers 10, 14 and 16 are proposals until their pair is final.

In the skeleton itself:
- `spread=(flap, ...)`: the open wing has to lie level in the air. Magma needs -20; first guess: minus the angle at which the tip stands over the shoulder.
- `gain` = how much of the stroke this wing takes, `lag` = how much later it follows (share of a beat; seraph sets its own), `soft` on a finger = how far it gives (over 1 softer, under 1 stiffer).
- A pair without arm, elbow and wrist folds by the average of all four joints, so a falcon with blades only does not stay shut.

## What has to stay as it is
The builder and the install tool make all of this; do not rename or add to it by hand.
- Parts `WingL`, `WingR`, `WingLGlow`, `WingRGlow` (and `...GlowGlass`), `Mount`. Bones `<Part>_<Name>`; `<Part>_0_1` is the still one.
- The skeleton goes into the game as the model's attribute `Skeleton`. The driver, the shop's cards, the buy films, the reveal's double and the tip trails all read it from there; no script knows a pair by name.
- The shop card frames the wing by `Span`, the trails start at the longest finger (`tip_torso`), embers and sparkles at the last bone of every finger. All three are worked out from your bones.
- Installing (coordinator only): build without `VW_OUT_ROOT`, delete `assets/models/VoxelWings/boned/<Id>.*`, then `python tools/studio_lock.py main -- python tools/voxel_wings_swap.py <Id>`. The tool is written to move the old pair to `ServerStorage.QA_Keep.BeforeFold`.

## Mistakes I made, and how to see them
- **The spread wing stood like a V** and never came under level: the flap in `spread` was 2 instead of -20. See the `beats` picture.
- **Tucked tips went through each other** by up to 1 stud: leaning the wing back also moves its tips inward. See `middle`; use `tuck` to find the angles.
- **Too long to hang.** A blade that hangs straight down from the shoulder may be about 3.7 studs long. `DemoFan`'s are 7.8 and reach 3 studs under the ground: it is a demo of folding, not of size. Longer ones need an arm that carries them up first, as Magma's does. See `lowest`.
- **Fingers curled too far when tucked** and no shoulder angle could help. Keep the tucked angles of a finger's links within about 15 degrees of each other.
- **A small act pushed a finger 0.49 studs into a leg** although the tucked pose was clean. Check the row `stand`, not only the five shares.
- **I judged from still pictures.** The worst fault (below) showed only in a clip of him standing still for ten seconds.

## Open and lately closed: do not work around these
- **Standing pose: closed.** He stands tucked in the game (`qa/progress/fold/001_0-00-02_Ground-from-behind.mp4`, `002_0-00-39_Ground-from-the-side.mp4`). The cause: the game puts every bone that a frame does not write back to the drawn pose. The driver now writes all of them every frame (`WingRig.Hold`); whoever moves bones of a worn pair himself has to do the same.
- **Enlarging: closed.** A part's `Size` leaves its bones where they were, so the wing tears off the back plate. `Model:ScaleTo` takes them along (the Wing Size upgrade does it that way), and `WingRig.Copy` now does it for loose copies at any `Size`. Both hold together in Studio at 1.8 times the size, in the buy film and in the potion film (`qa/lab/wings_pc_16x9_7.mp4`, `wings_pc_16x9_potion.mp4`). The opening film's large wing uses the same function and has not been filmed.
- **Glass: closed.** Astral Glass is in the game; its panes stay in their leads, folded and spread.
- **Two and three wings a side: closed.** Rainbow, Astral Glass and First Light are in the game.
- **Jets and turning parts.** Flames: `@pair(jets=[(bone, (x, y, z), size)])`, blowing along the bone from that point (tiers 4 and 9). Parts that turn by themselves (the rose window of tier 12, rings): this builder has none.
- **Pictures in the shops.** The tool also works out how far the open wings are raised there, so that a wide flat pair fills a square frame (`Picture` in the skeleton). `Kit.wingPicture` uses it everywhere; all sixteen on PC and phone: `qa/progress/fold_icons.jpg`.
- **Films.** In a film about new wings the actor's mode "idle" holds them open; everywhere else it means tucked. A film that wants a place on a wing asks `Sets.OnBone(model, bone, place, scale)`; a pair has only the parts `WingL`, `WingR`, their lights and `Mount`.
- **Large wings on the ground.** At the end of a build the tool writes two things into the skeleton: for every bone the point of its skin that hangs lowest when tucked (`Low`), and for every wing the smallest change of its shoulder that clears the ground at Wing Size 1.3 (`Big`). The driver lifts by them. Offline, standing and walking at 1.3, no pair goes deeper than 0.11 studs. By hand: `python tools/fold_check.py <Id> lows`.
- **Cost** with every bone written every frame, on this computer: one pair in flight 0.15 ms a frame, his own and three near 0.44 ms, six players 0.40 ms (worst frame 1.1 ms). Phones not measured.
