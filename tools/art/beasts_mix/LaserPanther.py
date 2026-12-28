"""LaserPanther in the MIX look: clean armour plates with rivets down each flank and slats of laser light between them, rivets in the plates of the thighs, a calm black hide"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "slit", 1.0, 1.18
A = np.array
_refine = X.refine


def refine(skin, unit_=1.0, most=90):
    """only the large plates get lit edges: the triangles go into the new gear"""
    was, X.LEAN[0] = X.LEAN[0], max(X.LEAN[0], 2)
    try:
        return _refine(skin, unit_, most)
    finally:
        X.LEAN[0] = was


X.refine = refine
LIGHT = (166, 62, 255)
NIGHT = ((22, 20, 40), (70, 66, 106), (140, 132, 188))
LEGS = {"FL": ((.84, -1.55, 2.40), (1.16, -1.32, 1.30), .42), "FR": ((-.84, -1.55, 2.40), (-1.18, -.72, 1.34), .42), "HL": ((.74, 1.70, 2.96), (1.10, .86, 1.72), .50), "HR": ((-.74, 1.70, 2.96), (-1.10, 1.22, 1.70), .50)}


def before(b):
    flank = lambda mid, col: abs(mid[0]) > .40 and -1.0 < mid[1] < 1.35 and mid[2] < 3.42                        # noqa: E731
    X.drop(b, "Body", flank)                                # the seams and plates that the cubes would swallow
    X.drop(b, "BodyGlow", lambda mid, col: flank(mid, col) and mid[2] < 3.12)


def dress(b, M):
    B = M["Body"]
    for s in (1, -1):
        for y, z, long in ((.92, 3.30, .56), (.30, 3.16, .66), (-.34, 3.10, .74)):
            out = A((s, 0, .06))
            x = max(abs(B.face((0, y + e, z - d), (s, 0, 0))[0]) for e in (-.15, .15) for d in (.1, long * .8))
            b.put("Body", X.plate((s * (x + .04), y, z), out, (0, .22, -1), .26, long, NIGHT, .10, .22, rivets=False), studs=False)
            q = y - .32
            x = max(abs(B.face((0, q, z - d), (s, 0, 0))[0]) for d in (.15, .5))
            b.put("BodyGlow", X.beam((s * x, q, z - .10), (s * x, q + .13, z - .60), (s, 0, 0), (0, 1, 0), .06, .09, LIGHT), studs=False)
    big = A([(-.62, .40), (-.10, .66), (.58, .34), (.50, -.26), (.06, -.62), (-.48, -.22)])
    for tag, (hip, knee, r) in LEGS.items():
        s = 1 if hip[0] > 0 else -1
        h, k = A(hip), A(knee)
        look, d = X.unit((s, -.08, .16)), X.unit(k - h)
        right = X.unit(np.cross(-d, look))
        up = np.cross(look, right)
        at = h + (k - h) * .02 + A((s * r * .86, 0, 0))
        for x, y in big[[0, 2, 4]] * 1.06 * .66:
            b.put("Leg" + tag, X.stud(at + right * x + up * y + look * .15, look, .06, "iron", 5), studs=False)
