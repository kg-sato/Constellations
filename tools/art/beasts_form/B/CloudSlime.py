"""CloudSlime, version B: a slime ogre. A mountain of clear pink jelly in a few closed pieces: a puddle, a trunk, shoulders, two arms like tree trunks with fists; a light burns deep in
its chest. Its crown and its shoulder plates are clouds: a few large soft blocks each. Finely cut are its things: the candy crystals in its back, its jaw and its knuckles, the cuff.
    python tools/art/turn.py tools/art/beasts_form/B/CloudSlime.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _soft as S  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "CloudSlime", "slit", 1.0, 1.0, 2.6, .10
FACE, AIM = 4.6, (0, 0, 0)
CLOSE = [("ArmL", 4.4, 8, 40), ("Body", 6.4, 12, 150), ("Crown", 5.0, 10, 30), ("Body", 5.6, 6, 0, (0, 0, -.4)), ("ArmR", 4.6, 8, -70)]
POSE = {"ArmL": (-50, 0, 0), "ArmR": (-40, 0, 0), "Head": (6, 0, 14), "Jaw": (14, 0, 0), "Crown": (0, 0, 6)}
SHADE = .78
JELLY = K.fur((255, 192, 226), (236, 105, 160), (164, 66, 116), (96, 36, 84))
GLOSS = JELLY(1.0)
CLOUD = K.fur((255, 255, 255), (234, 243, 255), (198, 216, 250), (150, 176, 228))
PLUM = ((116, 22, 106), (92, 14, 86), (64, 8, 62))
LIGHT = (130, 240, 255)
SHINE = (LIGHT,) * 3
CUFF = [(54, 60, 84), (206, 218, 240), (124, 136, 168), (206, 218, 240), (54, 60, 84), (54, 60, 84)]
P, HEAD_K, TILT, HINGE, GAPE = A((0, -1.05, 3.92)), 1.16, 6, A((0, .10, -.30)), 14
LOOK, EYES = X.unit((.32, -.94, .08)), A((.54, -.90, .18))
STEP = {1: -.10, -1: .28}                                   # one fist stands further forward


def prepare(b, clay):
    for n, p in b.pet.parts.items():
        if not n.startswith(("Lid", "HeadFace", "JawFace")):
            empty(p, n == "Body" or n.startswith("Arm"))
    X.drop(b, "ArmL", lambda mid, col: mid[2] < 1.75 and max(col) - min(col) < 45)       # the old strap and its chain
    R = K.turn((TILT, 0, 0))
    b.head = Frame(clay, "Head", P, R=R, k=HEAD_K)
    J = K.turn((TILT + GAPE, 0, 0))
    b.jaw = Frame(clay, "Jaw", b.head.at(HINGE) - J @ HINGE * HEAD_K, R=J, k=HEAD_K)
    K.eye_place(b, b.head.at(EYES), R @ LOOK, .30, .20, JELLY(-.4)[1])


def cloud(clay, part, items):
    """a bank of the game's clouds: soft blocks, (place, half size, turn)"""
    for p, r, g in items:
        g = g if isinstance(g, tuple) else (0, 0, g)
        clay.add(part, p, (r * 1.10, r * 1.02, r * .88), g, CLOUD(), bev=r * .30)
        if r > .34:                                         # smaller ones swell out of the large ones: single blocks had looked like a heap of stones
            for k, (x, y, z, q) in enumerate(((.62, -.42, .46, .66), (-.66, -.30, .24, .60), (.26, .50, .60, .62), (-.20, -.62, -.40, .58), (.70, .30, -.34, .56))):
                if (k + len(clay.forms)) % 3:
                    clay.add(part, A(p) + K.turn(g) @ (A((x, y, z)) * r), (r * q * 1.12, r * q, r * q * .90), (14 - 9 * k, 6 * k - 12, g[2] + 35 * k), CLOUD(.35 if z > .4 else -.45 if z < 0 else 0), bev=r * q * .30)


