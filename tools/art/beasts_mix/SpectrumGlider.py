"""SpectrumGlider in the MIX look: whip tails of square links with rings of light, silver collars on the neck; the bones of its wings stay smooth"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.1
TILT = {"Head": 10, "Jaw": 34}
A = np.array
VIOLET, LILAC, INDIGO = (126, 88, 236), (184, 160, 255), (74, 48, 176)
NIGHT, SILVER = ((38, 26, 104), (74, 48, 176), (150, 120, 240)), ((112, 100, 186), (200, 192, 244), (255, 252, 255))
PATH = F.curve([(.12, 2.15, 2.72), (.42, 3.05, 2.05), (1.00, 4.00, 1.25), (1.70, 5.00, .72), (2.30, 6.05, .82), (2.40, 6.95, 1.50), (2.05, 7.50, 2.35)], 28)       # as in the builder
THICK = np.linspace(.34, .07, 29)


def before(b):
    parts = b.pet.parts
    for tag in "LR":
        p = parts["Wing" + tag]
        p.uvs = [False] * len(p.uvs)                        # thin and slanted: as cubes the bones were a row of crumbs
        for n in ("Tail" + tag, "Tail" + tag + "2"):
            p = parts[n]
            keep = [i for i, u in enumerate(p.uvs) if not u]
            for k in ("faces", "cols", "uvs", "sign"):
                setattr(p, k, [getattr(p, k)[i] for i in keep])
    X.drop(b, "Neck", lambda mid, col: abs(mid[0]) < .1 and -2.72 < mid[1] < -2.05 and mid[2] > 5.4 and min(col) > 90)      # the old rings lay askew in the cubes


def dress(b, M):
    for s, tag in ((1, "L"), (-1, "R")):
        for i in range(28):
            p, q = PATH[i] * (s, 1, 1), PATH[i + 1] * (s, 1, 1)
            d = q - p
            t = X.unit(d)
            x = X.unit(A((1.0, 0, 0)) - t * t[0])
            y = np.cross(t, x)
            r = THICK[i] * (1 if s > 0 else .93)            # both tails start in one place: their faces may not share a plane
            ro = lambda a, k: [p + d * a + x * e * r * k + y * f * r * k for e, f in ((1, -1), (1, 1), (-1, 1), (-1, -1))]      # noqa: E731, B023
            m = F.mix(VIOLET, INDIGO, .6 * (i % 2))
            g = X.rings([ro(-.06, .80), ro(.10, 1.0), ro(.84, 1.0), ro(1.0, .80)], [X.lighter(m, .28), m, X.lighter(m, -.2)])
            g.c = [F.mix(c, LILAC, max(0, F.normal(f_)[2]) * .55) for f_, c in zip(g.q, g.c)]
            b.put("Tail" + tag + ("" if i < 14 else "2"), g, studs=False)
    N = M["Neck"]
    for z in (5.72, 6.28):
        lo, hi = N.box(z - .15, z + .40)
        b.put("Neck", X.cuff((lo[0], lo[1], z), (hi[0], hi[1], z + .24), NIGHT, SILVER, .10, .06, stitches=False, buckle=False), studs=False)
