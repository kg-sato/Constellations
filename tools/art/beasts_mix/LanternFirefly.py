"""LanternFirefly in the MIX look: a knight in square plates. Its thin limbs are bars of armour instead of crumbs of cubes, its wing cases stay whole shields, the chains
of the lantern have round links, a ring of gold with a lock holds the lantern to its waist"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.25
TILT = {"Head": 6}
LEAN, COUNT = 1, 32
A = np.array
BARS = (("ArmL", (1.22, -.10, 5.55), (2.25, -.35, 4.75), .40), ("ForeL", (2.25, -.35, 4.75), (2.30, -1.55, 5.10), .34), ("ArmR", (-1.22, -.10, 5.55), (-2.30, .10, 4.70), .40), ("ForeR", (-2.30, .10, 4.70), (-2.62, -1.20, 4.85), .34),
        *((n + t, a, z, r) for t, hip, knee, foot in (("FL", (.62, -.20, 4.35), (1.75, -1.15, 3.85), (1.55, -1.75, 2.35)), ("FR", (-.62, -.20, 4.35), (-1.80, -.95, 3.70), (-1.75, -1.35, 2.10)), ("HL", (.60, .45, 4.0), (1.95, .55, 3.45), (2.25, .35, 1.65)),
                                                      ("HR", (-.60, .45, 4.0), (-1.95, .65, 3.55), (-2.20, .85, 1.80))) for n, a, z, r in (("Limb", hip, knee, .27), ("Low", knee, foot, .22))))
top, ax = A((0, .42, 3.62)), X.unit((0, -.12, -1))
hook = lambda a: top + ax * .20 + A((np.sin(a) * 1.72, 0, 0)) + np.cross(ax, (1, 0, 0)) * np.cos(a) * 1.72       # noqa: E731


def before(b):
    parts = b.pet.parts
    for n, *_ in BARS:                                      # the skin of the limbs goes, joints, thorns, claws, shield and lance stay
        p = parts[n]
        keep = [i for i, u in enumerate(p.uvs) if not u]
        p.faces, p.cols, p.uvs = ([x[i] for i in keep] for x in (p.faces, p.cols, p.uvs))
        p.sign = [False] * len(keep)
    for n in ("CaseL", "CaseR"):
        parts[n].uvs = [False] * len(parts[n].faces)
    for a in np.radians((180, 62, -62)):
        p = hook(a)
        X.drop(b, "Tail", lambda mid, col: np.hypot(*(mid - p)[:2]) < .14 and -.98 < mid[2] - p[2] < .06)       # noqa: B023


def dress(b, M):
    from beasts import _s14_tree as Y
    hide = Y.shade((126, 172, 170), (66, 94, 104), (22, 28, 44), .8, .9)
    for n, a, z, r in BARS:
        a, z = A(a), A(z)
        d = z - a
        up = X.unit(np.cross(d, (1, 0, 0))) if abs(X.unit(d)[2]) > .8 else A((0, 0, 1.0))
        b.put(n, F.bare([F.loft([a + d * t for t in (.05, .20, .62, .74, .98)], [r * k for k in (.92, 1.42, 1.26, 1.02, .84)], 4, up)]).paint(hide), studs=False)
    for a in np.radians((180, 62, -62)):
        p = hook(a)
        b.put("Tail", X.chain([p + (0, 0, .02), p + (0, 0, -.92)], .34, .20, .04, "iron", (np.sin(a), -np.cos(a), 0)), studs=False)
    b.put("Tail", X.shackle(top - ax * .30, ax, .56, .34, "gold"), studs=False)
