"""NectarHummingbird, version B: the jewel duelist, the slimmest of the birds. An upright narrow body like a cut stone that ends in a long tail of light, a small round head in a dark mask
behind a rapier longer than its body, and wings that are no curtain but open fans: eight polished blades each, violet daggers over their roots.
Finely cut are only its things: the guard of the rapier, the belt with its stone, the clasps on the wrists, the golden edges, the two quills that end in burning petals.
    python tools/art/turn.py tools/art/beasts_form/B/NectarHummingbird.py out=<scratch folder> [grey]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _birds as W  # noqa: E402
import _blocks as K  # noqa: E402
from _blocks import A, F, X  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE = "NectarHummingbird", "round", 1.0, 1.0, 4.6
RISE, FACE = .10, 6.2
CLOSE = [("Body", 5.6, 4, 14), ("Body", 6.0, 10, 150), ("Head", 4.4, 14, 60), ("WingL", 7.8, 8, 10), ("Tail", 6.4, 10, 20)]
POSE = {"WingL": (0, -20, 0), "WingR": (0, 20, 0), "Head": (12, 0, 22), "Tail": (12, 0, 0)}
SHADE = .75
JEWEL = K.fur((124, 246, 204), (38, 194, 146), (14, 126, 116), (8, 72, 86))
EMERALD, MINT, FOREST = JEWEL(), JEWEL(.60), JEWEL(-.60)
PEARL = ((255, 255, 255), (232, 246, 246), (170, 204, 214))
STEEL = ((255, 255, 255), (222, 238, 244), (146, 170, 208))
VIOLET = ((206, 132, 255), (158, 76, 240), (98, 36, 172))
LILAC = ((246, 194, 255), (222, 144, 255), (158, 82, 226))
PLUM = ((116, 58, 190), (80, 32, 146), (48, 16, 98))
GOLD = ((255, 226, 118), (250, 190, 62), (206, 124, 34))
INK = ((66, 40, 116), (42, 22, 84), (24, 10, 54))
PIT = ((36, 18, 70), (26, 12, 52), (16, 6, 36))
LIGHT = (212, 122, 255)
GLOW = (LIGHT,) * 3
P, HEAD_K, TILT = A((0, -.62, 7.12)), 1.50, 6
LOOK, EYES, LID = X.unit((.66, -.75, .05)), A((.43, -.40, .14)), (.37, .27, PLUM[1])
ROOT, ELBOW, WRIST = A((.62, .15, 5.55)), A((1.45, .55, 5.95)), A((1.75, .10, 6.75))
BELT = (0, .34, 4.34), 1.17, 1.10, 26


def prepare(b, clay):
    W.start(b, clay, sys.modules[__name__], keep=("QuillL", "QuillLGlow", "QuillR", "QuillRGlow"))


def rapier(f):
    """where the blade begins and ends, and the way up on it"""
    a, z = f.at((0, -.72, .06)), f.at((0, -4.55, -.28))
    d = X.unit(z - a)
    return a, z, d, X.unit(A((0, 0, 1.0)) - d * d[2])


def head(b, clay):
    f = b.head
    # small and round
    K.skull(f, EMERALD, rows=[(.60, -.22, .32, .32, .26, .11), (.30, -.36, .49, .49, .38, .17), (-.10, -.37, .54, .54, .42, .17), (-.40, -.28, .47, .43, .31, .13), (-.58, -.16, .36, .28, .19, .08)])
    K.cheeks(f, EMERALD, "beak", wide=.88)
    # the beak: a short sheath of gold, out of it the long blade
    W.bill(f, ((-.44, .09, .23, .25), (-.70, .08, .170, .180), (-1.00, .05, .105, .110)), (GOLD, GOLD))
    a, z, d, u = rapier(f)
    long = float(np.linalg.norm(z - a))
    clay.tube("Head", [a, a + d * .9, a + d * long * .62, a + d * long * .92, z + d * .15], [(.17, .13), (.16, .12), (.125, .095), (.075, .055), (.012, .010)], u, STEEL, cut=.75)
    clay.tube("HeadGlow", [a + d * t + u * h for t, h in ((.80, .125), (long * .60, .092), (long * .88, .062))], [(.045, .02), (.036, .02), (.014, .012)], u, GLOW, n=4)      # a groove of light along its back
    # the mask of a duelist, dark round the eye and swept back to a point
    W.eye(f, sys.modules[__name__], PLUM, INK, PIT, -14, 1.14)
    W.path(f, ((.50, -.16, .20), (.60, .14, .27), (.60, .50, .38)), (1, -.1, .1), .17, .05, (PLUM,), slim=(1, .60))
    K.brow(f, MINT, ((.05, -.68, .36), (.26, -.60, .44), (.54, -.28, .58), (.70, .10, .74)), .12, .08)
    for x, long, rise, w in ((0, 2.5, .72, .32), (.24, 2.0, .42, .29), (.36, 1.40, .08, .24)):       # the plume of a hat, swept back
        W.plume(f, A((x, .05 + x * .4, .44 - x * .4)), (x * .9, 1, rise), long, w, (PLUM, VIOLET, LILAC, PEARL), up=(x, -.4, 1), bend=.22)


def body(b, clay):
    # slim and upright: the breast a violet mail, below the belt white, the back emerald
    mail, white = (VIOLET, VIOLET, EMERALD, EMERALD, EMERALD, EMERALD), (PEARL, PEARL, EMERALD, EMERALD, EMERALD, FOREST)
    W.trunk(clay, ((1.38, 2.94, .48, .42, .28, 132, white), (1.08, 3.40, .72, .62, .32, 125, white), (.74, 3.92, .94, .84, .34, 120, white), (.42, 4.48, 1.08, 1.00, .34, 117, mail), (.12, 5.06, 1.14, 1.08, .34, 113, mail),
                   (-.12, 5.64, 1.02, .98, .32, 110, mail), (-.30, 6.18, .78, .76, .30, 108, mail)), mail)
    clay.tube("Body", [(0, -.28, 6.02), (0, -.44, 6.50), (0, -.54, 6.98)], [(.72, .70), (.60, .58), (.52, .50)], (0, -1, .3), EMERALD)
    W.breast(clay, ((3.42, 2, .46), (3.92, 3, .48)), .86, ((PEARL, PEARL),), y0=.2)
    W.breast(clay, ((5.00, 3, .58), (5.48, 4, .52), (5.96, 3, .50)), .84, ((VIOLET, LILAC),), y0=-.1)
    for y, z, rx, rz, way, count, step, long in ((.92, 3.62, .82, .72, (0, .56, -.83), 4, 46, 1.15), (.42, 4.52, 1.08, 1.00, (0, .48, -.88), 5, 42, 1.25), (-.02, 5.44, 1.08, 1.02, (0, .38, -.92), 4, 44, 1.20)):
        W.row(clay, "Body", (0, y, z), rx, rz, W.half(count, step), long, (EMERALD, MINT), way)
    for s in (1, -1):                                       # legs drawn up: a thigh that grows out of the belly, a shank, a foot ("legs are floating", the owner, 30 December)
        hip, knee, heel, foot = A((.40 * s, .62, 3.72)), A((.50 * s, -.10, 3.12)), A((.52 * s, .22, 2.62)), A((.52 * s, -.16, 2.14))
        W.thigh(clay, "Body", s, hip, knee, (.40, .32), ((255, 0, 160), (235, 0, 150), (190, 0, 120)))              # a colour that nothing else has: _bare_birds1.py paints it
        W.shank(clay, "Body", s, (knee * .82 + heel * .18 + (0, .03, 0), heel, foot), .125, GOLD)
        W.foot(clay, "Body", foot + (0, -.02, -.20), GOLD, INK, (24, 0, 0), long=.72, w=.11, high=.22)


def tail(clay):
    W.fan(clay, lambda H: H.fan((0, 1.30, 2.95), (0, .62, -1), 2.6, 7, W.ONE, 92, (0, -1, -.5), W.ONE), (FOREST, EMERALD, MINT, PEARL), (PLUM, VIOLET))
    for x, long in ((.8, .84), (0, 1.0)):                   # three plumes of light, small violet blades on both sides of each
        c = F.curve([(x * .2, 1.45, 2.8), (x * .7, 2.35, 1.5), (x * 1.3, 2.75, .1), (x * 1.6, 2.15, -1.2 * long), (x * 1.75, 2.55, -2.5 * long)], 9)
        W.streamer(clay, "TailGlow", [c[i] for i in (0, 2, 4, 5, 6, 7, 8, 9)], .25, GLOW, (.1, -1, 0), leaf=1.7, twin=x > 0)
        for i in (2, 3, 4, 5):
            for k in (1, -1):
                d = X.unit(X.unit(c[i + 1] - c[i]) * .8 + A((k, 0, .1)))
                W.quill(clay, "Tail", c[i] - d * .06, c[i] + d * (.86 - .05 * i), (.1, -1, 0), .17, (PLUM, VIOLET, LILAC), .06, twin=x > 0)


def blades():
    """the eight blades of a wing: [(root, way, length)] from the topmost one down, as the carved wing has them"""
    got, longs = [], (4.45, 5.4, 5.9, 5.5, 4.8, 4.0, 3.2, 2.4)
    for i in range(8):
        q = i / 7
        a = math.radians(76 - 138 * q)
        got.append((WRIST * (1 - q) + ELBOW * q * .8 + ROOT * q * .2 + A((0, .05 * (i % 2), 0)), X.unit((math.cos(a), .30 + .20 * q, math.sin(a))), longs[i]))
    return got


def wings(clay):
    n = X.unit((.26, -1, .10))                              # the side that looks forward
    for i, (o, d, long) in enumerate(blades()):
        W.quill(clay, "WingL", o - d * .1, o + d * long, n, .47, (FOREST, EMERALD, MINT, PEARL), .085, shape=(.34, .82, 1, .84, .05), at=(.22, .56, .84), twin=True)
        q = i / 7
        if i < 7:                                           # a dagger over its root on both sides
            a = math.radians(68 - 124 * i / 6)
            e = X.unit((math.cos(a), .30 + .20 * q, math.sin(a)))
            for side in (1, -1):
                p = o + n * .15 * side
                W.quill(clay, "WingL", p - e * .1, p + e * (2.3, 2.7, 2.8, 2.6, 2.3, 2.0, 1.6)[i], n * side, .38, (PLUM, VIOLET, LILAC), .08, shape=(.40, .84, 1, .78, .08), twin=True)
    clay.tube("WingL", [ROOT - (.24, 0, .06), ROOT * .5 + ELBOW * .5, ELBOW, ELBOW * .4 + WRIST * .6, WRIST + (.05, -.02, .18)], [(.34, .32), (.36, .34), (.32, .32), (.28, .30), (.18, .20)], (0, 1, 0), EMERALD, twin=True)
    for i in range(4):                                      # broad scales over the shoulder
        p = ROOT * (1 - i / 3) + WRIST * (i / 3)
        d = X.unit((.85, .35, .10 - .35 * (1 - i / 3)))
        W.quill(clay, "WingL", p + (-.16, -.34 - .02 * i, .02), p + (-.16, -.30 - .02 * i, .02) + d * 1.05, (0, -1, .1), .38, (EMERALD, MINT), .08, twin=True)


def sculpt(b, clay):
    head(b, clay)
    body(b, clay)
    tail(clay)
    wings(clay)


def gear(b, clay):
    f = b.head
    put = lambda n, *s: b.put(n, *s, studs=False)                                                              # noqa: E731
    d_, m_, l_ = X.tones("gold")
    gold = lambda c, n: F.mix(m_, l_, np.clip(n[:, 2], 0, 1)) - np.clip(-n[:, 2:], 0, 1) * 60                  # noqa: E731
    K.spark(b, f.at(EYES), f.R @ LOOK, .040)
    W.lit(b, f, sys.modules[__name__], LIGHT)
    # the guard of the rapier: a cup and four bows swept back to the cheeks
    a, z, d, u = rapier(f)
    r = A((1.0, 0, 0))
    put("Head", X.rings(*X.turned(a, d, [(.26, .17), (.36, .44), (.46, .48), (.58, .38), (.70, .19)], [m_, l_, m_, d_], 10)))
    for s in (1, -1):
        for g, lift in ((.52, -.42), (.30, -.78)):
            c = [a + d * .48 + r * s * .62 * g + u * lift * .5, a + d * .14 + r * s * (.30 + g) + u * lift, a - d * .34 + r * s * (.42 + g) + u * lift, a - d * .70 + r * s * (.30 + g) + u * lift * .7]
            b.solid("Head", [F.loft(F.curve(c, 5), [.075, .085, .085, .08, .07, .05], 5, u)], gold)
    set_, gem = X.jewel(f.at((0, -.60, .50)), f.R @ A((0, -.6, .8)), .17, LIGHT, "gold", 5)
    put("Head", set_)
    put("HeadGlow", gem)
    # the belt of a swordsman with a stone
    plum = ((44, 20, 84), (92, 36, 160), (170, 110, 230))
    put("Body", W.band(*BELT, .36, plum, "gold", .09))
    c, rx, ry, lean = BELT
    o = A(c) + K.turn((lean, 0, 0)) @ A((0, -ry - .13, 0))
    set_, gem = X.jewel(o, K.turn((lean, 0, 0)) @ A((0, -1.0, 0)), .29, LIGHT, "gold", 8)
    put("Body", set_)
    put("BodyGlow", gem)
    # the wings: a golden edge on every blade, a clasp with a flower stone and a thorn at the wrist
    n = X.unit((.26, -1, .10))
    for s, tag in ((1, "L"), (-1, "R")):
        k = A((s, 1, 1))
        for p, e, long in blades():
            x = X.unit(np.cross(n, e))
            line = [p + e * long * t + x * .47 * w for t, w in ((.16, .80), (.55, 1.0), (.84, .84), (1.0, .06))]
            put("Wing" + tag, X.rings([[(q + v * g) * k for v, g in ((x, .05), (n, .075), (x, -.04), (n, -.075))] for q in line], [m_, l_, l_]))
        for side in (1, -1):
            set_, gem = X.jewel((WRIST + n * (.40 if side > 0 else -.36)) * k, n * side * k, .24, LIGHT, "gold", 5)
            put("Wing" + tag, set_)
            put("Wing" + tag + "Glow", gem)
        b.solid("Wing" + tag, [F.horn([(WRIST + q) * k for q in ((0, -.05, .1), (-.12, -.30, .62), (.10, -.62, 1.0))], .17, 6, 4, up=(1, 0, 0), full=.5)], gold)


if __name__ == "__main__":
    K.main(sys.modules[__name__])
