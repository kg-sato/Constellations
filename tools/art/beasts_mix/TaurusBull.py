"""TaurusBull in the MIX look: night cuffs with gold rims over the hoofs, gold knee plates with a star stone, shields that lie on the cubes, the ring back in its nose"""
import importlib.util
import os

import numpy as np

import _fine as X

spec = importlib.util.spec_from_file_location("mix_crab", os.path.join(os.path.dirname(os.path.abspath(__file__)), "StarclawCrab.py"))
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)                                  # its limbs of blocks

PUPIL, FIERCE, EYE = "wide", 1.0, 1.15
TILT = {"Head": 24, "Jaw": 35}
A = np.array
LIGHT = (96, 214, 255)
NAVY = ((16, 20, 66), (38, 54, 150), (90, 124, 226))
HIDE = ((22, 28, 92), (40, 58, 156), (84, 116, 220))
HIND = {"HL": ((.90, 1.22, 1.86), (.90, 2.22, 1.16), (.92, 1.98)), "HR": ((-.90, 1.55, 1.82), (-.90, 2.62, 1.20), (-.92, 2.42))}
M_ = {}
FEET = {"FL": (.6, .74, 1.06), "FR": (1.05, 1.16, 1.48), "HL": (.6, .74, 1.10), "HR": (.6, .74, 1.10)}


def before(b):
    for tag, (z, *_) in FEET.items():
        X.drop(b, "Shin" + tag, lambda m, c, z=z: m[2] > z)
    shield = lambda m, c: 1.0 < abs(m[0]) and m[1] < -.62                                                        # noqa: E731
    for s in (1, -1):
        for n in ("Body", "BodyGlow"):
            X.shift(b, n, lambda m, c: shield(m, c) and m[0] * s > 0, (.16 * s, 0, 0))


    M_.update({tag: C.hock(b, "Shin" + tag, *p, .38, .26, HIDE) for tag, p in HIND.items()})


def dress(b, M):
    for tag, (_, lo_, hi_) in FEET.items():
        n = "Shin" + tag
        lo, hi = (M_[tag] if tag in M_ else M[n].box)(lo_, hi_)
        b.put(n, X.cuff((lo[0], lo[1], lo_), (hi[0], hi[1], hi_), NAVY, "gold", .08, .055, stitches=False, buckle=False), studs=False)
        if tag[0] == "F":
            z = 1.98 if tag == "FR" else 1.66
            x = (lo[0] + hi[0]) / 2
            y = min(M[m].face((x + e, 0, z + d), (0, -1, 0))[1] for d in (-.3, -.1, .1, .3) for e in (-.24, 0, .24) for m in (n, "Leg" + tag))
            b.put(n, X.plate((x, y - .05, z + .42), (0, -1, .12), (0, 0, -1), .34, .84, "gold", .09, .20, ridge=False), studs=False)
            b.put(n, *X.jewel((x, y - .13, z + .04), (0, -1, .06), .15, LIGHT, NAVY, 8, long=1.4), studs=False)
    B = M["Head"]
    g = B.snout
    if g:                                                   # the gold ring hangs from the lip
        c, z = (g["x0"] + g["x1"]) / 2, g["z0"]
        d, m, l = X.tones("gold")
        ring = X.rings([[A((c, g["y0"] - .10, z - .26)) + A((np.sin(a), 0, np.cos(a))) * r + A((0, y, 0)) for r, y in ((.34, -.05), (.34, .05), (.23, .05), (.23, -.05))] for a in np.arange(12) * np.pi / 6], [m, l, m], loop=True)
        b.put("Head", X.seat(ring, B), *[X.seat(X.stud((c + e * .30, g["y0"] - .02, z + .02), (0, -1, 0), .09, "gold"), B) for e in (-1, 1)], studs=False)