def body(clay):
    # ---- the puddle it stands in, with five soft lobes; the trunk with its waist; the shoulders like a hill
    a = np.arange(20) * math.pi / 10
    clay.form("Body", [[(math.sin(q) * 2.36 * k * (1 + .07 * math.cos(5 * q)), .25 - math.cos(q) * 2.14 * k * (1 + .07 * math.cos(5 * q)), z) for q in a] for k, z in ((.98, .02), (1.06, .16), (1.0, .36), (.76, .52))],
              [JELLY(-.1), JELLY(.30), JELLY(.45)])
    S.hood(clay, "Body", [(0, .25, .30), (0, .22, .95), (0, .15, 1.70), (0, .02, 2.55), (0, -.05, 3.35), (0, -.10, 3.95)], [(1.72, 1.52), (1.34, 1.16), (1.40, 1.16), (1.78, 1.28), (1.70, 1.18), (1.02, .84)],
           [JELLY(.15), JELLY(-.05), JELLY(-.05), JELLY(.05), JELLY(.20)])
    clay.tube("Body", [(.70, .02, 2.98), (1.34, .02, 3.26), (1.98, .02, 3.20)], [(.50, .46), (.92, .80), (.62, .52)], (0, 0, 1), JELLY(.20), twin=True)
    # ---- the light deep in its chest: rings that grow brighter to the middle, as if seen through jelly
    y = clay.hit("Body", (0, 0, 1.95), (0, -1, 0))[1]
    for r, far, tone, part in ((.98, .03, ((232, 74, 158), (222, 64, 150), (196, 50, 140)), "Body"), (.74, .08, ((206, 92, 178), (196, 82, 172), (170, 62, 160)), "Body"),
                               (.52, .13, ((140, 170, 226), (128, 160, 220), (110, 130, 206)), "Body"), (.31, .18, SHINE, "BodyGlow")):
        clay.tube(part, [(0, y + .34 - far, 1.95), (0, y - far, 1.95)], [(r, r * 1.05)] * 2, (0, 0, 1), tone, cut=.586)
    for x, z, r, c in ((1.02, 1.16, .24, (150, 120, 226)), (-.92, 1.00, .21, (255, 196, 150)), (1.24, 2.66, .20, (255, 196, 150)), (-1.26, 2.52, .25, (150, 120, 226))):      # sweets that float in it
        o = X.unit((x * .7, -1, 0))
        c = (X.lighter(c, .30), c, A(c, float) * .70)
        S.scute(clay, "Body", clay.hit("Body", (x * .6, -.2, z), o), o, (0, 0, 1), r, r, (c,) * 2, ((1, -.12), (1, .02), (.6, .09)))


def arm(clay, s, tag):
    y, name, m = STEP[s], "Arm" + tag, A((s, 1, 1))
    clay.tube(name, [A(q) * m for q in ((1.45, .02, 3.36), (2.18, -.05, 3.08), (2.70, -.10 + y * .4, 2.34), (2.80, -.62 + y * .8, 1.52), (2.74, -1.02 + y, .92))], [(.60, .64), (.82, .82), (.72, .72), (.66, .66), (.74, .66)], (0, -1, 0),
              [JELLY(.20), JELLY(.10), JELLY(), JELLY(-.05)], cut=.45)
    clay.tube(name, [clay.hit(name, A(q) * m, (.35 * s, -.9, .35)) for q in ((2.02, -.72, 3.42), (2.62, -.78, 3.02), (3.06, -.80, 2.52))], [(.08, .05), (.16, .05), (.06, .05)], (.35 * s, -.9, .35), GLOSS)      # it shines as wet jelly does
    clay.form(name, [X.square(A((2.72 * s, -1.20 + y + v, (z0 + z1) / 2)), A((1.0, 0, 0)), A((0, 0, 1.0)), hx, (z1 - z0) / 2, c) for v, z0, z1, hx, c in ((.80, .12, .94, .58, .20), (.48, .02, 1.22, .84, .26), (-.28, .02, 1.16, .88, .26), (-.60, .06, .86, .80, .22))],
              JELLY(.10))
    for x in (-.54, 0, .54):                                # three fingers in one piece each
        q = A(((2.72 + x) * s, -1.60 + y, .56))
        clay.tube(name, [q, q + (0, -.36, .02), q + (0, -.60, -.16), q + (0, -.62, -.40)], [(.25, .26), (.27, .28), (.26, .24), (.22, .16)], (0, -.5, 1), JELLY(.25), cut=.4)


