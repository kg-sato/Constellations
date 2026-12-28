"""EarthdiverBeaver in the MIX look: a tree of blossom blocks, the island chained to its girth, leather cuffs with a green stone on square legs"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "round", .9, 1.05
TILT = {"Head": 6, "Jaw": 26}
SIZE = {"Tree": 1.3}
A = np.array
GREEN, HIDE = (96, 236, 120), ((66, 34, 58), (122, 62, 100), (186, 120, 160))


def before(b):
    p = b.pet.parts["Tree"]                                 # its crown becomes cubes like the clouds of this world
    for g in X.groups_of(p.faces):
        if len(g) > 90:
            for i in g:
                p.uvs[i] = True
    for tag in ("FL", "FR", "HL", "HR"):
        X.drop(b, "Shin" + tag, lambda mid, col: mid[2] > .55 and col[0] > 170 and col[2] < 150)
    X.drop(b, "Tail", lambda mid, col: col[0] > 170 and col[2] < 130)
    X.drop(b, "Body", lambda mid, col: mid[2] < 4.0 and mid[0] < -1.2 and (col[1] > col[0] or col[2] > 100 and col[0] > 200))        # the vine sank into the cubes


def dress(b, M):
    for q in b.pet.parts["LegFR"].verts:                    # else a face of it lies in one plane with its shin
        q.x, q.y, q.z = q.x - .017, q.y + .013, q.z + .015
    for tag, z in (("FL", 1.02), ("FR", 1.02), ("HL", 1.0), ("HR", 1.0)):
        lo, hi = M["Shin" + tag].box(z - .12, z + .16)
        b.put("Shin" + tag, X.cuff((lo[0], lo[1], z - .20), (hi[0], hi[1], z + .22), HIDE, "gold", .09, .06, buckle=False, rivets=False), studs=False)
        for q in X.jewel(((lo[0] + hi[0]) / 2, lo[1] - .12, z + .01), (0, -1, 0), .19, GREEN, "gold", 8) if tag[0] == "F" else ():
            b.put("Shin" + tag, q, studs=False)
    for s in (1, -1):                                       # the chains that hold the island
        for y0, y1 in ((-1.55, -.66), (.35, -.58)):
            top, low = A((2.02 * s, y0, 5.02)), M["Body"].face((0, y1, 3.55), (s, 0, 0)) + (.16 * s, 0, 0)
            b.put("Body", X.chain([top, top * .5 + low * .5 + (.10 * s, 0, -.16), low], .42, .28, .058, "iron", (s, 0, 0)), studs=False)
            b.put("Body", X.stud(top + (-.04 * s, 0, .06), (s, -.2, 0), .17, "iron", 8), studs=False)
    B = M["Head"]                                           # three marks of white clay over its brow, on the top and down the front
    lo, hi = B.box(-99, 99)

    def top(x, y):
        """how high the cubes of its head are at a place; far below where there are none"""
        at = B.back((x, y, 0))
        p = B.face(at, B.R[:, 2])
        return -99 if np.allclose(p, at) else B.into(p)[2]
    for x, long in ((0, 1.05), (.50, .80), (-.50, .80)):
        ys = np.arange(lo[1], lo[1] + .7 * (hi[1] - lo[1]), B.h * .5)
        z = max(top(x, y) for y in ys)                   # the brow is the highest step
        y = next(y for y in ys if top(x, y) > z - B.h * .5)
        b.put("Head", X.seat(X.beam((x, y - .02, z + .01), (x * 1.25, y + long, z + .01), (0, 0, 1), (1, 0, 0), .07, .24, (255, 240, 208)), B), studs=False)
        b.put("Head", X.seat(X.beam((x, y - .01, z + .05), (x * .96, y - .01, z - .30), (0, -1, 0), (1, 0, 0), .07, .24, (255, 240, 208)), B), studs=False)
