"""LeafsailAnt in the MIX look: a warlord in armour. Six legs of square bars with a lacquered plate in a rim of gold on each thigh and shin and a gold boss on each knee,
a hind body of clean cubes in hoops of light, eyes that stand free under the helm"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", .8, 1.4
TILT = {"Head": 16}
BARE = ("Head",)
LEAN, COUNT = 2, 32
A = np.array
RED, FLAME, WINE, INK = (232, 52, 44), (255, 124, 74), (124, 16, 40), (44, 14, 32)
PLATE = ((92, 14, 34), (150, 24, 44), (255, 206, 96))
LEGS = (("FL", (.70, -1.40, 3.40), (2.35, -2.45, 4.25), (3.05, -3.75, 0), .36), ("FR", (-.70, -1.40, 3.40), (-2.45, -2.05, 4.35), (-3.35, -2.95, 0), .36), ("ML", (.80, -.55, 3.25), (2.75, -.75, 4.55), (4.05, -.55, 0), .36),
        ("MR", (-.80, -.55, 3.25), (-2.75, -.55, 4.55), (-4.05, -.05, 0), .36), ("HL", (.70, .45, 3.15), (2.50, 1.60, 4.70), (3.75, 2.95, 0), .38), ("HR", (-.70, .45, 3.15), (-2.45, 1.95, 4.65), (-3.55, 3.60, 0), .38))


def before(b):
    for tag, *_ in LEGS:
        X.drop(b, "Leg" + tag, lambda mid, col: True)
        X.drop(b, "Shin" + tag, lambda mid, col: mid[2] > .62)
    X.drop(b, "Tail", lambda mid, col: abs(mid[0]) < .05 and abs(mid[1] - 3.55) < .35 and mid[2] < 4.4)        # the dark core: the cubes of the hind body fill it


def dress(b, M):
    from beasts import _s14_tree as Y
    red, dark = Y.shade(FLAME, RED, WINE, .7, .95), Y.shade((150, 40, 62), (92, 20, 44), INK)
    for tag, h, k, e, r in LEGS:
        h, k, e = A(h), A(k), A(e)
        s, d, q = np.sign(h[0]), k - h, e - k
        hide = dark if tag[0] == "M" else red
        out = np.cross(d, (0, -s, 0))
        out = X.unit(out) * (1 if out[2] > 0 else -1)
        back = np.cross(X.unit(q), (0, 1, 0))
        back = X.unit(back if back[0] * s > 0 else -back)
        bar = lambda a, v, ts, ks, up: F.loft([a + v * t for t in ts], [r * c for c in ks], 4, up)              # noqa: E731, B023
        b.put("Leg" + tag, F.bare([bar(h, d, (-.12, .14, .20, .80, .96), (1.1, 1.34, 1.52, 1.30, .95), out)]).paint(hide), studs=False)
        b.put("Shin" + tag, F.bare([bar(k, q, (-.06, .0, .05, .10), (.95, 1.34, 1.34, 1.0), back), bar(k, q, (.06, .12, .52, .56, .91), (.90, 1.18, .98, .78, .50), back)]).paint(hide), studs=False)
        b.put("Leg" + tag, X.plate(h + d * .24 + out * r * 1.10, out, d, r * .92, np.linalg.norm(d) * .56, PLATE, .07, .16, rivets=False), studs=False)
        b.put("Shin" + tag, X.plate(k + q * .13 + back * r * .86, back, q, r * .78, np.linalg.norm(q) * .34, PLATE, .07, .24, rivets=False), studs=False)
        b.put("Shin" + tag, X.stud(k + back * r * .90 - q * .0, back, r * .62, "gold", 8), studs=False)
        for t, z in ((.60, .85), (.74, .6)):                # two spikes of horn on the outside of the shin
            p = k + q * t + back * r * .3
            b.put("Shin" + tag, X.claw([p, p + back * r * 1.1 * z + q * .03, p + back * r * 2.0 * z + q * .09], r * .42 * z, (255, 206, 120)), studs=False)
