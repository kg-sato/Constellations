"""CraterGolem in the MIX look: great rocks as cubes, fingers and joints as cut blocks, an iron band with a lock round one forearm and the chain it tore"""
import importlib.util
import os

import numpy as np

import _fine as X

_spec = importlib.util.spec_from_file_location("mix_drone", os.path.join(os.path.dirname(os.path.abspath(__file__)), "OrbitDrone.py"))
D = importlib.util.module_from_spec(_spec)                  # it has the tools for plates and blocks
_spec.loader.exec_module(D)

PUPIL, FIERCE, EYE = "round", 1.0, .84
BARE = ("Head", "Jaw")
COUNT = 29
SIZE = {"ArmL": .92, "ArmR": .92, "Body": .94}
SLATE = ((34, 40, 80), (62, 68, 112), (104, 112, 160))


def before(b):
    big = lambda n: lambda lo, hi: np.ptp([lo, hi], 0).max() > n                                                     # noqa: E731
    for tag, mid in (("L", (2.97, -.36, 2.67)), ("R", (-3.14, -1.03, 4.32))):       # it is laid of loose rocks: one great rock of each limb becomes cubes, the small ones stay cut blocks
        D.hard(b, "Arm" + tag, soft=big(1.5))
        D.hard(b, "Fore" + tag, soft=lambda lo, hi: np.linalg.norm((lo + hi) / 2 - mid) < .45 and big(1.2)(lo, hi))      # noqa: B023
        D.hard(b, "Shin" + tag, soft=big(1.2))
        X.drop(b, "Crack" + tag, lambda m, col: abs(m[0]) > 1.68)
    s = b.pet.parts["Stones"]                               # eight small stones: as cubes only one would be left
    s.uvs = [False] * len(s.uvs)


def dress(b, M):
    b.put("Body", D.slab(2.36, 3.50, -.56, .56, -.30, .62, .16, SLATE), studs=False)      # the belly is closed behind its stones
    lo, hi = M["ForeL"].box(2.45, 2.75)
    b.put("ForeL", D.slab(2.40, 2.86, lo[0] + .01, hi[0] - .01, lo[1] + .01, hi[1] - .01, .25, SLATE), studs=False)
    b.put("ForeL", X.cuff((lo[0], lo[1], 2.40), (hi[0], hi[1], 2.84), "iron", "iron", .10, .06, stitches=False), studs=False)
    p = np.array((hi[0] + .16, (lo[1] + hi[1]) / 2, 2.62))
    b.put("ForeL", X.chain([p, p + (.18, 0, -.34), p + (.20, -.08, -.80), p + (.12, .06, -1.16)], .46, .30, .064, "iron", (1, 0, 0)), studs=False)
