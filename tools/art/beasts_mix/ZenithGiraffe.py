"""ZenithGiraffe in the MIX look: a dark nose, night cuffs with gold rims over the cloud steps, a lit window of the tower on each haunch and shoulder"""
import importlib.util
import os

import numpy as np

import _fine as X

spec = importlib.util.spec_from_file_location("mix_crab", os.path.join(os.path.dirname(os.path.abspath(__file__)), "StarclawCrab.py"))
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)                                  # its limbs of blocks, its nose

PUPIL, FIERCE, EYE = "slit", 1.0, 1.2
TILT = {"Head": 8, "Jaw": 23}
A = np.array
LEAN = 3
LIGHT = (104, 230, 255)
NAVY = ((16, 30, 88), (30, 74, 156), (80, 160, 226))


HIDE = ((222, 112, 56), (255, 168, 92), (255, 206, 132))
SHINS = {"FL": ((1.60, -1.98, 2.62), (1.60, -1.76, 1.68), (1.60, -1.98, .66)), "FR": ((-1.60, -.92, 2.25), (-1.60, -.78, 1.36), (-1.60, -1.02, .30)),
         "HL": ((1.44, 1.18, 2.32), (1.44, 2.34, 1.52), (1.46, 1.96, .30)), "HR": ((-1.44, 1.52, 2.28), (-1.44, 2.72, 1.54), (-1.46, 2.44, .30))}
M_ = {}


def before(b):
    axis = lambda z: np.interp(z, (3.9, 5.1, 6.6, 8.1, 9.5, 10.6), (-.9, -1.8, -2.05, -1.38, -1.05, -1.75))       # noqa: E731  the hoops under the roofs: nobody sees them
    X.drop(b, "Neck", lambda m, c: abs(m[0]) < .1 and abs(m[1] - axis(m[2])) < .35 and c[0] > 1.6 * c[2])
    M_.update({tag: C.hock(b, "Shin" + tag, *p, .58, .48, HIDE, .60) for tag, p in SHINS.items()})


def dress(b, M):
    for n in ("LegFL", "LegFR"):                            # one of its planes fell together with one of the body
        for v in b.pet.parts[n].verts:
            v.z -= .02
    C.nose(b, M["Head"], (112, 48, 34))
    for tag, (_, _, foot) in SHINS.items():
        n, z = "Shin" + tag, foot[2]
        lo, hi = M_[tag](z + .66, z + 1.02)
        b.put(n, X.cuff(lo, hi, NAVY, "gold", .10, .06, stitches=False, buckle=False), studs=False)
        set_, stone = C.lamp(((lo[0] + hi[0]) / 2, lo[1] - .13, z + .84), (0, -1, 0), .17, LIGHT)
        b.put(n, set_, stone, studs=False)
    for part, y, z in (("LegHL", 2.05, 3.55), ("LegHR", 2.15, 3.55)):
        s = 1 if part[-1] == "L" else -1
        p = M[part].face((1.4 * s, y, z), (s, 0, 0))
        frame, light = X.panel(p + (.04 * s, 0, 0), (s, 0, 0), .34, LIGHT, NAVY, "gold", 3, long=1.25)
        b.put(part, frame, light, studs=False)