def head(b, clay):
    f, j = b.head, b.jaw
    # ---- low between the shoulders, all brow and underjaw
    f.form([(.55, -.42, .60, .80, .70, .20), (.12, -.40, .72, 1.02, .86, .24), (-.44, -.25, .68, .98, .78, .22), (-.80, -.23, .46, .74, .56, .18), (-.96, -.18, .22, .44, .36, .12)], JELLY(.05))
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, JELLY(.05)), JELLY(.05), JELLY(-.3), JELLY(-.5), PLUM, fall=-16, slant=-9, s=.98)
    K.brow(f, JELLY(.35), ((.04, -1.12, .28), (.44, -1.04, .46), (.92, -.78, .61), (1.15, -.24, .73)), .17, .16)
    f.add((0, -.46, -.222), (.68, .36, .022), tone=PLUM, bev=0)
    K.jaw(j, JELLY(.12), rows=[(.14, -.84, -.34, .80, .92, .18), (-.40, -.97, -.33, .97, 1.13, .20), (-.92, -.98, -.31, .86, 1.02, .20), (-1.28, -.90, -.31, .46, .56, .14)])
    j.add((0, -.50, -.322), (.76, .52, .024), tone=PLUM, bev=0)
    f.add((0, -.34, -.285), (.24, .14, .03), tone=SHINE, part="HeadGlow", bev=0)                              # a little of its light shines up into the throat
    # ---- the crown: a bank of cloud with two horns that curl up, block by block
    ring = (((.80, -.16, .84), .38, 14), ((.90, .44, .80), .40, -18), ((.42, .74, .88), .42, 24), ((0, -.30, .98), .38, 0), ((.40, .22, 1.08), .46, -10), ((0, .60, 1.16), .40, 8))
    horn = (((1.26, .12, 1.10), .37, 30), ((1.62, .08, 1.36), .31, 14), ((1.82, .02, 1.72), .25, -8), ((1.80, -.06, 2.06), .18, -30))
    cloud(clay, "Crown", [(f.at((x * s, y, z)), r * f.k, g * s) for (x, y, z), r, g in ring for s in ((1, -1) if x else (1,))] + [(f.at((x * s, y, z)), r * f.k, (0, g * s, 10 * s)) for (x, y, z), r, g in horn for s in (1, -1)])


def sculpt(b, clay):
    body(clay)
    for s, tag in ((1, "L"), (-1, "R")):
        arm(clay, s, tag)
        cloud(clay, "Puff" + tag, [((x * s, y, z), r, g * s) for x, y, z, r, g in ((1.66, -.38, 3.94, .52, 12), (2.28, .0, 3.78, .50, -14), (1.64, .54, 3.98, .48, -8), (1.92, .06, 4.34, .42, 24), (2.42, -.46, 3.52, .30, 30))])
    head(b, clay)
    q = b.pet.parts["JawFace"].verts                        # its teeth of candy end below its eyes
    low = min(v[2] for v in q)
    for v in q:
        v[2] = low + (v[2] - low) * .60


def gear(b, clay):
    f = b.head
    K.spark(b, f.at(EYES), f.R @ LOOK, .040)
    lo, hi = A((2.75, -.43, 1.92)), A((2.78, -.61, 1.66))                   # an iron cuff on one arm: somebody once tried to keep it
    d = X.unit(hi - lo)
    b.put("ArmL", K.sleeve(lo - d * .06, hi + d * .06, (0, -1, 0), .72, .72, CUFF, ((0, -.05), (0, .10), (.24, .05), (.76, .05), (1, .10), (1, -.05)), cut=.45), studs=False)
    o = hi + (.78, 0, .06)
    b.put("ArmL", X.stud(o - (.06, 0, 0), (1, 0, 0), .11, "silver", 8), X.chain([o, o + (.10, -.02, -.36), o + (.08, -.05, -.80)], .34, .22, .045, "iron", (1, 0, 0)), studs=False)


if __name__ == "__main__":
    S.main(sys.modules[__name__])
