"""LanceSwordfish in the MIX look: a knight of the sea. Plates of steel with rims of gold overlap under its belly, a sapphire sits in the guard of its helmet, the band of
water and the band of light wind round the lance"""
import numpy as np
from mathutils import Matrix

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 1.0, 1.05
TILT = {"Head": -17, "Jaw": 6}
LEAN, COUNT = 2, 34
A = np.array
TURN, ABOUT = A(Matrix.Rotation(np.radians(-21), 3, "X")), A((0, 0, 3.0))   # the builder leans the finished fish back
to = lambda d: TURN @ A(d, float)                                                                               # noqa: E731
at = lambda p: TURN @ (A(p, float) - ABOUT) + ABOUT                                                             # noqa: E731
STEEL = ((96, 112, 176), (190, 206, 240), (255, 206, 92))
WATER = [(0, (240, 250, 255)), (.3, (170, 220, 255)), (.7, (124, 180, 255)), (1, (50, 108, 246))]
GLOW = (255, 226, 96)


def before(b):
    parts = b.pet.parts
    b.game = 12.87                                          # the height in the game stays that of the carved twin
    for s in "LR":                                          # how one looks into its eyes leans back with it
        n, p = parts["Lid" + s].way
        parts["Lid" + s].way = to(n), at(p)
    X.drop(b, "Body", lambda mid, col: abs(mid[0]) < .05 and (TURN.T @ (mid - ABOUT))[2] + 3 < 2.35 and (TURN.T @ (mid - ABOUT))[1] < 1.2)       # the plates of the belly sank in
    for n in ("Wake", "WakeGlow"):                          # both bands had become straight
        p = parts[n]
        v = A([tuple(q) for q in p.verts])
        gone = {i for g in X.groups_of(p.faces) if np.ptp(v[sorted({j for i in g for j in p.faces[i]})], 0).max() > .62 for i in g}
        keep = [i for i in range(len(p.faces)) if i not in gone]
        p.faces, p.cols, p.uvs = ([x[i] for i in keep] for x in (p.faces, p.cols, p.uvs))


def wake(b):
    from beasts import _s15_sea as Y
    from beasts import _s7_face as E
    H = E.Frame((0, -1.85, 3.12), 1.55, (4, 0, 0))
    a = H.at((0, -.48, .84))
    d = X.unit((0, -5.9, .62))
    x, y, _ = Y.axes(d)
    s = np.linspace(0, 1, 25)
    for start, far, wide, part in ((.4, 5.2, .30, "Wake"), (.4 + np.pi, 4.9, .13, "WakeGlow")):
        w = start + 2 * np.pi * 1.30 * s
        o = np.cos(w)[:, None] * x + np.sin(w)[:, None] * y
        path = a + d * (.95 + (far - .95) * s)[:, None] + o * (.24 + .56 * (1 - s))[:, None]
        way = np.gradient(path, axis=0)
        k = np.interp(s, (0, .10, .28, .62, 1), (.12, .82, 1, .66, .06))
        rows = [[at(p + X.unit(np.cross(t, q)) * wide * e * u + q * h * wide * (.16 + .16 * u)) for e, h in ((-1, -.3), (1, -.3), (.8, .8), (-.8, .8))] for p, t, q, u in zip(path, way, o, k)]
        band = X.rings(rows, [tuple(F.ramp(WATER, A([i / 24]))[0]) for i in range(24)])
        if part == "Wake":
            band.c = [X.lighter(c, .10 * np.sign(F.normal(q)[2]) * (F.normal(q)[2] ** 2)) for q, c in zip(band.q, band.c)]
        b.put(part, band, studs=False)
    return H


def dress(b, M):
    H = wake(b)
    for part, by, k in (("HeadFace", (0, 0, -.02), 1), ("HeadGlow", (0, -.02, .005), 1), ("TailGlow", (0, .02, 0), 1.3)):       # these lay in one plane with what carries them
        by = to(by)
        for v in b.pet.parts[part].verts:
            v[0], v[1], v[2] = v[0] * k, v[1] + by[1], v[2] + by[2]
    for y, z, w in ((1.05, 1.80, .52), (.42, 1.66, .62), (-.22, 1.62, .68), (-.86, 1.66, .66), (-1.46, 1.86, .56)):       # from behind, so that the front one lies on the next
        b.put("Body", X.plate(at((0, y - .50, z - .06)), to((0, -.16, -1)), to((0, 1, 0)), w, .86, STEEL, .08, .14, ridge=y > -.5, rivets=True), studs=False)
    set_, stone = X.jewel(at(H.at((0, -1.02, .62))), to(H.to((0, -.55, .85))), .17, (70, 150, 255), "gold", 8, to((0, 0, 1)), 1.25)
    b.put("Head", set_, stone, studs=False)
