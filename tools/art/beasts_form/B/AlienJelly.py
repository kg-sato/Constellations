"""AlienJelly, version B: the brain of another world. The brain is six thick folds, each one closed piece, with light in the gaps; the skirt is one sheet with eight waves; a visor
and a brow of steel in one piece each; the arms are closed pieces that end in the carved scythes. Finely cut are its things: the glass dome, the jewels, the scythes, the scouts.
    python tools/art/turn.py tools/art/beasts_form/B/AlienJelly.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _soft as S  # noqa: E402
from _blocks import A, F, X, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "AlienJelly", "wide", 1.0, 1.05, 4.2, .06
FACE, HEAD, AIM = 6.6, "Body", (0, -1.2, -.7)
CLOSE = [("Tentacle1", 4.6, 6, 20), ("Body", 7.0, 24, 150), ("Body", 6.0, 40, 20, (0, 0, .8)), ("Tentacle5", 4.8, 8, 140), ("Body", 6.4, -14, 30, (0, 0, -1.4))]
POSE = {"Tentacle1": (0, 0, 12), "Tentacle2": (0, 0, -12), "Tentacle3": (14, 0, 0), "Tentacle4": (-14, 0, 0), "Tentacle7": (12, 0, 0), "Veil": (8, 0, 0)}
SHADE = .75
JELLY = K.fur((214, 255, 150), (126, 240, 66), (44, 168, 66), (18, 92, 54))
SEA = K.fur((170, 246, 232), (52, 196, 180), (26, 120, 150), (14, 62, 96))
STEEL = K.fur((150, 222, 242), (54, 118, 154), (24, 66, 98), (12, 34, 60))
CYAN = ((190, 248, 255), (96, 224, 248), (52, 160, 200))
PIT = ((16, 40, 62), (12, 30, 50), (8, 20, 36))
LIGHT = (190, 255, 60)
SHINE = (LIGHT,) * 3
METAL = ((16, 44, 72), (74, 158, 186), (206, 246, 255))
MID = A((0, .1, 0))
LOOK, EYES = X.unit((.38, -.92, .02)), A((1.16, -2.68, 3.96))
ARMS = ((34, 1.25, 1.15, .40, .45), (-34, 1.25, 1.15, .40, -.45), (82, 1.45, .55, .42, .3), (-82, 1.45, .55, .42, -.3), (128, 1.2, .0, .40, .5), (-128, 1.2, .0, .40, -.5), (180, 1.15, .1, .40, .5))


def ring_at(a, r, z):
    return MID + (math.sin(a) * r, -math.cos(a) * r, z)


def prepare(b, clay):
    for tag in "LR":                                        # it has no lids: they only tell X.eyes where the two eyes sit
        b.part("Lid" + tag, "Body", "lid", "follow")
    for n, p in b.pet.parts.items():
        if not n.startswith(("Veil", "Scouts", "BodyFace", "Lid")):
            empty(p, n == "Body" or n.startswith("Tentacle"))
    X.drop(b, "Body", lambda mid, col: abs(mid[0]) < .3 and abs(mid[1] - .1) < .3 and 3.2 < mid[2] < 3.9 or abs(mid[0]) > 1.9 and mid[1] < -.6 and mid[2] > 4.4)     # the old skirt, throat and horns
    K.eye_place(b, EYES, LOOK, .42, .27, STEEL(-.4)[1])


def sculpt(b, clay):
    for tag in "LR":
        del b.pet.parts["Lid" + tag]
        b.pet.order.remove("Lid" + tag)
    # ---- the brain: three folds a side that wind from the front over the top to the back, light between them
    t = np.radians(np.linspace(-118, 118, 9))
    for x, high, deep, r, tone in ((.235, 1.10, 1.22, .24, JELLY(.10)), (.66, .98, 1.08, .24, JELLY(-.22)), (1.07, .68, .78, .23, JELLY(.02))):
        clay.tube("Body", [(x + .06 * math.sin(i * 1.9), .1 + math.sin(q) * deep, 5.28 + math.cos(q) * high) for i, q in enumerate(t)], [(r * k, .185) for k in (.8, .95, 1, 1.05, 1.1, 1.05, 1, .95, .8)], (1, 0, 0), tone, cut=.5, twin=True)
    clay.tube("Body", [(.90, .1, 5.12), (1.12, .1, 5.14), (1.26, .1, 5.16)], [(.46, .40), (.46, .40), (.28, .24)], (0, 0, 1), JELLY(-.15), cut=.5, twin=True)
    S.hood(clay, "BodyGlow", [(0, .1, 4.56), (0, .1, 5.05), (0, .1, 5.70), (0, .1, 6.20)], [(1.02, 1.04), (1.08, 1.10), (.94, .98), (.36, .40)], [SHINE] * 3)
    # ---- the skirt in one sheet, its hem in eight waves; the dark throat under it
    rings, a = [], np.arange(24) * math.pi / 12
    for r, z, w in ((2.10, 4.38, 0), (2.58, 4.04, .05), (2.86, 3.58, .15), (2.98, 3.08, .34), (2.84, 3.12, .32), (2.60, 3.50, .12), (1.70, 3.86, 0)):
        rings.append([ring_at(q, r + w * .55 * math.cos(8 * q), z - w * .85 * math.cos(8 * q)) for q in a])
    clay.form("Body", rings, [SEA(-.2), S.blend(SEA, JELLY, .6)(), JELLY(.25), JELLY(.6), JELLY(-.4), JELLY(-.6)], solid=False)
    S.hood(clay, "Body", [(0, .1, 2.80), (0, .1, 3.42), (0, .1, 4.20)], [(.78, .78), (1.36, 1.36), (1.84, 1.84)], [SEA(-.55), SEA(-.75)])
    S.hood(clay, "BodyGlow", [(0, 0, 2.64), (0, 0, 2.88)], [(.46, .46), (.70, .70)], [SHINE])
    # ---- the visor: one band of steel round its front, a heavy brow over it that comes down in a point, two horns
    clay.form("Body", [[ring_at(q, r, z) for r, z in ((2.34, 3.42), (2.88, 3.38), (3.06, 3.62), (3.06, 4.28), (2.88, 4.52), (2.30, 4.52))] for q in np.radians(np.linspace(-54, 54, 9))], STEEL())
    f = K.Frame(clay, "Body", (0, 0, 0))
    K.eye_blocks(K.eye_frame(clay, "Body", EYES, LOOK, STEEL()), STEEL(), STEEL(.3), STEEL(-.5), PIT, fall=-20, slant=-11, s=1.20)
    K.brow(f, STEEL(.12), ((.02, -3.16, 4.34), (.66, -3.08, 4.62), (1.36, -2.70, 4.94), (2.20, -1.78, 5.30)), .32, .25)
    clay.tube("Body", [(0, -3.02, 3.46), (0, -3.18, 4.06), (0, -3.18, 4.70), (0, -2.86, 5.30), (0, -2.46, 5.78)], [(.05, .05), (.26, .17), (.42, .24), (.30, .17), (.03, .03)], (0, -1, .35), STEEL(-.18))
    horn = F.curve([(1.86, -1.56, 4.88), (2.78, -1.48, 5.06), (3.24, -1.10, 5.78), (3.02, -.82, 6.55)], 6)
    clay.spike("Body", horn, (0, -1, .3), .35, [STEEL(k) for k in (-.7, -.5, -.3, 0, .4, .8)], (1, .92, .70, .14), twin=True)
    # ---- seven arms, each one piece from the hub to the cuff of its scythe
    for i, (g, reach, rise, r0, swing) in enumerate(ARMS):
        g = math.radians(g)
        d, s = A((math.sin(g), -math.cos(g), 0)), A((math.cos(g), math.sin(g), 0))
        o = d * 1.02 + (0, 0, 3.55)
        line = F.curve([o + (0, 0, .25), o + d * .75 * reach + (0, 0, -.55), o + d * 1.25 * reach + s * swing * .3 + (0, 0, -1.45), o + d * 1.0 * reach + s * swing * .8 + (0, 0, -2.25), o + d * 1.45 * reach + s * swing + (0, 0, -2.75 + rise)], 9)

        def down(k):
            q = np.cross(s, line[k + 1] - line[k])          # noqa: B023
            return q if q @ d < 0 else -q                   # noqa: B023
        S.arm(clay, "Tentacle%d" % (i + 1), line, np.linspace(r0, r0 * .36, 10) * 1.06, down, lambda k: S.blend(JELLY, SEA, k / 8), CYAN, None, cups=(), flat=.86)


def gear(b, clay):
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, EYES, LOOK, .052)
    put("Eyes", K.stone((0, -3.56, 4.64), (0, -.99, .12), .24, LIGHT, METAL))      # the third eye in the point of the brow
    for g in (76, 108, 144, 180, -144, -108, -76):          # portholes of light round the hull
        g = math.radians(g)
        put("BodyGlow", K.stone(ring_at(g, 2.80, 3.74), (math.sin(g), -math.cos(g), .34), .17, LIGHT, METAL))


if __name__ == "__main__":
    S.main(sys.modules[__name__])
