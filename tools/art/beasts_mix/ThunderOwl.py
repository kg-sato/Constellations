"""ThunderOwl in the MIX look: a chain of office of cast round links with a charged stone, bolted to its shoulders, gold bands round the thighs, a stone between the brows"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "round", 1.0, 1.0
A = np.array
LIGHT = (255, 220, 74)


def before(b):
    X.drop(b, "Body", lambda mid, col: col[0] - col[2] > 118 and mid[1] < -.4 and mid[2] > 2.9)
    X.drop(b, "BodyGlow", lambda mid, col: True)


def dress(b, M):
    way = A([(-1.16, -.74, 4.86), (-.90, -1.30, 4.44), (-.46, -1.60, 4.10), (0, -1.72, 3.96), (.46, -1.60, 4.10), (.90, -1.30, 4.44), (1.16, -.74, 4.86)])
    way[1:-1] += (0, .20, 0)                                # it lies on the breast
    b.put("Body", X.chain(way, .46, .32, .065, "gold"), studs=False)
    for s in (1, -1):
        b.put("Body", X.stud((1.16 * s, -.78, 4.86), (.6 * s, -1, .3), .22, "gold", 8), studs=False)
    o = A((0, -1.60, 3.60))
    b.put("Body", X.link(o + (0, .06, .34), (0, 0, 1), (1, 0, 0), .30, .24, .05, "gold"), X.plate(o + (0, .05, .28), (0, -1, 0), (0, 0, -1), .36, .72, "gold", .08, .34, ridge=False), studs=False)
    for part, at, out, r, n, long in (("Body", o + (0, -.06, -.04), (0, -1, 0), .20, 8, 1.15), ("Head", b.heads[0].at((0, -.70, .30)), (0, -1, .35), .16, 6, 1.5)):
        set_, stone = X.jewel(at, out, r, LIGHT, "gold", n, long=long)
        b.put(part, set_, studs=False)
        b.put(part + "Glow", stone, studs=False)
    for tag in "LR":
        lo, hi = M["Leg" + tag].box(1.36, 1.62)
        b.put("Leg" + tag, X.cuff((lo[0], lo[1], 1.36), (hi[0], hi[1], 1.66), "night", "gold", .09, .05, stitches=False), studs=False)
