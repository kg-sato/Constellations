"""GlacierOx in the MIX look: a broad pale muzzle with a ring through its nose, a cast bell on the herdsman's belt, iron cuffs over the front hooves, a slim coat"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "wide", 1.0, 1.12
TILT = {"Head": 16, "Jaw": 31}
SLIM = {"lock": .74}
X.STEPS["lock"] = (0, .45)                                  # a block and a long smooth tip; the tip takes the colour of the frost
_tuft = X.tuft
X.tuft = lambda path, out, wide, high, shape, colours, *a, **k: _tuft(path, out, wide, high, shape, [(t if t < .4 else .4 + (t - .4) * .72, c) for t, c in colours], *a, **k)
A = np.array
CREAM, HORN = (240, 226, 204), (58, 34, 38)
P, K = A((0, -2.62, 3.05)), 1.42
at = lambda *p: F.turn((16, 0, 0)) @ A(p, float) * K + P                                                         # noqa: E731
bell = lambda mid, col: col[0] > 150 and col[2] < 130 and mid[2] < 1.95                                          # noqa: E731

_refine = X.refine


def refine(skin, unit_=1.0, most=90):
    """only the large pieces of ice get lit edges: the triangles go into the coat"""
    was, X.LEAN[0] = X.LEAN[0], 3
    try:
        return _refine(skin, unit_, most)
    finally:
        X.LEAN[0] = was


X.refine = refine


def before(b):
    old = A(X.points(b, "Body", bell))
    b.bell = (old.min(0) + old.max(0)) / 2, old[:, 2].max()
    X.drop(b, "Body", lambda mid, col: bell(mid, col) or mid[2] < 1.3 and abs(mid[0]) < .3 and mid[1] < -2.2 and max(col) < 90)      # and its dark slit
    X.drop(b, "Head", lambda mid, col: col[2] > col[0] * 1.5 and np.linalg.norm(A((abs(mid[0]), *mid[1:])) - at(2.0, -.05, .45)) < .55 and mid[2] < at(2.0, -.05, .45)[2])


def dress(b, M):
    B = M["Head"]
    q = lambda *p: B.into(at(*p))                                                                                # noqa: E731
    c, n = A(CREAM, float) * (.95, .92, .88), A(HORN, float)

    def ring(y, wide, low, high, cut):
        """a cross-section of the snout, narrower above than below"""
        x, t = q(wide, y, low), q(wide * .74, y, high)
        d = cut * K
        return [A(p) for p in ((x[0] - d, x[1], x[2]), (x[0], x[1], x[2] + d), (t[0], x[1], t[2] - d), (t[0] - d, x[1], t[2]), (d - t[0], x[1], t[2]), (-t[0], x[1], t[2] - d), (-x[0], x[1], x[2] + d), (d - x[0], x[1], x[2]))]
    rows = [ring(-.92, .52, -.24, .30, .08), ring(-1.26, .53, -.27, .22, .09), ring(-1.44, .48, -.27, .12, .09), ring(-1.52, .38, -.20, .05, .07)]
    b.put("Head", X.seat(X.rings(rows, [c * .90, c, X.lighter(c, .12)]), B), studs=False)      # the muzzle slopes and rounds off: a plain block looked like a brick
    pad = [ring(-1.30, .33, -.10, .24, .06), ring(-1.52, .36, -.12, .17, .07), ring(-1.60, .30, -.08, .12, .06)]
    b.put("Head", X.seat(X.rings(pad, [n * 1.1, X.lighter(n, .16)]), B), studs=False)      # the dark nose over its upper edge
    for s in (1, -1):
        b.put("Head", X.seat(X.hole(q(.17 * s, -1.60, .03), (.25 * s, -1, .15), .10, (120, 78, 74), 28 * s), B), studs=False)
    b.put("Head", X.seat(X.link(q(0, -1.68, -.20), (0, 0, 1), (0, -1, .15), .56, .52, .062, "gold"), B), studs=False)
    mid, top = b.bell
    cup, clap = X.bell((mid[0], mid[1], top - .06), .46)
    clap.c = [A((96, 60, 40), float)] * len(clap.c)
    b.put("Body", cup, clap, studs=False)
    for tag in ("FL", "FR"):
        lo, hi = M["Shin" + tag].box(.72, .96)
        b.put("Shin" + tag, X.cuff((lo[0], lo[1], .72), (hi[0], hi[1], .98), "iron", "silver", .07, .04, stitches=False, buckle=False), studs=False)
        set_, stone = X.jewel(((lo[0] + hi[0]) / 2, lo[1] - .09, .85), (0, -1, 0), .12, (120, 226, 255), "silver", 8)
        b.put("Shin" + tag, set_, stone, studs=False)
