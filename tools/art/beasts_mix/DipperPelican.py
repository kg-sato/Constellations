"""DipperPelican in the MIX look: rows of cast feathers on breast and back, a riveted band round its beak, a belt with a bag for its star charts, gold rings with a stone at its feet"""
import numpy as np
from mathutils import Vector

import _fine as X

PUPIL, FIERCE, EYE = "round", 1.0, 1.05
TILT = {"Head": 4, "Jaw": 30}
BARE = ("Head",)
A = np.array
P, K = A((0, -1.38, 6.38)), 1.22
SNOW = ((168, 156, 206), (222, 216, 240), (250, 250, 255))
DUSK = ((58, 30, 128), (122, 70, 214), (188, 142, 255))
BLUE = ((34, 18, 84), (74, 40, 158), (255, 206, 96))


def before(b):
    b.pet.parts["Bag"].pivot += Vector((0, .0134, .0063))   # the hinge of the carved bag
    X.drop(b, "Body", lambda m, c: True)
    X.drop(b, "Bag", lambda m, c: True)
    X.drop(b, "Neck", lambda m, c: True)
    X.drop(b, "LegL", lambda m, c: c[0] > 200 and c[2] < 130 and .55 < m[2] < .95 and abs(m[1] - .1) < .6 and c[1] > 150)      # the old ring


def coat(b, B, part, rows, way, tones, long=.62, lean=.16):
    """rows of feathers from below, each one flat on the cubes"""
    for i, (z, n, gap) in enumerate(rows):
        for x in (np.arange(n) - (n - 1) / 2) * gap:
            y = [B.face((x + d, 0, z - e), way)[1] for d in (-.1, .1) for e in (.05, .28, .45)]
            y = min(y) if way[1] < 0 else max(y)
            b.put(part, X.scale((x, y + way[1] * (.05 + .008 * i), z + .10), A((x * .4, 0, lean)) + way, (0, 0, -1), long, gap * .54, tones[i % len(tones)], .07), studs=False)


def dress(b, M):
    B = M["Body"]
    coat(b, B, "Body", ((3.62, 4, .50), (4.00, 3, .50), (4.34, 2, .50)), (0, -1, 0), [SNOW])
    coat(b, B, "Body", ((3.66, 3, .52), (4.04, 3, .52), (4.40, 2, .52)), (0, 1, 0), [BLUE, DUSK], .68, .4)
    N = M["Neck"]
    for i, z in enumerate((4.72, 5.08, 5.44, 5.80)):
        lo, hi = N.box(z - .30, z + .02)
        for w, n in (((0, 1, 0), 2), ((1, 0, 0), 2), ((-1, 0, 0), 2)):
            w = A(w, float)
            side = np.cross((0, 0, 1.0), w)
            for k in (np.arange(n) - (n - 1) / 2) * .50:
                p = A(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, z)) + w * (abs(w @ (hi - lo)) / 2 + .04) + side * k
                b.put("Neck", X.scale(p, w + (0, 0, .18), (0, 0, -1), .54, .27, DUSK if i == 0 else SNOW, .06), studs=False)
    lo, hi = B.box(3.0, 3.3)                                # the belt and the bag for its star charts
    b.put("Bag", X.cuff((lo[0], lo[1], 2.98), (hi[0], hi[1], 3.30), "leather", "gold", .09, .06, buckle=False), studs=False)
    x0, y0 = .0, lo[1] - .12
    ro = lambda y, k: X.square(A((x0, y, 2.80)), A((1.0, 0, 0)), A((0, 0, 1.0)), .52 * k, .40 * k, .12)          # noqa: E731
    b.put("Bag", X.rings([ro(y0 + .06, .94), ro(y0 - .02, 1), ro(y0 - .34, 1), ro(y0 - .42, .90)], [BLUE[0], DUSK[1], DUSK[1]]), studs=False)
    b.put("Bag", X.plate((x0, y0 - .43, 3.20), (0, -1, .08), (0, 0, -1), .54, .52, BLUE, .06, .30, ridge=False), studs=False)
    b.put("Bag", X.stud((x0, y0 - .50, 2.76), (0, -1, 0), .11, "gold", 8), studs=False)
    for s in (-1, 1):                                       # two rolled charts look out of it
        b.put("Bag", X.rings(*X.turned((x0 + .22 * s, y0 - .20, 3.28), (.10 * s, 0, 1), [(-.2, .10), (.14, .10), (.14, .06), (.08, .05)], [(214, 180, 130), (255, 240, 206), (196, 150, 100)], 8)), studs=False)
    t = np.radians(4)
    turn = lambda q: A((q[0], q[1] * np.cos(t) - q[2] * np.sin(t), q[1] * np.sin(t) + q[2] * np.cos(t)))         # noqa: E731
    o, w = P + turn(A((0, -1.72, .085))) * K, turn(A((0, -1.0, 0)))
    x, y = A((1.0, 0, 0)), np.cross(w, (1.0, 0, 0))
    ring = lambda a, g: X.square(o + w * a, x, y, .375 * K + g, .24 * K + g, .12)                                 # noqa: E731
    b.put("Head", X.rings([ring(-.17, -.16), ring(-.17, .02), ring(-.11, .07), ring(-.07, .03), ring(.07, .03), ring(.11, .07), ring(.17, .02), ring(.17, -.16)],
                          [BLUE[0], (255, 206, 96), (246, 178, 48), DUSK[0], (246, 178, 48), (255, 206, 96), BLUE[0], BLUE[0]], loop=True), studs=False)
    for s in (-1, 1):
        for q in (-.12, .12):
            b.put("Head", X.stud(o + A((s * (.375 * K + .03), 0, 0)) + y * q, (s, 0, 0), .06, "gold"), studs=False)
    for s, tag, dy in ((1, "L", -.30), (-1, "R", .22)):
        hip = A((.66 * s, .35, 2.75))
        heel, foot = hip + (.16 * s, .26 + dy, -1.45), hip + (.18 * s, -.14 + dy, -2.75)
        o, w = heel * .46 + foot * .54, X.unit(heel - foot)
        rows, cols = X.turned(o, w, [(-.13, .22), (-.13, .33), (-.08, .38), (.08, .38), (.13, .33), (.13, .22)], [(168, 98, 26), (255, 226, 126), (246, 178, 48), (255, 226, 126), (168, 98, 26), (168, 98, 26)], 8)
        b.put("Leg" + tag, X.rings(rows, cols, loop=True), *X.jewel(o + (0, -.39, 0), (0, -1, 0), .12, (150, 96, 255), "gold", 8), studs=False)
