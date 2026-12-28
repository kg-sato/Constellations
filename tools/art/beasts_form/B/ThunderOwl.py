"""ThunderOwl, version B "all blocks": a horned owl that stands like a judge in his cloak. The widest head of the birds: two round discs of rays about the eyes, a white mark
between them, a short beak, golden brows that grow into horns which branch like lightning. A barrel of a body with a barred cream breast, trousers down to the toes, wings that hang
like a cloak. Finely cut are only its things: the chain of office with its stone, the bands round the legs, the stone between the brows, the ball of lightning in its ring.
    python tools/art/turn.py tools/art/beasts_form/B/ThunderOwl.py out=<scratch folder> [grey]"""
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
INK = ((62, 76, 150), (40, 50, 112), (24, 30, 76))
BRIGHT = ((255, 236, 128), (255, 212, 78), (230, 152, 42))
GILT = ((255, 214, 80), (248, 182, 46), (200, 120, 30))
AMBER = ((236, 164, 46), (208, 126, 34), (154, 82, 30))
IRON = ((78, 84, 150), (46, 50, 104), (26, 28, 66))
PIT = ((30, 28, 62), (22, 20, 50), (16, 14, 40))
LIGHT = (255, 220, 74)
GLOW = (LIGHT,) * 3
P, HEAD_K, TILT = A((0, -.72, 5.62)), 1.82, 8
LOOK, EYES, LID = X.unit((.30, -.95, .02)), A((.36, -.55, .03)), (.47, .345, NAVY(-.3)[1])
HIPS = {"L": (1, -.18), "R": (-1, .10)}
ONE = [(0, (255, 255, 255)), (1, (255, 255, 255))]


def prepare(b, clay):
    W.start(b, clay, sys.modules[__name__], keep=("Orb", "OrbGlow", "OrbRing"))


# ------------------------------------------------------------------------------------------------ the animal

def antler(f, a, z, wide, tones):
    """a horn that branches like lightning, laid from square pieces along the plan of the carved one, with a thread of light let into its front"""
    a, d, look = A(a), A(z) - A(a), A((.15, -1, .1))
    side = np.cross(d, look)
    side = side / np.linalg.norm(side) * np.linalg.norm(d)
    for line, thick in _bolt.root(3, 46, 1):
        pts = [a + d * x + side * y for x, y in line]
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            w = wide * max((thick[i] + thick[i + 1]) / 2, .24)
            f.bar(p, q, look, w, w * .85, tones[min(i, len(tones) - 1)], twin=True, cut=(-.10 if i else 0, 1))
            f.bar(p, q, look, w * .36, .030, GLOW, twin=True, part="HeadGlow", cut=(-.10 if i else .12, 1 if i < len(pts) - 2 else .72), lift=w * .85 * f.k)


