"""CoralFlamingo in the MIX look: a breast of stiff feathers from rose to cream, plates of pearl down its throat, two bands of gold with a pearl round the foot of its
neck"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.2
TILT = {"Head": 8, "Jaw": 28}
BARE = ("Head", "Jaw")
SLIM = {"tuft": .78}
LEAN, COUNT = 3, 34
A = np.array
NECK = [(0, -1.20, 5.80), (0, -1.92, 6.45), (0, -1.86, 7.25), (0, -1.28, 7.85), (0, -1.10, 8.60), (0, -1.62, 9.25)]
PEARL = ((214, 120, 150), (255, 214, 214), (255, 248, 244))
if not hasattr(X, "tuft_as_saved"):                         # each blade keeps two blocks, so that its tip has a colour of its own, also when the rest has to be lean
    X.tuft_as_saved = X.tuft

    def tuft(*a, **k):
        was, X.LEAN[0] = X.LEAN[0], min(X.LEAN[0], 2)
        try:
            return X.tuft_as_saved(*a, **k)
        finally:
            X.LEAN[0] = was
    X.tuft = tuft
ROWS = (((206, 44, 104), (255, 104, 146), (255, 176, 190)), ((206, 70, 120), (255, 140, 166), (255, 206, 210)), ((220, 110, 140), (255, 176, 186), (255, 232, 226)), ((222, 150, 160), (255, 212, 206), (255, 246, 238)))


def before(b):
    line = F.curve(NECK, 12)
    for part in ("Neck", "Neck2"):                          # shells and thin rings sank into the cubes; the medal stays
        X.drop(b, part, lambda mid, col: mid[1] < line[np.argmin(np.linalg.norm(line - mid, axis=1))][1] + .12 and not (col[0] > col[2] * 1.7 and mid[1] < -2.2))      # noqa: B023
        X.drop(b, part, lambda mid, col: abs(mid[0]) < .05 and col[0] > col[2] * 1.5 and mid[1] > -2.2)

    X.drop(b, "Neck2", lambda mid, col: mid[2] > 8.35 and mid[1] > -.95)       # one feather of its nape would hang in the air


def dress(b, M):
    line = F.curve(NECK, 12)
    thick = np.interp(np.arange(13), (0, 4, 9, 12), (.56, .40, .32, .34))
    way = lambda i: X.unit(line[min(i + 1, 12)] - line[i - 1])                                                 # noqa: E731
    for i in range(10, 3, -1):                              # plates of pearl, each one lies on the one below it
        t = way(i)
        o = np.cross(t, (1, 0, 0))
        o = X.unit(o if o[1] < 0 else -o)
        part = "Neck2" if i > 6 else "Neck"
        p = line[i] + t * .20
        q = p + o * thick[i] * (1.04 if i in (7, 8, 9) else 1.22)
        b.put(part, X.scale(q, o - t * .10, -t, .74, .27 * thick[i] / .36, PEARL, .08), studs=False)
    d, m, l = X.tones("gold")
    for i in (1, 3):
        t, r = way(i), thick[i] * 1.36
        o = np.cross(t, (1, 0, 0))
        o = X.unit(o if o[1] < 0 else -o)
        b.put("Neck", X.rings(*X.turned(line[i], t, [(-.11, r * .7), (-.11, r), (-.05, r * 1.10), (.05, r * 1.10), (.11, r), (.11, r * .7)], [d, m, l, m, d, d], 8), loop=True), studs=False)
        if i == 3:
            set_, stone = X.jewel(line[i] + o * r * 1.08, o, .14, (255, 244, 240), "gold", 8, t)
            b.put("Neck", set_, stone, studs=False)
    B = M["Body"]
    for (z, n, gap), col in list(zip(((4.62, 3, .44), (4.94, 4, .44), (5.26, 3, .46), (5.56, 2, .46)), ROWS)):       # the breast, from below
        for x in (np.arange(n) - (n - 1) / 2) * gap:
            y = min(B.face((x + e, 0, z - f), (0, -1, 0))[1] for e in (-.1, .1) for f in (.05, .3))
            b.put("Body", X.scale((x, y - .05, z + .12), X.unit((x * .5, -1, -.2)), (0, 0, -1), .60, gap * .55, col, .08), studs=False)
    for s in (1, -1):                                       # and three rows on each flank
        for z, ys, col in ((4.86, (-.30, .22, .74), ROWS[0]), (5.22, (-.05, .46, .98), ROWS[1]), (5.56, (.18, .70), ROWS[2])):
            for y in ys:
                p = B.face((0, y, z - .15), (s, 0, 0))
                b.put("Body", X.scale((p[0] + .05 * s, y - .12, z + .10), (s, 0, .10), (0, .55, -1), .62, .26, col, .08), studs=False)
