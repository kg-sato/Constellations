"""StaticHedgehog in the MIX look: a square iron shackle with its lock and a torn chain of round links, a second ring behind, a real nose, the yellow points of its quills whole again"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "slit", 1.0, 1.15
A = np.array
NIGHT, YELLOW = (58, 52, 88), (255, 214, 44)


def lock(at, r):
    x, z, o = np.eye(3)[0], np.eye(3)[2], A((0, -1.0, 0))
    d, m, l = X.tones("iron")
    return X.join(X.rings([X.square(at + o * h, x, z, r * k, r * 1.2 * k, .3 * r) for h, k in ((-.08, 1), (.10, 1), (.14, .80))], [m, l]),
                  X.rings([X.ring_of(6, at + o * h + z * .22 * r, x, z, .26 * r) for h in (.10, .155)], [d * .4]), X.rings([X.square(at + o * h - z * .28 * r, x, z, .11 * r, .36 * r, .03 * r) for h in (.10, .155)], [d * .4]))


def before(b):
    X.drop(b, "ShinFL", lambda mid, col: abs(col[0] - col[2]) < 60 and col[0] > 60 and (mid[2] > .55 or mid[0] > 1.8))      # the old ring and its chain
    for tag in ("FL", "FR", "HL", "HR"):                    # the painted band lies on the cubes, not one step above them: it met the shank in one plane
        q = b.pet.parts["Shin" + tag]
        q.sign = [False] * len(q.faces)
    p = b.pet.parts["Mane"]                                 # the bevels made the yellow points small: the last quarter of each quill is yellow again
    v = A([tuple(q) for q in p.verts])
    heart = A((0, .2, 1.6))
    for g in X.groups_of(p.faces):
        far = A([np.linalg.norm(v[list(p.faces[i])].mean(0) - heart) for i in g])
        for i, d in zip(g, far):
            if len(g) > 8 and (d - far.min()) / max(np.ptp(far), 1e-6) > .80:
                p.cols[i] = YELLOW


def dress(b, M):
    y = b.heads[0].at((0, -1.2, 0))[1]
    X.drop(b, "Head", lambda mid, col: mid[1] < y and abs(mid[0]) < .1)
    X.nose(b, M["Head"], "Head", NIGHT)
    lo, hi = M["ShinFL"].box(.72, 1.05)
    b.put("ShinFL", X.cuff((lo[0], lo[1], .74), (hi[0], hi[1], 1.10), "iron", "iron", .10, .06, buckle=False), lock(A(((lo[0] + hi[0]) / 2, lo[1] - .12, .92)), .22), studs=False)
    x, y = hi[0] + .14, (lo[1] + hi[1]) / 2
    b.put("ShinFL", X.chain([(x, y, .92), (x + .22, y, .62), (x + .30, y - .10, .28), (x + .34, y - .50, .10), (x + .14, y - 1.05, .10)], .34, .23, .05, "iron", (1, 0, 0)), studs=False)
    lo, hi = M["ShinHR"].box(.62, .90)
    b.put("ShinHR", X.cuff((lo[0], lo[1], .66), (hi[0], hi[1], .92), "iron", "iron", .09, .045, stitches=False, buckle=False), studs=False)
    x, y = lo[0] - .12, (lo[1] + hi[1]) / 2
    b.put("ShinHR", X.chain([(x, y, .80), (x - .16, y, .52), (x - .18, y + .04, .24)], .32, .22, .048, "iron", (1, 0, 0)), studs=False)
