"""SnowPenguin in the MIX look: a square crown band with stones, a gorget with a rim, a war belt with a buckle at the back, rivets round the great breastplate, gold anklets"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 1.0, 1.1
TILT = {"Head": 6, "Jaw": 30}
A = np.array
LIGHT, ICE, ENAMEL = (120, 240, 255), (52, 120, 236), ((18, 28, 74), (44, 84, 186), (110, 156, 240))
P, K = A((0, -.62, 5.72)), 1.28
at = lambda *p: F.turn((6, 0, 0)) @ A(p, float) * K + P                                                          # noqa: E731
gold = lambda col: col[0] > 170 and col[2] < 120                                                                 # noqa: E731


def before(b):
    X.drop(b, "Body", lambda mid, col: 1.1 < mid[2] < 1.95 and (col[0] > col[2] * .9 or abs(mid[0]) > 1.2))      # the old belt
    X.drop(b, "Body", lambda mid, col: gold(col) and mid[2] > 4.6)                                               # the old gorget
    X.drop(b, "Head", lambda mid, col: gold(col) and mid[1] > P[1] - .5 * K)                                     # the old band of the crown


def dress(b, M):
    B = M["Body"]
    lo, hi = B.box(1.40, 1.80)
    b.put("Body", X.cuff((lo[0], lo[1], 1.36), (hi[0], hi[1], 1.80), ((38, 24, 40), (82, 54, 70), (140, 100, 112)), "gold", .09, .07, front=(0, 1, 0)), studs=False)
    for s in (1, -1):
        set_, stone = X.jewel((1.28 * s, lo[1] - .12, 1.58), (0, -1, 0), .20, LIGHT, "gold", 8)
        b.put("Body", set_, stone, studs=False)
    lo, hi = B.box(4.75, 5.05)
    lo, hi = np.maximum(lo, (-1.25, -1.35, 0)), np.minimum(hi, (1.25, .80, 9))
    b.put("Body", X.cuff((lo[0], lo[1], 4.72), (hi[0], hi[1], 5.12), ENAMEL, "gold", .12, .07, stitches=False, buckle=False), studs=False)
    for x in (-.62, 0, .62):
        set_, stone = X.jewel((x, lo[1] - .15, 4.92), (0, -1, 0), .15 if x else .19, ICE, "gold", 6)
        b.put("Body", set_, stone, studs=False)
    rim = [(.95, 1.35), (1.28, .70), (1.22, -.75), (.55, -1.75), (0, -2.05)]        # rivets on the rim of the breastplate
    face = lambda x, z: min((v[1] for v in b.pet.parts["Body"].verts if abs(v[0] - x) < .22 and abs(v[2] - z) < .22), default=-1.4)     # noqa: E731
    for x, z in rim:
        for s in ((1, -1) if x else (1,)):
            p = (x * .93 * s, 3.05 + z * .95)
            b.put("Body", X.stud((p[0], face(*p) - .01, p[1]), (.2 * s * (x > .6), -1, 0), .085, "gold", 6), studs=False)
    g = A(X.points(b, "BodyGlow", lambda mid, col: abs(mid[0]) < .2 and 3 < mid[2] < 4))     # its star lies on the panes and does not float before them
    X.shift(b, "BodyGlow", lambda mid, col: abs(mid[0]) < .2 and 3 < mid[2] < 4, (0, face(0, 3.42) - g[:, 1].max() + .14, 0))
    for tag in ("LegL", "LegR"):
        lo, hi = M[tag].box(.74, .98, lambda p: p[:, 1] > -.95)
        b.put(tag, X.cuff((lo[0], lo[1], .74), (hi[0], hi[1], 1.00), ENAMEL, "gold", .06, .045, stitches=False, buckle=False), studs=False)
    H = M["Head"]
    q = lambda *p: H.into(at(*p))                                                                                # noqa: E731
    z0, z1 = q(0, 0, .46)[2], q(0, 0, .74)[2]
    lo, hi = H.box(z0 - .35, z1, lambda p: p[:, 1] > q(0, -.58, 0)[1])
    lo, hi = np.maximum(lo, q(-.62, -.66, -9)), np.minimum(hi, q(.62, .74, 9))
    cap = [X.square(A((*((lo + hi) / 2)[:2], z)), A((1.0, 0, 0)), A((0, 1.0, 0)), (hi[0] - lo[0]) / 2 - g, (hi[1] - lo[1]) / 2 - g, .3) for z, g in ((z0, .0), (z1 - .10, .0), (z1 - .02, .10))]
    b.put("Head", X.seat(X.rings(cap, [X.tones(ENAMEL)[1]]), H), studs=False)
    b.put("Head", X.seat(X.cuff((lo[0], lo[1], z0), (hi[0], hi[1], z1), ENAMEL, "gold", .10, .06, stitches=False, buckle=False), H), studs=False)
    for x in (-.36, .36):
        set_, stone = X.jewel((q(x, 0, 0)[0], lo[1] - .13, (z0 + z1) / 2), (0, -1, 0), .11, ICE, "gold", 6)
        b.put("Head", X.seat(set_, H), X.seat(stone, H), studs=False)
    star = lambda mid, col: abs(mid[0]) < .1 and mid[2] > P[2] + .4                                              # noqa: E731
    pts = A([H.into(p) for p in X.points(b, "HeadGlow", star)])
    if len(pts):
        X.shift(b, "HeadGlow", star, tuple(H.R @ A((0, lo[1] - .17 - (pts[:, 1].min() + pts[:, 1].max()) / 2, (z0 + z1) / 2 - (pts[:, 2].min() + pts[:, 2].max()) / 2))))
