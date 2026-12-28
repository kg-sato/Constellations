"""ClockworkCuckoo in the MIX look: a square clock case with a dial ring, twelve strokes and rivets round the open works, a winding key in its back"""
import importlib.util
import os

import numpy as np

import _fine as X
import beast_facets as F


def mate(pid):
    spec = importlib.util.spec_from_file_location("mix_" + pid, os.path.join(os.path.dirname(os.path.abspath(__file__)), pid + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


M_, P = mate("StarclawCrab"), mate("PiscesTwins")           # their limbs of blocks, their lighter feathers

PUPIL, FIERCE, EYE = "round", 1.0, 1.15
LEAN = 3
TILT = {"Head": 4, "Jaw": 31}
A = np.array
DARK = (24, 44, 66)
C = A((0, 0, 4.55))
dial = lambda m, c: m[1] < -.9 and np.hypot(m[0], m[2] - 4.55) < 1.2                                             # noqa: E731


TEAL = ((14, 74, 96), (38, 160, 176), (120, 226, 226))


def before(b):
    P.again(b, "ClockworkCuckoo", fin=None)
    for s in "LR":
        M_.skinless(b, "Wing" + s)
    X.drop(b, "Body", dial)


def rest(b, part, which, face, way, deep=.06):
    """moves a carved piece out until it lies on the cubes"""
    p = A(X.points(b, part, which))
    if len(p):
        way = X.unit(way)
        X.shift(b, part, which, tuple(way * max(0, face @ way - (p @ way).min() - deep)))


def dress(b, M):
    B = M["Body"]
    y = min(B.face((x, 0, 4.55 + z), (0, -1, 0))[1] for x, z in ((1.0, 0), (-1.0, 0), (0, 1.0), (0, -1.0)))
    d, m, l = X.tones("bronze")
    dg, mg, lg = X.tones("gold")
    U, W, O = A((1.0, 0, 0)), A((0, 0, 1.0)), A((0, -1.0, 0))
    ro = lambda k, o: X.square(C + O * (o - y), U, W, k, k, .22 * k)                                             # noqa: E731
    b.put("Body", X.rings([ro(1.22, -.25), ro(1.22, .06), ro(1.17, .12), ro(1.02, .12), ro(.98, .04), ro(.98, -.35)], [m, l, m, d, d, d], loop=True), studs=False)
    o8 = lambda k, o: X.ring_of(16, C + O * (o - y), U, W, k)                                                    # noqa: E731
    b.put("Body", X.rings([o8(1.02, -.35), o8(1.02, .10), o8(.98, .16), o8(.80, .16), o8(.76, .08), o8(.76, -.35)], [dg, lg, mg, lg, dg, dg], loop=True), studs=False)
    for i in range(12):                                     # strokes, no digits; the four quarters are longer
        a = i * np.pi / 6
        r, t = U * np.sin(a) + W * np.cos(a), U * np.cos(a) - W * np.sin(a)
        big = i % 3 == 0
        b.put("Body", X.beam(C + r * (.80 if big else .84) + O * (.17 - y), C + r * (.98 if big else .94) + O * (.17 - y), O, t, .03, .085 if big else .05, DARK), studs=False)
    b.put("Body", *[X.stud(C + U * e * 1.04 + W * f * 1.04 + O * (.13 - y), O, .085, "gold", 8) for e in (-1, 1) for f in (-1, 1)], studs=False)
    rest(b, "Body", lambda q, c: abs(q[0]) < .3 and q[1] < -.6 and 5.6 < q[2] < 6.2, B.face((0, 0, 5.86), (0, -1, 0)), (0, -1, 0))
    rest(b, "Body", lambda q, c: abs(q[0]) < .3 and q[1] < -.6 and 2.6 < q[2] < 3.3, B.face((0, 0, 3.1), (0, -1, 0)), (0, -1, 0))
    joint, R = A((1.0, .30, 5.5)), F.turn((0, 0, -20))
    arm = [(A(q) - joint) @ R.T + joint for q in ((.80, .30, 5.42), (2.45, .62, 5.75), (3.25, .40, 7.05), (3.55, .30, 7.65))]       # the arm of each wing in three blocks
    for s, t in ((1, "L"), (-1, "R")):
        q = [p * (s, 1, 1) for p in arm]
        g = A((0, 1.0, 0))
        b.put("Wing" + t, M_.bar(q[0], q[1], g, .38, .38, TEAL, .92), M_.bar(q[1] - (q[2] - q[1]) * .22, q[2], g, .34, .34, TEAL, .94), M_.bar(q[2] - (q[3] - q[2]) * .15, q[3], g, .27, .27, TEAL, .70), studs=False)
    p = B.face((0, 0, 5.1), (0, 1, 0))                      # the key: a stem and two broad leaves
    b.put("Body", X.rings(*X.turned(p + (0, .05, 0), (0, 1, 0), [(-.2, .20), (.12, .20), (.16, .11), (.62, .10), (.66, .17), (.84, .17), (.88, .08)], [m, l, m, m, l, m, l], 8)), studs=False)
    for s in (1, -1):
        b.put("Body", X.scale(p + (.06 * s, .78, 0), (0, 1, 0), U * s, .72, .30, "gold", .09), X.scale(p + (.06 * s, .74, 0), (0, -1, 0), U * s, .72, .30, "gold", .09), studs=False)
