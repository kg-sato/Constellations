"""HollyCardinal, version B: a frost cardinal in the moment of the strike. The most compact of the birds: a round breast thrown out, a short thick cone of a beak in a black mask, short
round wings with broad blunt feathers. What makes it tall is the crest, a halberd of fifteen red feathers.
Finely cut are only its things: the axe edge of ice on the crest with its silver clasp, the thorns and crystals of ice on the wings, the wreath of frosted holly, the greaves, the floes.
    python tools/art/turn.py tools/art/beasts_form/B/HollyCardinal.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _birds as W  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "HollyCardinal", "round", 1.0, 1.0, 4.0
RISE, FACE = .15, 5.4
CLOSE = [("LegL", 3.8, 12, 50), ("Body", 5.4, 10, 150), ("Body", 4.8, 4, 14), ("WingL", 5.8, 8, 10), ("Crest", 4.8, 6, 90)]
POSE = {"WingL": (0, -28, 0), "WingR": (0, 28, 0), "LegL": (20, 0, 0), "LegR": (-20, 0, 0), "Head": (8, 0, 24), "Tail": (12, 0, 0), "Jaw": (-10, 0, 0)}
SHADE = .75
BLOOD = K.fur((255, 96, 84), (232, 40, 48), (166, 16, 42), (102, 8, 38))
RED, BRIGHT, WINE = BLOOD(), BLOOD(.45), BLOOD(-.55)
BLACK = ((78, 62, 90), (46, 36, 58), (26, 20, 36))
EMBER = ((255, 180, 78), (250, 140, 44), (204, 84, 28))
AMBER = ((244, 146, 54), (218, 104, 34), (160, 64, 26))
SKY = ((190, 238, 255), (122, 196, 250), (66, 132, 224))
ICE = ((255, 255, 255), (222, 242, 255), (150, 198, 246))
PIT = ((70, 20, 34), (52, 14, 26), (34, 8, 18))
TONGUE = ((250, 130, 134), (236, 98, 110), (178, 56, 74))
LIGHT, BERRY = (140, 240, 255), (255, 74, 74)
P, HEAD_K, TILT, HINGE, GAPE = A((0, -1.12, 6.02)), 1.32, 8, A((0, -.36, -.16)), 25
LOOK, EYES, LID = X.unit((.68, -.73, .06)), A((.46, -.42, .16)), (.38, .27, BLACK[1])
LEGS = {"L": (1, .0), "R": (-1, .30)}


def prepare(b, clay):
    W.start(b, clay, sys.modules[__name__], keep=("Floes", "FloesGlow"))


def head(b, clay):
    f, j = b.head, b.jaw
    # the front of the skull is the black mask that runs round the beak
    K.skull(f, [RED, RED, BLACK, BLACK], rows=[(.56, -.24, .36, .34, .28, .12), (.28, -.38, .51, .50, .39, .16), (-.12, -.38, .55, .54, .42, .16), (-.44, -.32, .48, .46, .34, .13), (-.62, -.24, .42, .36, .26, .10)])
    K.cheeks(f, RED, "beak", wide=1.04)
    # the beak: a short thick cone that cracks ice, only its last end bends
    W.bill(f, ((-.46, .10, .33, .32), (-.72, .11, .30, .285), (-1.00, .05, .215, .200), (-1.20, -.06, .125, .115), (-1.32, -.24, .035, .035)), (EMBER, EMBER, EMBER, EMBER), cut=.40, hole=(A((.282, -.66, .22)), PIT))
    W.mouth(j, ((-.18, -.44, -.17, .31, .30, .09), (-.52, -.41, -.18, .26, .25, .08), (-.82, -.32, -.18, .155, .15, .045), (-1.00, -.25, -.19, .05, .05, .015)), AMBER, PIT, TONGUE, (.28, .20))
    W.eye(f, sys.modules[__name__], RED, BLACK, PIT, -15, 1.16)
    K.brow(f, BLACK, ((.06, -.72, .44), (.28, -.62, .49), (.58, -.30, .56), (.76, .12, .64)), .15, .10)
    # the crest: three rows swept up like the back of an axe, the middle ones stand on edge, the outer ones turn their broad side to the front
    for y, z, dy, dz, long, r in ((.44, .34, 1.0, .38, 1.20, .23), (.28, .44, .85, .78, 1.65, .28), (.10, .46, .52, 1.05, 1.95, .31)):
        for x, lean in ((0, 0), (.20, .42), (.36, .92)):
            q = long * (1 if not x else .86 if x < .3 else .66)
            W.plume(f, A((x, y, z - .1)), (lean, dy * .75, dz), q * HEAD_K, r * HEAD_K * (.95 if not x else 1.05), (WINE, RED, BLACK) if not x else (RED, BRIGHT, BLACK), up=(1, 0, .01) if not x else (-.45 * lean, -1, .35), thick=.07, part="Crest")


def body(b, clay):
    # thrown back, the breast out: short, deep and round
    W.trunk(clay, ((1.26, 2.50, .54, .46, .28, 152), (.82, 2.78, .84, .70, .32, 148), (.26, 3.20, 1.10, .98, .34, 138), (-.20, 3.74, 1.20, 1.12, .34, 124), (-.48, 4.28, 1.12, 1.04, .32, 114), (-.70, 4.78, .92, .86, .30, 107), (-.86, 5.26, .72, .70, .28, 104)),
            (BRIGHT, RED, RED, RED, RED, WINE))
    clay.tube("Body", [(0, -.72, 4.96), (0, -.92, 5.44), (0, -1.02, 5.90)], [(.70, .64), (.62, .58), (.56, .50)], (0, -1, .3), RED)
    clay.tube("Body", [(.50, .02, 4.96), (.86, -.14, 4.60), (.92, -.04, 4.10), (.78, .14, 3.64)], [(.18, .12), (.42, .28), (.44, .28), (.20, .12)], (1, 0, .1), RED, twin=True)
    W.breast(clay, ((3.14, 2, .56), (3.56, 3, .60), (3.98, 4, .56), (4.40, 3, .56)), .82, ((RED, BRIGHT),), y0=-.2)
    for y, z, rx, rz, way, count, step, long in ((.78, 2.90, .92, .78, (0, .80, -.60), 5, 40, 1.05), (.16, 3.52, 1.18, 1.06, (0, .66, -.75), 6, 38, 1.15), (-.32, 4.26, 1.14, 1.06, (0, .46, -.89), 5, 40, 1.15)):
        W.row(clay, "Body", (0, y, z), rx, rz, W.half(count, step), long, (WINE, RED), way)
    W.ruff(clay, (0, -.86, 5.44), .72, .72, W.half(9, 40), .86, .32, (WINE, RED, RED), lean=14, flare=(.40, .26, .06))
    W.fan(clay, lambda H: H.fan((0, 1.15, 2.62), (0, .72, -.62), 2.75, 7, W.ONE, 58, up=(0, .62, .72), cover=W.ONE), (WINE, RED, BLACK, SKY), (WINE, RED))


def legs(b, clay):
    for tag, (s, dz) in LEGS.items():
        L, hip, knee, foot = "Leg" + tag, A((.62 * s, -.15, 3.0)), A((.86 * s, -1.15, 2.65 + dz)), A((.92 * s, -1.75, 1.55 + dz))
        W.thigh(clay, L, s, hip, knee, (.60, .52), RED, ((.50, .52, .74, (RED, BRIGHT)),))
        W.shank(clay, L, s, (knee + (0, .10, .04), knee * .74 + foot * .26 + (0, .02, 0), foot + (0, .14, .22)), .180, BLACK)
        W.foot(clay, L, foot, BLACK, ICE, (-38, 0, 0), long=.93, w=.145, high=.28, hook=1.1)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(b, clay)
    b.wing = W.wing(clay, lambda H: H.wing((.70, -.20, 4.55), 4.9, W.ONE, W.ONE, fold=.12, lift=42, pitch=46, size=1, chord=1.05),
                    dict(flight=(RED, RED, BLACK, SKY), over=(RED,), lead=(WINE,), under=(RED,), front=(BRIGHT,), arm=RED), arm=.25, n=(9, 7, 5, 7, 5), shape=(.56, .90, 1, 1, .62), wide=.70)


def gear(b, clay):
    from beasts import _gear as G, _ice as I
    f, h = b.head, lambda *s: [(A([b.head.at(p) for p in q]), t) for q, t in s]                                  # noqa: E731
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .042)
    W.lit(b, f, sys.modules[__name__], LIGHT)
    # the axe edge of ice along the front of the crest, as the carved one has it: panes in the middle, two blades to the sides
    out_, in_ = [(-.46, .44), (-.44, .98), (-.22, 1.58), (.36, 2.12), (1.30, 2.42)], [(-.02, .44), (.10, .94), (.34, 1.40), (.76, 1.80), (1.30, 2.40)]
    for i in range(4):
        (y0, z0), (y1, z1), (y2, z2), (y3, z3) = out_[i], out_[i + 1], in_[i], in_[i + 1]
        m, z = (y0 + y1) / 2 * .6 + (y2 + y3) / 2 * .4, (z0 + z1 + z2 + z3) / 4
        pane = F.hull([(0, y0, z0 + .03), (0, y1, z1 - .02), (.08, y2, z2 + .03), (-.08, y2, z2 + .03), (.08 * (i < 3), y3, z3 - .02), (-.08 * (i < 3), y3, z3 - .02), (.05, m, z), (-.05, m, z)])
        b.solid("Crest", h(pane), lambda c, n, i=i: I.step((.12, .38, .66, .95)[i] + .45 * (I.chance(n + (0, i, 0)) - .5)))
    for s in (1, -1):
        for i, q in enumerate((((.04, -.40, .52), (.10, -.36, 1.20), (.66, -.16, .96), (.80, -.10, 1.34)), ((.08, -.36, 1.17), (.10, -.24, 1.66), (.79, -.10, 1.31), (.62, -.02, 1.86)))):
            p = A(q) * (s, 1, 1)
            m = p.mean(0)
            b.solid("Crest", h(F.hull([*p, m + (0, -.09, 0), m + (0, .09, 0), *(p[:2] + (0, .14, 0))])), lambda c, n, i=i: I.step((.30, .72)[i] + .28 * np.abs(n[:, 0]) + .4 * (I.chance(n) - .5)))
    up, out = f.R @ A((0, .10, 1.0)), f.R @ A((0, -1.0, .10))   # its silver clasp with a berry
    put("Crest", X.plate(f.at((0, -.58, .80)), out, -up, .50 * HEAD_K, .30 * HEAD_K, "silver", .08, .25, ridge=False), *X.jewel(f.at((0, -.655, .64)), out, .15, BERRY, "gold", 8))
    for s in (1, -1):
        put("Crest", X.stud(f.at((.27 * s, -.64, .65)), out, .07, "silver"))
    # thorns of ice on the front edge of the wings, a cluster of crystals at the bend
    e, r, t = (b.wing[k] for k in ("elbow", "wrist", "tip"))
    for s, tag in ((1, "L"), (-1, "R")):
        k = A((s, 1, 1))
        for p, d, q in ((e * .4 + r * .6, (.10, -.75, .55), .20), (r * .72 + t * .28, (.45, -.55, .80), .20), (r * .46 + t * .54, (.60, -.25, .62), .15)):
            I.grow(b, "Wing" + tag, (p - A(d) * .30) * k, (p + A(d)) * k, q, low=.1)
        still = G.crystals(r - (0, .05, .05), (.18, -.95, .85), 1.30, I.ICE, 5, 50, [(0, I.BLUE), (1, I.WHITE)], wide=.21, seed=3)
        put("Wing" + tag, still if s > 0 else G.mirror(still))
        # a silver greave before each shank between its rings
        s_, dz = LEGS[tag]
        knee, foot = A((.86 * s, -1.15, 2.65 + dz)), A((.92 * s, -1.75, 1.55 + dz))
        d = X.unit(foot - knee)
        front = X.unit(A((0, -1.0, 0)) + d * d[1])
        put("Leg" + tag, W.hoop(knee * .24 + foot * .76, d, .20, .05, .07, "silver", 8), X.plate(knee + (foot - knee) * .30 + front * .21, front, d, .19, .56, "silver", .06, .25, rivets=False))
    # the wreath of frosted holly round its neck with a berry on the breast
    wreath = G.laurel(1.04, [(0, I.DEEP), (.5, I.SKY), (1, I.WHITE)], berries=[(0, (150, 14, 34)), (1, (255, 92, 80))], leaves=8, gap=20)
    put("Body", G.place(wreath, (0, -.80, 4.94), (0, -1, -.16), (0, -.18, 1)))
    y = clay.hit("Body", (0, -.4, 4.62), (0, -1, 0))[1] - .10
    for s in (1, -1):
        put("Body", X.scale((.05 * s, y + .02, 4.72), (0, -1, .1), (.95 * s, 0, .22), .56, .17, ((52, 96, 214), (104, 176, 250), (214, 240, 255)), .06))
    put("Body", *X.jewel((0, y - .05, 4.70), (0, -1, .1), .19, BERRY, "silver", 8))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
