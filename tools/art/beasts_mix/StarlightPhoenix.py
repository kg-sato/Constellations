"""StarlightPhoenix in the MIX look: a coat of flame feathers with gold rims from gold at the belly to wine at the back, a gold gorget, its star on a shield"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "round", 1.0, 1.15
TILT = {"Head": 6, "Jaw": 32}
A = np.array
# rim dark, field, edge: from the belly up to the throat, then the back
FLAMES = [((190, 100, 26), (255, 196, 74), (255, 240, 170)), ((196, 74, 40), (255, 146, 72), (255, 214, 120)), ((170, 24, 84), (252, 88, 118), (255, 176, 120)),
          ((140, 14, 96), (238, 54, 152), (255, 140, 170)), ((104, 10, 78), (186, 28, 120), (248, 96, 160))]
WINE = ((84, 8, 62), (150, 18, 96), (210, 50, 140))


def before(b):
    X.drop(b, "Body", lambda m, c: True)
    X.drop(b, "Neck", lambda m, c: True)
    for v in b.pet.parts["BodyGlow"].verts:                 # its star waits inside the breast, or a cube grows out to hold it
        v[1] += .75


def box(B, z0, z1):
    """Block.box() in the world: this creature flies, its lowest point is not at height 0"""
    lo, hi = B.box(z0 - B.c[2], z1 - B.c[2])
    return lo + B.c, hi + B.c


def dress(b, M):
    B = M["Body"]
    for i, (z, n, gap) in enumerate(((2.92, 3, .46), (3.30, 4, .48), (3.68, 5, .48), (4.06, 4, .50), (4.44, 3, .50))):       # breast, from below
        for x in (np.arange(n) - (n - 1) / 2) * gap:
            y = min(B.face((x + d, 0, z - e), (0, -1, 0))[1] for d in (-.1, .1) for e in (.05, .3, .5))
            b.put("Body", X.scale((x, y - .05 - .008 * i, z + .10), (x * .5, -1, .16), (0, 0, -1), .66, gap * .54, FLAMES[min(i, 3)], .07), studs=False)
    for i, (z, n, gap) in enumerate(((3.72, 3, .54), (4.14, 3, .54), (4.56, 2, .54))):       # back
        for x in (np.arange(n) - (n - 1) / 2) * gap:
            y = [B.face((x + d, 0, z - e), (0, 1, 0))[1] for d in (-.1, .1) for e in (.05, .4)]
            y = min(max(y), min(y) + .34)
            b.put("Body", X.scale((x, y + .05, z + .10), (x * .3, 1, .35), (0, .2, -1), .66, gap * .54, FLAMES[4] if i % 2 else FLAMES[3], .07), studs=False)
    B = M["Neck"]
    for i, z in enumerate((5.50, 5.92)):              # throat and nape
        lo, hi = box(B, z - .36, z + .02)
        for way, n in (((0, -1, 0), 2), ((0, 1, 0), 2), ((1, 0, 0), 1), ((-1, 0, 0), 1)):
            w = A(way, float)
            side = np.cross((0, 0, 1.0), w)
            for k in (np.arange(n) - (n - 1) / 2) * .46:
                p = A(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, z)) + w * (abs(w @ (hi - lo)) / 2 + .04) + side * k
                b.put("Neck", X.scale(p, w + (0, 0, .18), (0, 0, -1), .58, .25 if n > 1 else .36, FLAMES[4 if w[1] > .5 else 3 if i else 2], .06), studs=False)
    lo, hi = box(B, 4.70, 5.10)                              # the gorget with three stones
    b.put("Neck", X.cuff((lo[0], lo[1], 4.70), (hi[0], hi[1], 5.10), WINE, "gold", .10, .07, stitches=False, buckle=False), studs=False)
    for x in (-.36, 0, .36):
        set_, stone = X.jewel(((lo[0] + hi[0]) / 2 + x, lo[1] - .13, 4.90), (0, -1, 0), .13 if x else .17, (120, 240, 255) if x == 0 else (255, 70, 150), "gold", 8)
        b.put("Neck", set_, stone, studs=False)
    z = 4.56                                                # the shield under its star
    y = min(M["Body"].face((x, 0, z - e), (0, -1, 0))[1] for x in (-.3, 0, .3) for e in (0, .3, .6)) - .16
    b.put("Body", X.plate((0, y, z), (0, -1, .12), (0, 0, -1), .50, .86, (WINE[0], (206, 28, 126), (255, 206, 90)), .09, .30, ridge=False), studs=False)
    old = np.mean(X.points(b, "BodyGlow", lambda m, c: True), 0)
    X.shift(b, "BodyGlow", lambda m, c: True, A((0, y - .16, z - .48)) - old)
    for v in b.pet.parts["Neck"].verts:                     # not in one plane with the body
        v.x, v.y, v.z = v.x + .013, v.y + .015, v.z + .011
