"""ThunderOwl, version B "all blocks": a horned owl that stands like a judge in his cloak. The widest head of the birds: two round shallow dishes about the eyes
that meet under a short beak, golden brows that grow into horns which branch like lightning. A barrel of a body with a barred cream breast, trousers down to the toes, wings that hang
like a cloak. Finely cut are only its things: the chain of office with its stone, the bands round the legs, the stone between the brows, the ball of lightning in its ring.
    python tools/art/turn.py tools/art/beasts_form/B/ThunderOwl.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _birds as W  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, X  # noqa: E402
from beasts import _bolt  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "ThunderOwl", "round", 1.0, 1.0, 3.6
RISE, FACE = .15, 6.4
CLOSE = [("LegL", 4.2, 12, 40), ("Body", 5.4, 10, 150), ("Body", 5.0, 4, 14), ("WingL", 7.0, 8, 10), ("Tail", 5.4, 20, 165)]
POSE = {"WingL": (0, -30, 0), "WingR": (0, 30, 0), "LegL": (24, 0, 0), "LegR": (-20, 0, 0), "Head": (6, 0, 40), "Tail": (12, 0, 0)}
SHADE = .75
NAVY = K.fur((100, 138, 244), (54, 80, 188), (36, 50, 134), (20, 26, 76))
DOWN, PALE, NIGHT = NAVY(), NAVY(.55), NAVY(-.60)
AZURE = ((128, 178, 255), (86, 136, 242), (50, 84, 190))
CYAN = ((120, 226, 255), (74, 190, 246), (42, 122, 206))
FOAM = ((206, 248, 255), (158, 230, 252), (92, 172, 226))
CREAM = ((255, 246, 222), (248, 228, 190), (204, 172, 146))
SAND = ((250, 214, 138), (236, 186, 104), (178, 126, 82))
VEIL = K.fur((255, 249, 230), (250, 236, 208), (222, 196, 166), (170, 138, 120))(.25)
INK = ((62, 76, 150), (40, 50, 112), (24, 30, 76))
BRIGHT = ((255, 236, 128), (255, 212, 78), (230, 152, 42))
GILT = ((255, 214, 80), (248, 182, 46), (200, 120, 30))
AMBER = ((236, 164, 46), (208, 126, 34), (154, 82, 30))
IRON = ((78, 84, 150), (46, 50, 104), (26, 28, 66))
PIT = ((30, 28, 62), (22, 20, 50), (16, 14, 40))
LIGHT = (255, 220, 74)
GLOW = (LIGHT,) * 3
P, HEAD_K, TILT = A((0, -.72, 5.62)), 1.82, 8
LOOK, EYES, LID = X.unit((.30, -.95, .02)), A((.36, -.61, .02)), (.52, .38, NAVY(-.3)[1])
HIPS = {"L": (1, -.18), "R": (-1, .10)}


def prepare(b, clay):
    W.start(b, clay, sys.modules[__name__], keep=("Orb", "OrbGlow", "OrbRing"))


# ------------------------------------------------------------------------------------------------ the animal

def head(b, clay):
    f = b.head
    # a head that is wider than high, in one piece; before it the two halves of the face, each one closed shallow dish with a clean rim, a dark one behind it as an outline
    K.skull(f, DOWN, rows=[(.60, -.26, .40, .44, .36, .14), (.32, -.42, .56, .64, .50, .20), (-.08, -.44, .60, .70, .54, .20), (-.38, -.40, .60, .64, .50, .17), (-.54, -.34, .52, .54, .40, .14)])
    W.dish(f, (.35, .0), ((.72, -.14), (.90, -.24), (.915, -.33), (.80, -.40)), (NIGHT, NIGHT, NIGHT), top=.60, inner=-.045)
    W.dish(f, (.35, .0), ((.62, -.26), (.765, -.36), (.79, -.43), (.70, -.485), (.30, -.545)), (SAND, SAND, SAND, VEIL), top=.49)
    W.eye(f, sys.modules[__name__], VEIL, IRON, PIT, -14, 1.60)
    # a short hooked beak where the two halves meet
    W.bill(f, ((-.44, .20, .15, .15), (-.70, .17, .175, .155), (-.88, .03, .145, .125), (-.95, -.18, .095, .085), (-.89, -.42, .030, .030)), (AMBER, AMBER, AMBER, IRON), hole=(A((.150, -.68, .19)), PIT))
    antlers(f)
    # the hood: two rows of broad feathers down the nape and round to the sides
    for c, rx, rz, way, count, step, long in (((0, .26, .02), .73, .40, (0, .12, -1), 7, 36, .90), ((0, .16, .30), .68, .40, (0, .66, -1), 5, 38, 1.15)):
        W.row(clay, "Head", f.at(c), rx * f.k, rz * f.k, W.half(count, step), long, (DOWN, DOWN, AZURE), f.R @ X.unit(way))


def antlers(f):
    """golden brows that grow in one piece into horns; the horns branch like lightning, along the plan of the carved ones, and carry a thread of light in front"""
    a, look = A((.50, -.36, .46)), A((.15, -1, .1))
    d = A((.98, .10, 1.86)) - a
    side = np.cross(d, look)
    side = side / np.linalg.norm(side) * np.linalg.norm(d)
    for i, (line, _) in enumerate(_bolt.root(3, 46, 1)):
        pts = [a + d * x + side * y for x, y in line]
        w = [.175, .135, .095, .040] if i == 0 else [.105, .080, .032]
        whole = [A((.02, -.80, .20)), A((.26, -.73, .34)), A((.46, -.54, .46))] + pts[1:] if i == 0 else [pts[0] - (pts[1] - pts[0]) * .12, *pts[1:]]
        size = [(.085, .10), (.150, .13), (.180, .155), (.135, .125), (.095, .09), (.040, .04)] if i == 0 else [(q, q * .9) for q in w]
        f.clay.tube("Head", [f.at(p) for p in whole], [(x * f.k, y * f.k) for x, y in size], f.R @ look, GILT, twin=True)
        for p, q, u, v in zip(pts, pts[1:], w, w[1:]):       # the thread lies on the front of the horn, which gets thinner to its end
            z = p + (q - p) * (.96 if v > .05 else .70)
            o = X.unit(look) * ((u + v) * .43)
            f.clay.tube("HeadGlow", [f.at(p + (q - p) * .06 + o * 1.06), f.at(z + o * (.94 if v > .05 else .80))], [(u * .34 * f.k, .035), (v * .40 * f.k, .035)], f.R @ look, GLOW, twin=True, n=4)


def body(b, clay):
    # upright, with a full breast in front, a back that falls in one line from the neck to the tail, and a neck under which the shoulders stand out
    W.trunk(clay, ((.72, 1.72, .84, .68, .28, 124), (.46, 2.20, 1.10, .94, .32, 114), (.16, 2.80, 1.30, 1.16, .34, 104), (-.20, 3.42, 1.38, 1.34, .34, 95),
                   (-.30, 4.00, 1.32, 1.24, .34, 86), (-.18, 4.54, 1.04, .88, .30, 84), (-.18, 5.00, .78, .64, .28, 90)), (CREAM, CREAM, DOWN, DOWN, DOWN, DOWN))
    clay.tube("Body", [(.70, .10, 4.72), (1.06, .06, 4.40), (1.12, .06, 3.92), (.98, .14, 3.46)], [(.20, .14), (.46, .28), (.44, .26), (.20, .12)], (1, -.1, 0), DOWN, twin=True)      # the shoulders
    # the back in four broad rows, the flanks stay smooth
    for y, z, rx, rz, way, count, step, long in ((.60, 2.06, 1.10, .88, (0, .46, -.89), 5, 42, 1.10), (.24, 2.80, 1.38, 1.14, (0, .40, -.92), 6, 40, 1.20), (-.06, 3.60, 1.46, 1.26, (0, .37, -.93), 5, 42, 1.25), (-.18, 4.36, 1.24, 1.08, (0, .42, -.91), 6, 40, 1.20)):
        W.row(clay, "Body", (0, y, z), rx, rz, W.half(count, step), long, (DOWN, DOWN, AZURE), way)
    # the breast: broad cream feathers with sandy ends, so that it is barred
    W.breast(clay, ((2.10, 2, .66), (2.76, 3, .68), (3.42, 4, .66), (4.08, 3, .66)), 1.02, ((CREAM, CREAM, SAND),), y0=-.2, splay=.50)
    W.fan(clay, lambda H: H.fan((0, 1.04, 2.02), (0, .52, -.86), 1.86, 5, W.ONE, 66, up=(0, 1, .6), cover=W.ONE), (AZURE, CYAN, FOAM), (DOWN, AZURE))


def legs(b, clay):
    for tag, (s, dy) in HIPS.items():
        L, hip, foot = "Leg" + tag, A((.66 * s, .02, 2.15)), A((.90 * s, -.30 + dy, 0))
        shin = hip * .42 + foot * .58 + (0, .06, .16)
        # trousers of broad feathers above the band, below it a smooth sock down to the toes
        W.thigh(clay, L, s, hip, shin, (.66, .54), DOWN, ((.50, .60, .74, (DOWN, AZURE)), (-.06, .64, .92, (DOWN, DOWN))), n=7)
        clay.tube(L, [shin + (0, .02, .30), shin * .5 + foot * .5 + (0, .05, .22), foot + (0, .06, .50), foot + (0, .04, .28)], [(.46, .44), (.44, .42), (.42, .40), (.34, .34)], (s, 0, 0), NIGHT)
        W.foot(clay, L, foot, GILT, IRON, long=1.40, w=.215, high=.42)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(b, clay)
    W.wing(clay, lambda H: H.wing((.98, .05, 4.65), 7.0, W.ONE, W.ONE, fold=.64, lift=34, pitch=80, size=1, seed=3, lead=W.ONE),
           dict(flight=(AZURE, CYAN, FOAM), over=(DOWN,), lead=(GILT,), under=(DOWN,), front=(PALE,), arm=DOWN), arm=.27, n=(11, 8, 6, 8, 6))


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .060)
    # the chain of office: from a golden knob on each shoulder down over the breast, with the charged stone on its plate
    lie = lambda x, z, o: A((x, min(clay.hit("Body", (x + e, -.2, z), (0, -1, 0))[1] for e in (-.12, 0, .12)) - o, z))                                                    # noqa: E731
    way = [lie(x, z, .09) for x, z in ((-1.16, 4.44), (-.90, 4.02), (-.48, 3.70), (0, 3.58), (.48, 3.70), (.90, 4.02), (1.16, 4.44))]
    put("Body", X.chain(way, .46, .32, .065, "gold"))
    for q in (way[0], way[-1]):
        put("Body", X.stud(q + (0, -.02, .10), (.6 * np.sign(q[0]), -1, .3), .22, "gold", 8))
    o = lie(0, 3.20, .13)
    put("Body", X.link(o + (0, .02, .34), (0, 0, 1), (1, 0, 0), .30, .24, .05, "gold"), X.plate(o + (0, 0, .28), (0, -1, 0), (0, 0, -1), .36, .72, "gold", .08, .34, ridge=False))
    for part, at, out, r, n, long in (("Body", o + (0, -.11, -.04), (0, -1, 0), .20, 8, 1.15), ("Head", f.at((0, -.86, .35)), f.R @ A((0, -1, .45)), .16, 6, 1.4)):
        set_, stone = X.jewel(at, out, r, LIGHT, "gold", n, long=long)
        put(part, set_)
        put(part + "Glow", stone)
    for tag in "LR":                                        # the bands stand where the trousers end, on the feathers of the shin
        lo, hi = W.girth(clay, "Leg" + tag, .84, .98)
        put("Leg" + tag, X.cuff((*(lo + .10), .80), (*(hi - .10), 1.04), "night", "gold", .09, .05, stitches=False))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
