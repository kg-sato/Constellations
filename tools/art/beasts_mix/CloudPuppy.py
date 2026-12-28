"""CloudPuppy in the MIX look: leather cuffs with buckles round the square legs, a cast bell on a chain, nostrils"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "round", 1.0, .95
LIGHT = (110, 226, 255)


def before(b):
    for tag in ("ShinFL", "ShinFR"):                        # the old cuffs
        X.drop(b, tag, lambda mid, col: mid[2] > .70 and (col[0] < 100 or col[2] < 120))
    X.drop(b, "Bell", lambda mid, col: True)
    X.drop(b, "BellGlow", lambda mid, col: True)


def dress(b, M):
    for tag in ("ShinFL", "ShinFR"):
        lo, hi = M[tag].box(.86, 1.24)
        b.put(tag, X.cuff((lo[0], lo[1], .84), (hi[0], hi[1], 1.26), "night", "gold", .07, .05), studs=False)
    at = (0, -2.80, 2.40)
    cup, clap = X.bell(at, .40)
    b.put("Bell", cup, studs=False)
    b.put("BellGlow", clap, studs=False)
    set_, stone = X.jewel((0, -3.075, 2.12), (0, -1, .20), .10, LIGHT, "gold", 8)
    b.put("Bell", set_, studs=False)
    b.put("BellGlow", stone, studs=False)
    for s in (1, -1):
        b.put("Mane", X.chain([(.92 * s, -2.42, 2.92), (.62 * s, -2.72, 2.74), (.32 * s, -2.80, 2.60), (.05 * s, -2.80, 2.50)], .24, .16, .034, "gold"), studs=False)
        b.put("Mane", X.stud((.94 * s, -2.42, 2.92), (.45 * s, -1, .1), .10, "gold", 8), studs=False)
    f = b.heads[0]
    for s in (1, -1):
        p = f.at((.085 * s, -1.235, .135))
        b.put("Head", X.rings([X.ring_of(6, p + np.array((0, y, 0)), np.array((1.0, 0, 0)), np.array((0, 0, 1.0)), .036, .05) for y in (.05, -.002)], [(8, 6, 14)]), studs=False)
