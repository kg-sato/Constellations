"""RadarBat in the MIX look: a resonator of cut light on chains before the ruff, iron rings with a lock on both feet, rings in the rim of one dish"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.12
SLIM = {"lock": .66}
SIZE = {"WingL": 1.17, "WingR": 1.17, "LegL": .53, "LegR": .53}
CYAN = (60, 230, 255)


def foot(s):
    """middle and direction of the shank over the foot, as the builder has them"""
    hip = np.array((.56 * s, .42 - .14 * s, 2.30))
    heel, toe = hip + (.26 * s, .02, -1.28), hip + (.30 * s, -.30, -2.25)
    return heel * .42 + toe * .58, toe - heel


def before(b):
    h = b.pet.parts["Head"]                                 # the dark round the old slits lay wider than the new eyes
    h.cols = [(72, 52, 156) if u and tuple(c) == (24, 14, 62) else c for c, u in zip(h.cols, h.uvs)]
    f = b.heads[0]
    way, at = X.unit(F.turn((f.tilt, 0, 0)) @ np.array((.46, -.86, .16))), f.at((.44, -.68, .22))
    for s, tag in ((1, "L"), (-1, "R")):                    # the plate of its eye is closed: here is how one looks into it
        b.pet.parts["Lid" + tag].way = way * (s, 1, 1), at * (s, 1, 1)
        X.drop(b, "HeadGlow", lambda mid, col: np.linalg.norm(mid - at * (s, 1, 1)) < .40)
        c = foot(s)[0]
        X.drop(b, "Leg" + tag, lambda mid, col: abs(mid[2] - c[2]) < .16 and min(col) > 60 and np.linalg.norm(mid - c) < .5)


def dress(b, M):
    for s, tag in ((1, "L"), (-1, "R")):
        c, way = foot(s)
        b.put("Leg" + tag, X.shackle(c, way, .27, .36, "iron", (.35 * s, -1, 0)), studs=False)
    B = M["Body"]
    p = B.face((0, 0, 3.52), (0, -1, 0)) + (0, -.30, 0)
    set_, stone = X.jewel(p, (0, -1, .12), .30, CYAN, "silver", 8, long=1.25)
    b.put("Body", set_, stone, studs=False)
    for s in (1, -1):
        b.put("Body", X.chain([p + (.36 * s, .02, .10), p + (.70 * s, .06, .34), p + (.98 * s, .34, .72)], .30, .20, .042, "silver"), studs=False)
    f = b.heads[0]
    for k, q in enumerate(((1.62, .10, 1.10), (1.66, .06, 1.42))):
        b.put("EarL", X.link(f.at(q), (1, 0, .1), (0, -1, 0), .30, .30, .042, "silver"), studs=False)
