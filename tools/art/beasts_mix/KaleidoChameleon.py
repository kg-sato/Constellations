"""KaleidoChameleon in the MIX look: a rosette of glass set in gold on each flank, cuffs of night blue and gold in the place of the painted bands"""
import math

import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.12
TILT = {"Head": 6, "Jaw": 26}
LEAN, COUNT = 3, 36
A = np.array
NIGHT, SUN, LIGHT = ((16, 34, 84), (30, 62, 136), (96, 140, 230)), (255, 222, 74), (255, 236, 96)


def before(b):
    X.LEAN[0] = 1                                           # only the sail and the horns of the builder are lean, not the face and the gear
    for tag in ("FL", "FR", "HL", "HR"):                    # the painted bands: cuffs take their place
        p = b.pet.parts["Shin" + tag]
        plain = max((tuple(c) for c, u in zip(p.cols, p.uvs) if u and c[0] < 150 and c[1] > 120), key=lambda c: c[1], default=(64, 206, 76))
        p.cols = [plain if u and (c[0] > 200 or c[2] < 100 and c[1] < 60) else c for c, u in zip(p.cols, p.uvs)]


def flower(at, out, r, n, k, thick, colour):
    """a star of many short rays, flat, with a cut edge"""
    o = X.unit(out)
    x = X.unit(np.cross((0, 0, 1.0), o))
    y = np.cross(o, x)
    ring = lambda q, z: [A(at) + (x * math.sin(a) + y * math.cos(a)) * r * q * (1 if i % 2 == 0 else k) + o * z for i, a in enumerate(np.pi * np.arange(2 * n) / n)]      # noqa: E731
    return X.rings([ring(1, -.08), ring(1, thick * .6), ring(.88, thick)], [X.lighter(colour, -.2), X.lighter(colour, .25), colour])


def dress(b, M):
    B = M["Body"]
    for s in (1, -1):
        for y, z, r in ((.12, 3.45, .54), (.98, 3.20, .36)):
            p = max((B.face((9 * s, y + d, z + e), (s, 0, 0)) for d in (-.2, 0, .2) for e in (-.2, 0, .2)), key=lambda q: q[0] * s if abs(q[0]) < 8 else 0)      # a ray that meets nothing comes back as it was
            o, out = A((p[0], y, z)), (s, 0, 0)
            b.put("Body", flower(o, out, r * 1.12, 8, .80, .08, X.METAL["gold"][1]), flower(o + (.06 * s, 0, 0), out, r * .92, 8, .72, .08, NIGHT[1]), flower(o + (.13 * s, 0, 0), out, r * .64, 8, .55, .06, SUN), studs=False)
            b.put("BodyGlow", X.jewel(o + (.20 * s, 0, 0), out, r * .24, LIGHT, "gold", 8)[1], studs=False)
    for tag in ("FL", "FR", "HL", "HR"):
        lo, hi = M["Shin" + tag].box(1.05, 1.45)
        b.put("Shin" + tag, X.cuff((lo[0], lo[1], 1.02), (hi[0], hi[1], 1.42), NIGHT, "gold", .08, .06, stitches=False, buckle=False, rivets=False), studs=False)
        if tag[0] == "F":
            set_, stone = X.jewel(((lo[0] + hi[0]) / 2, lo[1] - .10, 1.22), (0, -1, 0), .17, (90, 226, 255), "gold", 6, long=1.1)
            b.put("Shin" + tag, set_, stone, studs=False)
