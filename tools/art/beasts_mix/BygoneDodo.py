"""BygoneDodo in the MIX look: a breast of broad worn feathers in rows, a brass band with a maker's plate on the leg by which it was once kept"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "slit", 1.0, 1.1
LEAN = 3
TILT = {"Head": 9, "Jaw": 33}
A = np.array
PLUME = ((134, 156, 200), (206, 220, 242), (250, 244, 230))


def before(b):
    p = b.pet.parts["Body"]                                 # the crumpled small feathers of the breast; the ribs over them are longer
    v, out = A([tuple(q) for q in p.verts]), set()
    for g in X.groups_of(p.faces):
        w = v[sorted({j for i in g for j in p.faces[i]})]
        m = (w.min(0) + w.max(0)) / 2
        if not p.uvs[g[0]] and m[1] < -.80 and np.ptp(w, 0).max() < 1.6 and 2.95 < m[2] < 5.9 and not (m[2] > 5.4 and abs(m[0]) < .5 and m[1] > -1.7) and np.mean([p.cols[i][0] for i in g]) > 170:
            out |= set(g)
    ok = [i for i in range(len(p.faces)) if i not in out]
    p.faces, p.cols, p.uvs, p.sign = [p.faces[i] for i in ok], [p.cols[i] for i in ok], [p.uvs[i] for i in ok], [False] * len(ok)
    X.drop(b, "ShinL", lambda m, c: .62 < m[2] < 1.05 and m[1] < .75 and c[0] > 1.35 * c[2])


def dress(b, M):
    B = M["Body"]
    rows = ((3.36, 4, .56), (3.80, 5, .54), (4.24, 6, .52), (4.68, 5, .52), (5.10, 4, .50), (5.48, 3, .48))
    for z, count, gap in rows:
        for x in (np.arange(count) - (count - 1) / 2) * gap:
            way = X.unit((x * .42, -1, 0))
            y = min(B.face((x + dx, 0, z - dz), (0, -1, 0))[1] for dx in (-.12, .12) for dz in (.05, .35, .6))
            y = max(y, B.face((x, 0, z - .1), (0, -1, 0))[1] - .5)
            b.put("Body", X.scale((x, y - .06, z + .06), way + A((0, 0, .20)), (0, 0, -1), .82, gap * .55, PLUME, .08), studs=False)
    lo, hi = M["ShinL"].box(.80, 1.12)
    b.put("ShinL", X.cuff((lo[0], lo[1], .78), (hi[0], hi[1], 1.16), "bronze", "gold", .10, .06, stitches=False, buckle=False), studs=False)
    b.put("ShinL", X.plate(((lo[0] + hi[0]) / 2, lo[1] - .13, 1.12), (0, -1, 0), (0, 0, -1), .24, .46, "gold", .07, .18), studs=False)
