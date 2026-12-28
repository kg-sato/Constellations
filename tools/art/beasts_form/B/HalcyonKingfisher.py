"""HalcyonKingfisher, version B: the bird that calms the sea, in the moment before it strikes. The whole animal is one falling line: tail streamers high behind, a stout body that slopes down, a
head as large as the body and a beak like a spear, longer than both. The wings stand up swept back like two breaking waves, foam on every crest.
Finely cut are only its things: the golden socket of the spear with its stone, the white sash with its clasp, the bands on the shanks, the rings of light before the point.
    python tools/art/turn.py tools/art/beasts_form/B/HalcyonKingfisher.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _birds as W  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "HalcyonKingfisher", "round", 1.0, 1.0, 4.0
RISE, FACE = .12, 7.4
CLOSE = [("LegL", 3.6, 12, 120), ("Body", 5.6, 10, 150), ("Sash", 5.4, 2, 60), ("WingL", 7.0, 8, 10), ("Tail", 5.6, 16, 150)]
POSE = {"WingL": (0, -22, 0), "WingR": (0, 22, 0), "LegL": (18, 0, 0), "LegR": (-14, 0, 0), "Head": (-8, 0, 18), "Tail": (10, 0, 0), "Jaw": (8, 0, 0)}
SHADE = .75
SEA = K.fur((88, 208, 240), (34, 154, 216), (22, 92, 176), (18, 44, 112))
TEAL, AQUA, DEEP = SEA(), SEA(.55), SEA(-.60)
SURF = ((170, 242, 252), (118, 222, 242), (60, 156, 208))
FOAM = ((255, 255, 255), (236, 247, 255), (176, 208, 240))
NAVY = ((48, 76, 156), (26, 48, 118), (14, 26, 76))
FIRE = ((255, 182, 98), (252, 142, 58), (206, 84, 36))
PEACH = ((255, 214, 150), (255, 186, 106), (226, 124, 56))
STEEL = ((248, 251, 255), (206, 220, 244), (128, 148, 198))
GOLD = ((255, 226, 118), (250, 188, 60), (204, 122, 34))
PIT = ((20, 34, 84), (14, 24, 64), (8, 14, 42))
LIGHT = (150, 242, 255)
P, HEAD_K, TILT, HINGE, GAPE = A((0, -1.72, 2.92)), 1.52, 22, A((0, -.36, -.14)), 8
LOOK, EYES, LID = X.unit((.68, -.71, .18)), A((.47, -.40, .20)), (.38, .27, NAVY[1])
ROOT, SWEEP = (.88, .10, 4.35), dict(fold=.12, lift=54, pitch=50, sweep_=26, size=2, chord=1.10, seed=4)


def prepare(b, clay):
    W.start(b, clay, sys.modules[__name__], keep=("Rings", "Sash"))


def head(b, clay):
    f, j = b.head, b.jaw
    # a large flat head, blue above; the cheek in one white piece with a flash of orange behind the eye
    K.skull(f, TEAL, rows=[(.60, -.24, .38, .36, .30, .12), (.30, -.38, .53, .53, .42, .16), (-.12, -.38, .57, .56, .44, .16), (-.44, -.32, .50, .48, .35, .13), (-.62, -.22, .42, .38, .26, .10)])
    K.cheeks(f, FOAM, "beak", wide=1.10, high=1.12)
    W.path(f, ((.555, -.16, -.02), (.615, .10, -.02), (.56, .42, .02), (.46, .66, .06)), (1, -.1, 0), .11, .05, (FIRE,), slim=(.9, 1, .7))
    # the spear: one long blade of steel with a ridge, each half a closed piece
    W.bill(f, ((-.44, .13, .30, .34), (-.90, .13, .265, .32), (-1.50, .10, .205, .280), (-2.20, .06, .140, .215), (-2.90, .02, .080, .130), (-3.54, -.02, .016, .020)), (STEEL,) * 5, cut=.55)
    K.jaw(j, STEEL, rows=((-.18, -.46, -.15, .33, .32, .09), (-.80, -.40, -.15, .30, .29, .08), (-1.60, -.32, -.14, .225, .215, .06), (-2.40, -.23, -.12, .125, .12, .035), (-3.20, -.13, -.09, .022, .022, .008)))
    W.eye(f, sys.modules[__name__], TEAL, NAVY, PIT, -15, 1.16)
    K.brow(f, DEEP, ((.06, -.70, .46), (.30, -.60, .54), (.62, -.28, .66), (.84, .18, .84)), .16, .11)
    # a shaggy crown that the wind presses back, foam at its ends
    for x, z, long, rise in ((0, .46, 2.10, .62), (.20, .44, 1.85, .46), (.38, .34, 1.55, .26), (.50, .18, 1.20, .02), (0, .52, 1.45, 1.10)):
        W.plume(f, A((x, .10 + x * .3 - (rise > 1) * .14, z)), (x * .9, 1, rise), long, .30, (DEEP, TEAL, FOAM), up=(x * 1.6, -.4, 1), bend=.14)


def breaker(clay, part, root, way, over, size, wide, m=(1, 1, 1)):
    """one breaking wave in two closed pieces: water that rises along `way` and curls over towards `over`, foam on its crest"""
    root, w, o = A(root, float), X.unit(way), A(over, float)
    o = X.unit(o - w * (o @ w))
    c = [(root + w * size * a + o * size * e) * m for a, e in ((-.12, 0), (.42, -.10), (.86, .02), (1.05, .34), (.92, .64), (.64, .60))]
    clay.tube(part, c, [(wide * a, wide * t) for a, t in ((1.25, .56), (1.18, .46), (1.02, .34), (.82, .26), (.60, .20), (.26, .08))], o * m, [DEEP, TEAL, TEAL, SURF, SURF], cut=.45)
    mid = (root + w * size * .72 + o * size * .34) * m
    lip = [p + (p - mid) * .10 for p in c[2:]]
    clay.tube(part, lip, [(wide * a, wide * t) for a, t in ((.70, .16), (.98, .22), (.84, .22), (.44, .12))], o * m, FOAM, cut=.45)


def body(b, clay):
    # stout and falling: from the high rump down to the breast, blue above, copper below
    W.trunk(clay, ((1.72, 4.68, .62, .50, .30, 198), (1.22, 4.50, .90, .72, .32, 202), (.60, 4.22, 1.12, .92, .36, 207), (-.06, 3.84, 1.20, 1.02, .36, 211), (-.66, 3.44, 1.12, .98, .34, 214), (-1.14, 3.10, .94, .88, .30, 213),
                   (-1.48, 2.88, .80, .76, .26, 211)), (FIRE, FIRE, FIRE, TEAL, TEAL, DEEP))
    clay.tube("Body", [(.44, -.62, 4.22), (.84, -.32, 4.16), (.94, .16, 4.24), (.80, .66, 4.50)], [(.18, .14), (.42, .30), (.44, .30), (.20, .14)], (.8, 0, .7), TEAL, twin=True)
    for y, z, way, count, long in ((1.00, 4.42, (0, .93, .37), 5, 1.15), (.30, 4.04, (0, .90, .44), 5, 1.20), (-.42, 3.60, (0, .86, .50), 5, 1.15)):      # the back
        W.row(clay, "Body", (0, y, z), 1.10 - .10 * abs(y - .1), .92, W.half(count, 38), long, (TEAL, AQUA), way)
    for y, z, way, count, long in ((.52, 4.12, (0, .90, .44), 4, 1.10), (-.12, 3.76, (0, .88, .48), 5, 1.15), (-.74, 3.36, (0, .86, .50), 4, 1.10)):    # the belly, copper
        W.row(clay, "Body", (0, y, z), 1.12 - .08 * abs(y), .98, [180 + g for g in W.half(count, 38)], long, (FIRE, PEACH), way)
    # the white collar of a kingfisher: broad feathers laid back from the throat
    W.row(clay, "Body", (0, -1.20, 3.10), 1.12, 1.06, W.ring_of(10, 18), 1.05, (FOAM,), (0, .86, .50), lift=6)
    for y, z, q in ((-.40, 4.50, .74), (.28, 4.94, .92), (.96, 5.10, .72)):      # a wave runs down its back
        breaker(clay, "Body", (0, y, z - .12), (0, .55, 1), (0, -1, .1), q, .40 * q)
    W.fan(clay, lambda H: H.fan((0, 1.75, 4.72), (0, 1, .42), 2.3, 7, W.ONE, 88, up=(0, -.4, 1), cover=W.ONE, point=.30), (DEEP, TEAL, FOAM), (DEEP, TEAL))
    W.streamer(clay, "Tail", F.curve([(.16, 1.9, 4.78), (.70, 3.2, 5.35), (1.20, 4.5, 5.35), (1.25, 5.7, 5.95)], 5), .19, [DEEP, TEAL, TEAL, SURF, FOAM], (0, -.3, 1), leaf=1.7)


def legs(b, clay):
    for s, tag in ((1, "L"), (-1, "R")):                    # drawn up under the tail
        L, hip = "Leg" + tag, A((.46 * s, .95, 3.75))
        knee, foot = hip + (.10 * s, -.10, -.55), hip + (.12 * s, .62, -.95)
        W.thigh(clay, L, s, hip, knee, (.46, .38), FIRE, ((.40, .36, .50, (FIRE, PEACH)),))
        clay.tube(L, [knee + (0, .04, .08), knee * .6 + foot * .4, foot + (0, -.02, .06)], [(.20, .19), (.17, .165), (.17, .165)], (s, 0, 0), FIRE)
        W.foot(clay, L, foot, FIRE, NAVY, (58, 0, 0), long=.80, w=.125, high=.24)


def wings(clay):
    w = W.wing(clay, lambda H: H.wing(ROOT, 5.8, W.ONE, W.ONE, **SWEEP), dict(flight=(DEEP, TEAL, SURF, FOAM), over=(DEEP,), lead=(TEAL,), under=(DEEP,), front=(TEAL,), arm=DEEP), arm=.26, n=(12, 9, 7, 9, 7), shoulder=False)
    elbow, knot, at = w["elbow"], w["wrist"], A(ROOT)
    for t, q in ((.12, .58), (.36, .80), (.62, 1.00), (.88, 1.20)):       # breakers along the front edge, larger towards the bend
        p = at + (elbow - at) * min(t * 2, 1) + (knot - elbow) * max(0, t * 2 - 1)
        way = X.unit(A((.10, -.10, 1.0)) + X.unit((elbow - at) if t < .5 else (knot - elbow)) * .35)
        for part, m in (("WingL", (1, 1, 1)), ("WingR", (-1, 1, 1))):
            breaker(clay, part, p + (0, -.10, -.05), way, (.15, -1, .05), q, .25 + .20 * q, A(m))


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    legs(b, clay)
    wings(clay)


def gear(b, clay):
    from beasts import _gear as G
    f = b.head
    R = f.R
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    K.spark(b, f.at(EYES), R @ LOOK, .042)
    # the golden socket that holds the spear: a collar in two steps with rivets and a set stone
    d, m, l = X.tones("gold")
    ro = lambda y, g: X.square(f.at((0, y, .13)), A((1.0, 0, 0)), R @ A((0, 0, 1.0)), (.335 + g) * HEAD_K, (.290 + g) * HEAD_K, .20)      # noqa: E731
    put("Head", X.rings([ro(-.52, -.06), ro(-.52, .045), ro(-.62, .060), ro(-.68, .030), ro(-.90, .020), ro(-.96, .045), ro(-1.04, .030), ro(-1.04, -.06)], [d, m, l, m, l, m, d, d], loop=True))
    for s in (1, -1):
        for z in (.26, .0):
            put("Head", X.stud(f.at((.365 * s, -.79, z)), R @ A((s, 0, 0)), .06, "gold"))
    set_, gem = X.jewel(f.at((0, -.79, .455)), R @ A((0, -.10, 1.0)), .17, LIGHT, "gold", 8, up=R @ A((0, 1.0, .1)), long=1.35)
    put("Head", set_)
    put("HeadGlow", gem)
    put("Body", G.place(G.jewel(.24, FIRE[1], G.GOLD), (0, -1.38, 2.10), (0, -.5, -.87)))                       # the clasp of the sash
    for s, tag in ((1, "L"), (-1, "R")):
        k, z = A((.56 * s, .85, 3.20)), A((.58 * s, 1.57, 2.80))
        put("Leg" + tag, W.hoop(k * .45 + z * .55, z - k, .195, .10, .07, n=8))


if __name__ == "__main__":
    K.main(sys.modules[__name__])
