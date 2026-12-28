"""LoomSpider in the MIX look: a mask of ivory with plates over the brows, square hoops of gold round the great spindle of its belly, plates with gold rims along its thighs"""
import importlib.util
import os

import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "slit", 1.0, 1.08
TILT, BARE = {"Head": 4}, ("Head",)
VIOLET = ((190, 112, 34), (92, 70, 210), (255, 214, 104))
A = np.array
X_, Z = A((1.0, 0, 0)), A((0, 0, 1.0))
LIGHT, IVORY = (255, 214, 96), ((150, 128, 178), (232, 214, 226), (255, 250, 240))
ROSE = ((150, 34, 96), (255, 106, 150), (255, 200, 214))


def of(name):
    """another file of this folder: the builder beside it has the same name"""
    s = importlib.util.spec_from_file_location("mix_" + name, os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def hoop(b, M, part, y, wide, metal, thick=.10, where=lambda p: True):
    """a square hoop of metal round a body that lies along y"""
    B = M[part]
    lo, hi = (q + B.c for q in B.box(-99, 99, lambda p: (abs(p[:, 1] - y) < max(wide * .5 + B.h * .3, B.h * .51)) & where(p + B.c)))      # the grid begins at the creature's lowest point
    mid, w, h = (lo + hi) / 2, (hi[0] - lo[0]) / 2, (hi[2] - lo[2]) / 2
    d, m, l = X.tones(metal)
    ro = lambda t, g: X.square(A((mid[0], y + t, mid[2])), X_, Z, w + g, h + g, .30 * min(w, h))                 # noqa: E731
    b.put(part, X.rings([ro(-wide / 2, -.10), ro(-wide / 2, thick * .7), ro(-wide * .25, thick), ro(wide * .25, thick), ro(wide / 2, thick * .7), ro(wide / 2, -.10)], [d, m, l, m, d, d], loop=True), studs=False)
    return lo, hi


def before(b):
    X.drop(b, "Belly", lambda mid, col: abs(mid[0]) < .15 and col[0] > 190 and col[2] < 130 and mid[1] < 4.0 and mid[2] < 7.4 and mid[2] > 5.5)     # the old round hoops
    for n in ("FL", "FR", "HL", "HR", "ML", "MR"):
        X.drop(b, "Leg" + n, lambda mid, col: True)
    X.drop(b, "HeadGlow", lambda mid, col: mid[1] < -2.6 and mid[2] < 4.78)                  # the lower pair of eyes: slits that the cubes tear
    p = b.pet.parts["Head"]                                 # painted marks make crumbs on small cubes
    p.cols = [(236, 220, 230) if u and c[0] > 200 and c[1] < 160 else c for c, u in zip(p.cols, p.uvs)]


def dress(b, M):
    for n, s in (("LegML", 1), ("LegMR", -1)):              # else faces of them lie in one plane with the body
        for q in b.pet.parts[n].verts:
            q.x, q.y, q.z = q.x + .021 * s, q.y + .029, q.z + .029
    for y, w in ((1.95, .26), (3.15, .26)):
        lo, hi = hoop(b, M, "Belly", y, w, "gold")
        for s in (1, -1):
            set_, stone = X.jewel(((hi[0] if s > 0 else lo[0]) + .12 * s, y, (lo[2] + hi[2]) / 2), (s, 0, 0), .20, LIGHT, "gold", 8)
            b.put("Belly", set_, studs=False)
            b.put("BellyGlow", stone, studs=False)
    for tag, hip, knee in (("F", (.95, -1.05, 5.05), (3.05, -2.35, 7.35)), ("H", (.85, .55, 5.15), (3.15, 2.20, 7.75)), ("M", (1.10, -.25, 5.10), (3.85, -.05, 7.95))):
        for s, side in ((1, "L"), (-1, "R")):
            i, k, n = A(hip) * (s, 1, 1), A(knee) * (s, 1, 1), "Leg" + tag + side
            of("SunScarab").lay(b, M[n], n, i * .66 + k * .34, i * .06 + k * .94, (0, 0, 1), .36, VIOLET, .22)
    B = M["Head"]
    f = lambda x, z: B.into(B.face(B.back((x, 0, z)), -B.R[:, 1]))                                               # noqa: E731
    z = max(B.into(A([tuple(q) for q in b.pet.parts[n].verts]))[:, 2].max() for n in ("LidL", "LidR")) + .06
    b.put("Head", X.seat(X.plate(f(0, z + .30) + (0, -.05, .34), (0, -1, .12), (0, 0, -1), .24, .74, ROSE, .08, .42, rivets=False), B), studs=False)
    for s in (1, -1):
        p = B.face((.68 * s, 0, 4.50), (0, -1, 0))
        of("SunScarab").light(b, "Head", p + (0, -.08, 0), (.35 * s, -1, -.1), .15, colour=LIGHT)         # the lower pair of eyes
        b.put("Head", X.seat(X.plate(f(.62 * s, z + .22) + (0, -.05, .30), (.35 * s, -1, .15), (-.30 * s, 0, -1), .26, .48, IVORY, .08, .2, rivets=False), B), studs=False)
