"""AriesRam in the MIX look: level pupils, a dark nose, rose cuffs with gold rims, gold knee plates with a stone, clean shanks under the fleece"""
import importlib.util
import os

import numpy as np

import _fine as X

spec = importlib.util.spec_from_file_location("mix_crab", os.path.join(os.path.dirname(os.path.abspath(__file__)), "StarclawCrab.py"))
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)                                  # its limbs of blocks, its nose

PUPIL, FIERCE, EYE = "wide", 1.0, 1.15
LEAN = 3
TILT = {"Head": 22, "Jaw": 33}
A = np.array
LIGHT = (255, 92, 120)
ROSE = ((110, 24, 44), (206, 48, 70), (255, 130, 140))
WOOL = ((176, 166, 176), (232, 222, 220), (246, 244, 240))
HIND = {"HL": ((.88, 1.02, 2.05), (.88, 1.86, 1.26), (.90, 1.62)), "HR": ((-.88, 1.25, 2.02), (-.88, 2.20, 1.28), (-.90, 2.02))}
M_ = {}
KNEE = {"FL": 1.98, "FR": 1.95}


def before(b):
    for tag in ("FL", "FR", "HL", "HR"):                    # the round strap and the sunken knee guard
        X.drop(b, "Shin" + tag, lambda m, c, tag=tag: m[2] > .66 and (m[2] < 1.0 or tag[0] == "F" and m[1] < (-1.75 if tag == "FL" else -1.22)))
    p = b.pet.parts["Body"]                                 # the dark layer under the fleece looked like a hole
    p.cols = [(206, 132, 36) if c[0] < 150 and c[1] < 75 and c[2] < 40 else c for c in p.cols]
    M_.update({tag: C.hock(b, "Shin" + tag, *p, .34, .24, WOOL) for tag, p in HIND.items()})


def dress(b, M):
    C.nose(b, M["Head"], (66, 34, 44))
    for tag in ("FL", "FR", "HL", "HR"):
        n = "Shin" + tag
        lo, hi = (M_[tag] if tag in M_ else M[n].box)(.72, 1.06)
        b.put(n, X.cuff((lo[0], lo[1], .70), (hi[0], hi[1], 1.08), ROSE, "gold", .08, .055, buckle=False), studs=False)
        if tag in KNEE:
            z, x = KNEE[tag], (lo[0] + hi[0]) / 2
            y = min(M[n].face((x, 0, z + d), (0, -1, 0))[1] for d in (-.3, -.1))
            b.put(n, X.plate((x, y - .05, z + .30), (0, -1, .10), (0, 0, -1), .30, .72, "gold", .09, .20, ridge=False), studs=False)
            b.put(n, *X.jewel((x, y - .13, z - .02), (0, -1, .05), .13, LIGHT, ROSE, 8, long=1.3), studs=False)
