"""BalloonPiglet in the MIX look: a stone set in blue steel between the eyes, leather cuffs with gold rims above the hooves, armour in front of the cubes"""
import numpy as np
from mathutils import Vector

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 1.0, 1.15
LEAN = 2
A = np.array
STEEL, LIGHT = ((22, 44, 112), (48, 102, 200), (140, 204, 255)), (124, 232, 255)
armour = lambda mid, col: (col[2] < 130 or col[0] < 150) and mid[2] > 1.2                                       # noqa: E731


def before(b):
    X.LEAN[0] = 0                                           # only the balloons and sails of the builder are lean, not the face and the gear
    for tag in ("FL", "FR", "HL", "HR"):                    # the old rings of gold
        X.drop(b, "Shin" + tag, lambda mid, col: col[2] < 110 and col[1] > 130)


def dress(b, M):
    parts = b.pet.parts
    mids = {t: np.ptp([tuple(q) for q in parts["Lid" + t].verts], 0) / 2 + np.min([tuple(q) for q in parts["Lid" + t].verts], 0) for t in "LR"}
    for i, q in enumerate(parts["HeadGlow"].verts):         # the line of light round the eye: its wall may not lie in the plane of the socket's
        m = mids["L" if q.x > 0 else "R"]
        parts["HeadGlow"].verts[i] = Vector(m + (A(tuple(q)) - m) * .97)
    for tag in ("FL", "FR", "HL", "HR"):
        s = 1 if tag[1] == "L" else -1
        S, L = M["Shin" + tag], M["Leg" + tag]
        lo, hi = S.box(.72, 1.05)
        b.put("Shin" + tag, X.cuff((lo[0], lo[1], .70), (hi[0], hi[1], 1.04), "leather", "gold", .08, .06, stitches=False, buckle=tag[0] == "F"), studs=False)
        v = A(X.points(b, "Leg" + tag, armour))
        if len(v):
            mid = (v.min(0) + v.max(0)) / 2
            p = max((L.face((9 * s, mid[1] + dy, mid[2] + dz), (s, 0, 0)) for dy in (-.3, 0, .3) for dz in (-.3, 0, .3)), key=lambda q: q[0] * s if abs(q[0]) < 8 else 0)      # a ray that meets nothing comes back as it was
            back = np.sort(v[:, 0] * s)[len(v) // 10]
            X.shift(b, "Leg" + tag, armour, (max(0, p[0] * s - back - .02) * s, 0, 0))
    B, f = M["Head"], b.heads[0]                             # the stone of the captain between the eyes
    z = np.mean([m[2] for _, m, _ in B.eyes]) + 2.2 * B.h
    p = B.face(B.back((0, B.eyes[0][1][1] - 4 * B.h, z)), -B.R[:, 1])
    out = X.unit(-B.R[:, 1] + .45 * B.R[:, 2])
    b.put("Head", X.plate(p + out * .06 + B.R[:, 2] * .34, out, -B.R[:, 2], .30, .62, STEEL, .09, .14, False), studs=False)
    set_, stone = X.jewel(p + out * .20 + B.R[:, 2] * .04, out, .17, LIGHT, "gold", 8, long=1.25)
    b.put("Head", set_, studs=False)
    b.put("HeadGlow", stone, studs=False)
