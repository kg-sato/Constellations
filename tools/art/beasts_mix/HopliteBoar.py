"""HopliteBoar in the MIX look: a shoulder of overlapping bronze plates, bronze greaves with a ridge, a war belt and a strap laid square round the body, a snout disc with a rim and burning nostrils"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "round", 1.0, 1.05
LEAN = 1
TILT = {"Head": 17, "Jaw": 34}
A = np.array
LIGHT = (84, 190, 255)
gold = lambda mid, col: col[0] > 120 and col[0] - col[2] > 60                                                   # noqa: E731


t_ = np.radians(17)
R = A(((1, 0, 0), (0, np.cos(t_), -np.sin(t_)), (0, np.sin(t_), np.cos(t_))))
at = lambda p: R @ A(p, float) * 1.42 + A((0, -1.75, 3.45))      # a place in the space of the carved head          # noqa: E731


def girdle(B, y, h, body, trim=None):
    """a band laid square round the trunk at y"""
    i = B.lo + (np.argwhere(B.solid) + .5) * B.h
    q = i[abs(i[:, 1] - y) < h + .5 * B.h]
    lo, hi = q.min(0) - .5 * B.h, q.max(0) + .5 * B.h
    c, hx, hz = A(((lo[0] + hi[0]) / 2, y, (lo[2] + hi[2]) / 2)), (hi[0] - lo[0]) / 2, (hi[2] - lo[2]) / 2
    d, m, l = X.tones(body)
    dt, mt, lt = X.tones(trim or body)
    ro = lambda e, g: X.square(c + A((0, e, 0)), A((1.0, 0, 0)), A((0, 0, 1.0)), hx + g, hz + g, .36 * min(hx, hz))      # noqa: E731
    return X.rings([ro(-h, -.12), ro(-h, .08), ro(-h * .70, .13), ro(-h * .55, .06), ro(h * .55, .06), ro(h * .70, .13), ro(h, .08), ro(h, -.12)], [dt, lt, mt, m, mt, lt, dt, dt], loop=True)


def before(b):
    p = b.pet.parts["Body"]
    p.sign = [False] * len(p.faces)
    X.drop(b, "Body", lambda mid, col: mid[0] < -1.75 and mid[1] < -.3 and mid[2] > 2.7)      # the old pauldron
    v = A([tuple(q) for q in p.verts])                      # belt and strap ran round the carved trunk
    gone = set()
    for g in X.groups_of(p.faces):
        w = v[sorted({j for i in g for j in p.faces[i]})]
        if not p.uvs[g[0]] and np.ptp(w[:, 0]) > 1.9:
            gone |= set(g)
    p.faces, p.cols, p.uvs = ([x for i, x in enumerate(k) if i not in gone] for k in (p.faces, p.cols, p.uvs))
    p.sign = [False] * len(p.faces)
    X.drop(b, "Head", lambda mid, col: abs(mid[0]) < .1 and np.linalg.norm(mid - at((0, -1.74, .03))) < .25)
    X.drop(b, "HeadGlow", lambda mid, col: abs(mid[0]) < .4)
    for tag in ("FL", "FR"):
        X.drop(b, "Shin" + tag, lambda mid, col: gold(mid, col) and mid[2] > (.62 if tag == "FL" else 1.2))


def dress(b, M):
    B = M["Body"]
    x = min(B.face((0, y, z), (-1, 0, 0))[0] for y in (-1.5, -1.05, -.6) for z in (4.1, 3.8, 3.5, 3.2)) - .04
    b.put("Body", X.lames((x - .06, -1.05, 4.30), (-1, -.20, .30), (0, 0, -1), .78, .92, 3, "bronze", .12), studs=False)
    for tag, y in (("FL", 0), ("FR", 0)):
        S_ = M["Shin" + tag]
        z = 1.64 if tag == "FL" else 2.14
        lo, hi = S_.box(z - .74, z)
        b.put("Shin" + tag, X.plate(((lo[0] + hi[0]) / 2, lo[1] - .05, z), (0, -1, .05), (0, 0, -1), .42, .74, "bronze", .10, .16), studs=False)
    b.put("Body", girdle(B, .72, .20, "bronze", "gold"), girdle(B, -.05, .15, "leather"), studs=False)
    o, u, c = R @ A((0, -1.0, 0)), R @ A((0, 0, 1.0)), at((0, -1.64, .03))      # the disc of its snout
    ro = lambda z, k: X.square(c + o * z, A((1.0, 0, 0)), u, .52 * k, .44 * k, .17 * k)                          # noqa: E731
    rose = A((186, 108, 100.0))
    b.put("Head", X.rings([ro(-.10, .92), ro(.10, 1.04), ro(.22, 1.04), ro(.30, .94), ro(.31, .80), ro(.25, .74)], [X.lighter(rose, -.3), rose, X.lighter(rose, .28), X.lighter(rose, .12), X.lighter(rose, -.25), rose]), studs=False)
    for s in (1, -1):
        q = c + o * .25 + A((.21 * s, 0, 0)) - u * .02
        b.put("Head", X.hole(q, o, .10, X.lighter(rose, -.12), 20 * s), studs=False)
        b.put("HeadGlow", X.rings([X.ring_of(6, q + o * z, A((1.0, 0, 0)), u, .055, .085) for z in (-.02, .035)], [LIGHT]), studs=False)
