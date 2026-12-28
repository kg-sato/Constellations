"""SparkWolf in the MIX look: knee guards of silver over straps with a charged stone, bands on the hind legs, a silver ring in its torn ear, two raised scars over the left eye"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "slit", 1.0, 1.2
SLIM = {"lock": .84}
A = np.array
STEEL, SKY, SCAR = ((30, 44, 116), (66, 92, 190), (236, 244, 255)), (120, 206, 255), (178, 132, 226)


def before(b):
    for tag in ("ShinFL", "ShinFR"):
        X.drop(b, tag, lambda mid, col: mid[2] > .55)
    p = b.pet.parts["Head"]                                 # the painted scars: raised ones take their place
    p.cols = [(222, 236, 255) if abs(c[0] - 104) < 2 and abs(c[1] - 72) < 2 else c for c in p.cols]


def dress(b, M):
    for n, by in (("LegFL", (.012, .015, .010)), ("LegFR", (-.012, .015, .010))):      # a hair aside: some of its faces lay in one plane with those of its neighbour
        for v in b.pet.parts[n].verts:
            v.x, v.y, v.z = v.x + by[0], v.y + by[1], v.z + by[2]
    B, f = M["Head"], b.heads[0]
    nose = f.at((0, -1.46, 0))[1]
    X.drop(b, "Head", lambda mid, col: mid[1] < nose and abs(mid[0]) < .1)
    X.nose(b, B, "Head", (40, 46, 104))
    ring, mid, _ = max(B.eyes, key=lambda e: e[1][0])
    top, h = ring[:, 2].max(), B.h
    for dx, up, down in ((-.04, 2.0, .8), (.16, 2.3, .5)):
        z0, z1, x = top + up * h, top - down * h, mid[0] + dx + .09
        y = B.into(B.face(B.back((x, mid[1], top + .5 * h)), B.R @ A((0, -1.0, 0))))[1]
        b.put("Head", X.seat(X.beam((x + .06, y - .01, z0), (x - .06, y - .01, z1), (0, -1, 0), (1, 0, 0), .05, .09, SCAR), B), studs=False)
    for tag, s in (("ShinFL", 1), ("ShinFR", -1)):
        lo, hi = M[tag].box(.98, 1.30)
        x = (lo[0] + hi[0]) / 2
        b.put(tag, X.cuff((lo[0], lo[1], .98), (hi[0], hi[1], 1.32), "night", "silver", .08, .05, buckle=False), studs=False)
        b.put(tag, *X.jewel((x, lo[1] - .11, 1.15), (0, -1, 0), .15, SKY, "silver", 8), studs=False)
        y = min(M[tag].face((x + e, 0, z), (0, -1, 0))[1] for e in (-.15, 0, .15) for z in (1.45, 1.7))
        b.put(tag, X.plate((x, y - .03, 1.90), (0, -1, .15), (0, 0, -1), .30, .52, STEEL, .08, .10), studs=False)
    for tag in ("ShinHL", "ShinHR"):
        lo, hi = M[tag].box(.66, .90)
        b.put(tag, X.cuff((lo[0], lo[1], .66), (hi[0], hi[1], .90), "night", "silver", .07, .04, stitches=False, buckle=False), studs=False)
    e = f.at((-.60, .42, .92))
    b.put("EarR", X.link(e + (.0, -.02, -.24), (0, 0, 1), (.3, 1, 0), .34, .30, .05, "silver"), studs=False)
