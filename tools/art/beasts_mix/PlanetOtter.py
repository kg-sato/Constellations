"""PlanetOtter in the MIX look: a planet of cut stone on a chain before its chest, bronze rings on the shins, plates that overlap down the thighs"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 1.0, 1.10
CYAN = (60, 230, 255)
SEA, SAND = ((14, 26, 74), (46, 78, 158), (120, 168, 232)), ((120, 92, 70), (214, 186, 130), (255, 240, 200))


def before(b):
    h = b.pet.parts["Head"]                                 # the dark round the old slits lay wider than the new eyes
    h.cols = [(24, 66, 132) if u and tuple(c) == (8, 18, 46) else c for c, u in zip(h.cols, h.uvs)]
    f = b.heads[0]
    way, at = X.unit(F.turn((f.tilt, 0, 0)) @ np.array((.46, -.86, .16))), f.at((.46, -.64, .18))
    for s, tag in ((1, "L"), (-1, "R")):                    # the plate of its eye is closed: here is how one looks into it
        b.pet.parts["Lid" + tag].way = way * (s, 1, 1), at * (s, 1, 1)
        X.drop(b, "HeadGlow", lambda mid, col: np.linalg.norm(mid - at * (s, 1, 1)) < .40)
        X.drop(b, "Leg" + tag, lambda mid, col: mid[2] > 1.1 and max(col) < 190)

    h = b.pet.parts["Head"]                                 # the red of its mouth ran up the sides of the lip
    v = np.array([tuple(q) for q in h.verts])
    h.cols = [(204, 195, 175) if u and tuple(c) == (120, 34, 70) and abs(v[list(g)].mean(0)[0]) > .34 * f.K else c for g, c, u in zip(h.faces, h.cols, h.uvs)]
    X.drop(b, "Body", lambda mid, col: abs(mid[0]) < .8 and mid[1] < -.6 and 2.9 < mid[2] < 4.05 and min(col) > 120)      # the lowest row of the bib: the planet hangs there


def dress(b, M):
    for s, tag in ((1, "L"), (-1, "R")):
        B = M["Leg" + tag]
        lo, hi = B.box(1.0, 2.1, lambda q: abs(q[:, 1] - .80) < .45)
        p = np.array((hi[0] + .06 if s > 0 else lo[0] - .06, .80, 1.62))
        b.put("Leg" + tag, X.lames(p + (.02 * s, 0, .46), (s, 0, .12), (0, -.18, -1), .42, .50, 3, SEA, .07), studs=False)
        lo, hi = B.box(.62, .90, lambda q: q[:, 1] > -.2)
        b.put("Leg" + tag, X.cuff((lo[0], lo[1], .62), (hi[0], hi[1], .92), SEA, SAND, .07, .045, stitches=False, buckle=False), studs=False)
    B = M["Body"]
    p = B.face((0, 0, 3.70), (0, -1, 0)) + (0, -.30, 0)
    set_, stone = X.jewel(p, (0, -1, .05), .25, CYAN, SAND, 8)
    x, y, w = X.unit((1, 0, .22)), X.unit((0, -.90, -.42)), X.unit((0, -.42, .90))        # its ring runs before the stone below and behind it above
    ring = X.rings([X.ring_of(14, p + (0, -.04, 0) + w * z, x, y, r) for r, z in ((.50, -.02), (.50, .03), (.38, .03), (.38, -.02))], [SAND[2], SAND[1], SAND[0], SAND[0]], loop=True)
    b.put("Body", set_, ring, stone, studs=False)
    for s in (1, -1):
        b.put("Body", X.chain([p + (.10 * s, .02, .34), p + (.34 * s, .06, .80), p + (.44 * s, .20, 1.26)], .26, .17, .036, SAND), studs=False)
