"""EarthdiverBeaver, version B "all blocks": the shaper of the first land. As broad as a hill, three rows of long locks down each flank, forepaws like shovels with claws of stone, a head as
broad as a door with chisels of gold and tusks, a crown of blossom blocks like the clouds of this world. Finely cut are only its things: the island with its standing stones, girth and chains,
the paddle of stone plates with light in its cracks, gold rings, cuffs.
    python tools/art/turn.py tools/art/beasts_form/B/EarthdiverBeaver.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _heavy as H  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "EarthdiverBeaver", "round", 1.0, 1.0, 3.0, .13
FACE = 6.6
CLOSE = [("ShinFL", 5.2, 12, 50), ("Body", 8.4, 8, 90), ("Tail2", 8.0, 10, 160), ("Head", 5.6, 6, 90)]
POSE = {"LegFL": (20, 0, 0), "ShinFL": (-14, 0, 0), "LegFR": (-20, 0, 0), "LegHL": (-20, 0, 0), "ShinHL": (14, 0, 0), "LegHR": (20, 0, 0), "Head": (8, 0, 14), "Jaw": (-8, 0, 0), "Tail": (0, 0, 14)}
SHADE = .75
COAT = K.fur((255, 196, 118), (214, 126, 62), (138, 68, 42), (84, 38, 32))
TOP, FUR, DEEP, DARK = COAT(.40), COAT(), COAT(-.46), COAT(-.90)
CREAM = ((255, 246, 218), (255, 230, 188), (216, 172, 136))
CLAW = H.three((160, 150, 190))
NOSE, PIT = ((104, 70, 100), (74, 46, 74), (48, 28, 50)), ((40, 22, 40), (31, 17, 31), (22, 12, 22))
GUM, ROSE = ((166, 48, 66), (130, 34, 50), (88, 22, 34)), ((255, 160, 186), (246, 124, 160), (196, 80, 120))
CHISEL = [H.three(c) for c in ((226, 132, 46), (250, 184, 82), (255, 226, 150))]
IVORY = [H.three(c) for c in ((214, 164, 116), (248, 224, 184), (255, 248, 230))]
BLOSSOM = ((255, 214, 226), (246, 142, 180), (190, 76, 128))
GREEN, HIDE = (96, 236, 120), ((66, 34, 58), (122, 62, 100), (186, 120, 160))
P, HEAD_K, HINGE = A((0, -2.75, 3.95)), 2.0, (0, -.18, -.28)
SIGHT, EYES = X.unit((.58, -.81, .06)), A((.585, -.56, .15))
LEGS = {"FL": ((1.45, -1.40, 2.75), (1.85, -1.10, 1.75), (1.72, -1.72, .95), (1.75, -2.10)), "FR": ((-1.45, -1.40, 2.75), (-1.85, -.80, 1.75), (-1.72, -1.15, .95), (-1.75, -1.40)),
        "HL": ((1.38, 1.55, 2.50), (1.90, .95, 1.75), (1.72, 1.95, 1.0), (1.78, 1.55)), "HR": ((-1.38, 1.55, 2.50), (-1.90, 1.25, 1.75), (-1.72, 2.45, 1.0), (-1.78, 2.15))}
BACK = [(0, 2.85, 2.47), (0, 2.40, 2.58), (0, 1.70, 2.80), (0, .75, 3.00), (0, -.45, 3.10), (0, -1.50, 3.05), (0, -2.15, 3.05)]
ROUND = [(.90, .72, .70), (1.42, 1.10, 1.06), (1.88, 1.38, 1.38), (2.04, 1.56, 1.56), (2.02, 1.58, 1.58), (1.84, 1.48, 1.46), (1.34, 1.22, 1.20)]


def prepare(b, clay):
    crown = A((.2, .8, 8.5))
    H.clear(b, keep={"Body": lambda m, c: m[2] > 4.0, "BodyGlow": lambda m, c: m[2] > 4.5, "Tree": lambda m, c: np.linalg.norm(A(m) - crown) > .45 or c[2] < 90}, whole=("Rocks", "Tail2", "Tail2Glow"))
    b.head, b.jaw = H.frames(b, clay, P, HEAD_K, 6, HINGE, 20)
    K.eye_place(b, b.head.at(EYES), b.head.R @ SIGHT, .43, .26, DEEP[1])


def head(b, clay):
    f, j = b.head, b.jaw
    one, two = H.tools(f, FUR)
    size = dict(long=.76)
    K.skull(f, FUR, "heavy", high=.98, **size)
    K.cheeks(f, FUR, "heavy", wide=1.06, **size)
    K.lips(f, CREAM, "heavy", long=.80)
    K.jaw(j, CREAM, "heavy", wide=.90, long=.72)
    one((0, -.66, -.300), (.34, .40, .02), (0, 0, 0), GUM, bev=0)
    j.add((0, -.56, -.318), (.34, .36, .02), tone=GUM, bev=0)
    f.form([(-.92, .06, .345, .20, .15, .05), (-1.09, .02, .325, .22, .165, .06), (-1.16, .06, .27, .17, .12, .04)], NOSE)
    two((.095, -1.155, .15), (.044, .03, .044), (0, 0, 0), PIT, bev=0)
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ SIGHT, FUR), FUR, TOP, DEEP, PIT, fall=-19, slant=-17, s=1.22)
    K.brow(f, TOP, ((.14, -.86, .32), (.31, -.78, .39), (.58, -.55, .52), (.84, -.16, .57)), .125, .085)
    for x, long in ((0, .40), (.155, .32)):                 # marks of white clay that run over the forehead
        clay.tube("Head", [f.at((x, y, z)) for y, z in ((-.68, .405), (-.50, .455), (-.68 + long * 1.6, .490))], [(.030 * HEAD_K, .02 * HEAD_K), (.046 * HEAD_K, .022 * HEAD_K), (.030 * HEAD_K, .02 * HEAD_K)], f.R @ A((0, 0, 1.0)), CREAM, twin=x > 0)
    # two chisels above, two below, tusks beside them
    clay.tube("HeadFace", [f.at((.135, y, z)) for y, z in ((-.98, -.12), (-1.07, -.34), (-1.08, -.62), (-1.02, -.86))], [(.112 * HEAD_K, .07 * HEAD_K), (.116 * HEAD_K, .075 * HEAD_K), (.112 * HEAD_K, .06 * HEAD_K), (.10 * HEAD_K, .02 * HEAD_K)],
              f.R @ A((0, -1, 0)), [CHISEL[0], CHISEL[1], CHISEL[2]], twin=True)
    clay.tube("JawFace", [j.at((.105, y, z)) for y, z in ((-.84, -.36), (-.89, -.14), (-.86, .10))], [(.088 * HEAD_K, .05 * HEAD_K), (.09 * HEAD_K, .05 * HEAD_K), (.08 * HEAD_K, .02 * HEAD_K)], j.R @ A((0, -1, 0)), [CHISEL[1], CHISEL[2]], twin=True)
    H.horn(j, F.curve([(.36, -.48, -.38), (.78, -.86, -.40), (.92, -1.10, -.02), (.80, -1.20, .46)], 5), (0, 1, .3), .128, (IVORY[0], IVORY[1], IVORY[1], IVORY[2], IVORY[2]), "Jaw", slim=(1, .98, .86, .66, .38, .05))
    # the ruff of the cheeks, ears like shells
    for p, long in (((.70, .08, -.28), 1.15), ((.74, .06, -.02), 1.25), ((.68, .10, .24), 1.10)):
        o = X.unit((1, .1, p[2] * .8))
        q = f.at(p)
        clay.lock("Head", [q - f.R @ o * .10, q + f.R @ (o * .32 + A((0, .85, -.40))) * long * .55, q + f.R @ (o * .40 + A((0, 1.0, -.72))) * long], f.R @ o, .32, .11, (FUR, TOP), slim=(1, .70), twin=True)
    c = [(.215 * math.cos(math.radians(a)), .215 * math.sin(math.radians(a)) + .13) for a in range(-22, 337, 45)]
    H.ear(clay, "EarL", f, (.54, .14, .46), (.10, -.98, -.16), c, (FUR, ROSE), thick=.055)


def body(b, clay):
    H.barrel(clay, BACK, ROUND, (FUR, FUR, FUR, FUR, DEEP, CREAM))
    clay.tube("Body", [(.44, -2.16, 3.70), (.78, -2.14, 3.05), (.80, -1.90, 2.34), (.60, -1.44, 1.80)], [(.32, .12), (.60, .26), (.58, .26), (.36, .12)], (.3, -1, 0), CREAM, twin=True)      # the bib
    # three rows of long locks down the flank, the lowest first
    for z, y0, y1, n, long in ((2.42, -.10, 2.30, 5, 1.35), (3.15, -.25, 2.15, 5, 1.50), (3.85, -.20, 1.80, 4, 1.45)):
        for i in range(n):
            y = y0 + (y1 - y0) * i / (n - 1)
            p = clay.hit("Body", (0, y, z - .10 * i / n), (1, 0, 0))
            H.fringe(clay, "Body", p, (1, 0, .15), long * (1 + .06 * math.sin(i * 2.4)), .40, ((DEEP, FUR, FUR), (FUR, FUR, TOP))[i % 2], thick=.09, flow=(.02, .50, -1), lift=.14)
    root = F.curve([(0, 2.55, 2.55), (0, 3.45, 2.75), (0, 4.15, 3.45)], 5)
    clay.tube("Tail", root, [(.92, .80), (.90, .74), (.84, .64), (.80, .55), (.80, .47), (.80, .40)], (0, -.3, 1), FUR)
    for (x, y, z), (a, d, h) in (((.25, .75, 8.50), (1.28, 1.22, .66)), ((1.55, .65, 8.25), (.78, .80, .48)), ((-1.10, 1.25, 8.05), (.84, .82, .50)), ((.10, -.15, 8.12), (.74, .72, .42)), ((.35, 1.75, 8.18), (.78, .76, .44)), ((.70, .70, 9.18), (.72, .70, .38)),
                                 ((-.55, .35, 8.72), (.60, .62, .44)), ((1.05, 1.35, 8.70), (.62, .60, .42))):
        clay.add("Tree", (x, y, z), (a, d, h), (0, 0, 8 * math.sin(x * 5 + y)), BLOSSOM, bev=.17)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    for tag, (h, k, w, (x, y)) in LEGS.items():
        front = tag[0] == "F"
        clay.leg(tag, h, k, w, (x, y), (TOP, FUR, DEEP, DEEP, (DEEP, DARK)), s=1.74 if front else 1.68, tuft=False)
        clay.paw("Shin" + tag, x, y, (-.51, -.17, .17, .51), .155, DARK, CLAW, wide=.68, long=1.36, high=1.20, hook=2.8)


def gear(b, clay):
    from beasts import _gear as G
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    X.LEAN[0] = 3
    K.spark(b, f.at(EYES), f.R @ SIGHT, .050)
    H.eyeline(b, f, EYES, SIGHT, .43, .26, GREEN)
    gold = X.tones("gold")
    # ---- the girth that ties the island on, with stones of light; the chains that hold it
    band, pts = H.girdle(clay, -.62, .26, (gold[0], gold[2], A((124, 62, 102))), thick=.12, off=.12, z=3.05)
    put("Body", band)
    for i in (3, 10, 4, 9):
        p, d = pts[i]
        put("Body", X.rings([X.ring_of(8, p + d * h, A((0, 1.0, 0)), np.cross((0, 1.0, 0), d), r) for h, r in ((-.06, .27), (.05, .28), (.10, .21))], [gold[0], gold[2], gold[1]]))
        put("BodyGlow", K.stone(p + d * .10, d, .15, (132, 255, 116), ((132, 255, 116),) * 3))
    for s in (1, -1):
        for y0, y1 in ((-1.55, -.66), (.35, -.58)):
            top, low = A((2.02 * s, y0, 5.02)), clay.hit("Body", (0, y1, 3.55), (s, 0, 0)) + (.24 * s, 0, 0)
            put("Body", X.chain([top, top * .5 + low * .5 + (.10 * s, 0, -.16), low], .42, .28, .058, "iron", (s, 0, 0)), X.stud(top + (-.04 * s, 0, .06), (s, -.2, 0), .17, "iron", 8))
    for tag, (h, k, w, _) in LEGS.items():                  # leather cuffs, a green stone on the front ones
        k, w = A(k), A(w)
        c = k * .16 + w * .84
        r = .47 if tag[0] == "F" else .46
        put("Shin" + tag, X.cuff(c - (r, r * .94, .19), c + (r, r * .94, .19), HIDE, "gold", .09, .06, buckle=False, rivets=False))
        if tag[0] == "F":
            put("Shin" + tag, *X.jewel(c + (0, -r * .94 - .12, 0), (0, -1, 0), .19, GREEN, "gold", 8))
    c = [b.jaw.at(p) for p in F.curve([(.36, -.48, -.38), (.78, -.86, -.40), (.92, -1.10, -.02), (.80, -1.20, .46)], 5)]
    for i, k in ((1, .250), (2, .215)):
        q = K.sleeve(c[i] * .92 + c[i + 1] * .08, c[i] * .40 + c[i + 1] * .60, b.jaw.R @ A((0, 1, .3)), k, k, (gold[0], gold[2], gold[1], gold[0]), ((0, -.04), (.14, .07), (.86, .07), (1, -.04)))
        put("Jaw", q, X.mirror(q))
    put("EarL", G.place(G.earring(.34, G.GOLD, (70, 190, 120)), f.at((.88, .06, .56)), (0, -1, 0)))
    put("Tail", K.sleeve((0, 3.92, 3.18), (0, 4.10, 3.42), (0, -.6, .5), .82, .46, (gold[0], gold[2], gold[1], gold[0]), ((0, -.10), (.14, .12), (.86, .12), (1, -.10))))
    X.LEAN[0] = 0


if __name__ == "__main__":
    K.main(sys.modules[__name__])
