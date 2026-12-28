"""LureAngler in the MIX look: helmet plates of horn with rivets, the swallowed anchor on round links, windows of light along its flanks"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "round", 1.0, 1.35
LEAN, SIZE = 3, {"Head": .47}
TILT = {"Head": -9, "Jaw": 22}
A = np.array
HORN = ((58, 32, 66), (122, 78, 132), (206, 172, 206))
P, K = A((0, -.55, 3.42)), 1.32


def at(p, turn=-9):
    """a place in the space of the carved head"""
    t = np.radians(turn)
    m = A(((1, 0, 0), (0, np.cos(t), -np.sin(t)), (0, np.sin(t), np.cos(t))))
    return m @ A(p, float) * K + P, m


def top(B, p, o, spots):
    """the middle p of a plate, moved out to the highest cube face below it; spots = where it could touch, from its middle"""
    return p + o * (max(B.face(p + A(q), o) @ o for q in spots) - p @ o)


def before(b):
    p = b.pet.parts["Body"]
    b.light = b.pet.parts["BodyGlow"].glow
    p.sign = [False] * len(p.faces)                         # its bands are painted on the cubes, gills and lamps come back on the cubes too
    X.drop(b, "BodyGlow", lambda mid, col: True)
    q = A(tuple(b.pet.parts["Anchor"].pivot))
    X.drop(b, "Anchor", lambda mid, col: mid[2] > q[2] - .95)
    bone = lambda mid, col: abs(mid[0]) > .7 and col[2] > col[1] * 1.15 and mid[2] > at((0, 0, .55))[0][2]      # noqa: E731
    X.drop(b, "Head", lambda mid, col: bone(mid, col) and mid[1] < .2)
    X.drop(b, "Jaw", lambda mid, col: True)


def dress(b, M):
    q = A(tuple(b.pet.parts["Anchor"].pivot))
    B = M["Head"]
    m = at((0, 0, 0))[1]
    for s in (1, -1):                                       # the helmet: one plate over each eye, one on the temple
        for p, out, down, w, long, thick in (((.80, -.10, .9), (.30, -.42, .86), (.12, -1, -.3), .46, .86, .10), ((1.0, .42, .85), (.90, -.10, .42), (0, -.35, -1), .40, .74, .10)):
            o = m @ X.unit(A(out) * (s, 1, 1))
            dn = m @ (A(down) * (s, 1, 1))
            dn = X.unit(dn - o * (dn @ o))
            sd = np.cross(dn, o)
            f = top(B, at(A(p) * (s, 1, 1))[0], o, [dn * long * a + sd * w * e for a in (.1, .5, .9) for e in (-.8, 0, .8)])
            b.put("Head", X.plate(f + o * .10, o, m @ (A(down) * (s, 1, 1)), w, long, HORN, thick, .16), studs=False)
    for s in (1, -1):
        for y, z, r in ((1.02, 2.62, .17), (1.55, 2.70, .15), (2.05, 2.78, .13), (2.50, 2.84, .11), (2.92, 2.90, .09)):
            f = M["Body"].face((0, y, z), (s, 0, 0))
            frame, light = X.panel(f, (s, 0, 0), r, b.light, "night", HORN, int(y * 10), long=1.2)
            b.put("Body", frame, studs=False)
            b.put("BodyGlow", light, studs=False)
        for i in range(3):
            y = .02 + .30 * i
            f = M["Body"].face((0, y, 2.80), (s, 0, 0))
            b.put("BodyGlow", X.beam((f[0], y + .12, 3.30 - .06 * i), (f[0], y - .06, 2.32 + .06 * i), (s, 0, 0), (0, 1, 0), .06, .10, b.light), studs=False)
    b.put("Anchor", X.chain([q + (-.10, -.02, .14), q + (.16, -.08, -.10), q + (.20, -.05, -.50), q + (.20, -.04, -.92)], .40, .27, .055, "gold"), studs=False)
