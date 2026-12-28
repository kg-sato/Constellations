"""MoonRabbit in the MIX look: a harness of steel plates with rims of gold that lies on the square trunk, a belt with a buckle, a skirt and greaves of the same make"""
import math

import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "slit", 1.0, 1.18
SLIM = {"lock": .72, "tuft": .72}
STEEL = ((26, 36, 96), (58, 92, 204), (255, 212, 98))
LIGHT = (255, 224, 100)


def before(b):
    X.drop(b, "Body", lambda mid, col: mid[2] < 5.3 and not min(col) > 150)
    X.drop(b, "BodyGlow", lambda mid, col: True)
    for tag in "LR":
        X.drop(b, "Shin" + tag, lambda mid, col: mid[2] > .72)


def dress(b, M):
    from beasts import _moon
    B = M["Body"]
    ahead, down = (0, -1, 0), (0, 0, -1)
    y = min(B.face((x, 0, 4.4), ahead)[1] for x in (.2, .5, .8))
    for s in (1, -1):
        b.put("Body", X.plate((.50 * s, y - .02, 5.02), (.12 * s, -1, 0), down, .50, 1.16, STEEL, .10, .10, ridge=False), studs=False)
        b.put("Body", X.plate(B.face((0, -.05, 4.35), (s, 0, 0)) + (0, 0, .30), (s, 0, 0), down, .56, .90, STEEL, .09, .06, ridge=False), studs=False)
    q = min(B.face((0, 0, z), ahead)[1] for z in (3.45, 3.75))
    for i in range(3):
        b.put("Body", X.plate((0, q - .04 + .02 * i, 3.98 - .24 * i), (0, -1, .16), down, .62 - .06 * i, .34, STEEL, .08, .10, ridge=False, rivets=i == 0), studs=False)
    d, m, l = X.tones("gold")
    c = np.array((0, y - .16, 4.52))
    disc = lambda r, o: X.ring_of(10, c + (0, -o, 0), (1, 0, 0), (0, 0, 1), r)                                       # noqa: E731
    b.put("Body", X.rings([disc(.46, -.10), disc(.46, .05), disc(.42, .10), disc(.38, .08), disc(.36, .02)], [d, l, m, (26, 36, 96), (26, 36, 96)]), studs=False)
    b.solid("BodyGlow", [_moon.crescent(c + (0, -.08, 0), ahead, .22, .10, .07, 240, 35, 8)], LIGHT)
    lo, hi = B.box(2.95, 3.30)
    b.put("Body", X.cuff((lo[0], lo[1], 2.96), (hi[0], hi[1], 3.28), "leather", "gold", .10, .06, stitches=False), studs=False)
    for a, w, long in ((0, .30, .86), (40, .34, .82), (-40, .34, .82), (88, .38, .78), (-88, .38, .78), (140, .34, .78), (-140, .34, .78)):
        t = math.radians(a)
        o = np.array((math.sin(t), -math.cos(t), 0))
        b.put("Body", X.plate(np.array((0, .10, 3.02)) + o * (1.52, 1.66 if a == 40 else 1.30, 0), o + (0, 0, .24), (o[0] * .24, o[1] * .24, -1), w, long, STEEL, .08, .16, ridge=False, rivets=False), studs=False)
    for s, tag in ((1, "L"), (-1, "R")):
        G_ = M["Shin" + tag]
        lo, hi = G_.box(1.2, 1.7)
        x = (lo[0] + hi[0]) / 2
        f = min(G_.face((x, 0, z), ahead)[1] for z in (1.2, 1.5, 1.75))
        b.put("Shin" + tag, X.plate((x, f - .02, 1.94), ahead, down, .36, .92, STEEL, .09, .14, ridge=False), X.stud((x, f - .10, 1.92), (0, -1, .2), .17, "gold", 8), studs=False)
