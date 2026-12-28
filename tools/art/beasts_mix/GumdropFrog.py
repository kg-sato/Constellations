"""GumdropFrog in the MIX look: a toad's eyes with a flat pupil, bracers with a sugar stone, bronze plates on its shoulders"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "wide", .8, 1.1
TILT = {"Head": 4, "Jaw": 21}
SIZE = {"LegFL": .93, "LegFR": .93, "LegHL": .91, "LegHR": .93}      # so close to body, shins and jaw no shift alone keeps their planes apart
A = np.array
SUGAR = (255, 112, 190)


def before(b):
    X.drop(b, "JawFace", lambda mid, col: abs(mid[0]) > .7 and mid[1] < -2.55)      # the tusks: the step kept only one
    p = b.pet.parts["Jaw"]                                  # the pale throat ran up over its lip
    p.cols = [(60, 206, 146) if u and c[0] > 200 and c[1] > 180 else c for c, u in zip(p.cols, p.uvs)]


def dress(b, M):
    J = M["Jaw"]
    for s in (1, -1):
        p = J.face((.86 * s, -2.55, 2.4), J.R[:, 2])
        b.put("JawFace", X.tooth([p - (0, 0, .14), p + (.10 * s, -.12, .22), p + (.04 * s, -.08, .66)], .17, (255, 250, 236), up=(0, 1, 0)), studs=False)
    for s, tag in ((1, "FL"), (-1, "FR")):
        B = M["Shin" + tag]
        lo, hi = B.box(.78, 1.16)
        b.put("Shin" + tag, X.cuff((lo[0], lo[1], .78), (hi[0], hi[1], 1.16), "leather", "gold", .09, .06, buckle=False), studs=False)
        set_, stone = X.jewel(((lo[0] + hi[0]) / 2, lo[1] - .11, .97), (0, -1, 0), .18, SUGAR, "gold", 6, long=1.1)
        b.put("Shin" + tag, set_, stone, studs=False)
        B = M["Leg" + tag]
        lo, hi = B.box(1.6, 2.6)
        p = max((B.face((9 * s, (lo[1] + hi[1]) / 2 + d, z), (s, 0, 0)) for d in (-.3, 0, .3) for z in (1.75, 2.0, 2.3, 2.6)), key=lambda q: q[0] * s if abs(q[0]) < 8 else 0)      # a ray that meets nothing comes back as it was
        b.put("Leg" + tag, X.lames(A((p[0] + .05 * s, (lo[1] + hi[1]) / 2, 2.72)), (s, 0, .1), (0, 0, -1), .44, .56, 2, "bronze", .09), studs=False)
