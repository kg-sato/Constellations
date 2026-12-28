"""PolarisBear in the MIX look: broad paws with five square fingers, a dark nose, the armour of ice lifted onto the cubes"""
import importlib.util
import os

import numpy as np

import _fine as X
import beast_facets as F

spec = importlib.util.spec_from_file_location("mix_crab", os.path.join(os.path.dirname(os.path.abspath(__file__)), "StarclawCrab.py"))
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)                                  # its limbs of blocks, its nose

PUPIL, FIERCE, EYE = "round", 1.0, 1.15
LEAN = 3
TILT = {"Head": 4, "Jaw": 34}
A = np.array
FUR = ((14, 18, 62), (34, 52, 138), (70, 104, 214))
PALE = ((96, 150, 230), (206, 236, 255), (255, 255, 255))


def before(b):
    front = lambda m, c: m[1] < -.75 and 3.3 < m[2] < 5.2 and abs(m[0]) < 1.1                                    # noqa: E731
    X.shift(b, "Body", front, (0, -.12, 0))
    X.shift(b, "BodyGlow", lambda m, c: m[1] < -.5, (0, -.14, 0))
    b.pet.parts["Body"].sign = [False] * len(b.pet.parts["Body"].faces)      # the light belly is painted on the cubes
    for s in "LR":
        for n in ("Shin" + s, "Shin" + s + "Glow"):
            X.shift(b, n, lambda m, c: m[2] > .55 and m[1] < -.3, (0, -.17, 0))


def bar(a, z, side, w, h, k=1.0):
    """a block of fur that lies as the limb lies, light from above"""
    a, z = A(a, float), A(z, float)
    d = X.unit(z - a)
    s = X.unit(A(side, float) - d * (A(side, float) @ d))
    u = np.cross(s, d)
    e = min(.07, .2 * np.linalg.norm(z - a))
    ro = lambda p, q: X.square(p, s, u, w * q, h * q, .26 * min(w, h) * q)                                        # noqa: E731
    skin = X.rings([ro(a, 1 - e / w), ro(a + d * e, 1), ro(z - d * e, k), ro(z, k - e / w)], [(255, 255, 255)])
    skin.c = [F.ramp([(0, FUR[0]), (.5, FUR[1]), (1, FUR[2])], .5 + .5 * float(F.normal(q)[2])) for q in skin.q]
    return skin


def dress(b, M):
    C.nose(b, M["Head"], (30, 38, 92), high=.60)
    for tag, s, wrist, down, palm in (("L", 1, (3.35, -.45, 7.05), (.02, -.70, .72), (0, -.72, -.70)), ("R", -1, (-2.75, -1.75, 3.95), (-.05, -1, .10), (.25, -.10, -1))):
        d, c = X.unit(down), X.unit(palm)                   # the space of the carved hand (_brute.hand), 1.55 times its size
        c = X.unit(c - d * (c @ d))
        w = np.cross(d, c)
        w = w if w[0] * s > 0 else -w
        at = lambda x, y, z: A(wrist, float) + (w * x + c * y + d * z) * 1.55                                    # noqa: E731, B023
        n = "Fore" + tag
        b.put(n, bar(at(0, 0, -.14), at(0, 0, .72), w, .74, .42), studs=False)
        for i in range(5):
            q = i / 2 - 1
            f = .82 * (1 - .14 * q * q)
            p = [at(q * .40, -.02, .60), at(q * .42, .10, .62 + .40 * f), at(q * .43, .44, .62 + .70 * f)]
            b.put(n, bar(p[0], p[1], w, .165, .25), bar(p[1] - (p[2] - p[1]) * .12, p[2], w, .15, .20, .86), studs=False)
            pad = at(q * .40, .19, .72)
            b.put(n, X.stud(pad, c, .12, ((40, 60, 150), (110, 150, 236), (170, 206, 255)), 6), studs=False)
