"""NectarHummingbird in the MIX look: a duelist in a mail of cut amethyst, scale over scale, white scales below it, a swordsman's belt with a stone on a square waist"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "round", .85, 1.05
TILT, BARE, SIZE = {"Head": 6}, ("Head",), {"Head": .5, "Body": .72}
A = np.array
LIGHT = (212, 122, 255)
STONE, PEARL = ((92, 32, 158), (156, 70, 240), (236, 170, 255)), ((140, 168, 184), (214, 236, 236), (255, 255, 255))
LEAF = ((6, 84, 88), (24, 176, 130), (130, 246, 200))


def before(b):
    X.drop(b, "Body", lambda mid, col: mid[2] > 3.3 and not (col[0] > 180 and col[2] < 140 and mid[2] < 3.5) and (abs(mid[0]) < 1.1 or mid[1] < .2) and not (col[1] > 120 and col[0] < 150 and mid[1] > .6))
    X.drop(b, "BodyGlow", lambda mid, col: True)
    p = b.pet.parts["Body"]
    p.sign = [False] * len(p.faces)                         # the white of its breast is painted on the cubes, not laid over them


def dress(b, M):
    B = M["Body"]
    for z, count, gap, long, metal in ((3.62, 3, .42, .62, PEARL), (3.98, 4, .42, .62, PEARL), (4.98, 4, .46, .60, STONE), (5.30, 5, .43, .60, STONE), (5.61, 4, .44, .58, STONE), (5.91, 3, .44, .56, STONE), (6.18, 2, .42, .52, STONE)):
        for x in (np.arange(count) - (count - 1) / 2) * gap:
            y = min(B.face((x + dx, 0, z - dz), (0, -1, 0))[1] for dx in (-.1, .1) for dz in (.05, .3, .45))
            b.put("Body", X.scale((x, y - .05, z + .06), X.unit((x * .5, -1, 0)) + (0, 0, .16), (0, 0, -1), long, gap * .54, metal, .07), studs=False)
    lo, hi = B.box(4.12 - B.c[2], 4.52 - B.c[2])            # the grid begins at the creature's lowest point
    b.put("Body", X.cuff((lo[0], lo[1], 4.12), (hi[0], hi[1], 4.50), ((44, 20, 84), (92, 36, 160), (170, 110, 230)), "gold", .10, .065, buckle=False), studs=False)
    set_, stone = X.jewel(((lo[0] + hi[0]) / 2, lo[1] - .14, 4.31), (0, -1, 0), .30, LIGHT, "gold", 8)
    b.put("Body", set_, studs=False)
    b.put("BodyGlow", stone, studs=False)
    B = M["Head"]
    z = max(B.into(A([tuple(q) for q in b.pet.parts[n].verts]))[:, 2].max() for n in ("LidL", "LidR")) + .06
    def brow(x, z):
        """the front of its head at x: from the height z downwards, the first place where there is a cube"""
        while True:
            at = B.back((x, 0, z))
            p = B.face(at, -B.R[:, 1])
            if not np.allclose(p, at) or z < -99:
                return B.into(p)
            z -= .5 * B.h
    for s in (1, -1):                                       # two leaves of enamel over the brows, swept back
        for i, (x, long) in enumerate(((.62, .95), (.34, .80))):
            p = brow(x * s, z + .12)
            b.put("Head", X.seat(X.scale(p + (0, -.06, -.02 + .10 * i), (.25 * s, -.75, .7), (.75 * s, .55, .62), long, .20, LEAF, .09), B), studs=False)