def head(b, clay):
    f = b.head
    one = lambda c, h, rot=(0, 0, 0), tone=DOWN, **k: f.add(c, h, rot, tone, twin=False, **k)                    # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=DOWN, **k: f.add(c, h, rot, tone, twin=True, **k)                     # noqa: E731
    # masses: a head that is wider than high, flat on top, round behind; a wall on each side that carries the disc
    one((0, .06, .06), (.60, .46, .42))
    one((0, .06, .50), (.46, .42, .08), (-4, 0, 0), PALE)
    one((0, .52, .06), (.42, .16, .36), (-6, 0, 0), NIGHT)
    two((.56, .14, .06), (.16, .34, .34), (0, 0, 6), NIGHT)
    two((.42, -.34, .02), (.36, .14, .42), (0, 0, 14), NIGHT, bev=.06)
    one((0, -.36, .06), (.20, .16, .40), tone=NIGHT)
    # the disc: dark long rays below, cream ones above them, each round closed like a fan
    W.disc(f, (.35, -.47, .0), (((34, 8, -18, -44, -70, -96, -122), .28, .68, .160, (NIGHT, INK), .0), ((48, 20, -6, -32, -58, -84, -110), .22, .50, .142, (CREAM, CREAM, SAND), .06)))
    K.eye_blocks(K.eye_frame(clay, "Head", f.at(EYES), f.R @ LOOK, CREAM), CREAM, CREAM, NIGHT, PIT, fall=-15, slant=-9, s=1.46)
    # the white mark between the eyes, the beak that comes out of it
    W.path(f, ((.11, -.72, .30), (.12, -.76, .04), (.16, -.72, -.24), (.25, -.64, -.44)), (0, -1, .1), .070, .05, (CREAM, CREAM, SAND), slim=(.9, 1, .8))
    W.beak(f, ((-.52, .17, .155, .17), (-.80, .10, .125, .15)), (GILT,), BRIGHT, None, (A((.135, -.70, .12)), PIT), crest=(.50, .26))
    W.path(f, ((0, -.74, .06), (0, -.92, -.04), (0, -.95, -.26)), (0, -1, .5), .118, .10, (GILT, AMBER), slim=(1, .80), twin=False)
    W.path(f, ((0, -.948, -.20), (0, -.91, -.40), (0, -.83, -.54)), (0, -1, .1), .078, .07, (IRON,), slim=(1, .60), twin=False)
    one((0, -.64, -.24), (.105, .14, .055), (14, 0, 0), AMBER)
    one((0, -.60, -.36), (.16, .10, .07), (10, 0, 0), CREAM, bev=.04)
    # brows of gold in two layers, like the peak of a helmet; the horns grow out of them
    W.path(f, ((.03, -.78, .20), (.32, -.68, .34), (.64, -.44, .52), (.80, -.14, .60)), (.10, -.6, 1), .125, .060, (AMBER, AMBER, AMBER), slim=(.9, 1, .66))
    W.path(f, ((.02, -.82, .27), (.30, -.72, .41), (.58, -.48, .58)), (.10, -.6, 1), .100, .050, (BRIGHT, GILT), slim=(.9, 1))
    antler(f, (.50, -.36, .46), (.98, .10, 1.86), .170, (GILT, GILT, BRIGHT))
    # the hood: rows of broad feathers over the crown and down the nape
    at = lambda c, rx, rz, way, count, step, long, tones: clay.shingle("Head", f.at(c), rx * f.k, rz * f.k, W.half(count, step), long, tones, f.R @ X.unit(way), thick=.05)       # noqa: E731
    f.coat((.765, .06, .34), (1, 0, .05), (0, .22, -1), 4, 3, .20, .46, (DOWN, DOWN, NIGHT), lift=4)
    at((0, .40, -.04), .71, .30, (0, .05, -1), 7, 30, .66, (NIGHT, DOWN))
    at((0, .36, .20), .68, .36, (0, .55, -1), 5, 34, .90, (NIGHT, DOWN))
    at((0, .02, .26), .52, .34, (0, 1, -.30), 5, 32, .92, (DOWN, AZURE))


