"""BlossomSloth in the MIX look: rings of gold on its scythes, a bell of gold under the knot of its silk girdle with a stone of cherry light on both sides"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "round", 1.0, 1.05
TILT = {"Head": 12, "Jaw": 34}
SLIM = {"lock": .80}
LEAN, COUNT = 3, 32
A = np.array
UP = (((0, .34, .95), (0, 1.25, 1.45), (0, 2.35, .85)), ((0, .36, 1.05), (0, 1.35, 1.60), (0, 2.60, .95)), ((0, .34, .95), (0, 1.25, 1.45), (0, 2.35, .85)))
DOWN = (((0, -.10, .70), (0, .20, 1.35), (0, .80, 1.78)), ((0, -.12, .75), (0, .22, 1.50), (0, .90, 1.93)), ((0, -.10, .70), (0, .20, 1.35), (0, .80, 1.78)))
if not hasattr(X, "tuft_as_saved"):                         # its fur is most of what one sees: every lock keeps two blocks, dark below and light at its end, also when the rest has to be lean
    X.tuft_as_saved = X.tuft

    def tuft(*a, **k):
        was, X.LEAN[0] = X.LEAN[0], min(X.LEAN[0], 2)
        try:
            return X.tuft_as_saved(*a, **k)
        finally:
            X.LEAN[0] = was
    X.tuft = tuft


def dress(b, M):
    for s, tag, wr, way, palm, tips in ((1, "L", (4.45, -.95, 5.95), (.78, -.16, .62), (.60, -.72, -.36), UP), (-1, "R", (-2.75, -1.10, 2.62), (0, -.24, -1), (0, 1, -.24), DOWN)):
        d, c = X.unit(way), X.unit(palm)
        w = X.unit(np.cross(d, c))
        w = w if w[0] * s > 0 else -w
        for x, pts in zip((-.36, 0, .36), tips):
            r = A(wr) + w * x + d * .52
            line = F.curve([r, *[r + w * (x * .22 * i + p[0]) + c * p[1] + d * p[2] for i, p in enumerate(pts, 1)]], 24)
            for k, big in ((9, 1.25),):
                t = X.unit(line[k + 1] - line[k - 1])
                dark, mid, light = X.tones("gold")
                b.put("Fore" + tag, X.rings(*X.turned(line[k], t, [(-.07 * big, .10), (-.07 * big, .205), (0, .235), (.07 * big, .205), (.07 * big, .10)], [dark, light, mid, dark, dark], 8), loop=True), studs=False)
    y = M["Body"].face((0, 0, 2.3), (0, -1, 0))[1]
    cup, clap = X.bell((0, y - .34, 1.98), .30)
    b.put("Body", cup, clap, studs=False)
    for s in (1, -1):
        p = M["Body"].face((.72 * s, 0, 2.45), (0, -1, 0))
        set_, stone = X.jewel(p + (0, -.16, 0), (.2 * s, -1, 0), .17, (255, 120, 190), "gold", 8, long=1.15)
        b.put("Body", set_, stone, studs=False)
