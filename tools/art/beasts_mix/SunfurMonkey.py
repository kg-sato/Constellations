"""SunfurMonkey in the MIX look: a medal of the sun on a chain across its blue chest, cuffs of a king round its shins, a hand of blocks for the arm that it flings out"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 1.0, 1.1
TILT = {"Head": 4, "Jaw": 34}
SLIM, SIZE = {"lock": .86}, {"Tail": 1.15}
LEAN, COUNT = 3, 33
LIGHT = (255, 228, 120)
ROYAL = ((20, 28, 92), (40, 70, 178), (96, 146, 244))
A = np.array
if not hasattr(X, "tuft_as_saved"):                         # its fur is most of what one sees: every lock keeps two blocks, dark below and light at its end, also when the rest has to be lean
    X.tuft_as_saved = X.tuft

    def tuft(*a, **k):
        was, X.LEAN[0] = X.LEAN[0], min(X.LEAN[0], 2)
        try:
            return X.tuft_as_saved(*a, **k)
        finally:
            X.LEAN[0] = was
    X.tuft = tuft


def before(b):
    parts = b.pet.parts
    parts["Body"].sign = [False] * len(parts["Body"].faces)  # the muscles of its chest are painted on the cubes
    for tag in "LR":
        parts["Ear" + tag].uvs = [False] * len(parts["Ear" + tag].faces)      # an ear is too thin for cubes
        X.drop(b, "Shin" + tag, lambda mid, col: mid[2] > .8)


def hand(b):
    """the open hand: a square palm, four fingers and a thumb of two blocks each; the claws of the builder sit on their ends"""
    from beasts import _s14_tree as Y
    d, c = X.unit((.62, -.62, -.12)), X.unit((.10, -.30, -1))
    c = X.unit(c - d * (c @ d))
    w = np.cross(d, c)
    w = w if w[0] > 0 else -w
    at = lambda x, y, z: A((3.65, -.95, 2.95)) + (w * x + c * y + d * z) * 1.02                                 # noqa: E731
    box = lambda p, q, a, h: F.hull([o + w * x * a + c * y * h for o in (p, q) for x in (-1, 1) for y in (-1, 1)])      # noqa: E731
    got = [box(at(0, 0, -.95), at(0, 0, .02), .30, .26), F.hull([at(x, y, z) for x in (-1, 1) for x, y, z in ((x * .34, -.22, -.08), (x * .34, .22, -.08), (x * .52, -.25, .34), (x * .52, .22, .34), (x * .50, -.22, .76), (x * .50, .18, .76))])]
    for i in range(4):
        q = 2 * i / 3 - 1
        n = 1.05 * (1 - .14 * q * q)
        p = [at(q * .37, -.02, .66), at(q * .42, .08, .62 + .38 * n), at(q * .44, .36, .62 + .70 * n)]
        got += [box(p[0], p[1], .118, .15), box(p[1] - (p[2] - p[1]) * .14, p[2], .108, .13)]
    p = [at(-.36, .04, .14), at(-.68, .16, .42), at(-.70, .36, .74)]
    got += [box(p[0], p[1], .15, .17), box(p[1] - (p[2] - p[1]) * .2, p[2], .13, .15)]
    b.put("ForeL", F.bare(got).paint(Y.shade((160, 208, 255), (74, 140, 246), (26, 44, 124), .7, .8)), studs=False)


def dress(b, M):
    hand(b)
    for tag, z0, z1 in (("L", 1.24, 1.60), ("R", .94, 1.26)):
        lo, hi = M["Shin" + tag].box(z0, z1)
        b.put("Shin" + tag, X.cuff((lo[0], lo[1], z0), (hi[0], hi[1], z1), ROYAL, "gold", .08, .055, stitches=False, buckle=False, rivets=False), studs=False)
    B = M["Body"]
    on = lambda x, z, o=.07: B.face((x, 0, z), (0, -1, 0)) + (0, -o, 0)                                         # noqa: E731
    c = on(0, 2.98, .10)
    for i in range(8):                                      # the medal: eight rays under a stone
        a = np.pi * (i + .5) / 4
        d = A((np.sin(a), 0, np.cos(a)))
        b.put("Body", X.scale(c + d * .16, (0, -1, 0), d, .42 if i % 2 else .34, .13, "gold", .06), studs=False)
    set_, stone = X.jewel(c + (0, -.05, 0), (0, -1, 0), .22, LIGHT, "gold", 8)
    b.put("Body", set_, studs=False)
    b.put("BodyGlow", stone, studs=False)
    for s in (1, -1):
        b.put("Body", X.chain([c + (.20 * s, 0, .16), on(.52 * s, 3.36), on(.84 * s, 3.74), on(1.08 * s, 4.16)], .40, .24, .05, "gold"), studs=False)
    for v in b.pet.parts["LegR"].verts:                     # no face of it shares a plane with its neighbour
        v[:] = v[0], v[1] + .012, v[2]