def body(b, clay):
    two = lambda c, h, rot=(0, 0, 0), tone=DOWN, **k: clay.add("Body", c, h, rot, tone, twin=True, **k)          # noqa: E731
    # upright, with a full breast in front, a back that falls in one line from the neck to the tail, and a neck under which the shoulders stand out
    W.trunk(clay, ((.72, 1.72, .84, .68, .28, 124), (.46, 2.20, 1.10, .94, .32, 114), (.16, 2.80, 1.30, 1.16, .34, 104), (-.10, 3.42, 1.38, 1.26, .34, 95),
                   (-.20, 4.00, 1.30, 1.16, .34, 86), (-.18, 4.54, 1.02, .86, .30, 84), (-.18, 5.00, .74, .60, .28, 90)),
            (CREAM, DOWN, DOWN, DOWN, NIGHT, NIGHT), core=((0, .10, 3.2), (.82, .64, 1.4), (10, 0, 0), NIGHT), bev=0)
    two((1.04, .04, 4.22), (.30, .46, .44), (0, 16, 0), DOWN, bev=.07)
    # the back and the flanks in six calm rows
    W.cloak(clay, ((.66, 1.92, 1.06, .84, (0, .46, -.89), 8, 32, .90, (NIGHT, AZURE)), (.44, 2.42, 1.28, 1.02, (0, .42, -.91), 9, 31, .92, (NIGHT, DOWN)), (.18, 2.98, 1.42, 1.20, (0, .38, -.92), 10, 29, .92, (NIGHT, DOWN)),
                   (-.04, 3.56, 1.46, 1.24, (0, .36, -.93), 9, 31, .92, (NIGHT, DOWN)), (-.16, 4.12, 1.36, 1.16, (0, .40, -.92), 10, 29, .92, (NIGHT, DOWN)), (-.20, 4.62, 1.04, .90, (0, .44, -.90), 8, 31, .82, (NIGHT, DOWN))), lift=8)
    # the breast: cream with sandy ends, so that it is barred
    W.breast(clay, ((2.02, 3, .50), (2.58, 4, .52), (3.14, 5, .50), (3.70, 4, .52), (4.26, 5, .48), (4.74, 4, .44)), .84, ((CREAM, SAND),), y0=-.2, splay=.50)
    W.fan(clay, lambda H: H.fan((0, 1.04, 2.02), (0, .52, -.86), 1.86, 5, ONE, 66, up=(0, 1, .6), cover=ONE), (DOWN, CYAN, FOAM), (NIGHT, AZURE), wide=(.90, .84))


def legs(b, clay):
    for tag, (s, dy) in HIPS.items():
        L, hip, foot = "Leg" + tag, A((.66 * s, .02, 2.15)), A((.80 * s, -.30 + dy, 0))
        shin = hip * .42 + foot * .58 + (0, .06, .16)
        # trousers in two storeys: broad ones above the band, a sock of short ones below it, down to the toes
        W.thigh(clay, L, s, hip, shin, (.60, .50), DOWN, PALE, ((.62, .56, .62, (DOWN, AZURE)), (-.02, .65, .86, (NIGHT, DOWN))), lift=4)
        clay.bar(L, shin + (0, .02, .20), foot + (0, .08, .46), (s, 0, 0), .40, .38, NIGHT, bev=.05)
        clay.shingle(L, foot + (0, .08, .74), .42, .46, W.ring_of(7), .46, (DOWN, AZURE), (0, 0, -1), lift=9)
        clay.talon(L, foot[0], foot[1], GILT, IRON, long=1.40, w=.205, high=.42)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(b, clay)
    W.wing(clay, lambda H: H.wing((.98, .05, 4.65), 7.0, ONE, ONE, fold=.64, lift=34, pitch=80, size=1, seed=3, lead=ONE),
           dict(flight=(AZURE, CYAN, FOAM), over=(DOWN, AZURE), lead=(AMBER, GILT), under=(DOWN, AZURE), front=(NIGHT, PALE), arm=DOWN), arm=.27)


# ------------------------------------------------------------------------------------------------ its things, finely cut

def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .060)
    # the chain of office: from a golden knob on each shoulder down over the breast, with the charged stone on its plate
    lie = lambda x, z, o: A((x, min(clay.hit("Body", (x + e, -.2, z), (0, -1, 0))[1] for e in (-.12, 0, .12)) - o, z))                                                    # noqa: E731
    way = [lie(x, z, .07) for x, z in ((-1.08, 4.70), (-.84, 4.36), (-.44, 4.06), (0, 3.94), (.44, 4.06), (.84, 4.36), (1.08, 4.70))]
    put("Body", X.chain(way, .46, .32, .065, "gold"))
    for q in (way[0], way[-1]):
        put("Body", X.stud(q + (0, -.02, .10), (.6 * np.sign(q[0]), -1, .3), .22, "gold", 8))
    o = lie(0, 3.56, .13)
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
