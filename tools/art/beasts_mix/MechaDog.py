"""MechaDog in the MIX look: a cube head with lenses under steel shutters, a trunk of stacked blocks with dark seams and rivets, square pods, bars of light on the snout"""
import importlib.util
import os

import numpy as np

import _fine as X

_spec = importlib.util.spec_from_file_location("mix_drone", os.path.join(os.path.dirname(os.path.abspath(__file__)), "OrbitDrone.py"))
D = importlib.util.module_from_spec(_spec)                  # the other machine has the tools for plates and blocks
_spec.loader.exec_module(D)

PUPIL, FIERCE, EYE = "round", .9, 1.13
TILT = {"Head": 10, "Jaw": 34}
CYAN = (60, 230, 255)
WHITE, DARK, BLUE = ((132, 146, 190), (220, 228, 248), (255, 255, 255)), ((20, 24, 40), (52, 60, 86), (84, 94, 126)), ((20, 44, 140), (54, 110, 244), (140, 184, 255))


def before(b):
    for tag in "LR":                                        # the lens is a closed block: here is how one looks into it
        p = b.pet.parts["Lid" + tag]
        v = np.array([tuple(q) for q in p.verts])
        s = 1 if tag == "L" else -1
        p.way = X.unit((.62 * s, -.78, .12)), (v.min(0) + v.max(0)) / 2
    X.drop(b, "HeadGlow", lambda mid, col: True)
    D.hard(b, "Body", lambda lo, hi: True)                  # flank and rump come back as blocks
    for n in list(b.pet.order):
        if n.startswith("Pod") and b.pet.parts[n].kind == "part":
            D.hard(b, n, lambda lo, hi: True)
        elif n.startswith(("Leg", "Neck", "Tail")):
            D.hard(b, n)
        elif n.startswith("Shin"):
            D.hard(b, n, soft=lambda lo, hi: lo[2] < .35)   # the paws are cubes


def dress(b, M):
    for s in (1, -1):
        for z0, z1, x0, x1, y0, y1 in ((2.52, 3.12, .42, .84, -1.98, -.50), (3.19, 3.98, .50, 1.12, -2.08, -.12), (4.05, 4.74, .44, 1.00, -2.02, -.16)):
            x = sorted((x0 * s, x1 * s))
            b.put("Body", D.slab(z0, z1, *x, y0, y1, .12, WHITE), D.slab(z0 - .12, z0 + .07, x[0] + .07, x[1] - .07, y0 + .07, y1 - .07, .10, DARK), studs=False)
        for y in (-1.80, -.36):
            b.put("Body", X.stud((1.0 * s, y, 4.42), (s, 0, 0), .075, "iron"), studs=False)
        b.put("Body", D.slab(3.95, 4.42, *sorted((.10 * s, .84 * s)), 1.10, 2.32, .12, WHITE), D.slab(3.38, 3.90, *sorted((.10 * s, .64 * s)), 1.16, 2.40, .12, WHITE), studs=False)
        b.put("Pod" + ("L" if s > 0 else "R"), D.slab(4.98, 5.84, *sorted((.52 * s, 1.58 * s)), -1.24, .42, .10, WHITE), D.slab(5.80, 5.94, *sorted((.70 * s, 1.40 * s)), -.90, .10, .10, BLUE),
              *[X.stud((1.58 * s, y, z), (s, 0, 0), .075, "iron") for y, z in ((-1.0, 5.66), (.20, 5.16))], studs=False)
    B = M["Head"]
    g = B.snout
    y, z = g["y1"] - g["y0"], (g["z0"] + g["z1"]) / 2 + .02
    for s in (1, -1):                                       # two bars of light in a dark bed on each side of the snout
        x = g["x1"] if s > 0 else g["x0"]
        p, q = (x, g["y0"] + .08 * y, z), (x, g["y0"] + .32 * y, z)
        b.put("Head", X.seat(X.beam((x, p[1] - .05, z), (x, q[1] + .05, z), (s, 0, 0), (0, 0, 1), .05, .20, DARK[0]), B), studs=False)
        b.put("HeadGlow", *[X.seat(X.beam((x, p[1], z + e), (x, q[1], z + e), (s, 0, 0), (0, 0, 1), .08, .055, CYAN), B) for e in (.045, -.045)], studs=False)
