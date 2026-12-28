"""LureAngler, version B "all blocks": the angler of the abyss from few closed pieces. Almost all of it is a mouth: an underjaw like a drawbridge with needles as long as swords, small
burning eyes under a helmet of horn, torn fins with long bones. Things: the star in its golden cage on the rod, the swallowed anchor on round links, windows of light along its
flanks, rivets in the helmet.
    python tools/art/turn.py tools/art/beasts_form/B/LureAngler.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _swimmers as W  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "LureAngler", "round", 1.0, 1.0, 3.2, .10
FACE = 6.0
CLOSE = [("Body", 7.4, 10, 90), ("FinL", 5.4, 24, 50), ("Tail", 6.4, 10, 70), ("Jaw", 5.4, 0, 20), ("Body", 9.4, 40, 150)]
POSE = {"Head": (6, 0, 12), "Jaw": (-12, 0, 0), "FinL": (0, 24, 0), "FinR": (0, 20, 0), "Tail": (0, 0, 24)}
SHADE = .75
SKIN = K.fur((255, 190, 92), (240, 122, 46), (178, 64, 38), (112, 30, 36))
SUN, HIDE, RUST, DARK = SKIN(.42), SKIN(), SKIN(-.42), SKIN(-.90)
NIGHT = K.fur((132, 88, 144), (86, 50, 96), (56, 28, 62), (34, 16, 40))
PLUM, DEEP = NIGHT(.0), NIGHT(-.70)
HORN = K.fur((214, 182, 214), (146, 104, 154), (90, 54, 98), (54, 28, 60))
LILAC, HORN2 = HORN(.20), HORN(-.35)
BONE = ((255, 250, 228), (255, 242, 212), (214, 190, 170))
GUM = ((224, 76, 96), (196, 52, 76), (134, 28, 54))
MAW = ((96, 20, 52), (74, 14, 40), (48, 8, 28))
PIT = ((40, 18, 46), (30, 12, 36), (20, 8, 26))
GLOW = (255, 226, 110)
SHINE = (GLOW,) * 3
FIN = [PLUM, RUST, HIDE, SUN]
RAY = [HORN2, LILAC, BONE]
P, HEAD_K, TILT, HINGE, GAPE = A((0, -.55, 3.42)), 1.32, -9, A((0, .30, -.22)), 34
LOOK, EYES = X.unit((.64, -.76, .10)), A((.86, -1.04, .48))
SKULL = [(.88, -.10, 1.18, 1.14, .62, .24), (.36, -.16, 1.36, 1.26, .70, .29), (-.36, -.12, 1.32, 1.22, .66, .29), (-.86, -.08, 1.04, 1.06, .56, .22), (-1.26, -.04, .72, .84, .44, .16), (-1.62, -.02, .44, .56, .30, .10),
         (-1.80, .02, .28, .38, .20, .06)]
UPPER = [(1.16, -.10, -.08), (1.10, -.60, -.05), (.86, -1.18, -.03), (.42, -1.62, -.02), (0, -1.74, -.02)]
LOWER = [(1.24, -.05, -.19), (1.24, -.66, -.19), (.94, -1.52, -.19), (.42, -2.06, -.18), (0, -2.20, -.18)]
TRUNK = W.Hull([(0, -.70, 3.25), (0, .1, 3.35), (0, 1.0, 3.30), (.04, 1.9, 3.15), (.16, 2.8, 3.02), (.36, 3.5, 2.98)],
               [(1.46, 1.50, 1.62), (1.66, 1.62, 1.86), (1.50, 1.40, 1.66), (1.08, 1.04, 1.20), (.62, .70, .70), (.40, .50, .46)])
CUTS = (.0, .21, .30, .37, .45, .52, .60, .665, .725, .79, .84, 1.0)      # every second stretch is a plum band
ROOT, STERN = A((1.28, .55, 2.75)), A((.36, 3.45, 2.98))


def prepare(b, clay):
    W.start(b, clay, P, HEAD_K, TILT, HINGE, GAPE, EYES, LOOK, RUST[1], .40, .24, keep=("Lure", "Motes", "Anchor"))
    q = A(tuple(b.pet.parts["Anchor"].pivot))
    X.drop(b, "Anchor", lambda mid, col: mid[2] > q[2] - .95)       # round links take the place of the old chain


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f, j = b.head, b.jaw
    K.skull(f, W.jawed(HIDE, MAW, rows=6, top=SUN, tip=1), rows=SKULL)
    K.cheeks(f, HIDE, rows=[(-1.00, (.40, .98), -.10, .20, .09), (-.56, (.40, 1.24), -.20, .30, .13), (.0, (.40, 1.42), -.34, .36, .16), (.46, (.40, 1.44), -.42, .32, .16), (.84, (.40, 1.20), -.34, .22, .13)])
    W.lips(f, SUN, GUM, [(-1.86, (.0, .36), -.08, .12, .05), (-1.62, (.0, .60), -.10, .12, .06), (-1.12, (.30, .94), -.13, .08, .07), (-.56, (.40, 1.18), -.18, .03, .07), (-.10, (.40, 1.32), -.24, -.04, .06)])
    K.jaw(j, W.jawed(HIDE, MAW, GUM, SUN, 5, SUN), rows=[(.46, -.86, -.17, 1.08, 1.26, .22), (-.12, -1.04, -.19, 1.14, 1.38, .27), (-.80, -1.18, -.19, 1.08, 1.36, .27), (-1.50, -1.08, -.19, .78, 1.06, .23), (-2.08, -.86, -.17, .44, .60, .15), (-2.28, -.66, -.21, .28, .42, .08)])
    # the helmet of horn: a heavy brow, a keel down the middle, a plate on the temple, three horns a side
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, HIDE), HIDE, HORN2, DEEP, PIT, fall=-17, slant=-15, s=1.22)
    K.brow(f, LILAC, ((.16, -1.66, .50), (.56, -1.42, .72), (1.06, -.88, 1.00), (1.38, -.24, 1.16)), .22, .13)
    W.tube(f, [(0, -1.74, .40), (0, -1.20, .80), (0, -.40, 1.38), (0, .40, 1.42)], [(.08, .05), (.19, .11), (.23, .13), (.12, .05)], (0, -.5, 1), LILAC, twin=False)
    W.tube(f, [(1.06, -.34, .88), (1.13, .16, .92), (1.06, .66, .84)], [(.18, .06), (.36, .13), (.20, .06)], (.90, -.05, .50), HORN2)
    for x, y, z, q in ((.96, .16, 1.08, 1.25), (1.30, .20, .50, .95), (1.36, .30, .02, .72)):
        W.spike(clay, "Head", [f.at(p) for p in ((x - .10, y - .06, z - .08), (x + .22 * q, y + .16 * q, z + .30 * q), (x + .36 * q, y + .74 * q, z + .72 * q))], (1, 0, 0), .165 * q * HEAD_K, [LILAC, BONE], twin=True, tip=.12, m=3)
    # teeth like swords in the drawbridge, a tongue, bone blades along its side and a thorn under the chin
    W.teeth(f, "HeadFace", UPPER, 7, .110, .66, BONE, grow=(.50, 1))
    W.teeth(f, "HeadFace", [(x * .78, y * .90, z) for x, y, z in UPPER], 5, .080, .34, BONE, lean=-.25)
    W.teeth(j, "JawFace", LOWER, 7, .130, 1.02, BONE, down=(0, 0, 1), grow=(.38, 1), lean=.12, hook=.14)
    W.teeth(j, "JawFace", [(x * .78, y * .88, z) for x, y, z in LOWER], 5, .085, .44, BONE, down=(0, 0, 1), lean=-.20)
    W.tube(j, [(0, .1, -.20), (0, -.6, -.10), (0, -1.15, -.08), (0, -1.60, .02)], [(.46, .08), (.52, .13), (.40, .12), (.16, .06)], (0, 0, 1), GUM, twin=False)
    for x, y, z, q in ((1.30, -.02, -.60, 1.0), (1.26, -.62, -.66, .85), (1.02, -1.22, -.66, .75), (.68, -1.74, -.60, .60)):
        W.spike(clay, "Jaw", [j.at(p) for p in ((x - .06, y - .06, z), (x + .22 * q, y + .22 * q, z - .06), (x + .30 * q, y + .62 * q, z - .04))], (0, 0, 1), .16 * q * HEAD_K, [LILAC, BONE], twin=True, tip=.14, flat=.7)
    W.spike(clay, "Jaw", [j.at(p) for p in ((0, -1.96, -.76), (0, -2.10, -1.06), (0, -1.96, -1.38))], (1, 0, 0), .17 * HEAD_K, [LILAC, BONE], tip=.14)


def body(clay):
    W.trunk(clay, "Body", TRUNK, CUTS, lambda t, a: PLUM if a < 100 and any(CUTS[i] < t < CUTS[i + 1] for i in range(1, 11, 2)) else RUST if a > 140 else SUN if a < 40 else HIDE, n=12)
    W.lay(clay, "Body", TRUNK, [(.10, 62), (.21, 60), (.30, 58), (.46, 54)], [(.16, .06), (.42, .18), (.40, .17), (.12, .05)], SUN)
    for i in range(3):                                      # gills: strips of light
        t = .165 + .062 * i
        W.lay(clay, "BodyGlow", TRUNK, [(t + .030, 84 + 3 * i), (t, 102), (t + .012, 122 - 3 * i)], [(.03, .05), (.085, .07), (.03, .05)], SHINE, n=4, lift=.02)
    # bone along the ridge, large, middle and small
    for y, z, q in ((-.25, 4.70, 1.0), (.38, 4.82, .62), (.92, 4.62, .82), (1.45, 4.32, .48), (1.92, 4.05, .62), (2.40, 3.78, .38)):
        W.spike(clay, "Body", [A(p) + (.02, y, z) for p in ((0, -.16 * q, -.22), (0, .14 * q, .46 * q), (0, .50 * q, .92 * q), (0, .95 * q, 1.28 * q))], (1, 0, 0), .24 * q + .05, [HORN2, LILAC, BONE], tip=.10, flat=.80)
    for i, t in enumerate((.12, .26, .40)):
        q = .9 - .16 * i
        for s in (1, -1):
            p, o, d = TRUNK.at(t, 32 * s), TRUNK.out(t, 32 * s), TRUNK.way(t)
            W.spike(clay, "Body", [p - o * .10, p + o * .26 * q + d * .16 * q, p + o * .44 * q + d * .60 * q], X.unit(np.cross(o, d)), .19 * q, [HORN2, LILAC], tip=.14)
    # fins like torn sails: on the back, below, at the breast
    W.fan(clay, "Body", [[(0, 1.25, 4.35), (0, 1.75, 5.15), (0, 2.45, 5.95)], [(.02, 1.65, 4.10), (.05, 2.35, 4.75), (.08, 3.25, 5.35)], [(.06, 2.05, 3.85), (.12, 2.85, 4.30), (.20, 3.75, 4.60)]], (1, 0, 0), FIN, .07, RAY, .12, .34, .14)
    W.fan(clay, "Body", [[(.55, .95, 1.75), (.90, 1.45, 1.05), (1.15, 2.15, .55)], [(.50, 1.25, 1.85), (.72, 1.95, 1.35), (.85, 2.75, 1.05)]], (1, 0, .3), FIN, .06, RAY, .10, .32, .14, twin=True)
    W.fan(clay, "FinL", [[ROOT + p for p in q] for q in (((.1, -.10, .05), (1.15, -.15, .55), (2.25, .35, .95)), ((.15, .05, 0), (1.25, .45, .15), (2.25, 1.20, .20)), ((.15, .18, -.05), (1.05, .85, -.30), (1.75, 1.75, -.60)),
                                                         ((.05, .28, -.10), (.62, .98, -.65), (.95, 1.75, -1.15)))], (0, 0, 1), FIN, .07, RAY, .13, .30, .14, twin=True)
    clay.tube("FinL", [ROOT - (.34, .06, -.06), ROOT + (.04, .02, 0), ROOT + (.42, .16, -.05)], [(.34, .28), (.42, .36), (.26, .22)], (0, 0, 1), RUST, twin=True)
    # the tail: a short stem, five bones with a light at the ends of the middle ones
    o = STERN
    clay.tube("Tail", [o - (.10, .34, 0), o, o + (.14, .45, .02), o + (.28, .84, .04)], [(.34, .42), (.38, .46), (.28, .42), (.16, .40)], (0, 0, 1), [HIDE, RUST, PLUM])
    tips = ((.75, 1.95, 2.10), (.95, 2.45, 1.20), (1.02, 2.55, .15), (.95, 2.30, -.90), (.72, 1.75, -1.75))
    bones = [[o + (.20, .62, .30 - .15 * i), o + (x * .55, .3 + y * .52, z * .55), o + (x, y, z)] for i, (x, y, z) in enumerate(tips)]
    W.fan(clay, "Tail", bones, (1, -.4, 0), FIN, .08, RAY, .13, .28, .12)
    for q in bones[1:4]:
        d = X.unit(q[-1] - q[-2])
        W.spark(clay, "TailGlow", q[-1] + d * .30, d, (1, -.4, 0), .13, SHINE)


def sculpt(b, clay):
    head(b, clay)
    body(clay)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f, j = b.head, b.jaw
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .046)
    s5 = F.gem((0, .02, .12), (0, -1, .5), 5, .62, .28, .16)                                                    # the star it has swallowed shines in its throat
    b.solid("JawGlow", [(A([j.at(p) for p in s5[0]]), s5[1])], GLOW)
    for s in (1, -1):
        b.solid("HeadGlow", [F.gem(W.touch(clay, "Head", f.at((0, y, z)), (s, 0, 0)), (s * .9, -.3, .1), 4, q, q * .3, .06, r) for y, z, q, r in ((-.24, .12, .19, 0), (.10, .08, .14, 15))], GLOW)
        for y, z, r in ((1.02, 2.62, .17), (1.55, 2.70, .15), (2.05, 2.78, .13), (2.50, 2.84, .11), (2.92, 2.90, .09)):      # windows of light along its flank
            frame, light = X.panel(W.touch(clay, "Body", (0, y, z), (s, 0, 0)), (s, 0, 0), r, GLOW, "night", ((58, 32, 66), (122, 78, 132), (206, 172, 206)), int(y * 10), long=1.2)
            put("Body", frame)
            put("BodyGlow", light)
        for p, o in (((.62, -1.36, .5), (.15, -.45, 1)), ((1.24, -.52, .5), (.15, -.45, 1)), ((.8, -.16, .92), (.9, 0, .5)), ((.8, .46, .90), (.9, 0, .5))):      # rivets in the helmet
            o = f.R @ X.unit(A(o) * (s, 1, 1))
            put("Head", X.stud(W.touch(clay, "Head", f.at(A(p) * (s, 1, 1)), o), o, .085, "gold"))
    q = A(tuple(b.pet.parts["Anchor"].pivot))
    put("Anchor", X.chain([q + (-.10, -.02, .14), q + (.16, -.08, -.10), q + (.20, -.05, -.50), q + (.20, -.04, -.92)], .40, .27, .055, "gold"))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
