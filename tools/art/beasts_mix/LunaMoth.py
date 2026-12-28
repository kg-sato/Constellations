"""LunaMoth in the MIX look: the jewel of a queen on a chain of gold over her ruff, a hind body of blocks that curls to the sting"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.10
SLIM = {"lock": .74}
PINK, MINT, PLUM, DEEP = (255, 120, 196), (140, 222, 152), (116, 52, 128), (44, 18, 58)


def before(b):
    old = lambda mid, col: abs(mid[0]) < .5 and mid[1] < -.75 and 4.2 < mid[2] < 5.4 and col[0] > 1.15 * col[2]          # noqa: E731
    X.drop(b, "Body", old)
    X.drop(b, "BodyGlow", lambda mid, col: True)
    X.drop(b, "Tail", lambda mid, col: True)


def dress(b, M):
    p = np.array((0, -1.06, 4.50))
    set_, stone = X.jewel(p, (0, -1, -.05), .24, PINK, "gold", 8, long=1.35)
    b.put("Body", set_, X.link(p + (0, 0, .46), (0, 0, 1), (0, -1, 0), .26, .26, .045, "gold"), studs=False)
    b.put("BodyGlow", stone, studs=False)
    for s in (1, -1):
        b.put("Body", X.chain([p + (.06 * s, 0, .56), p + (.46 * s, .06, .86), p + (.86 * s, .34, 1.22)], .30, .20, .042, "gold"), studs=False)
    line = F.curve([(0, .15, 4.45), (0, .55, 3.70), (0, .82, 2.80), (0, .62, 1.90), (0, .02, 1.36), (0, -.62, 1.42)], 9)       # the builder's line and widths
    w = [.52, .66, .72, .70, .64, .56, .46, .35, .24, .10]
    x = np.array((1.0, 0, 0))
    for i in range(9):
        t = X.unit(line[i + 1] - line[i])
        y = np.cross(t, x)
        ro = lambda q, r: X.square(q, x, y, r, r * .92, r * .42)                                                     # noqa: E731, B023
        long = np.linalg.norm(line[i + 1] - line[i])
        c = np.array((MINT, PLUM)[i % 2 == 0], float)
        if i < 8:
            a, z = line[i] - t * .04, line[i] + t * long * .86
            b.put("Tail", X.rings([ro(a, w[i] * .84), ro(a + t * .07, w[i]), ro(z - t * .07, w[i + 1] * 1.02), ro(z, w[i + 1] * .88)], [X.lighter(c, .22), c, X.lighter(c, .10)]), studs=False)
        b.put("Tail", X.rings([ro(line[i] - t * .02, w[i] * .72), ro(line[i + 1], max(w[i + 1] * .72, .10))], [DEEP]), studs=False)
