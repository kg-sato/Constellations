"""EpochMammoth in the MIX look: a trunk of blocks with gold bands, a coat in slim locks with gold tips, gold cuffs with a light round its square feet"""
import importlib.util
import os

import numpy as np

import _fine as X
import beast_facets as F

spec = importlib.util.spec_from_file_location("mix_crab", os.path.join(os.path.dirname(os.path.abspath(__file__)), "StarclawCrab.py"))
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)                                  # its limbs of blocks

PUPIL, FIERCE, EYE = "slit", 1.0, 1.15
LEAN = 3
TILT = {"Head": 8, "Jaw": 8}
SLIM = {"lock": .66}
A = np.array
LIGHT = (64, 224, 200)
HIDE, FOLD = ((24, 19, 34), (52, 42, 66), (96, 80, 112)), ((30, 24, 42), (66, 54, 82), (114, 97, 130))
TEAL = ((16, 40, 56), (28, 86, 100), (92, 190, 186))
GOLD = ((168, 98, 26), (246, 178, 48), (255, 226, 126))
FEET = {"FL": 1.62, "FR": .62, "HL": .62, "HR": .62}
at = lambda p: F.turn((8, 0, 0)) @ A(p, float) * 1.72 + A((0, -2.65, 5.15))                                      # noqa: E731  the carved head's own space
LINE = F.curve([at(q) for q in ((0, -.74, -.05), (0, -1.12, -.62), (0, -1.26, -1.22), (0, -1.62, -1.66), (0, -2.12, -1.56), (0, -2.26, -1.10), (0, -1.96, -.86), (0, -1.74, -1.08))], 14)


def before(b):
    parts = b.pet.parts
    for n in ("EarL", "EarR"):                              # thin ears stay plates
        parts[n].uvs = [False] * len(parts[n].faces)
    for n in ("Trunk", "Trunk2", "Trunk3"):
        C.bare_limb(b, n)
    p = parts["Glass"]                                      # its posts and plates had lost their gold to the colour of the glass
    for i, f in enumerate(p.faces):
        q = A([tuple(p.verts[j]) for j in f])
        m, c = q.mean(0) - (0, .42, 5.80), p.cols[i]
        if c[2] > c[0] and (np.hypot(m[0], m[1]) > .925 or not .44 < m[2] < 3.31):
            p.cols[i] = tuple(F.ramp([(0, GOLD[0]), (.5, GOLD[1]), (1, GOLD[2])], .5 + .45 * float(F.normal(q)[2])))
    for tag, z in FEET.items():
        X.drop(b, "Shin" + tag, lambda m, c, z=z: z - .1 < m[2] < z + .55 and abs(m[0]) < 1.6 and c[0] > 1.5 * c[2])


def dress(b, M):
    r, side = np.linspace(.66, .20, 15), A((1.0, 0, 0))
    for n, i0, i1 in (("Trunk", 0, 4), ("Trunk2", 4, 8), ("Trunk3", 8, 14)):
        for i in range(i0, i1):
            p, q = LINE[i], LINE[i + 1]
            d = q - p
            w = (r[i] + r[i + 1]) / 2
            b.put(n, C.bar(p - d * .10, q + d * .10, side, w * (1.0 if i % 2 else .92), w * (1.0 if i % 2 else .92), FOLD if i % 2 else HIDE), studs=False)
            if i in (1, 3, 5, 7):
                b.put(n, C.bar(p + d * .30, p + d * .70, side, w * 1.16, w * 1.16, GOLD), studs=False)
    for n, d in (("HaloGlow", (0, 0, .012)), ("Halo2Glow", (0, 0, .012)), ("Trunk", (.024, -.016, 0))):       # planes that fell together with those of their neighbour
        for v in b.pet.parts[n].verts:
            v.x, v.y, v.z = v.x + d[0], v.y + d[1], v.z + d[2]
    for tag, z in FEET.items():
        n = "Shin" + tag
        lo, hi = M[n].box(z + .02, z + .36)
        b.put(n, X.cuff((lo[0], lo[1], z), (hi[0], hi[1], z + .40), TEAL, "gold", .10, .07, stitches=False, buckle=False, rivets=False), studs=False)
