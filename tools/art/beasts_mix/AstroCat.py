"""AstroCat in the MIX look: plates of white metal that overlap over each shoulder, night cuffs with a cut star stone, eyes that can look"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.15
WHITE, NIGHT = ((126, 120, 190), (222, 222, 246), (255, 255, 255)), ((20, 14, 54), (62, 46, 140), (150, 110, 232))
CYAN = (90, 240, 255)


def before(b):
    h = b.pet.parts["Head"]                                 # the dark round the old slits lay wider than the new eyes
    h.cols = [(44, 34, 108) if u and tuple(c) == (8, 6, 26) else c for c, u in zip(h.cols, h.uvs)]
    f = b.heads[0]
    way, at = X.unit(F.turn((f.tilt, 0, 0)) @ np.array((.46, -.86, .18))), f.at((.42, -.72, .25))
    for s, tag in ((1, "L"), (-1, "R")):                    # the plate of its eye is closed: here is how one looks into it
        b.pet.parts["Lid" + tag].way = way * (s, 1, 1), at * (s, 1, 1)
        X.drop(b, "HeadGlow", lambda mid, col: np.linalg.norm(mid - at * (s, 1, 1)) < .45)
        X.drop(b, "LegF" + tag, lambda mid, col: mid[2] > 2.2 and abs(mid[0]) > 1.05 and mid[1] < -.6)

    for s, tag in ((1, "FL"), (-1, "FR")):                  # the stone of the old shoulder piece
        X.drop(b, "Star" + tag, lambda mid, col: np.linalg.norm(mid - (1.55 * s, -1.42, 2.98)) < .30)                # noqa: B023
    star = lambda col: min(col) > 235 or col[1] > 200                                                                # noqa: E731
    for n in ("Body", "BodyGlow", "LegFL", "LegFR", "LegHL", "LegHR", "StarFL", "StarFR", "StarHL", "StarHR"):      # the stars stand clear of the cubes, which would cut them
        for s in (1, -1):
            X.shift(b, n, lambda mid, col: star(col) and mid[0] * s > .32, (.13 * s, 0, 0))                          # noqa: B023
        X.shift(b, n, lambda mid, col: star(col) and abs(mid[0]) < .32, (0, 0, .04))
    for n in ("Body", "LegFL", "LegFR", "LegHL", "LegHR", "ShinFL", "ShinFR", "ShinHL", "ShinHR"):
        p = b.pet.parts[n]                                  # its nebula is painted on the cubes, not laid on them
        p.sign = [False] * len(p.faces)


def dress(b, M):
    for s, tag in ((1, "FL"), (-1, "FR")):
        lo, hi = M["Leg" + tag].box(2.2, 3.1, lambda q: abs(q[:, 1] + 1.40) < .45)
        p = np.array((hi[0] if s > 0 else lo[0], -1.40, 2.60))
        b.put("Leg" + tag, X.lames(p + (.03 * s, 0, .62), (s, 0, .16), (0, .10, -1), .58, .62, 3, WHITE, .09), studs=False)
    for tag, k, h, toe, z in (("FL", (1.08, -1.86, 1.42), (1.10, -2.78, .78), -2.92, 1.05), ("FR", (-1.10, -.66, 1.56), (-1.10, -1.06, .70), -1.12, 1.05),
                              ("HL", (1.08, .74, 1.68), (1.04, 1.98, 1.04), 1.96, 1.02), ("HR", (-1.08, 1.10, 1.62), (-1.04, 2.46, 1.12), 2.48, 1.05)):
        line = [np.array(q, float) for q in (k, h, (h[0], toe, .20))]
        for p, q, w, c in ((line[0], line[1], .25, (58, 44, 138)), (line[1], line[2], .22, (30, 22, 78))):       # a bone from the knee to the paw: the slanted shins are thin, their cubes may leave a gap
            t = X.unit(q - p)
            x = np.array((1.0, 0, 0))
            y = np.cross(t, x)
            b.put("Shin" + tag, X.rings([X.square(e, x, y, w, w, .08) for e in (p - t * .12, q + t * .12)], [c]), studs=False)
        B = M["Shin" + tag]
        lo, hi = B.box(0, 9)
        if hi[2] > z + .2:
            lo, hi = B.box(z - .12, z + .12)
        else:
            z = h[2] - .06
            lo, hi = line[1] - (.30, .34, 0), line[1] + (.30, .34, 0)
        b.put("Shin" + tag, X.cuff((lo[0], lo[1], z - .15), (hi[0], hi[1], z + .15), NIGHT, WHITE, .08, .05, stitches=False, buckle=False), studs=False)
        if tag[0] == "F":
            b.put("Shin" + tag, *X.jewel(((lo[0] + hi[0]) / 2, lo[1] - .10, z), (0, -1, 0), .13, CYAN, WHITE, 8, long=1.25), studs=False)
