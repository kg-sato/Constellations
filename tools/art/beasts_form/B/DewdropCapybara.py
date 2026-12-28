"""DewdropCapybara, version B "all blocks": the river titan. Broad as a ferry, one closed piece from the throat to the rump on four pillars; the deep blunt head of a capybara with a brow of
old bronze, tusks and a beard of moss. Finely cut are only its things: the spring between stones, the old tree, the water down both flanks, plates and cuffs of green bronze.
    python tools/art/turn.py tools/art/beasts_form/B/DewdropCapybara.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _heavy as H  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "DewdropCapybara", "round", 1.0, 1.0, 3.0, .15
FACE = 5.6
CLOSE = [("ShinFL", 4.6, 12, 50), ("Body", 7.4, 8, 90), ("Body", 7.4, 16, 160), ("Head", 5.2, 6, 90)]
POSE = {"LegFL": (20, 0, 0), "ShinFL": (-14, 0, 0), "LegFR": (-20, 0, 0), "LegHL": (-20, 0, 0), "ShinHL": (14, 0, 0), "LegHR": (20, 0, 0), "Head": (8, 0, 16), "Jaw": (-6, 0, 0)}
SHADE = .74
FUR = K.fur((250, 214, 154), (212, 156, 96), (140, 90, 60), (82, 52, 46))
TOP, TAN, UMBER, DARK = FUR(.34), FUR(), FUR(-.44), FUR(-.85)
CREAM = ((255, 246, 222), (250, 230, 196), (212, 176, 144))
NOSE, PIT = ((112, 76, 78), (84, 54, 58), (56, 36, 42)), ((48, 28, 34), (38, 22, 28), (26, 15, 20))
GUM, INNER = ((176, 66, 76), (142, 48, 60), (98, 32, 42)), ((216, 158, 132), (190, 132, 110), (152, 98, 84))
IVORY = [H.three(c) for c in ((212, 168, 124), (244, 220, 180), (255, 246, 226))]
MOSS = K.fur((196, 230, 112), (110, 178, 76), (58, 118, 62), (34, 80, 52))
LEAF = ((MOSS(-.45), MOSS(-.1), MOSS(.45)), (MOSS(-.2), MOSS(.2), MOSS(.6)))
LIGHT, BRONZE = (120, 230, 255), ((20, 78, 84), (52, 150, 132), (176, 240, 206))
OLD = ((16, 40, 52), (30, 80, 86), (78, 146, 138))
P, HEAD_K, HINGE = A((0, -2.80, 3.75)), 1.62, (0, -.20, -.30)
SIGHT, EYES = X.unit((.62, -.78, .06)), A((.62, -.62, .20))
LEGS = {"FL": ((1.20, -1.40, 2.85), (1.50, -1.45, 1.70), (1.50, -1.76), .66), "FR": ((-1.20, -1.40, 2.85), (-1.50, -1.10, 1.70), (-1.50, -1.20), .66),
        "HL": ((1.15, 1.80, 2.70), (1.45, 1.55, 1.65), (1.46, 1.90), .64), "HR": ((-1.15, 1.80, 2.70), (-1.45, 1.35, 1.65), (-1.46, 1.54), .64)}
BACK = [(0, 2.80, 2.78), (0, 2.30, 2.90), (0, 1.25, 3.00), (0, .0, 3.05), (0, -1.10, 3.15), (0, -1.90, 3.34), (0, -2.45, 3.52)]
ROUND = [(1.02, .84, .90), (1.48, 1.16, 1.24), (1.70, 1.36, 1.54), (1.74, 1.38, 1.60), (1.70, 1.40, 1.50), (1.46, 1.24, 1.26), (1.12, 1.06, 1.06)]


def prepare(b, clay):
    def spring(m, c):
        """stones, lilies, water, roots and moss stay, the locks of the ruff and the tail do not"""
        brown = c[0] > c[1] > c[2] and c[0] - c[2] > 40
        return not (brown and (m[1] < -1.2 or m[1] > 2.75 and abs(m[0]) < .45))
    H.clear(b, keep={"Body": spring, "Head": lambda m, c: c[1] > c[0] + 15, "HeadGlow": lambda m, c: abs(m[0]) < .3}, whole=("BodyGlow", "Ripples", "Foam", "Tree", "TreeGlow", "Rings"))
    for v in b.pet.parts["BodyGlow"].verts:                 # the threads of light had the back of the water for their own back
        if abs(v[0]) > .9:
            v[0], v[1], v[2] = v[0] + (.03 if v[0] > 0 else -.03), v[1] + .012, v[2] + .02
    b.head, b.jaw = H.frames(b, clay, P, HEAD_K, 7, HINGE, 13)
    K.eye_place(b, b.head.at(EYES), b.head.R @ SIGHT, .37, .23, UMBER[1])


def head(b, clay):
    f, j = b.head, b.jaw
    one, two = H.tools(f, TAN)
    K.skull(f, TAN, "heavy", long=1.02)
    K.cheeks(f, TAN, "heavy", wide=1.04)
    K.lips(f, CREAM, "heavy", long=1.06, wide=1.04)
    K.jaw(j, CREAM, "heavy", long=1.02, wide=1.02)
    one((0, -.90, -.300), (.36, .52, .02), (0, 0, 0), GUM, bev=0)
    j.add((0, -.84, -.318), (.38, .50, .02), tone=GUM, bev=0)
    # one broad pad of leather for a nose, two dark holes far apart, a darker bridge
    f.form([(-1.10, .02, .368, .36, .27, .06), (-1.42, -.03, .352, .37, .285, .08), (-1.51, .02, .30, .31, .24, .05)], NOSE)
    two((.185, -1.505, .17), (.068, .035, .062), (0, 0, 0), PIT, bev=0)
    f.form([(-.42, .40, .485, .20, .15, .04), (-.80, .34, .425, .24, .18, .04), (-1.16, .28, .372, .26, .20, .04)], UMBER)
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ SIGHT, TAN), TAN, TOP, UMBER, PIT, fall=-12, slant=-11, s=1.06)
    K.brow(f, TOP, ((.24, -.92, .36), (.40, -.84, .44), (.66, -.64, .54), (.88, -.24, .54)), .125, .085)
    for s in (1, -1):                                       # the great front teeth
        clay.tube("HeadFace", [f.at((.135 * s, y, z)) for y, z in ((-1.34, -.20), (-1.42, -.36), (-1.43, -.56))], [(.11 * HEAD_K, .07 * HEAD_K), (.115 * HEAD_K, .07 * HEAD_K), (.10 * HEAD_K, .04 * HEAD_K)], f.R @ A((0, -1, 0)), IVORY[2])
    H.horn(j, F.curve([(.42, -.86, -.42), (.86, -1.22, -.56), (1.14, -1.62, -.30), (1.10, -1.92, .34)], 5), (0, .4, -1), .160, (IVORY[0], IVORY[1], IVORY[1], IVORY[2], IVORY[2]), "Jaw", slim=(1, .98, .88, .68, .40, .05))
    H.horn(j, ((.46, -.58, -.42), (.84, -.80, -.50), (1.04, -1.02, -.28), (1.04, -1.12, .08)), (0, .4, -1), .095, IVORY, "Jaw", slim=(1, .90, .60, .08))
    # a beard of moss
    for i in range(4):
        H.fringe(clay, "Jaw", j.at((.42 - .07 * i, -.42 - .24 * i, -.56 - .02 * i)), j.R @ A((1, -.25 * i, -.3)), (.95, 1.15, 1.30, 1.40)[i], .25, LEAF[i % 2], flow=(-.10, .18, -1), lift=.12)
    H.fringe(clay, "Jaw", j.at((0, -1.26, -.52)), j.R @ A((0, -1, -.2)), 1.45, .27, LEAF[0], flow=(0, .22, -1), lift=.14, twin=False)
    H.ear(clay, "EarL", f, (.44, .22, .46), (.20, -.97, .10), ((-.08, -.04), (.16, -.08), (.32, .10), (.28, .36), (.10, .46), (-.06, .28)), (TAN, INNER), thick=.05)


def sculpt(b, clay):
    head(b, clay)
    H.barrel(clay, BACK, ROUND, (TOP, TOP, TAN, TAN, UMBER, UMBER))
    clay.tube("Body", [(.46, -2.30, 3.95), (.78, -2.24, 3.30), (.80, -2.02, 2.58), (.62, -1.56, 2.02)], [(.32, .12), (.58, .26), (.56, .26), (.36, .12)], (.3, -1, 0), TAN, twin=True)       # the breast in two halves
    clay.tube("Body", [(.70, 1.95, 3.55), (.92, 2.40, 3.00), (.92, 2.40, 2.35), (.76, 2.05, 1.80)], [(.30, .10), (.56, .22), (.58, .22), (.38, .10)], (.5, 1, 0), TAN, twin=True)
    # a heavy ruff between head and shoulders: two rounds of broad locks, the hind one first
    clay.strands("Body", (0, -1.55, 3.42), 1.52, 1.36, range(-112, 113, 32), 1.20, .52, ((TAN, TOP), (UMBER, TAN)), back=(0, 1, -.50), curl=((.14, .0, .52), (.0, .02, .48)), slim=(1, .70), thick=.08)
    clay.strands("Body", (0, -2.12, 3.52), 1.30, 1.20, range(-128, 129, 32), 1.20, .46, ((TAN, TOP),), back=(0, 1, -.45), curl=((.20, .0, .52), (.0, .02, .48)), slim=(1, .70), thick=.08)
    for i, (x, long) in enumerate(((0, .95), (.17, .80), (-.17, .80))):          # a short tail of three locks
        clay.lock("Body", [(x * .5, 2.70, 3.10), (x, 3.12, 2.92), (x * 1.2, 3.34, 2.92 - long * .75)], (0, .6, 1), .22, .11, (TAN, TOP), slim=(1, .72))
    for tag, (h, k, f, r) in LEGS.items():
        H.pillar(clay, tag, h, k, f, r, (TOP, TAN, UMBER, DARK), CREAM, angles=(-54, -18, 18, 54) if tag[0] == "F" else (-42, 0, 42), nails=1.0, deep=1.06)


def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    X.LEAN[0] = 3
    K.spark(b, f.at(EYES), f.R @ SIGHT, .046)
    H.back(b)
    for tag, (h, k, (x, y), r) in LEGS.items():
        s = 1 if tag[1] == "L" else -1
        q = max(clay.hit("Leg" + tag, (0, h[1] + e, h[2] + d), (s, 0, 0))[0] * s for e in (-.35, 0, .35) for d in (-.5, 0, .5))
        w = .70 if tag[0] == "F" else .64
        for i in (2, 1, 0):                                 # three lames, the upper one carries a stone of water
            put("Leg" + tag, X.plate((s * (q + .05 - .02 * i), h[1], h[2] + .58 - .52 * i), (s, 0, .20), (0, 0, -1), w * (1 - .10 * i), .74, (OLD[0], OLD[1], BRONZE[2]), .09, .22 if i == 2 else .06, i == 2, i == 0))
        set_, stone = X.jewel((s * (q + .14), h[1], h[2] + .27), (s, 0, .20), .23, LIGHT, BRONZE, 8, long=1.15)
        put("Leg" + tag, set_)
        put("Leg" + tag + "Glow", stone)
        t = (1.20 - .15) / (k[2] - .15)
        c = A((x * (1 - t) + k[0] * t, y * (1 - t) + k[1] * t, 1.20))
        put("Shin" + tag, X.cuff(c - (r * .88, r * .94, .22), c + (r * .88, r * .94, .22), OLD, BRONZE, .09, .06, stitches=False, buckle=tag[0] == "F"))
    c = [b.jaw.at(p) for p in F.curve([(.42, -.86, -.42), (.86, -1.22, -.56), (1.14, -1.62, -.30), (1.10, -1.92, .34)], 5)]
    for t, w in ((.9, .262), (1.7, .245)):                  # rings of bronze on the tusks
        i = int(t)
        a, z = c[i] + (c[i + 1] - c[i]) * (t - i), c[i] + (c[i + 1] - c[i]) * min(1, t - i + .42) if t - i < .6 else c[i + 1] + (c[i + 2] - c[i + 1]) * .32
        q = K.sleeve(a, z, b.jaw.R @ A((0, .4, -1)), w, w, (BRONZE[0], BRONZE[2], BRONZE[1], BRONZE[0]), ((0, -.04), (.14, .06), (.86, .06), (1, -.04)))
        put("Jaw", q, X.mirror(q))
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
