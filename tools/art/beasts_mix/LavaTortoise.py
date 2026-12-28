"""LavaTortoise in the MIX look: overlapping slabs of stone down its legs, two locked irons with torn chains from those who tried to hold a mountain"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "slit", .95, 1.15
TILT = {"Head": 4, "Jaw": 28}
A = np.array
STONE = ((52, 34, 42), (112, 78, 80), (190, 156, 148))
LEGS = (("FL", -1.50), ("FR", -1.40), ("HL", 1.62), ("HR", 1.72))


def before(b):
    for tag, _ in LEGS:
        X.drop(b, "Leg" + tag, lambda m, c: True)
        X.drop(b, "Shin" + tag, lambda m, c: m[2] > .62)


def dress(b, M):
    for tag, y in LEGS:
        s = 1 if tag[1] == "L" else -1
        x = max(abs(M["Leg" + tag].face((0, y + e, z), (s, 0, 0))[0]) for z in (2.2, 1.8, 1.45) for e in (-.3, .3))
        b.put("Leg" + tag, X.lames((s * (x + .05), y, 2.34), (s, 0, .10), (0, 0, -1), .66, .62, 2, STONE, .11), studs=False)
        lo, hi = M["Shin" + tag].box(.74, 1.04)
        if tag[0] == "F":
            b.put("Shin" + tag, X.cuff((lo[0], lo[1], .70), (hi[0], hi[1], 1.10), "iron", "iron", .10, .07, stitches=False, buckle=False), studs=False)
            f = A(((lo[0] + hi[0]) / 2, lo[1] - .10, .90))
            b.put("Shin" + tag, X.plate(f + (0, -.03, .20), (0, -1, 0), (0, 0, -1), .20, .42, "iron", .10, .0, ridge=False), X.stud(f + (0, -.13, -.02), (0, -1, 0), .07, ((10, 8, 14), (24, 18, 28), (40, 30, 44))), studs=False)
            p = A((hi[0] + .16 if s > 0 else lo[0] - .16, (lo[1] + hi[1]) / 2, .90))
            b.put("Shin" + tag, X.chain([p, p + (.16 * s, .04, -.30), p + (.22 * s, .22, -.62), p + (.28 * s, .66, -.80)][:4 if s > 0 else 3], .36, .24, .055, "iron", (1, 0, 0)), studs=False)
    for v in b.pet.parts["BodyGlow"].verts:                 # no face of it shares a plane with its neighbour
        v[2] -= .010
