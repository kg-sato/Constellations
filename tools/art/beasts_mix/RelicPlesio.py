"""RelicPlesio in the MIX look: flippers of overlapping slabs behind a gold edge, lit windows with gold rims instead of the drawn signs, a waterfall of light that hugs the cubes"""
import importlib.util
import os

import numpy as np

import _fine as X
import beast_facets as F


def mate(pid):
    spec = importlib.util.spec_from_file_location("mix_" + pid, os.path.join(os.path.dirname(os.path.abspath(__file__)), pid + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C, P = mate("StarclawCrab"), mate("PiscesTwins")            # their limbs of blocks, their fins

PUPIL, FIERCE, EYE = "slit", .85, 1.2
LEAN = 3
TILT = {"Head": 10, "Jaw": 37}
A = np.array
LIGHT = (64, 240, 216)
SEA = ((14, 84, 108), (36, 158, 164), (128, 232, 212))
FINS = {"Fin": ([(1.35, -1.55, 3.85), (2.85, -1.55, 3.20), (4.35, -.85, 1.95), (5.45, .45, .75)], (.80, 1.02, .86, .22), (.42, .32, .20, .07)),
        "Fin2": ([(1.15, 1.95, 3.85), (2.40, 2.35, 3.25), (3.55, 3.20, 2.25), (4.25, 4.25, 1.35)], (.62, .80, .66, .16), (.34, .26, .16, .06))}


def before(b):
    P.again(b, "RelicPlesio", sail=P.sail)
    for n in ("NeckGlow", "Neck2Glow"):                     # drawn signs: on cubes they read like letters
        X.drop(b, n, lambda m, c: abs(m[0]) > .25)
    X.drop(b, "BodyGlow", lambda m, c: abs(m[0]) > 1.45)
    X.drop(b, "Body", lambda m, c: np.linalg.norm(m - A((-1.4, -1.7, 4.9))) < .8 or np.linalg.norm(m - A((.8, 2.9, 4.8))) < .7)      # barnacles that looked like eyes
    for f in FINS:
        for s in "LR":
            C.skinless(b, f + s)
            X.drop(b, f + s + "Glow", lambda m, c: True)


def dress(b, M):
    for f, (path, chord, thick) in FINS.items():
        c = F.curve(path, 6)
        t = np.linspace(0, 1, 7)
        w, h = np.interp(t, np.linspace(0, 1, 4), chord), np.interp(t, np.linspace(0, 1, 4), thick)
        for s, tag in ((1, "L"), (-1, "R")):
            q = A((s, 1, 1))
            for i in (5, 4, 3, 2, 1, 0):                    # each slab lies a little under the one before it
                d = c[i + 1] - c[i]
                front = X.unit(np.cross(d, (0, 0, 1.0)))
                k = (w[i] + w[i + 1]) / 2 * (.96 if i % 2 else 1.0)
                b.put(f + tag, C.bar((c[i] - d * .16) * q, (c[i + 1] + d * .12) * q, front * q, k, (h[i] + h[i + 1]) / 2 * 1.02 + .02 * (5 - i), SEA, .94 if i < 4 else .62), studs=False)
            p = (c[2] * .5 + c[3] * .5)
            n = X.unit(np.cross(c[3] - c[2], np.cross(c[3] - c[2], (0, 0, 1.0))))
            n = n if n[2] > 0 else -n
            o = p + n * (h[2] + .10)
            b.put(f + tag + "Glow", F.bare([F.gem(o * q, n * q, 4, .46 * w[2], .15, .08)]), studs=False)
    line = F.curve([(0, -2.75, 4.40), (0, -3.95, 4.95), (0, -4.55, 6.20), (0, -4.20, 7.65), (0, -3.85, 8.95), (0, -4.35, 10.05)], 14)
    for part, i, r in (("Neck", 2, .30), ("Neck", 6, .22), ("Neck2", 8, .26), ("Neck2", 10, .20)):
        for s in (1, -1):
            p = M[part].face(line[i], (s, 0, 0))
            rim, light = X.panel(p + (.03 * s, 0, 0), (s, 0, 0), r, LIGHT, "night", "gold", i, long=1.25)
            b.put(part, rim, studs=False)
            b.put(part + "Glow", light, studs=False)
    B = M["Body"]
    for s in (1, -1):                                       # the water of the temple: five columns of light, each as long as it likes
        for j, z1 in enumerate((3.60, 3.00, 2.70, 3.10, 3.70)):
            y, z = -.35 + .34 * j, 4.60
            while z > z1:
                x = B.face((0, y, z - .2), (s, 0, 0))[0]
                b.put("BodyGlow", C.block((x + (.03 + .05 * (j % 2)) * s, y, z - .22), (.05, .13 + .02 * (j % 2), .235), (LIGHT, LIGHT, LIGHT)), studs=False)
                z -= .45
