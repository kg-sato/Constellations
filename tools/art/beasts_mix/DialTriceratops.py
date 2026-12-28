"""DialTriceratops in the MIX look: the dial stays one smooth plate, royal cuffs with a stone round its square legs, the armour of its shoulders lies on the cubes"""
import importlib.util
import os

import numpy as np

import _fine as X

spec = importlib.util.spec_from_file_location("mix_crab", os.path.join(os.path.dirname(os.path.abspath(__file__)), "StarclawCrab.py"))
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)                                  # its lamps

PUPIL, FIERCE, EYE = "slit", 1.0, 1.1
LEAN = 2
TILT = {"Head": 10, "Jaw": 35}
A = np.array
LIGHT = (44, 118, 255)
ROYAL = ((18, 40, 116), (38, 84, 196), (120, 170, 255))


def before(b):
    for n, p in b.pet.parts.items():
        p.sign = [False] * len(p.faces)                     # stripes are painted on the cubes
        if n == "Frill":
            p.uvs = [False] * len(p.faces)                  # cubes of its thin dish came through the dial
    for tag in ("FL", "FR", "HL", "HR"):
        X.drop(b, "Shin" + tag, lambda m, c: m[2] > .75)
        X.drop(b, "GlowShin" + tag, lambda m, c: True)
    for tag, s in (("FL", 1), ("FR", -1)):
        for n in ("Leg" + tag, "GlowLeg" + tag):
            X.shift(b, n, lambda m, c: True, (.20 * s, -.06, 0))


def dress(b, M):
    for tag, z in (("FL", 1.02), ("FR", 1.02), ("HL", 1.10), ("HR", 1.10)):
        n = "Shin" + tag
        s = 1 if tag[1] == "L" else -1
        lo, hi = M[n].box(z + .06, z + .36)
        b.put(n, X.cuff((lo[0], lo[1], z), (hi[0], hi[1], z + .42), ROYAL, "gold", .10, .06, stitches=False, buckle=False, rivets=tag[0] == "F"), studs=False)
        at, o = (((lo[0] + hi[0]) / 2, lo[1] - .13, z + .21), (0, -1, 0)) if tag[0] == "F" else ((hi[0] + .13 if s > 0 else lo[0] - .13, (lo[1] + hi[1]) / 2, z + .21), (s, 0, 0))
        set_, stone = C.lamp(at, o, .16, LIGHT)
        b.put(n, set_, studs=False)
        b.put("Glow" + n, stone, studs=False)
