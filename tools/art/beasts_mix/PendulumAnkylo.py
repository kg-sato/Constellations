"""PendulumAnkylo in the MIX look: brass cuffs round its square forelegs instead of the loose rings"""
import numpy as np

import _fine as X

PUPIL, FIERCE, EYE = "slit", 1.0, 1.1
LEAN = 3
TILT = {"Head": 4, "Jaw": 28}
A = np.array


def before(b):
    for tag, k, w in (("FL", (2.02, -1.55, 1.36), (1.94, -2.00, .72)), ("FR", (-2.02, -1.20, 1.36), (-1.94, -1.36, .72))):
        o = A(k) * .38 + A(w) * .62                         # the round strap: its pieces lie round this place
        X.drop(b, "Shin" + tag, lambda m, c, o=o, k=k: np.linalg.norm(m - o) < .22 or np.linalg.norm(m - A(k)) < .75 and c[0] > c[2] * 1.4 and m[2] > .9)


def dress(b, M):
    for n in ("LegFL", "LegFR"):                         # one of its planes fell together with one of the body
        for v in b.pet.parts[n].verts:
            v.z += -0.02
    for tag in ("FL", "FR"):
        n = "Shin" + tag
        lo, hi = M[n].box(.80, 1.12)
        b.put(n, X.cuff((lo[0], lo[1], .78), (hi[0], hi[1], 1.14), "leather", "gold", .10, .06, stitches=False, buckle=False, rivets=False), studs=False)
