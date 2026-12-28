"""ParadoxPtero in the MIX look: a lance of a beak in three tapering blocks with teeth of its own, wing arms and legs of blocks, the breastplate on the cubes"""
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
TILT = {"Head": 15, "Jaw": 37}
BARE = ("Head", "Jaw")
A = np.array
RED, SKIN, GUM = ((104, 32, 52), (176, 58, 46), (232, 104, 62)), ((150, 58, 42), (232, 118, 48), (255, 186, 92)), ((92, 20, 54), (134, 34, 74), (190, 70, 104))
IVORY = (255, 246, 222)
R, PLACE, K = F.turn((15, 0, 0)), A((0, -2.70, 7.56)), 1.62
at = lambda *p: R @ A(p, float) * K + PLACE                                                                      # noqa: E731  the carved head's own space
HINGE = A((0, -.30, -.18))
low = lambda *p: at(*(F.turn((22, 0, 0)) @ (A(p, float) - HINGE) + HINGE))                                       # noqa: E731  the same on the open jaw


def before(b):
    p = b.pet.parts["Head"]                                 # the carved beak goes back into the face: the step made a square pipe of it
    for i in {i for f, u in zip(p.faces, p.uvs) if u for i in f}:
        q = R.T @ (A(tuple(p.verts[i])) - PLACE) / K
        if q[1] < -.90:
            p.verts[i] = type(p.verts[i])(at(q[0], -.90, q[2]))
    X.drop(b, "Head", lambda m, c: m[1] < at(0, -1.2, .2)[1] and max(c) < 90)
    C.skinless(b, "Jaw")
    for n in ("HeadFace", "JawFace"):
        X.drop(b, n, lambda m, c: True)
    for s, t in ((1, "L"), (-1, "R")):
        C.skinless(b, "Wing" + t)
        hip, dy = A((.48 * s, 1.25, 4.00)), 0 if s > 0 else -.35
        C.shank(b, "Shin" + t, hip + (.30 * s, -.95 + dy, -.45), hip + (.34 * s, -.55 + dy, -1.50), (.86 * s, -.25 + dy), (.32, .22, .19), SKIN, .92, 2.0, .20)
    for n in ("Body", "BodyGlow"):
        if n in b.pet.parts:
            X.shift(b, n, lambda m, c: m[1] < -1.1 and abs(m[0]) < .9 and m[2] > 4.55, (0, -.34, .04))


def dress(b, M):
    for n in ("LegR",):                         # one of its planes fell together with one of the body
        for v in b.pet.parts[n].verts:
            v.z += -0.02
    side = A((1.0, 0, 0))
    for y0, y1, z0, z1, w, h, k in ((-.72, -1.42, .13, .10, .46, .36, .86), (-1.34, -2.12, .09, .05, .34, .26, .84), (-2.04, -2.80, .04, -.01, .22, .17, .62)):
        b.put("Head", C.bar(at(0, y0, z0), at(0, y1, z1), side, w, h, RED, k), studs=False)
        e = h / K * .80                                     # the lighter edge of the beak and the gum under it
        b.put("Head", C.bar(at(0, y0, z0 - e), at(0, y1 - .02, z1 - e * k), side, w + .045, h * .22, SKIN, k), C.bar(at(0, y0, z0 - e - h * .16), at(0, y1, z1 - e * k - h * .16), side, w * .82, h * .16, GUM, k), studs=False)
    for s in (1, -1):
        b.put("Head", X.hole(at(.27 * s, -1.05, .19), R @ A((s, -.10, .15)), .085, (214, 92, 60), 0), studs=False)
        for i, t in enumerate(np.linspace(0, 1, 7)):        # teeth, long ones in front
            for part, f, a, z, long, up in (("HeadFace", at, (.28, -.80, -.10), (.11, -2.52, -.10), .20 + .14 * t, -1), ("JawFace", low, (.22, -.78, -.12), (.07, -2.24, -.08), .17 + .13 * t, 1)):
                p = A(a) + (A(z) - A(a)) * t
                o, e = f(p[0] * s, p[1], p[2]), f(p[0] * s, p[1] - .05, p[2] + long * up)
                d = X.unit(e - o)
                u = np.cross(d, side)
                b.put(part, X.rings([X.ring_of(4, o - d * .06, side, u, .095), X.ring_of(4, o + (e - o) * .5, side, u, .07), X.ring_of(4, e, side, u, .012)], [X.lighter(IVORY, -.12), IVORY]), studs=False)
    for y0, y1, z0, z1, w, h, k in ((-.24, -1.34, -.31, -.27, .44, .20, .74), (-1.26, -2.46, -.25, -.16, .30, .15, .46)):
        b.put("Jaw", C.bar(low(0, y0, z0), low(0, y1, z1), side, w, h, SKIN, k), C.bar(low(0, y0, z0 + h / K * .92), low(0, y1, z1 + h / K * .92 * k), side, w * .80, h * .20, GUM, k), studs=False)
    for s, t in ((1, "L"), (-1, "R")):
        q = A((s, 1, 1))
        root, elbow, wrist = A((.35, -.55, 5.0)) * q, A((2.05, .20, 5.60)) * q, A((3.00, -.75, 7.05)) * q
        g = A((0, 1.0, .2))
        b.put("Wing" + t, C.bar(root, elbow + (elbow - root) * .05, g, .36, .36, RED, .84), C.bar(elbow - (wrist - elbow) * .14, wrist, g, .29, .29, RED, .88), studs=False)
